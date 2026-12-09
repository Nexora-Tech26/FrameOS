#!/bin/bash
set -Eeuo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
[[ $EUID -eq 0 ]] || exit 2
state=/var/lib/frameos/hardware
[[ -f "$state/installed" && ! -e "$state/drivers-complete" && ! -e /etc/frameos/disable-auto-drivers ]] || exit 0
case " $(cat /proc/cmdline) " in *" boot=casper "*|*" frameos.safe "*) exit 0;; esac
case "$(findmnt -n -o FSTYPE /)" in overlay|squashfs|tmpfs) exit 0;; esac
exec 9>"$state/drivers.lock"
flock -n 9 || exit 0
command -v ubuntu-drivers >/dev/null
apt-get -o Acquire::Retries=2 -o APT::Update::Error-Mode=any -o DPkg::Lock::Timeout=120 update
DEBIAN_FRONTEND=noninteractive ubuntu-drivers install
touch "$state/drivers-complete"
