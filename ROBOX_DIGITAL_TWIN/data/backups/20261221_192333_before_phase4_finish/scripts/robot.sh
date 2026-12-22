#!/usr/bin/env bash
# Short commands for the simulated robot. Run without arguments to see them.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

usage() {
  cat <<'TXT'
bash scripts/robot.sh COMMAND

  start                 open the robot and a basket in Gazebo (Ctrl+C closes it)
  start-rviz            the same, and RViz2 as well
  look [ANGLE]          only look at the robot in RViz2, arm at ANGLE degrees
  test                  check the robot model, about half a minute
  pictures              remake the pictures in documentation/images
  build                 needed after adding new files
  guesses               list the settings that are still estimates

With Gazebo running, in a second terminal:
  drive SPEED SECONDS   metres per second, at most 0.4; negative is backwards
  turn SPEED SECONDS    degrees per second; positive is left
  arm ANGLE             0 = stowed, 90 = up, 180 = behind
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
  test)       exec bash scripts/run.sh python3 robox_testing/simulation_tests/test_robot_model.py ;;
  pictures)   exec bash scripts/run.sh python3 scripts/05_robot_pictures.py ;;
  build)      exec bash scripts/04_build.sh ;;
  guesses)    awk '/^[a-z_]+:/{s=$1} /est: *true/{sub(/^ +/,""); print s " " $0}' robot_description/config/robot_params.yaml ;;
  drive|turn) need $# 2; number "$1"; number "$2"; tell "$cmd" "$1" "$2" ;;
  arm)        need $# 1; number "$1"; tell arm "$1" ;;
  where)      tell where ;;
  help|-h|--help) usage ;;
  *)          usage; exit 2 ;;
esac
