#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
for f in storage_core.py storage_panel.py; do sudo install -D -m 0644 "build/$f" "$root/usr/local/bin/$f"; done
sudo install -D -m 0644 build/storage_core.py "$root/usr/local/lib/frameos/storage_core.py"
sudo install -D -m 0755 build/storage-apply.py "$root/usr/local/lib/frameos/storage-apply"
sudo install -D -m 0644 production/config/60-frameos-io.rules "$root/etc/udev/rules.d/60-frameos-io.rules"
# Enable the target's existing timer offline; do not run TRIM in the build environment.
if [[ -f "$root/usr/lib/systemd/system/fstrim.timer" || -f "$root/lib/systemd/system/fstrim.timer" ]]; then
 if [[ "$(sudo systemctl --root="$root" is-enabled fstrim.timer 2>/dev/null || true)" != masked ]]; then
  sudo systemctl --root="$root" enable fstrim.timer
 fi
fi
