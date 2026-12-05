#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
for f in hardware_core.py hardware_panel.py; do sudo install -D -m 0644 "build/$f" "$root/usr/local/bin/$f"; done
sudo install -D -m 0644 build/hardware_core.py "$root/usr/lib/frameos/hardware/hardware_core.py"
sudo install -D -m 0755 build/hardware-detect.py "$root/usr/lib/frameos/hardware/frameos-hardware-detect"
sudo install -d "$root/usr/lib/frameos/hardware/profiles" "$root/etc/frameos"
# No unverified profiles, kernel flags or firmware writes. Detection runs on target only.
