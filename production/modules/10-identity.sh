#!/usr/bin/env bash
set -Eeuo pipefail
[[ $# == 1 ]] || exit 2
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" && -d "$root/usr/share" ]] || { echo "Refusing invalid target" >&2; exit 1; }
sudo install -d -m 0755 "$root/usr/share/frameos/production"
printf 'series=2\npart=24\nchannel=rc1\nsource=%s\n' "${FRAMEOS_SOURCE_HASH:?}" | sudo tee "$root/usr/share/frameos/production/build-info" >/dev/null
sudo chmod 0644 "$root/usr/share/frameos/production/build-info"
