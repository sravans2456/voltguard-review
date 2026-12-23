# VoltGuard telemetry review

An offline review tool for synthetic water-pipeline telemetry. Run `python monitor.py` for the bundled demo and `python -m unittest -v` for the tests. Python 3.11 or later needs no additional packages.

Use `python monitor.py samples.jsonl` for a normalized export following the example. Samples contain elapsed seconds, pump speed in RPM, valve position as a percentage and pressure in bar. The example flags line 3 for a pressure warning, INTLK-001 and a valve slew violation.

The streaming reader validates samples, checks simulated thresholds and compares consecutive readings using elapsed time. Invalid rows interrupt rate calculations. The two interlock predicates mirror the bundled illustrative rules. The tool emits JSON findings with source line numbers.

This component uses synthetic telemetry only. It performs no network I/O or device control. It does not parse raw Modbus traffic, predict hydraulic states, or implement the proposed control dashboard. The illustrative limits have no industrial certification.
