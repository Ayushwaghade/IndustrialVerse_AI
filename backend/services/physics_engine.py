"""
Physics Degradation Engine for Industrial Digital Twin
═══════════════════════════════════════════════════════
Deterministic, continuous mathematical wear & fatigue simulation for industrial equipment.
- Calibrates degradation curves to starting health and failure prediction boundary conditions.
- Models non-linear Weibull/exponential wear with operational micro-variance.
- Dynamically projects type-specific sensor parameters (e.g. belt speed, hydraulic bar, temp, vibration).
- Extracts critical threshold breaches and operational milestones with 0 token latency (sub-millisecond).
"""
import math
import random
from typing import Dict, Any, List, Optional, Tuple


def simulate_physics_degradation(
    machine_id: str,
    machine_name: str,
    machine_type: str,
    starting_health: float,
    current_readings: Dict[str, Any],
    rated_parameters: Dict[str, Dict[str, Any]],
    failure_prediction: Optional[Dict[str, Any]] = None,
    simulation_days: int = 30
) -> Dict[str, Any]:
    """
    Executes a high-precision deterministic degradation simulation over the requested days horizon.
    Returns:
    - simulation_summary: summary KPI metrics (failure day, final health, event count)
    - daily_simulation: day-by-day continuous time-series array with all dynamic parameters
    - milestones: list of significant operational threshold breach events
    """
    simulation_days = max(7, min(180, int(simulation_days)))
    h0 = max(10.0, min(100.0, float(starting_health)))

    # 1. Determine failure day boundary condition from failure_prediction if available
    pred_failure_day: Optional[int] = None
    pred_mode = ""
    if failure_prediction and isinstance(failure_prediction, dict):
        est_days = failure_prediction.get("estimated_days_to_failure")
        if est_days is not None:
            try:
                val = int(est_days)
                if val > 0:
                    pred_failure_day = val
            except (ValueError, TypeError):
                pass
        pred_mode = failure_prediction.get("primary_failure_mode", "")

    # If no prediction provided, determine if current health indicates impending failure
    if pred_failure_day is None:
        if h0 < 45.0:
            pred_failure_day = max(2, int(h0 * 0.15))
        elif h0 < 65.0:
            pred_failure_day = max(5, int(h0 * 0.35))
        else:
            # Asset is healthy - failure occurs far outside or late if at all
            pass

    # Critical health threshold for functional failure
    CRIT_HEALTH_THRESHOLD = 32.0
    WARN_HEALTH_THRESHOLD = 60.0

    daily: List[Dict[str, Any]] = []
    milestones: List[str] = []
    actual_failure_day: Optional[int] = None
    warning_day: Optional[int] = None
    critical_events_count = 0

    # Ensure deterministic pseudo-randomness per machine + day for smooth repeatable micro-variance
    seed_base = sum(ord(c) for c in f"{machine_id}_{simulation_days}_{round(h0)}")

    # 2. Baseline Day 0 Point (Exact measured state at log inspection time)
    day_0_point: Dict[str, Any] = {
        "day": 0,
        "health_score": round(h0, 1),
        "status": "CRITICAL" if h0 <= CRIT_HEALTH_THRESHOLD else ("WARNING" if h0 <= WARN_HEALTH_THRESHOLD else "OK"),
        "event": "Current Log Inspection Baseline"
    }

    for param_key, spec in rated_parameters.items():
        if not isinstance(spec, dict):
            continue
        rated = float(spec.get("rated", 100.0))
        v0 = float(current_readings.get(param_key, rated))
        if rated >= 500:
            day_0_point[param_key] = round(v0, 0)
        elif rated >= 10:
            day_0_point[param_key] = round(v0, 1)
        else:
            day_0_point[param_key] = round(v0, 2)

    # Ensure temperature & vibration keys exist for legacy compatibility
    if "temperature" not in day_0_point and "temperature" in current_readings:
        day_0_point["temperature"] = round(float(current_readings["temperature"]), 1)
    elif "temperature" not in day_0_point:
        day_0_point["temperature"] = 72.0

    if "vibration" not in day_0_point and "vibration" in current_readings:
        day_0_point["vibration"] = round(float(current_readings["vibration"]), 2)
    elif "vibration" not in day_0_point:
        day_0_point["vibration"] = 3.2

    daily.append(day_0_point)

    # 3. Daily Simulation Loop (Day 1 to simulation_days)
    for d in range(1, simulation_days + 1):
        # Calculate base health curve
        if pred_failure_day and pred_failure_day <= simulation_days:
            # Calibrated failure curve: reaches CRIT_HEALTH_THRESHOLD on pred_failure_day
            if d <= pred_failure_day:
                progress = (d / pred_failure_day) ** 1.35
                curr_health = h0 - (h0 - CRIT_HEALTH_THRESHOLD) * progress
            else:
                # Post-failure catastrophic plateau
                post_days = d - pred_failure_day
                curr_health = CRIT_HEALTH_THRESHOLD - 18.0 * (1.0 - math.exp(-0.18 * post_days))
        else:
            # Normal progressive wear curve
            decay_rate = max(0.12, (h0 - 40.0) / (simulation_days * 1.8))
            curr_health = h0 - (decay_rate * d) - (0.002 * (d ** 1.3))

        # Diurnal thermal/load operational harmonic fluctuation (sinusoidal micro-variance)
        harmonic_noise = 0.55 * math.sin(0.72 * d + seed_base) + 0.35 * math.cos(1.45 * d)
        effective_health = max(8.0, min(100.0, curr_health + harmonic_noise))
        effective_health = round(effective_health, 1)

        # Determine status
        if effective_health <= CRIT_HEALTH_THRESHOLD:
            status = "CRITICAL"
        elif effective_health <= WARN_HEALTH_THRESHOLD:
            status = "WARNING"
        else:
            status = "OK"

        event = None

        # Check health milestones
        if effective_health <= WARN_HEALTH_THRESHOLD and warning_day is None:
            warning_day = d
            event = f"Asset entered warning degradation threshold ({effective_health}%)"
            milestones.append(f"Day {d}: Equipment health dropped into WARNING band ({effective_health}%)")

        if effective_health <= CRIT_HEALTH_THRESHOLD and actual_failure_day is None:
            actual_failure_day = d
            event = f"CRITICAL FAILURE: Threshold breached ({effective_health}%). {pred_mode or 'Functional breakdown'}"
            critical_events_count += 1
            milestones.append(f"Day {d}: Functional mechanical breakdown threshold reached ({effective_health}%)")

        # 3. Simulate Dynamic Parameters for this machine
        daily_point: Dict[str, Any] = {
            "day": d,
            "health_score": effective_health,
            "status": status,
            "event": event
        }

        wear_ratio = max(0.0, min(1.0, (h0 - effective_health) / max(10.0, h0 - 20.0)))

        for param_key, spec in rated_parameters.items():
            if not isinstance(spec, dict):
                continue

            rated = float(spec.get("rated", 100.0))
            max_limit = float(spec.get("max", rated * 1.3))
            min_limit = float(spec.get("min", rated * 0.7))

            # Initial measured value or rated fallback
            v0 = float(current_readings.get(param_key, rated))

            # Parameter noise - smooth ramp-in from Day 0
            param_seed = seed_base + sum(ord(c) for c in param_key)
            ramp = min(1.0, d / 3.0)
            p_noise = ramp * 0.015 * rated * math.sin(0.9 * d + param_seed)

            # Determine drift direction:
            # Does this parameter escalate upward (e.g. temp, vibration, motor current)?
            # Or degrade downward (e.g. pressure, belt speed, cycle rate)?
            param_lower = param_key.lower()
            is_downward = any(term in param_lower for term in ["speed", "pressure", "flow", "factor", "resistance", "clearance"]) and "inlet" not in param_lower

            if is_downward and v0 <= rated:
                # Downward degradation towards/below min_limit
                drift_range = rated - min_limit
                escalation = max(rated - v0, drift_range * 0.6) * wear_ratio * 1.35
                sim_val = v0 - escalation + p_noise
                sim_val = max(min_limit * 0.4, sim_val)
            else:
                # Upward escalation towards/above max_limit
                drift_range = max_limit - rated
                escalation = max(v0 - rated, drift_range * 0.6) * wear_ratio * 1.35
                sim_val = v0 + escalation + p_noise
                sim_val = min(max_limit * 1.6, sim_val)

            # Check parameter breach milestone
            if sim_val > max_limit and d == actual_failure_day:
                critical_events_count += 1
                milestones.append(f"Day {d}: {param_key} exceeded safety ceiling ({round(sim_val, 2)} > {max_limit})")
            elif sim_val < min_limit and d == actual_failure_day:
                critical_events_count += 1
                milestones.append(f"Day {d}: {param_key} dropped below safety floor ({round(sim_val, 2)} < {min_limit})")

            # Round according to parameter scale
            if rated >= 500:
                daily_point[param_key] = round(sim_val, 0)
            elif rated >= 10:
                daily_point[param_key] = round(sim_val, 1)
            else:
                daily_point[param_key] = round(sim_val, 2)

        # For backward compatibility with legacy charts, ensure temperature and vibration keys always exist
        if "temperature" not in daily_point:
            temp_wear = 45.0 + (35.0 * wear_ratio) + (0.5 * math.sin(d))
            daily_point["temperature"] = round(temp_wear, 1)
        if "vibration" not in daily_point:
            vib_wear = 1.2 + (4.8 * wear_ratio) + (0.1 * math.cos(d))
            daily_point["vibration"] = round(vib_wear, 2)

        daily.append(daily_point)

    # Summary KPIs
    final_health = daily[-1]["health_score"] if daily else h0
    failure_day = actual_failure_day or pred_failure_day

    summary = {
        "days_simulated": simulation_days,
        "final_health_score": final_health,
        "failure_occurred": failure_day is not None and failure_day <= simulation_days,
        "failure_day": failure_day if (failure_day and failure_day <= simulation_days) else None,
        "critical_events_count": max(1 if (failure_day and failure_day <= simulation_days) else 0, critical_events_count),
        "warning_day": warning_day
    }

    return {
        "simulation_summary": summary,
        "daily_simulation": daily,
        "milestones": milestones[:6]
    }
