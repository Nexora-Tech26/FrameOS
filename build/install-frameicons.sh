#!/usr/bin/env bash
set -Eeuo pipefail
root="$1"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/icons" "$work/home" "$work/generated"
git clone --depth 1 https://github.com/vinceliuice/Colloid-icon-theme.git "$work/colloid"
HOME="$work/home" bash "$work/colloid/install.sh" -d "$work/icons"
sudo cp -a "$work/icons/." "$root/usr/share/icons/"
sudo install -d "$root/usr/share/doc/frameicons"
git -C "$work/colloid" rev-parse HEAD | sudo tee "$root/usr/share/doc/frameicons/colloid-commit" >/dev/null
for license in LICENSE COPYING LICENSE.md; do
 if [[ -f "$work/colloid/$license" ]]; then sudo cp "$work/colloid/$license" "$root/usr/share/doc/frameicons/colloid-$license"; fi
done
# Fluent is installed by the existing base build. Preserve its upstream license
# and source in the derived distribution, rather than relabeling it as original art.
git clone --depth 1 https://github.com/vinceliuice/Fluent-icon-theme.git "$work/fluent"
for license in LICENSE COPYING LICENSE.md; do
 if [[ -f "$work/fluent/$license" ]]; then sudo cp "$work/fluent/$license" "$root/usr/share/doc/frameicons/fluent-$license"; fi
done
python3 build/frameicons.py "$root/usr/share/icons" "$work/generated" | sudo tee "$root/usr/share/doc/frameicons/build-report.json"
# Deduplicate identical files with hard links to limit ISO and installed size.
python3 - "$work/generated" <<'PY'
import hashlib,os,pathlib,sys
seen={}
for p in pathlib.Path(sys.argv[1]).rglob('*.svg'):
 key=hashlib.sha256(p.read_bytes()).digest()
 if key in seen:p.unlink();os.link(seen[key],p)
 else:seen[key]=p
PY
sudo cp -a "$work/generated/." "$root/usr/share/icons/"
printf "[org/gnome/desktop/interface]\nicon-theme='FrameIcons-Squircle-Color-Soft'\n" | sudo tee "$root/etc/dconf/db/local.d/97-frameicons" >/dev/null
sudo test -s "$root/usr/share/icons/FrameIcons-Squircle-Color-Soft/index.theme"
