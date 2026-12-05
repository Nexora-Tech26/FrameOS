#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
for f in display_core.py display_panel.py; do sudo install -D -m 0644 "build/$f" "$root/usr/local/bin/$f"; done
# Select fonts only after the actual target fontconfig inventory confirms them.
sudo chroot "$root" fc-cache -f
families=$(sudo chroot "$root" fc-list : family)
sudo install -d "$root/etc/dconf/db/local.d"
{
 printf '[org/gnome/desktop/interface]\n'
 if grep -Eq '(^|,)Inter(,|$)' <<<"$families"; then printf "font-name='Inter 11'\n"; fi
 if grep -Eq '(^|,)JetBrains Mono(,|$)' <<<"$families"; then printf "monospace-font-name='JetBrains Mono 11'\n"; fi
} | sudo tee "$root/etc/dconf/db/local.d/98-frameos-display" >/dev/null
sudo chroot "$root" dconf update
# Leave Mutter feature defaults, GDM, monitor XML, XWayland and GPU options untouched.
