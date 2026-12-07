#!/usr/bin/env bash
set -Eeuo pipefail
for cmd in git sha256sum python3 flock sudo xorriso grub-mkrescue unsquashfs mksquashfs debootstrap; do
 command -v "$cmd" >/dev/null || { echo "Missing tool: $cmd" >&2; exit 1; }
done
[[ "$(uname -m)" == x86_64 ]] || { echo "AMD64 build host required" >&2; exit 1; }
[[ -f build/part56.sh && -f build/production-v2.sh ]] || exit 1
# Require room for unpacked rootfs, compression and ISO, even on a cold build.
available=$(df -Pk . | awk 'NR==2 {print $4}')
[[ "$available" =~ ^[0-9]+$ && "$available" -ge 15728640 ]] || { echo "At least 15 GiB free required" >&2; exit 1; }
for dir in .installer-root .installer-iso; do
 [[ ! -e "$dir" && ! -L "$dir" ]] || { echo "Stale build directory: $dir; inspect mounts before removing" >&2; exit 1; }
done
sudo -n true || { echo "Noninteractive sudo required" >&2; exit 1; }
