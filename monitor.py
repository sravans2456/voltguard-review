"""Read-only review of synthetic VoltGuard telemetry exports."""
import argparse
import json
import math
from pathlib import Path


def review(rows):
    limits = json.loads(Path(__file__).with_name("equipment_limits.json").read_text())["safety_limits"]
    previous = None
    for number, line in enumerate(rows, 1):
        try:
            row = json.loads(line)
            fields = [row[key] for key in ("seconds", "pump_speed_rpm", "valve_position_pct", "pressure_bar")]
            if any(type(value) not in (int, float) or not math.isfinite(value) for value in fields):
                raise ValueError
            seconds, speed, valve, pressure = fields
            if seconds < 0 or (previous and seconds <= previous[0]):
                raise ValueError
        except (ValueError, KeyError, TypeError, OverflowError):
            yield {"line": number, "issues": ["invalid_sample"]}
            previous = None
            continue
        issues = []
        if not 0 <= valve <= 100 or speed < 0 or pressure < 0:
            issues.append("invalid_range")
        if pressure >= limits["pressure_bar"]["high_warning_threshold"]:
            issues.append("pressure_warning")
        if speed > limits["pump_speed_rpm"]["max_operating_speed"]:
            issues.append("speed_warning")
        if speed > 1200 and valve < 10:
            issues.append("INTLK-001")
        if speed > 1000 and valve < 2:
            issues.append("INTLK-002")
        if previous and "invalid_range" not in issues:
            elapsed = seconds - previous[0]
            if abs(speed - previous[1]) > elapsed * limits["pump_speed_rpm"]["max_ramp_rate_rpm_per_sec"]:
                issues.append("pump_ramp")
            if abs(valve - previous[2]) > elapsed * limits["valve_position_pct"]["max_slew_rate_pct_per_sec"]:
                issues.append("valve_slew")
        previous = None if "invalid_range" in issues else (seconds, speed, valve)
        if issues:
            yield {"line": number, "issues": issues}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, default=Path(__file__).with_name("demo.jsonl"))
    with parser.parse_args().file.open(encoding="utf-8") as stream:
        for finding in review(stream):
            print(json.dumps(finding))
