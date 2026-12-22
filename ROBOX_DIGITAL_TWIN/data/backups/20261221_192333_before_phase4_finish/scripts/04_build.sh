#!/usr/bin/env bash
# Build the RoboX ROS 2 packages. Sources stay here; build files go to ~/robox_ws.
# Files are linked, so changed launch, world, model and settings files need no rebuild.
# Run again after adding a new file.
set -eo pipefail
project="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$project/scripts/env.sh"
mkdir -p "$HOME/robox_ws"
cd "$HOME/robox_ws"
colcon build --symlink-install --base-paths "$project" "$@"
