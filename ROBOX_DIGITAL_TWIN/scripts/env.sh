# Source this in every terminal you use for RoboX:
#   source /mnt/d/RoboX/ROBOX_DIGITAL_TWIN/scripts/env.sh
# It is deliberately NOT added to ~/.bashrc, so other projects are unaffected.
if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  echo "This file must be loaded, not run. Put 'source' in front:  source $0" >&2
  echo "Or start one program directly:  bash $(dirname "$0")/run.sh rviz2" >&2
  exit 1
fi
if [ ! -f /opt/ros/jazzy/setup.bash ]; then
  echo "ROS 2 Jazzy is not installed. Run scripts/02_install.sh first." >&2
  return 1 2>/dev/null || exit 1
fi
case $- in *u*) _robox_u=1; set +u ;; *) _robox_u= ;; esac   # setup.bash is not 'set -u' safe
source /opt/ros/jazzy/setup.bash
[ -f "$HOME/robox_ws/install/setup.bash" ] && source "$HOME/robox_ws/install/setup.bash"
# Let robot programs saved in any folder find the robox_simulation package.
_robox_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
case ":${PYTHONPATH:-}:" in
  *":$_robox_dir:"*) ;;
  *) export PYTHONPATH="$_robox_dir${PYTHONPATH:+:$PYTHONPATH}" ;;
esac
unset _robox_dir
[ -n "$_robox_u" ] && set -u
unset _robox_u

# Keep ROS and Gazebo traffic on this computer.
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export GZ_IP=127.0.0.1

# Graphics. In WSL, Mesa picks the CPU renderer unless told to use Direct3D 12.
# Use the graphics card (NVIDIA if present). Values you set yourself are kept.
# If Gazebo shows a black window or crashes, use the CPU renderer:
#   ROBOX_SOFTWARE_GL=1 source .../env.sh
if [ "${ROBOX_SOFTWARE_GL:-0}" = 1 ]; then
  export LIBGL_ALWAYS_SOFTWARE=1
  unset GALLIUM_DRIVER
elif [ -e /dev/dxg ]; then
  export GALLIUM_DRIVER="${GALLIUM_DRIVER:-d3d12}"
  export MESA_D3D12_DEFAULT_ADAPTER_NAME="${MESA_D3D12_DEFAULT_ADAPTER_NAME:-NVIDIA}"
fi
