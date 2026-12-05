#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
for f in driver_core.py driver_panel.py; do sudo install -D -m 0644 "build/$f" "$root/usr/local/bin/$f"; done
sudo install -d "$root/usr/share/frameos/production"
sudo chroot "$root" dpkg-query -W -f='${Package}\t${Version}\t${Status}\n' | awk '$1 ~ /^(linux-(image|modules|firmware)|intel-microcode|amd64-microcode|fwupd|mesa-|libgl1-mesa|ubuntu-drivers)/ && /install ok installed/' | sudo tee "$root/usr/share/frameos/production/driver-packages.tsv" >/dev/null
# No firmware flashing, DKMS installation or hardware detection on the build host.
