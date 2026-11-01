"""
Spec Comparator Service for IndustrialVerse AI
Compares observed machine sensor readings against registered rated parameters.
Identifies threshold violations (upper ceilings & lower floors) and computes deviations.
"""
import logging
from typing import Dict, Any, Tuple

logger = logging.getLogger(__name__)

def compare_readings_to_specs(
    raw_metrics: Dict[str, float],
    rated_parameters: Dict[str, dict]
) -> Tuple[Dict[str, dict], float]:
    """
    Compares raw extracted sensor metrics against the machine's rated parameters.

    Returns:
    - annotated_readings: Detailed dictionary mapping each parameter to its status & deviation.
    - health_score: Composite 0-100 machine health score based on deviations.
    """
    annotated = {}
    penalty_points = 0.0
    total_evaluated = 0

    for param_name, spec in rated_parameters.items():
        unit = spec.get("unit", "")
        rated = float(spec.get("rated", 0.0))
        max_val = float(spec.get("max", rated * 1.5)) if "max" in spec else None
        min_val = float(spec.get("min", rated * 0.5)) if "min" in spec else None
        desc = spec.get("description", param_name)

        # Look up value in raw metrics (multi-stage matching)
        value = None
        norm_param = param_name.lower().strip().replace(" ", "_").replace("-", "_")
        for suf in ["_psi", "_bar", "_pct", "_c", "_f", "_m3h", "_m3/h", "_mms", "_mm/s", "_mps", "_m/s", 
                    "_a", "_amp", "_amps", "_v", "_volt", "_volts", "_n", "_kn", "_kg", "_rpm", "_cfm", 
                    "_kgh", "_hz", "_s", "_sec", "_mmpm"]:
            if norm_param.endswith(suf):
                norm_param = norm_param[:-len(suf)]
                break

        # Stage 1: Exact match
        for k, v in raw_metrics.items():
            if k.lower() == param_name.lower():
                try:
                    value = float(v)
                    break
                except (ValueError, TypeError):
                    pass

        # Stage 2: Suffix-stripped normalized match
        if value is None:
            for k, v in raw_metrics.items():
                k_clean = k.lower().strip().replace(" ", "_").replace("-", "_")
                for suf in ["_psi", "_bar", "_pct", "_c", "_f", "_m3h", "_m3/h", "_mms", "_mm/s", "_mps", "_m/s", 
                            "_a", "_amp", "_amps", "_v", "_volt", "_volts", "_n", "_kn", "_kg", "_rpm", "_cfm", 
                            "_kgh", "_hz", "_s", "_sec", "_mmpm"]:
                    if k_clean.endswith(suf):
                        k_clean = k_clean[:-len(suf)]
                        break
                if k_clean == norm_param:
                    try:
                        value = float(v)
                        break
                    except (ValueError, TypeError):
                        pass

        # Stage 3: Substring / prefix-suffix match (e.g. valve_position in valve_position_pct)
        if value is None:
            for k, v in raw_metrics.items():
                k_lower = k.lower()
                if norm_param in k_lower or k_lower in norm_param:
                    try:
                        value = float(v)
                        break
                    except (ValueError, TypeError):
                        pass
        
        # If not present in log, use rated value as nominal placeholder
        is_missing = False
        if value is None:
            value = rated
            is_missing = True

        total_evaluated += 1

        # Calculate deviation percentage from rated operating point
        if rated != 0:
            deviation_pct = round(((value - rated) / rated) * 100, 1)
        else:
            deviation_pct = 0.0

        # Status evaluation
        status = "NORMAL"
        deviation_notes = []

        if not is_missing:
            # Check upper threshold
            if max_val is not None and value > max_val:
                overage = round(value - max_val, 2)
                if value > (max_val * 1.15):
                    status = "CRITICAL"
                    penalty_points += 30.0
                    deviation_notes.append(f"Exceeds max safe ceiling ({max_val}{unit}) by {overage}{unit} (+{deviation_pct}% over rated)")
                else:
                    status = "WARNING"
                    penalty_points += 15.0
                    deviation_notes.append(f"Above max safe ceiling ({max_val}{unit}) by {overage}{unit}")

            # Check lower threshold (e.g. pressure drop, belt speed drop, voltage sag)
            elif min_val is not None and value < min_val:
                underage = round(min_val - value, 2)
                if value < (min_val * 0.85):
                    status = "CRITICAL"
                    penalty_points += 28.0
                    deviation_notes.append(f"Severely dropped below minimum floor ({min_val}{unit}) by {underage}{unit} ({deviation_pct}% from rated)")
                else:
                    status = "WARNING"
                    penalty_points += 14.0
                    deviation_notes.append(f"Below minimum safe floor ({min_val}{unit}) by {underage}{unit}")

            # Significant deviation even if within absolute min/max
            elif abs(deviation_pct) >= 35.0:
                status = "WARNING"
                penalty_points += 10.0
                deviation_notes.append(f"{'+' if deviation_pct > 0 else ''}{deviation_pct}% shift from nominal rated baseline")
            else:
                deviation_notes.append(f"Operating nominally within tolerance ({'+' if deviation_pct > 0 else ''}{deviation_pct}% from rated)")
        else:
            deviation_notes.append(f"Sensor omitted from current log file (evaluated at rated spec {rated}{unit})")

        annotated[param_name] = {
            "value": round(value, 2),
            "unit": unit,
            "rated": rated,
            "max": max_val,
            "min": min_val,
            "description": desc,
            "status": status,
            "deviation_pct": deviation_pct,
            "summary": "; ".join(deviation_notes),
            "deviation": "; ".join(deviation_notes)
        }

    # Compute composite health score (10.0 to 98.0)
    calculated_health = max(12.0, min(98.0, round(100.0 - penalty_points, 1)))

    return annotated, calculated_health
