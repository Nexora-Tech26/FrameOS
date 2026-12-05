#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
for f in application_core.py application_panel.py; do sudo install -D -m 0644 "build/$f" "$root/usr/local/bin/$f"; done
for pkg in flatpak gnome-software gnome-software-plugin-flatpak; do
 sudo chroot "$root" dpkg-query -W -f='${Status}' "$pkg" | grep -q '^install ok installed$'
done
# No network remote configuration or app installations in chroot.
