#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
for f in media_core.py media_panel.py; do sudo install -D -m 0644 "build/$f" "$root/usr/local/bin/$f"; done
# Verify session stack in target; retain package-owned defaults and portal permissions.
for pkg in pipewire pipewire-pulse wireplumber libspa-0.2-bluetooth xdg-desktop-portal-gnome pulseaudio-utils; do
 sudo chroot "$root" dpkg-query -W -f='${Status}' "$pkg" | grep -q '^install ok installed$'
done
# No user-session services started during image creation.
