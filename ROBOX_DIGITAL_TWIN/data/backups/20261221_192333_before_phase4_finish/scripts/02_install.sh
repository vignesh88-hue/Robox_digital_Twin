#!/usr/bin/env bash
# Installs ROS 2 Jazzy + Gazebo Harmonic on Ubuntu 24.04, following
#   https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html
#   https://gazebosim.org/docs/latest/ros_installation/
# Run as your normal user; it asks for your password through sudo.
#   --dry-run   run the checks and show the plan, install nothing
# Safe to run again. Stops before installing if anything would be removed.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$HERE")"
die(){ echo "STOPPED: $*" >&2; exit 1; }
DRY=0; [ "${1:-}" = --dry-run ] && DRY=1

echo "[1/6] Checking this system"
. /etc/os-release
[ "$ID" = ubuntu ] && [ "$VERSION_ID" = 24.04 ] || die "needs Ubuntu 24.04, found $PRETTY_NAME"
[ "$(dpkg --print-architecture)" = amd64 ] || die "needs a 64-bit Intel/AMD system"
[ "$(id -u)" -ne 0 ] || die "run as your normal user, not with sudo"
for d in /opt/ros/*/; do
  [ -d "$d" ] && [ "$(basename "$d")" != jazzy ] && die "another ROS version is present: $d"
done
FREE_MB=$(df --output=avail -m / | tail -1 | tr -d ' ')
[ "$FREE_MB" -ge 6000 ] || die "needs 6 GB free, found ${FREE_MB} MB"
# The WSL disk is a growing file, so also check the Windows drive this project is on.
HOST_MB=$(df --output=avail -m "$ROOT" | tail -1 | tr -d ' ')
[ "$HOST_MB" -ge 6000 ] || die "needs 6 GB free on the drive holding $ROOT, found ${HOST_MB} MB"
grep -Rqs universe /etc/apt/sources.list /etc/apt/sources.list.d || die "Ubuntu 'universe' is off: sudo add-apt-repository universe"
[ -z "$(dpkg --audit)" ] || die "dpkg reports half-installed packages; fix with: sudo dpkg --configure -a"
mapfile -t PKGS < <(tr -d '\r' < "$HERE/packages.txt" | grep -vE '^\s*(#|$)')
echo "      OK: $PRETTY_NAME, ${FREE_MB} MB free, ${#PKGS[@]} packages requested"
if [ "$DRY" = 1 ]; then printf '      would install: %s\n' "${PKGS[@]}"; echo "Dry run: nothing changed."; exit 0; fi

echo "[2/6] Backing up package list and APT configuration"
bash "$HERE/01_backup.sh"
LOG="$ROOT/data/logs/install_$(date +%Y%m%d_%H%M%S).log"; mkdir -p "$(dirname "$LOG")"
echo "      Log: $LOG"
sudo -v || die "sudo was refused"

echo "[3/6] Adding the official ROS 2 package source"
sudo apt-get update 2>&1 | tee -a "$LOG" | tail -2
command -v curl >/dev/null || sudo apt-get install -y curl
if ! dpkg -s ros2-apt-source >/dev/null 2>&1; then
  T="$(mktemp -d)"
  VER="$(curl -fsSL -o /dev/null -w '%{url_effective}' https://github.com/ros-infrastructure/ros-apt-source/releases/latest | awk -F/ '{print $NF}')"
  [ -n "$VER" ] || die "could not find the ros-apt-source version"
  curl -fL --retry 3 -o "$T/ros2-apt-source.deb" "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${VER}/ros2-apt-source_${VER}.${VERSION_CODENAME}_all.deb"
  sudo dpkg -i "$T/ros2-apt-source.deb" | tee -a "$LOG"
  sudo apt-get update 2>&1 | tee -a "$LOG" | tail -2
fi

echo "[4/6] Working out what will change"
PLAN="$(sudo apt-get -s install --no-install-recommends "${PKGS[@]}")" || die "APT cannot satisfy these packages"
printf '%s\n' "$PLAN" >> "$LOG"
printf '%s\n' "$PLAN" | grep -E 'upgraded,.*newly installed' || true
if grep '^Remv ' <<< "$PLAN"; then   # no pipe: with pipefail, 'grep -q' could hide a match
  die "APT wants to remove packages. Nothing was installed."
fi

echo "[5/6] Installing"
# Reuse packages already downloaded; APT still checks each one's signed hash.
CACHE="$HOME/.cache/robox_aptsim/archives"
if compgen -G "$CACHE/*.deb" >/dev/null; then sudo cp -n "$CACHE"/*.deb /var/cache/apt/archives/; fi
sudo env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=l apt-get install -y --no-install-recommends "${PKGS[@]}" 2>&1 | tee -a "$LOG" | tail -3
sudo apt-get clean

echo "[6/6] Checking the result"
[ -f /opt/ros/jazzy/setup.bash ] || die "/opt/ros/jazzy/setup.bash is missing, see $LOG"
[ -z "$(dpkg --audit)" ] || die "some packages are not fully configured, see $LOG"
dpkg-query -W -f='${binary:Package}\t${Version}\n' "${PKGS[@]}" ros-jazzy-gz-sim-vendor | tee "$ROOT/data/logs/installed_versions.tsv"
echo; echo "Installed. Now run:  python3 $HERE/03_test_environment.py"
