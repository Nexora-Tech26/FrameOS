#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
sudo install -D -m 0644 build/framesetup_core.py "$root/usr/local/bin/framesetup_core.py"
sudo install -D -m 0755 build/framesetup.py "$root/usr/local/bin/frameos-install"
sudo test -x "$root/usr/local/bin/frameos-install-legacy"
# Preserve the existing Calamares launcher and all installer configuration.
