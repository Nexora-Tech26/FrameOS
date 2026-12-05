#!/bin/bash
set -Eeuo pipefail
[[ " $(cat /proc/cmdline) " == *" boot=casper "* ]] || exit 1
[[ $EUID -ne 0 ]] || exit 1
lockdir="${XDG_RUNTIME_DIR:-$HOME/.local/state}"
mkdir -p "$lockdir"
exec 9>"$lockdir/frameos-installer.lock"
flock -n 9 || { zenity --error --text="An installer is already running." || true; exit 1; }
log="$HOME/.local/state/frameos-installer.log"
mkdir -p "$(dirname "$log")"
export QT_LOGGING_RULES="qt.qpa.*=true"
if ! sudo -n /usr/bin/env DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" QT_STYLE_OVERRIDE=Fusion QT_QPA_PLATFORMTHEME= QT_QUICK_CONTROLS_STYLE=Fusion QT_QPA_PLATFORM=xcb QT_QUICK_BACKEND=software /usr/bin/calamares -stylesheet /etc/calamares/branding/frameos/stylesheet.qss -d >"$log" 2>&1; then
  zenity --error --text="Installer could not start. See $log" || true
  exit 1
fi
