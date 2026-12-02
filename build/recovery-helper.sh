#!/bin/bash
set -Eeuo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
[[ $EUID -eq 0 && $# -eq 1 ]] || exit 2
case "$1" in
 configure) exec dpkg --configure -a ;;
 dependencies) exec apt-get --no-remove --fix-broken install ;;
 clean) exec apt-get clean ;;
 disks) exec smartctl --scan-open ;;
 *) exit 2 ;;
esac
