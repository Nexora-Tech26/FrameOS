#!/bin/bash
set -Eeuo pipefail
grep -qw boot=casper /proc/cmdline || exit 1
case "${1:-}" in Light|Dark) theme="$1";; *) exit 2;; esac
b=/usr/share/calamares/branding/frameos
install -m 0644 "$b/stylesheet.$theme.qss" "$b/stylesheet.qss"
install -m 0644 "$b/branding.$theme.desc" "$b/branding.desc"
# The live filesystem is copied from squashfs, so use Calamares global storage via separate target job below.
# Persist choice into the running configuration used by shellprocess.
sed -i '/^  - .*apply-installed-theme/d' /etc/calamares/modules/shellprocess.conf
sed -i "/^script:/a\  - /usr/local/lib/frameos/apply-installed-theme $theme" /etc/calamares/modules/shellprocess.conf
