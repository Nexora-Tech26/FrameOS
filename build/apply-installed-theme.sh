#!/bin/bash
set -Eeuo pipefail
case "${1:-}" in Light) scheme=prefer-light;; Dark) scheme=prefer-dark;; *) exit 2;; esac
install -d /etc/dconf/db/local.d /etc/skel/.config/gtk-4.0
printf "[org/gnome/desktop/interface]\ngtk-theme='Frame-GTK-%s'\ncolor-scheme='%s'\n" "$1" "$scheme" > /etc/dconf/db/local.d/90-frame-appearance
cp -a "/usr/share/themes/Frame-GTK-$1/gtk-4.0/." /etc/skel/.config/gtk-4.0/
dconf update
