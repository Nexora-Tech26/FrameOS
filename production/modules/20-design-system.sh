#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
sudo install -D -m 0644 production/design/tokens.json "$root/usr/share/frameos/design/tokens.json"
sudo install -D -m 0644 build/frame_palette.py "$root/usr/local/bin/frame_palette.py"
ext="$root/usr/share/gnome-shell/extensions/frame-taskbar@frameos"
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
python3 production/design/generate.py "$temp"
sudo install -m 0644 "$temp/design-tokens.js" "$ext/design-tokens.js"
# Base stylesheet is copied fresh by the build pipeline. Replace only our marked suffix on reruns.
sudo python3 - "$ext/stylesheet.css" "$temp/design-palette.css" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]); marker='/* Generated FrameUI palette; geometry is unchanged. */'
p.write_text(p.read_text().split(marker,1)[0].rstrip()+'\n'+Path(sys.argv[2]).read_text())
PY

sudo install -D -m 0755 build/frame-colors.py "$root/usr/local/bin/frameos-colors"
sudo install -D -m 0644 build/frame-colors.desktop "$root/etc/xdg/autostart/frame-colors.desktop"

sudo install -D -m 0644 build/framekit.py "$root/usr/local/bin/framekit.py"
sudo install -D -m 0755 build/frame-notes.py "$root/usr/local/bin/frameos-notes"
sudo install -D -m 0644 build/frame-notes.desktop "$root/usr/share/applications/org.frameos.Notes.desktop"
