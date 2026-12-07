#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
for f in adaptive_core.py adaptive_panel.py; do sudo install -D -m 0644 "build/$f" "$root/usr/local/bin/$f"; done
