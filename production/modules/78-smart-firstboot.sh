#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
sudo install -d -m 0755 "$root/usr/lib/frameos/hardware" "$root/var/log/frameos" "$root/var/lib/frameos/hardware"
for f in firstboot_core.py hardware_core.py driver_core.py memory_core.py storage_core.py input_core.py power_core.py; do sudo install -m 0644 "build/$f" "$root/usr/lib/frameos/hardware/$f"; done
sudo install -m 0755 build/hardware-firstboot.py "$root/usr/lib/frameos/hardware/frameos-hardware-firstboot"
sudo install -D -m 0644 production/config/frameos-hardware-firstboot.service "$root/etc/systemd/system/frameos-hardware-firstboot.service"
sudo systemctl --root="$root" enable frameos-hardware-firstboot.service
# The live image never carries an installed marker.
sudo rm -f "$root/var/lib/frameos/hardware/installed" "$root/var/lib/frameos/hardware/firstboot-complete.json"

sudo install -D -m 0755 build/driver-autoinstall.sh "$root/usr/lib/frameos/hardware/driver-autoinstall"
sudo install -D -m 0644 production/config/frameos-drivers.service "$root/etc/systemd/system/frameos-drivers.service"
sudo install -D -m 0644 production/config/frameos-drivers.timer "$root/etc/systemd/system/frameos-drivers.timer"
sudo systemctl --root="$root" enable frameos-drivers.timer
