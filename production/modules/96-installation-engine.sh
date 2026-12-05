#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
for f in install_verify_core.py firstboot_core.py; do sudo install -D -m 0644 "build/$f" "$root/usr/local/lib/frameos/$f"; done
sudo install -D -m 0755 build/install-verify.py "$root/usr/local/lib/frameos/install-verify"
sudo install -D -m 0644 production/config/verify-install.conf "$root/etc/calamares/modules/verify-install.conf"
sudo grep -q 'shellprocess@verify' "$root/etc/calamares/settings.conf"
