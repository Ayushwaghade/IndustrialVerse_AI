"""
Sensor Signature & Telemetry Compatibility Validator for IndustrialVerse AI
Enforces physical compatibility between uploaded telemetry logs and target machines.
Prevents cross-machine contamination without requiring strict machine ID strings.
"""
import re
import logging
from typing import Dict, Any, List, Tuple, Optional, Set

logger = logging.getLogger(__name__)

# Common electromechanical metrics that can appear on almost any industrial asset
GENERIC_SENSORS: Set[str] = {
    "temperature",
    "vibration",
    "voltage",
    "current"
}

# Machine type profiles defining sensor signatures
MACHINE_SIGNATURES: Dict[str, Dict[str, Any]] = {
    "conveyor": {
        "display_name": "Conveyor Belt",
        "exclusive_sensors": {"belt_speed", "belt_tension", "load_weight", "load_kg"},
        "forbidden_sensors": {"steam_inlet_temp", "flow_rate", "steam_pressure", "boiler_temp"},
        "required_one_of": {"belt_speed", "belt_tension", "load_weight"}
    },
    "turbine": {
        "display_name": "Steam Turbine",
        "exclusive_sensors": {"steam_inlet_temp", "steam_temp", "pressure", "rpm", "steam_pressure"},
        "forbidden_sensors": {"belt_speed", "belt_tension", "load_weight", "flow_rate"},
        "required_one_of": {"steam_inlet_temp", "pressure", "rpm"}
    },
    "pump": {
        "display_name": "Centrifugal Pump",
        "exclusive_sensors": {"flow_rate", "flow", "discharge_pressure", "head_pressure"},
        "forbidden_sensors": {"belt_speed", "belt_tension", "steam_inlet_temp", "load_weight", "winding_temp"},
        "required_one_of": {"flow_rate", "pressure"}
    },
    "motor": {
        "display_name": "Electric Motor",
        "exclusive_sensors": {"winding_temp", "rotor_rpm", "rpm"},
        "forbidden_sensors": {"belt_speed", "belt_tension", "steam_inlet_temp", "flow_rate", "load_weight"},
        "required_one_of": {"winding_temp", "rpm"}
    }
}


def _match_profile(machine_type: str) -> Optional[Dict[str, Any]]:
    """Resolve equipment profile based on machine_type string."""
    mt = (machine_type or "").lower().strip()
    for key, profile in MACHINE_SIGNATURES.items():
        if key in mt:
            return profile
    return None


def _normalize_sensor_name(s: str) -> str:
    """Normalize raw sensor column name into canonical identifier."""
    name = s.lower().strip()
    name = re.sub(r'[^a-z0-9_]', '', name.replace(' ', '_').replace('-', '_'))
    
    # Map common variations
    if "belt" in name and "speed" in name:
        return "belt_speed"
    if "tension" in name:
        return "belt_tension"
    if "load" in name or "weight" in name:
        return "load_weight"
    if "steam" in name and "temp" in name:
        return "steam_inlet_temp"
    if "winding" in name and "temp" in name:
        return "winding_temp"
    if "flow" in name:
        return "flow_rate"
    if "press" in name:
        return "pressure"
    if "vib" in name:
        return "vibration"
    if "temp" in name:
        return "temperature"
    if "curr" in name or "amp" in name:
        return "current"
    if "volt" in name:
        return "voltage"
    if "rpm" in name or "speed" in name:
        return "rpm"

    return name


