# robox_testing

| What | Command |
|---|---|
| all automated tests A to M, report in `reports/<time>/` | `python3 robox_testing/run_tests.py` (see `documentation/testing.md`) |
| sensor and motor formulas | `python3 robox_testing/unit_tests/test_models.py` |
| robot model in Gazebo | `bash scripts/robot.sh test` |
| sensors in Gazebo | `bash scripts/robot.sh test-sensors` |
| fields against the rulebook | `bash scripts/robot.sh test-arena` |

`hardware_tests/` and `integration_tests/` are empty: tests on the real robot are `robot_programs/competition_robot_full/check_robot.py`
and `arm_test.py`, run on the robot itself (see `documentation/hardware_integration.md`).
