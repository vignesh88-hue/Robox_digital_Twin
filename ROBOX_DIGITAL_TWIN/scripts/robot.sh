#!/usr/bin/env bash
# Short commands for the simulated robot. Run without arguments to see them.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

usage() {
  cat <<'TXT'
bash scripts/robot.sh COMMAND

  dashboard             everything in the browser: http://localhost:8026
  test-all [--help]     automated tests A to M with a report, a few minutes, no window (phase 11)
  fast-check [--help]   the competition program over many fields in the fast 2-D simulation
  calibrate [FILE]      real measurements into robot settings and simulation settings (phase 12)
  start                 open the robot and a basket in Gazebo (Ctrl+C closes it)
  start-rviz            the same, and RViz2 as well
  look [ANGLE]          only look at the robot in RViz2, arm at ANGLE degrees
  test                  check the robot model, about half a minute
  test-sensors [GROUP]  check motors, sensors and servo, about 1.5 minutes; groups:
                        motors low-battery imu ultrasonic line servo ros reset
  test-models           check the sensor and motor formulas without Gazebo, a few seconds
  arena LEVEL [FIELD]   open a competition field in Gazebo, the robot stands at the start (Ctrl+C closes it)
                        LEVEL 1 practice (FIELD: line corner junction gap maze), 2 basic,
                        3 competition, 4 extra hard (FIELD: any number; the same number = the same field)
  make-arena LEVEL [FIELD]   only make the field, its map and the rule check
  test-arena            check many fields against the rulebook and try the levels in Gazebo
  try-fields [--help]   drive the line and gap program over many fields and save the results (phase 6)
  pictures              remake the pictures in documentation/images
  build                 needed after adding new files
  guesses               list the settings that are still estimates

With Gazebo running, in a second terminal:
  drive SPEED SECONDS   metres per second, at most 0.4; negative is backwards
  turn SPEED SECONDS    degrees per second; positive is left
  arm ANGLE             0 = stowed, 90 = up, 180 = behind
  run-code FILE         run your own robot program (MicroPython with XRPLib) on the simulated robot
  follow [SECONDS]      run your LineFollowerV2 and show how far it gets
  restart               put robot, basket and obstacles back to the start
  where                 show the position measured by the wheels
TXT
}

number() { [[ "$1" =~ ^-?([0-9]+\.?[0-9]*|\.[0-9]+)$ ]] || { echo "Not a number: $1" >&2; exit 2; }; }
need() { [ "$1" -ge "$2" ] || { usage; exit 2; }; }
tell() { exec bash scripts/run.sh python3 scripts/command_robot.py "$@"; }

cmd=${1:-help}; [ $# -eq 0 ] || shift
case "$cmd" in
  start)      exec bash scripts/run.sh ros2 launch robox_gazebo robot.launch.py basket:=true ;;
  start-rviz) exec bash scripts/run.sh ros2 launch robox_gazebo robot.launch.py basket:=true rviz:=true ;;
  look)       a=${1:-0}; number "$a"
              exec bash scripts/run.sh ros2 launch robox_description view_robot.launch.py "arm_deg:=$a" ;;
  dashboard)  exec bash scripts/run.sh python3 robox_control/dashboard/server.py ;;
  test-all)   exec python3 robox_testing/run_tests.py "$@" ;;
  fast-check) exec python3 robot_programs/phase7_maze/fast_check.py "$@" ;;
  calibrate)  exec python3 robox_hardware/calibration_transfer.py "$@" ;;
  arena)      need $# 1
              out=$(bash scripts/run.sh python3 competition_arena/make_arena.py "$@") || { echo "$out"; exit 1; }
              echo "$out"
              exec bash scripts/run.sh ros2 launch robox_gazebo robot.launch.py "arena:=$(tail -n 1 <<<"$out")" "gui:=${ROBOX_GUI:-true}" ;;
  make-arena) need $# 1; exec bash scripts/run.sh python3 competition_arena/make_arena.py "$@" ;;
  test-arena) exec bash scripts/run.sh python3 robox_testing/simulation_tests/test_arena.py "$@" ;;
  run-code)   need $# 1; exec bash scripts/run.sh python3 -m robox_simulation.run_code "$@" ;;
  follow)     exec bash scripts/run.sh python3 -m robox_simulation.run_code scripts/follow_line_v2.py "$@" ;;
  restart)    exec bash scripts/run.sh python3 -m robox_simulation.run_code --restart ;;
  try-fields) exec bash scripts/run.sh python3 robot_programs/phase6_line_and_gaps/try_fields.py "$@" ;;
  test)       exec bash scripts/run.sh python3 robox_testing/simulation_tests/test_robot_model.py ;;
  test-sensors) exec bash scripts/run.sh python3 robox_testing/simulation_tests/test_sensors.py "$@" ;;
  test-models) exec bash scripts/run.sh python3 robox_testing/unit_tests/test_models.py ;;
  pictures)   exec bash scripts/run.sh python3 scripts/05_robot_pictures.py ;;
  build)      exec bash scripts/04_build.sh ;;
  guesses)    awk '/^[a-z_]+:/{s=$1} /^ .*est: *true/{sub(/^ +/,""); print s " " $0}' robot_description/config/{robot,sensor}_params.yaml ;;
  drive|turn) need $# 2; number "$1"; number "$2"; tell "$cmd" "$1" "$2" ;;
  arm)        need $# 1; number "$1"; tell arm "$1" ;;
  where)      tell where ;;
  help|-h|--help) usage ;;
  *)          usage; exit 2 ;;
esac
