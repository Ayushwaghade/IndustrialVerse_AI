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
    "temperature": r"(?i)(?:temp(?:erature)?|casing\s*temp|winding\s*temp)[:\s]*([0-9]+\.?[0-9]*)\s*(?:°?[CF]|deg)?",
    "vibration": r"(?i)(?:vibr(?:ation)?|de_vib|housing\s*vib)[:\s]*([0-9]+\.?[0-9]*)\s*(?:mm\/s|g|m\/s2)?",
    "belt_speed": r"(?i)(?:belt\s*speed|line\s*speed|travel\s*speed)[:\s]*([0-9]+\.?[0-9]*)\s*(?:m\/s|m\/min|ft\/s)?",
    "belt_tension": r"(?i)(?:belt\s*tension|takeup\s*tension|tension)[:\s]*([0-9]+\.?[0-9]*)\s*(?:N|kN|lbs)?",
    "load_weight": r"(?i)(?:load(?:_weight)?|throughput|mass)[:\s]*([0-9]+\.?[0-9]*)\s*(?:kg|ton|lbs)?",
    "pressure": r"(?i)(?:press(?:ure)?|head\s*pressure|steam\s*pressure)[:\s]*([0-9]+\.?[0-9]*)\s*(?:psi|bar|kPa|MPa)?",
    "rpm": r"(?i)(?:rpm|rotational\s*speed|rotor\s*speed)[:\s]*([0-9]+\.?[0-9]*)",
    "voltage": r"(?i)(?:volt(?:age)?|supply\s*voltage)[:\s]*([0-9]+\.?[0-9]*)\s*[Vv]?",
    "current": r"(?i)(?:curr(?:ent)?|motor\s*current|amps)[:\s]*([0-9]+\.?[0-9]*)\s*[Aa]?",
    "flow_rate": r"(?i)(?:flow(?:_rate)?|delivery\s*rate)[:\s]*([0-9]+\.?[0-9]*)\s*(?:m3\/h|gpm|l\/s)?",
    "winding_temp": r"(?i)(?:winding\s*temp(?:erature)?)[:\s]*([0-9]+\.?[0-9]*)\s*(?:°?[CF]|deg)?",
    "steam_inlet_temp": r"(?i)(?:steam\s*(?:inlet)?\s*temp(?:erature)?)[:\s]*([0-9]+\.?[0-9]*)\s*(?:°?[CF]|deg)?",
    "health_score": r"(?i)health[_\s]?score[:\s]*([0-9]+\.?[0-9]*)"
}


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

        # For vibration, temperature, and current, peak/stress value is critical
        if "vib" in col:
            raw_metrics["vibration"] = max_val
        elif "temp" in col and "winding" in col:
            raw_metrics["winding_temp"] = max_val
        elif "temp" in col:
            raw_metrics["temperature"] = max_val
        elif "belt" in col and "speed" in col:
            raw_metrics["belt_speed"] = avg_val
        elif "tension" in col:
            raw_metrics["belt_tension"] = min_val # loss of tension is critical
        elif "rpm" in col or "speed" in col:
            raw_metrics["rpm"] = avg_val
        elif "pressure" in col:
            raw_metrics["pressure"] = avg_val
        elif "volt" in col:
            raw_metrics["voltage"] = avg_val
        elif "curr" in col:
            raw_metrics["current"] = max_val
        elif "flow" in col:
            raw_metrics["flow_rate"] = avg_val
        elif "load" in col or "weight" in col:
            raw_metrics["load_weight"] = max_val
        else:
            raw_metrics[col] = avg_val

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
