#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" && -f "$root/etc/os-release" ]] || exit 1
sudo install -D -m 0644 production/config/99-frameboot.cfg "$root/etc/default/grub.d/99-frameboot.cfg"
# Reuse stock spinner plugin and assets, including encryption/password prompts.
src="$root/usr/share/plymouth/themes/spinner"
if [[ -f "$src/spinner.plymouth" && -f "$src/watermark.png" ]]; then
 dest="$root/usr/share/plymouth/themes/frameboot"
 sudo install -d "$dest"
 sudo cp -a "$src/." "$dest/"
 sudo mv "$dest/spinner.plymouth" "$dest/frameboot.plymouth"
 sudo sed -i 's|^Name=.*|Name=FrameBoot|;s|/themes/spinner|/themes/frameboot|g' "$dest/frameboot.plymouth"
 tmp=$(mktemp)
 trap 'rm -f "$tmp"' EXIT
 rsvg-convert production/config/frameboot-logo.svg -o "$tmp"
 sudo install -m 0644 "$tmp" "$dest/watermark.png"
 if sudo chroot "$root" test -x /usr/sbin/plymouth-set-default-theme; then
  sudo chroot "$root" plymouth-set-default-theme frameboot
 elif sudo chroot "$root" test -x /usr/bin/plymouth-set-default-theme; then
  sudo chroot "$root" plymouth-set-default-theme frameboot
 else
  sudo chroot "$root" update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth /usr/share/plymouth/themes/frameboot/frameboot.plymouth 200
  sudo chroot "$root" update-alternatives --set default.plymouth /usr/share/plymouth/themes/frameboot/frameboot.plymouth
 fi
else
 echo 'Stock spinner theme unavailable; preserving Plymouth default'
fi
# Existing build performs update-initramfs afterwards. Never run grub-install on host.
