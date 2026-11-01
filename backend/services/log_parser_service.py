"""
Log Parser Service for IndustrialVerse AI
Parses uploaded log files (PDF reports, CSV time-series data, and JSON logs).
Extracts raw numerical sensor metrics and descriptive log text for machine analysis.
"""
import io
import re
import csv
import json
import logging
from typing import Dict, Any, Tuple
import pymupdf as fitz

logger = logging.getLogger(__name__)

# Generalized regex patterns matching common industrial telemetry terms
COMMON_METRIC_PATTERNS = {
    "temperature": r"(?i)(?:temp(?:erature)?|casing\s*temp|winding\s*temp|fluid\s*temp)[:\s]*([0-9]+\.?[0-9]*)\s*(?:°?[CF]|deg)?",
    "vibration": r"(?i)(?:vibr(?:ation)?|de_vib|housing\s*vib)[:\s]*([0-9]+\.?[0-9]*)\s*(?:mm\/s|g|m\/s2)?",
    "belt_speed": r"(?i)(?:belt\s*speed|line\s*speed|travel\s*speed)[:\s]*([0-9]+\.?[0-9]*)\s*(?:m\/s|m\/min|ft\/s)?",
    "belt_tension": r"(?i)(?:belt\s*tension|takeup\s*tension|tension)[:\s]*([0-9]+\.?[0-9]*)\s*(?:N|kN|lbs)?",
    "load_weight": r"(?i)(?:load(?:_weight)?|throughput|mass)[:\s]*([0-9]+\.?[0-9]*)\s*(?:kg|ton|lbs)?",
    "pressure": r"(?i)(?:press(?:ure)?|head\s*pressure|steam\s*pressure|inlet\s*pressure|outlet\s*pressure|actuator\s*pressure)[:\s]*([0-9]+\.?[0-9]*)\s*(?:psi|bar|kPa|MPa)?",
    "rpm": r"(?i)(?:rpm|rotational\s*speed|rotor\s*speed|spindle\s*speed)[:\s]*([0-9]+\.?[0-9]*)",
    "voltage": r"(?i)(?:volt(?:age)?|supply\s*voltage)[:\s]*([0-9]+\.?[0-9]*)\s*[Vv]?",
    "current": r"(?i)(?:curr(?:ent)?|motor\s*current|amps)[:\s]*([0-9]+\.?[0-9]*)\s*[Aa]?",
    "flow_rate": r"(?i)(?:flow(?:_rate)?|delivery\s*rate)[:\s]*([0-9]+\.?[0-9]*)\s*(?:m3\/h|gpm|l\/s|cfm)?",
    "valve_position": r"(?i)(?:valve\s*position|valve\s*pos|opening)[:\s]*([0-9]+\.?[0-9]*)\s*%?",
    "winding_temp": r"(?i)(?:winding\s*temp(?:erature)?)[:\s]*([0-9]+\.?[0-9]*)\s*(?:°?[CF]|deg)?",
    "steam_inlet_temp": r"(?i)(?:steam\s*(?:inlet)?\s*temp(?:erature)?)[:\s]*([0-9]+\.?[0-9]*)\s*(?:°?[CF]|deg)?",
    "health_score": r"(?i)health[_\s]?score[:\s]*([0-9]+\.?[0-9]*)"
}

COMMON_UNIT_SUFFIXES = [
    "_psi", "_bar", "_pct", "_c", "_f", "_m3h", "_m3/h", "_mms", "_mm/s", "_mps", "_m/s", 
    "_a", "_amp", "_amps", "_v", "_volt", "_volts", "_n", "_kn", "_kg", "_rpm", "_cfm", 
    "_kgh", "_hz", "_s", "_sec", "_mmpm"
]

def strip_metric_suffix(key: str) -> str:
    k = key.strip().lower().replace(" ", "_").replace("-", "_")
    for suf in COMMON_UNIT_SUFFIXES:
        if k.endswith(suf):
            k = k[:-len(suf)]
            break
    return k


def parse_pdf_log(file_bytes: bytes) -> Dict[str, Any]:
    """Extract text and metrics from a PDF log or maintenance report."""
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    full_text = ""
    for page in doc:
        full_text += page.get_text() + "\n"
    doc.close()

    raw_metrics = {}
    for metric_name, pattern in COMMON_METRIC_PATTERNS.items():
        match = re.search(pattern, full_text)
        if match:
            try:
                raw_metrics[metric_name] = float(match.group(1))
            except ValueError:
                pass

    return {
        "file_type": "pdf",
        "log_text": full_text.strip(),
        "raw_metrics": raw_metrics,
        "raw_columns": list(raw_metrics.keys()),
        "run_duration_hours": 24.0
    }


