#!/usr/bin/env bash
set -Eeuo pipefail
root="$1"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
git clone --depth 1 https://github.com/vinceliuice/Orchis-theme.git "$work/orchis"
mkdir -p "$work/themes" "$work/home"
# Installer default color variant is Orchis blue; install light and dark.
HOME="$work/home" bash "$work/orchis/install.sh" -d "$work/themes" -n FrameUI -c light dark --tweaks macos
sudo install -d "$root/usr/share/themes" "$root/usr/share/doc/frameui-orchis"
# Modify the actual installed GTK3 theme, preserving upstream CSS and resources.
for theme_dir in "$work/themes"/FrameUI*; do
 css="$theme_dir/gtk-3.0/gtk.css"
 if [[ -f "$css" && ! -L "$css" ]]; then
  printf '\n/* FrameUI Squircle Edition */\n' >> "$css"
  cat build/frame-gtk.css >> "$css"
 fi
done
sudo cp -a "$work/themes/." "$root/usr/share/themes/"
git -C "$work/orchis" rev-parse HEAD | sudo tee "$root/usr/share/doc/frameui-orchis/upstream-commit" >/dev/null
for license in LICENSE COPYING LICENSE.md; do
 if [[ -f "$work/orchis/$license" ]]; then sudo cp "$work/orchis/$license" "$root/usr/share/doc/frameui-orchis/"; fi
done
# Use exact installed names; never guess the installer suffix.
theme=$(find "$work/themes" -mindepth 1 -maxdepth 1 -type d -name 'FrameUI*Dark*' -printf '%f\n' | sort | head -1)
test -n "$theme"
sudo test -s "$root/usr/share/themes/$theme/gtk-3.0/gtk.css"
printf "[org/gnome/desktop/interface]\ngtk-theme='%s'\n" "$theme" | sudo tee "$root/etc/dconf/db/local.d/96-frameui-theme" >/dev/null
