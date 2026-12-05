#!/bin/bash
set -Eeuo pipefail
# Critical target preparation must not perform package transactions.
if findmnt -n -o FSTYPE / | grep -Eq '^(overlay|squashfs)$'; then
  echo "Refusing cleanup on live filesystem" >&2
  exit 1
fi
test -f /etc/os-release
install -d -m 0755 /var/log/frameos
exec > >(tee -a /var/log/frameos/install-cleanup.log) 2>&1
echo "Preparing installed system; retaining live packages until optional post-install maintenance."
rm -f /etc/xdg/autostart/frameos-welcome.desktop /etc/xdg/autostart/frameos-install-mode.desktop /etc/xdg/autostart/frameos-safe-desktop.desktop
rm -f /usr/share/applications/frameos-installer.desktop /usr/share/applications/frameos-welcome.desktop /usr/share/applications/org.frameos.LiveWelcome.desktop /usr/local/bin/frameos-install /usr/local/bin/frameos-install-legacy /usr/local/bin/frameos-welcome /usr/local/bin/frameos-safe-desktop
# Hide package-provided installer launchers without modifying the package database.
for f in /usr/share/applications/*calamares*.desktop; do
  [[ -f "$f" ]] || continue
  install -d /etc/xdg/autostart
  sed -i '/^Hidden=/d; /^NoDisplay=/d; /^\[Desktop Entry\]/a NoDisplay=true' "$f"
done
# Retain casper configuration and package hooks: boot without boot=casper is normal installed boot.
install -d -m 0755 /var/lib/frameos/hardware
if [[ -f /etc/systemd/system/frameos-hardware-firstboot.service ]]; then
  if [[ -x /usr/local/lib/frameos/install-verify ]]; then
    install -m 0600 /dev/null /var/lib/frameos/hardware/install-prepared
  else
    install -m 0644 /dev/null /var/lib/frameos/hardware/installed
  fi
fi
echo "Target cleanup completed."
