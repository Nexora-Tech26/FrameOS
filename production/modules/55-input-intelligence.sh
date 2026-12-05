#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
for f in input_core.py input_panel.py; do sudo install -D -m 0644 "build/$f" "$root/usr/local/bin/$f"; done
# Native compositor owns input devices. No input group grants, udev overrides or kernel quirks.
