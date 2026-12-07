#!/usr/bin/env bash
set -Eeuo pipefail
root=$(realpath -- "$1")
[[ "$root" == "$(pwd -P)/.installer-root" ]] || exit 1
for f in usr/local/bin/frameos-install usr/local/bin/frameos-install-legacy usr/local/lib/frameos/install-verify usr/lib/frameos/hardware/frameos-hardware-firstboot; do sudo test -x "$root/$f"; done
for f in etc/calamares/settings.conf etc/calamares/modules/verify-install.conf etc/systemd/system/frameos-hardware-firstboot.service etc/default/grub.d/99-frameboot.cfg etc/default/ufw etc/apt/apt.conf.d/99-frameos-authentication usr/share/frameos/design/tokens.json; do sudo test -s "$root/$f"; done
sudo test ! -e "$root/var/lib/frameos/hardware/installed"
sudo test ! -e "$root/var/lib/frameos/hardware/install-prepared"
sudo test ! -e "$root/var/lib/frameos/hardware/firstboot-complete.json"
sudo grep -Eq "icon-theme='Fluent[A-Za-z0-9_-]*'" "$root/etc/dconf/db/local.d/97-fluent-icons"
[[ -z "$(sudo find "$root/usr/share/icons" -maxdepth 1 -name 'FrameIcons-*' -print -quit)" ]]
sudo chroot "$root" /usr/bin/python3 -c 'import sys; sys.path.insert(0,"/usr/local/bin"); import gi; gi.require_version("Gtk","4.0"); gi.require_version("Adw","1"); from gi.repository import Gtk,Adw; import frameui,hardware_panel,media_panel,security_panel,application_panel,framesetup_core; assert hasattr(Adw,"OverlaySplitView") and hasattr(Adw,"Breakpoint")'
sudo chroot "$root" /usr/bin/python3 -c 'import sys;sys.path.insert(0,"/usr/local/lib/frameos");import install_verify_core,firstboot_core'
sudo chroot "$root" /usr/bin/python3 -c 'import sys;sys.path.insert(0,"/usr/lib/frameos/hardware");from driver_core import pci_inventory,usb_inventory;from memory_core import report;from storage_core import inventory;from input_core import inventory;from power_core import batteries,temperatures'
echo 'Rootfs dependency and file checks passed; GUI and boot not tested.'
