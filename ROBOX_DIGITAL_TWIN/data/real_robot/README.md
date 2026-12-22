# ROBOX 2026 — Real Robot Data Package (`real_robot/`)

Collected strictly from `/home/kundhan/Documents/RoboX` and this project's conversation history so another AI assistant can match a simulation to the **real** robot.

- No existing project files were modified, moved, or deleted.
- No passwords, API keys, Wi-Fi details, or personal information are included.

## Contents

- `ROBOT_SPECS.md` — Complete table of hardware, pins, geometry, sensors, actuators, firmware, control/PID parameters, and arena specs with value, unit, source, and status.
- `CALIBRATION_HISTORY.md` — Chronological log of real hardware tests, measurements, bugs found, and parameter changes.
- `SIMULATION_SUMMARY.json` — Machine-readable summary of the newest values.
- `code_snapshot/` — Unmodified copies of `calibration.json`, `config.py`, `pid.py`, `odometry.py`, `turn_controller.py`, `line_follower.py`, and `line_follower_v2.py`.

## Status Legend

- **MEASURED** — Measured directly on the real robot/hardware.
- **CODE** — A setting defined in project source code.
- **DATASHEET** — From an official datasheet, board definition (`pins.csv`), library source, or competition rulebook.
- **ESTIMATE** — Assumed or calculated from other values.
- **NOT FOUND** — Not present in project files or conversation history.
