#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
for f in memory_core.py memory_panel.py; do sudo install -D -m 0644 "build/$f" "$root/usr/local/bin/$f"; done
# Use only systemd-zram-generator, and only if no competing manager or administrator config exists.
if ! sudo chroot "$root" dpkg-query -W -f='${Status}' systemd-zram-generator 2>/dev/null | grep -q '^install ok installed$'; then
 echo "ZRAM generator unavailable; retaining normal swap"; exit 0
fi
for pkg in zram-tools zramswap; do
 if sudo chroot "$root" dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null | grep -q '^install ok installed$'; then
  echo "Existing ZRAM manager detected; leaving configuration unchanged"; exit 0
 fi
done
if [[ -e "$root/etc/systemd/zram-generator.conf" || -d "$root/etc/systemd/zram-generator.conf.d" ]]; then
 echo "Existing ZRAM configuration detected; preserving it"; exit 0
fi
sudo install -d -m 0755 "$root/etc/systemd/zram-generator.conf.d"
sudo install -m 0644 production/config/60-frameos-zram.conf "$root/etc/systemd/zram-generator.conf.d/60-frameos.conf"
# Do not change global swappiness, disk swap, resume configuration or host kernel state.
