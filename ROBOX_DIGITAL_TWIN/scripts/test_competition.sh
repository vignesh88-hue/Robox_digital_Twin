#!/usr/bin/env bash
# Tests the competition program (robot_programs/competition_robot_full) in the simulations. Run in Ubuntu-24.04 (WSL):
#
#   bash scripts/test_competition.sh fast  [GYRO]            whole mission, levels 2-4, 24 fields each, fast 2-D sim (~1-2 min)
#   bash scripts/test_competition.sh maze  [GYRO]            maze only, levels 2-4, 16 fields each, fast 2-D sim (~1 min)
#   bash scripts/test_competition.sh one   LEVEL FIELD       one whole mission in the fast sim, every line it says is shown
#   bash scripts/test_competition.sh gazebo LEVEL FIRST [N]  N whole missions in Gazebo without a window (~5 min for 6)
#   bash scripts/test_competition.sh gazebo-maze LEVEL FIRST [N]   maze only in Gazebo
#   bash scripts/test_competition.sh micropython LEVEL FIELD whole mission in real MicroPython 1.28 (XRPLib), 256 KB heap (the .py source; the spare/ .mpy files need only 192 KB)
#   bash scripts/test_competition.sh dashboard               browser: http://localhost:8026 (fast or Gazebo with 3-D window)
#
# GYRO = how much too far the simulated gyro reads (1.01513 = what was measured on the robot, the default;
#        1.035 or 0.995 = a gyro 2 % different from GYRO_SCALE in settings.py).
# Gazebo results go to robot_programs/phase10_mission/results/<date>_<name>/ (summary.md, one log per field).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
P=robot_programs
mode=${1:-help}; [ $# -eq 0 ] || shift
case "$mode" in
  fast)  python3 $P/phase7_maze/fast_check.py --part W --level 2 3 4 --fields 24 --first 600 --set "BASKET=1" --robot "yaw=${1:-1.01513}" --workers 4 | tail -4 ;;
  maze)  python3 $P/phase7_maze/fast_check.py --part M --level 2 3 4 --fields 16 --first 600 --robot "yaw=${1:-1.01513}" --workers 4 | tail -3 ;;
  one)   python3 $P/phase7_maze/fast_check.py --part W --level "$1" --fields 1 --first "$2" --set "BASKET=1" --robot "yaw=1.01513" --workers 1 --show ;;
  gazebo|gazebo-maze)
         parts=W; [ "$mode" = gazebo-maze ] && parts=M
         name="$(date +%Y%m%d_%H%M)_${mode}_L$1_$2"
         timeout 1500 bash scripts/robot.sh try-fields --program full --name "$name" --workers 3 --level "$1" --fields "${3:-3}" --first "$2" \
               --parts $parts --robot "BASKET=1" 2>&1 | grep --line-buffered "FAIL\|OK \|passed\|rror" ;;
  micropython)
         MP=~/robox_mp/mp/ports/unix/build-standard/micropython
         [ -x "$MP" ] || { echo "MicroPython is not built in ~/robox_mp (see documentation/test_results.md section 2)"; exit 1; }
         D=$(mktemp -d); python3 $P/phase10_mission/make_mp_field.py "$1" "$2" "$D/f.json"
         (cd "$D" && timeout 250 "$MP" -X heapsize=256k "$OLDPWD/$P/phase6_line_and_gaps/micropython_check.py" ~/robox_mp/xrplib \
               "$OLDPWD/$P/competition_robot_full" 9 "$D/f.json" | tail -4; cat error.txt 2>/dev/null || true) ;;
  dashboard) exec bash scripts/robot.sh dashboard ;;
  *)     sed -n 2,15p "$0" ;;
esac