def parse_csv_log(file_bytes: bytes) -> Dict[str, Any]:
    """
    Parse a CSV time-series log (e.g. 24 hours of minute-by-minute sensor readings).
    Computes statistical summaries (mean, peak, min) for each sensor column.
    """
    content = file_bytes.decode("utf-8", errors="ignore")
    reader = csv.DictReader(io.StringIO(content))
    
    rows = list(reader)
    if not rows:
        return {"file_type": "csv", "log_text": "Empty CSV file", "raw_metrics": {}, "run_duration_hours": 0.0}

    num_samples = len(rows)
    column_values: Dict[str, list] = {}

    for row in rows:
        for col_name, val in row.items():
            if not col_name or col_name.lower() in ("timestamp", "time", "date", "index", "id"):
                continue
            cleaned_col = col_name.strip().lower().replace(" ", "_").replace("-", "_")
            try:
                numeric_val = float(val)
                if cleaned_col not in column_values:
                    column_values[cleaned_col] = []
                column_values[cleaned_col].append(numeric_val)
            except (ValueError, TypeError):
                continue

    raw_metrics = {}
    stats_summary = []

    for col, values in column_values.items():
        if not values:
            continue
        avg_val = round(sum(values) / len(values), 2)
        max_val = round(max(values), 2)
        min_val = round(min(values), 2)

        lower_col = col.lower()

        # Decide representative stress value:
        # Downward sensitive metrics: loss of tension, actuator pressure loss, outlet starvation, feedwater, coolant
        if any(term in lower_col for term in ["tension", "actuator", "outlet", "feedwater", "coolant"]):
            rep_val = min_val if abs(min_val - avg_val) >= abs(max_val - avg_val) else avg_val
        # Upward sensitive metrics: vibration, temperature, current, load, inlet overpressure, valve hunting
        elif any(term in lower_col for term in ["vib", "temp", "curr", "load", "weight", "inlet", "valve_pos"]):
            rep_val = max_val if abs(max_val - avg_val) >= abs(min_val - avg_val) else avg_val
        else:
            rep_val = avg_val

        clean_col = strip_metric_suffix(col)

        # Store both exact column and suffix-stripped key (e.g. inlet_pressure_psi and inlet_pressure)
        raw_metrics[col] = rep_val
        raw_metrics[clean_col] = rep_val

        # Also store common canonical fallback aliases if not already populated
        if "vib" in lower_col and "vibration" not in raw_metrics:
            raw_metrics["vibration"] = max_val
        elif "temp" in lower_col and "winding" in lower_col and "winding_temp" not in raw_metrics:
            raw_metrics["winding_temp"] = max_val
        elif "temp" in lower_col and "temperature" not in raw_metrics:
            raw_metrics["temperature"] = max_val
        elif "curr" in lower_col and "current" not in raw_metrics:
            raw_metrics["current"] = max_val
        elif "rpm" in lower_col and "rpm" not in raw_metrics:
            raw_metrics["rpm"] = avg_val
        elif "flow" in lower_col and "flow_rate" not in raw_metrics:
            raw_metrics["flow_rate"] = rep_val
        elif ("pressure" in lower_col or "press" in lower_col) and "pressure" not in raw_metrics:
            raw_metrics["pressure"] = rep_val

        stats_summary.append(f"{col}: avg={avg_val}, max={max_val}, min={min_val}")

    summary_text = (
        f"24-Hour Continuous Run Log. {num_samples} telemetry samples processed.\n"
        f"Telemetry Profile: " + "; ".join(stats_summary)
    )

    # Build structured chronological time-series table for AI context
    headers = [k for k in rows[0].keys() if k and k.lower() not in ("machine_id", "id")]
    
    # Format time-series rows
    if num_samples <= 120:
        display_rows = rows
    else:
        # Sample evenly across long logs, always keeping first 5 and last 15 critical rows
        step = max(1, num_samples // 80)
        selected_indices = set(range(0, min(5, num_samples)))
        selected_indices.update(range(0, num_samples, step))
        selected_indices.update(range(max(0, num_samples - 15), num_samples))
        display_rows = [rows[i] for i in sorted(selected_indices)]

    table_lines = [" | ".join(headers)]
    table_lines.append("-" * len(table_lines[0]))
    for r in display_rows:
        row_vals = [str(r.get(h, "")) for h in headers]
        table_lines.append(" | ".join(row_vals))

    timeline_table = "\n".join(table_lines)
    first_r = rows[0]
    last_r = rows[-1]
    first_ts = first_r.get("timestamp") or first_r.get("time") or "Start"
    last_ts = last_r.get("timestamp") or last_r.get("time") or "End"

    full_log_text = (
        f"CHRONOLOGICAL TELEMETRY STREAM ({num_samples} time-series samples from {first_ts} to {last_ts}):\n"
        f"Statistical Summary (Peak & Nominal): " + "; ".join(stats_summary) + "\n\n"
        f"DETAILED TIMESTAMPED TIMELINE TABLE:\n"
        f"{timeline_table}"
    )

    return {
        "file_type": "csv",
        "log_text": full_log_text,
        "raw_metrics": raw_metrics,
        "raw_columns": list(column_values.keys()),
        "run_duration_hours": round(num_samples / 60.0, 1) if num_samples > 60 else 1.0
    }


def parse_json_log(file_bytes: bytes) -> Dict[str, Any]:
    """Parse a structured JSON log payload."""
    data = json.loads(file_bytes.decode("utf-8"))
    
    # Extract raw metrics from sensor_data or top-level keys
    raw_metrics = data.get("sensor_data", {})
    if not raw_metrics:
        raw_metrics = {k: v for k, v in data.items() if isinstance(v, (int, float))}

    log_text = data.get("log_text", "")
    if not log_text and "notes" in data:
        log_text = data["notes"]
    if not log_text:
        log_text = f"JSON telemetry payload containing metrics: {list(raw_metrics.keys())}"

    return {
        "file_type": "json",
        "log_text": log_text,
        "raw_metrics": raw_metrics,
        "raw_columns": list(raw_metrics.keys()),
        "run_duration_hours": float(data.get("run_duration_hours", 24.0))
    }


def parse_uploaded_log(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    """General dispatcher based on file extension."""
    lower_name = filename.lower()
    if lower_name.endswith(".csv"):
        return parse_csv_log(file_bytes)
    elif lower_name.endswith(".json"):
        return parse_json_log(file_bytes)
    else:
        # Default to PDF parser
        return parse_pdf_log(file_bytes)
