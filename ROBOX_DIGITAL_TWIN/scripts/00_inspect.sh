#!/usr/bin/env bash
# Read-only report on this computer. Changes nothing.
echo "== OS";      . /etc/os-release; echo "$PRETTY_NAME  $(uname -r)  $(uname -m)"
echo "== CPU/RAM"; nproc; free -h | sed -n 1,3p
echo "== Disk";    df -h / /mnt/c /mnt/d 2>/dev/null
echo "== GPU";     ls /dev/dxg /dev/dri 2>/dev/null
command -v nvidia-smi >/dev/null && nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader
command -v glxinfo >/dev/null && glxinfo -B 2>/dev/null | grep -E 'OpenGL (renderer|core profile version)'
echo "== Display"; echo "DISPLAY=${DISPLAY:-} WAYLAND_DISPLAY=${WAYLAND_DISPLAY:-}"
echo "== ROS / Gazebo"; ls /opt/ros 2>/dev/null || echo "no /opt/ros"
dpkg -l 2>/dev/null | awk '$2 ~ /^(ros-|gz-|gazebo|libgz-|ignition)/ {n++} END {print n+0, "ROS/Gazebo packages installed"}'
echo "== Python";  python3 --version
echo "== APT sources"; ls /etc/apt/sources.list.d; echo "held packages: $(apt-mark showhold | tr '\n' ' ')"
echo "== Failed services"; systemctl --failed --no-legend --plain 2>/dev/null
exit 0
