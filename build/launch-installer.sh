#!/bin/bash
set -Eeuo pipefail
log="$HOME/.local/state/frameos-installer.log"
mkdir -p "$(dirname "$log")"
export QT_LOGGING_RULES="qt.qpa.*=true"
if ! sudo -n /usr/bin/env DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" QT_STYLE_OVERRIDE=Fusion QT_QPA_PLATFORM=xcb QT_QUICK_BACKEND=software /usr/bin/calamares -d -stylesheet /etc/calamares/branding/frameos/stylesheet.qss >"$log" 2>&1; then
  zenity --error --text="Installer could not start. See $log" || true
  exit 1
fi
