#!/usr/bin/env bash
# Run one program with ROS 2, Gazebo and the graphics settings loaded, e.g.
#   bash run.sh rviz2
#   bash run.sh gz sim shapes.sdf
if [ $# -eq 0 ]; then echo "Usage: bash $0 PROGRAM [ARGUMENTS]" >&2; exit 2; fi
source "$(dirname "${BASH_SOURCE[0]}")/env.sh" || exit 1
exec "$@"
