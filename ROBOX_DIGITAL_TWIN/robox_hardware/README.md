# robox_hardware

| File | What |
|---|---|
| `calibration_transfer.py` | real measurements (`data/calibration/measurements.json`) into robot settings and simulation settings, with a real vs simulation table; `--log FILE` compares a real run printed by Thonny with the simulation. See `documentation/hardware_integration.md` |
| `micropython/`, `xrp_adapter/` | empty placeholders: the XRPLib stand-in for Gazebo is `robox_simulation/adapters/xrp_sim.py`, the MicroPython check is `robot_programs/phase6_line_and_gaps/micropython_check.py` |

The robot program itself: `robot_programs/competition_robot_full/` (copy to the XRP) and `robot_programs/competition_robot/` (fallback).