def validate_log_compatibility(
    raw_metrics: Dict[str, float],
    machine_name: str,
    machine_type: str,
    rated_parameters: Dict[str, dict],
    raw_columns: Optional[List[str]] = None
) -> Tuple[bool, Optional[str]]:
    """
    Validates that extracted telemetry is physically compatible with target equipment.
    
    Returns:
    - (True, None) if compatible
    - (False, error_message) if incompatible
    """
    profile = _match_profile(machine_type)
    rated_param_keys = {k.lower() for k in rated_parameters.keys()}

    # Collect all detected normalized sensors from raw metrics and columns
    detected_sensors: Set[str] = set()
    for k in raw_metrics.keys():
        detected_sensors.add(_normalize_sensor_name(k))

    if raw_columns:
        for col in raw_columns:
            detected_sensors.add(_normalize_sensor_name(col))

    # ─────────────────────────────────────────────────────────────────────────────
    # CHECK 1: FORBIDDEN FOREIGN SENSORS (Negative Signature Check)
    # ─────────────────────────────────────────────────────────────────────────────
    if profile:
        forbidden = profile.get("forbidden_sensors", set())
        conflicting = detected_sensors.intersection(forbidden)
        if conflicting:
            conflicting_str = ", ".join(f"'{c}'" for c in sorted(conflicting))
            return False, (
                f"Incompatible Telemetry: Uploaded log contains {conflicting_str}, "
                f"which cannot be evaluated on a {profile['display_name']} ({machine_name}). "
                f"Please ensure you selected the correct equipment for this file."
            )

    # Also check if log contains sensors foreign to the machine's rated parameters
    # (e.g. if target machine doesn't have belt_speed/belt_tension and log has them)
    conveyor_specific = {"belt_speed", "belt_tension", "load_weight"}
    if not conveyor_specific.intersection(rated_param_keys):
        # Machine is NOT a conveyor, but log has conveyor sensors
        conveyor_detected = detected_sensors.intersection(conveyor_specific)
        if conveyor_detected:
            c_str = ", ".join(f"'{c}'" for c in sorted(conveyor_detected))
            return False, (
                f"Incompatible Telemetry: Uploaded file contains conveyor-specific sensors ({c_str}), "
                f"which do not exist on '{machine_name}' ({machine_type})."
            )

    turbine_specific = {"steam_inlet_temp"}
    if not turbine_specific.intersection(rated_param_keys):
        turbine_detected = detected_sensors.intersection(turbine_specific)
        if turbine_detected:
            t_str = ", ".join(f"'{t}'" for t in sorted(turbine_detected))
            return False, (
                f"Incompatible Telemetry: Uploaded file contains steam turbine sensors ({t_str}), "
                f"which do not exist on '{machine_name}' ({machine_type})."
            )

    # ─────────────────────────────────────────────────────────────────────────────
    # CHECK 2: CORE EQUIPMENT METRIC REQUIREMENT (Primary Parameter Check)
    # ─────────────────────────────────────────────────────────────────────────────
    if profile:
        required_one_of = profile.get("required_one_of", set())
        # Filter required_one_of to only those present in rated_parameters
        relevant_required = required_one_of.intersection(rated_param_keys)
        if relevant_required:
            has_primary = bool(detected_sensors.intersection(relevant_required))
            if not has_primary:
                # Log only contains generic sensors (like temp and vib) and misses defining sensors
                req_str = ", ".join(f"'{r}'" for r in sorted(relevant_required))
                return False, (
                    f"Insufficient Sensor Coverage: Telemetry log only contains generic metrics "
                    f"and is missing primary operating parameters for {profile['display_name']} "
                    f"(expected at least one of: {req_str})."
                )

    # ─────────────────────────────────────────────────────────────────────────────
    # CHECK 3: MINIMUM TELEMETRY COVERAGE THRESHOLD
    # ─────────────────────────────────────────────────────────────────────────────
    if rated_param_keys:
        matched_params = set()
        for p in rated_param_keys:
            norm_p = _normalize_sensor_name(p)
            if norm_p in detected_sensors or p in raw_metrics:
                matched_params.add(p)

        coverage_ratio = len(matched_params) / len(rated_param_keys)
        # Require at least 40% coverage
        if coverage_ratio < 0.40 and len(matched_params) < 3:
            missing_params = sorted(rated_param_keys - matched_params)
            missing_str = ", ".join(f"'{m}'" for m in missing_params[:4])
            return False, (
                f"Low Telemetry Coverage: Log file only provides {len(matched_params)} of "
                f"{len(rated_param_keys)} rated parameters ({round(coverage_ratio * 100)}% coverage) "
                f"for '{machine_name}'. Missing core sensors: {missing_str}."
            )

    return True, None
