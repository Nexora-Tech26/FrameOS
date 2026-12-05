#!/bin/bash
set -Eeuo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
[[ $EUID -eq 0 && $# -eq 1 ]] || exit 2
case "$1" in
 refresh) exec apt-get -o Acquire::Retries=2 -o APT::Update::Error-Mode=any update ;;
 upgrade) exec apt-get -y upgrade --with-new-pkgs ;;
 drivers) exec ubuntu-drivers install ;;
 *) exit 2 ;;
esac
