#!/bin/bash
set -Eeuo pipefail
log="$HOME/.local/state/frameos-installer.log"
mkdir -p "$(dirname "$log")"
# Choose appearance before opening Calamares; cancellation does not start installation.
choice=$(zenity --list --radiolist --title="FrameOS appearance" --text="Choose the installer and installed desktop appearance." --column="" --column="Theme" TRUE Dark FALSE Light --width=450 --height=270) || exit 0
case "$choice" in Dark|Light) ;; *) exit 1 ;; esac
sudo -n /usr/local/lib/frameos/installer-appearance "$choice"
export QT_LOGGING_RULES="qt.qpa.*=true"
if ! sudo -n /usr/bin/env DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" QT_STYLE_OVERRIDE=Fusion QT_QPA_PLATFORM=xcb QT_QUICK_BACKEND=software /usr/bin/calamares -d >"$log" 2>&1; then
  zenity --error --text="Installer could not start. See $log" || true
  exit 1
fi
