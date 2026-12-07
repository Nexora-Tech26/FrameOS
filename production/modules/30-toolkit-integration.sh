#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
sudo install -D -m 0644 build/toolkit_core.py "$root/usr/local/bin/toolkit_core.py"
sudo install -D -m 0755 build/toolkit-sync.py "$root/usr/local/bin/frameos-toolkit-sync"
sudo install -d "$root/etc/xdg/autostart"
sudo tee "$root/etc/xdg/autostart/frameos-toolkit-sync.desktop" >/dev/null <<'EOF'
[Desktop Entry]
Type=Application
Name=FrameUI Toolkit Sync
Exec=/usr/local/bin/frameos-toolkit-sync
OnlyShowIn=GNOME;
NoDisplay=true
EOF
# No global QT_QPA_PLATFORMTHEME, GTK_THEME, forced Wayland or sandbox overrides.
