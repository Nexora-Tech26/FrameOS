#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
# Reuse the original Fluent artwork installed in the base image.
theme=Fluent
if [[ ! -f "$root/usr/share/icons/$theme/index.theme" ]]; then
 theme=$(find "$root/usr/share/icons" -mindepth 2 -maxdepth 2 -path '*/Fluent*/index.theme' -printf '%h\n' | sort | head -n 1)
 theme=${theme##*/}
fi
[[ "$theme" =~ ^Fluent[A-Za-z0-9_-]*$ && -f "$root/usr/share/icons/$theme/index.theme" ]] || { echo 'Original Fluent theme missing' >&2; exit 1; }
# Remove generated variants from target only, never from host or user home.
sudo find "$root/usr/share/icons" -mindepth 1 -maxdepth 1 -type d -name 'FrameIcons-*' -exec rm -rf -- {} +
sudo rm -f "$root/etc/dconf/db/local.d/97-frameicons" "$root/usr/local/bin/frameicons_panel.py" "$root/usr/local/bin/frameicons_preferences.py"
sudo install -d "$root/etc/dconf/db/local.d"
printf "[org/gnome/desktop/interface]\nicon-theme='%s'\n" "$theme" | sudo tee "$root/etc/dconf/db/local.d/97-fluent-icons" >/dev/null
sudo chroot "$root" dconf update
