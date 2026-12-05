#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
for f in security_core.py security_panel.py; do sudo install -D -m 0644 "build/$f" "$root/usr/local/bin/$f"; done
sudo install -D -m 0644 production/config/99-frameos-authentication "$root/etc/apt/apt.conf.d/99-frameos-authentication"
# Never invoke ufw enable/reload in chroot: it shares the build host kernel.
sudo test -f "$root/etc/default/ufw"
sudo test -f "$root/etc/ufw/ufw.conf"
sudo sed -i -E 's/^IPV6=.*/IPV6=yes/;s/^DEFAULT_INPUT_POLICY=.*/DEFAULT_INPUT_POLICY="DROP"/;s/^DEFAULT_OUTPUT_POLICY=.*/DEFAULT_OUTPUT_POLICY="ACCEPT"/;s/^DEFAULT_FORWARD_POLICY=.*/DEFAULT_FORWARD_POLICY="DROP"/' "$root/etc/default/ufw"
sudo sed -i -E 's/^ENABLED=.*/ENABLED=yes/' "$root/etc/ufw/ufw.conf"
sudo grep -qx 'IPV6=yes' "$root/etc/default/ufw"
sudo grep -qx 'DEFAULT_INPUT_POLICY="DROP"' "$root/etc/default/ufw"
sudo grep -qx 'DEFAULT_OUTPUT_POLICY="ACCEPT"' "$root/etc/default/ufw"
sudo grep -qx 'ENABLED=yes' "$root/etc/ufw/ufw.conf"
sudo systemctl --root="$root" enable ufw.service apparmor.service
# Inspect known source files without rewriting trusted settings silently.
set +e
sudo grep -REi 'trusted[[:space:]]*=[[:space:]]*yes|^[[:space:]]*Trusted:[[:space:]]*yes|allow-insecure[[:space:]]*=[[:space:]]*yes|^[[:space:]]*Allow-Insecure:[[:space:]]*yes' "$root/etc/apt/sources.list" "$root/etc/apt/sources.list.d"
scan_rc=$?
set -e
if [[ "$scan_rc" == 0 ]]; then
 echo 'Insecure APT source override detected' >&2; exit 1
elif [[ "$scan_rc" != 1 ]]; then
 echo 'APT source security scan failed' >&2; exit 1
fi
# No host firewall, kernel parameters, AppArmor loading or firmware changes.
