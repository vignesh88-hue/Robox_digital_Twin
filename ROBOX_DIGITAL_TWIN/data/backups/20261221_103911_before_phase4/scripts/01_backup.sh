#!/usr/bin/env bash
# Records the package list, APT configuration and shell files so the system
# state before the ROS install is known. Needs no password, deletes nothing.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/data/backups/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUT/home"
dpkg-query -W -f='${binary:Package}\t${Version}\t${Status}\n' > "$OUT/packages_versions.tsv"
dpkg --get-selections > "$OUT/packages_selections.txt"
apt-mark showmanual   > "$OUT/packages_manual.txt"
apt-mark showhold     > "$OUT/packages_held.txt"
# -h stores what links point at; files on D: cannot hold Linux permissions, a tar can.
tar -czhf "$OUT/etc_apt.tar.gz" -C /etc apt 2> "$OUT/tar_warnings.txt" || echo "note: some APT files were unreadable, see tar_warnings.txt"
for f in .bashrc .profile .bash_aliases; do [ -f "$HOME/$f" ] && cp "$HOME/$f" "$OUT/home/$f"; done
(cd "$OUT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
tar -tzf "$OUT/etc_apt.tar.gz" > /dev/null
echo "Backup written and readable: $OUT ($(wc -l < "$OUT/packages_versions.tsv") packages recorded)"
