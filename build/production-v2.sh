#!/usr/bin/env bash
set -Eeuo pipefail
cd "$(dirname "$0")/.."
base="$PWD/.build-cache/minimal"
desktop="$PWD/.build-cache/native-desktop"
cache="$PWD/.build-cache/production-v2/${FRAMEOS_SOURCE_HASH:?Use production builder}"
root="$PWD/.installer-root"
iso="$PWD/.installer-iso"
dist="$PWD/dist"
mkdir -p "$cache" "$dist"
if [[ ! -s "$desktop/filesystem.squashfs" || ! -s "$base/vmlinuz" ]]; then
  bash build/part5-integration.sh
  rm -f "$dist/FrameOS-1.0-part5-live-amd64.iso"
fi
cleanup() {
  for p in run sys proc dev; do
    if mountpoint -q "$root/$p"; then sudo umount -R "$root/$p"; fi
  done
  sudo rm -rf "$root" "$iso"
}
trap cleanup EXIT
if [[ ! -s "$cache/filesystem.squashfs" || ! -s "$cache/initrd" || ! -s "$cache/vmlinuz" ]]; then
  sudo unsquashfs -no-progress -d "$root" "$desktop/filesystem.squashfs"
  sudo rm -f "$root/etc/resolv.conf"
  sudo cp -L /etc/resolv.conf "$root/etc/resolv.conf"
  for p in dev proc sys; do sudo mount --rbind "/$p" "$root/$p"; sudo mount --make-rslave "$root/$p"; done
  sudo mount -t tmpfs tmpfs "$root/run"
  printf '#!/bin/sh\nexit 101\n' | sudo tee "$root/usr/sbin/policy-rc.d" >/dev/null
  sudo chmod 755 "$root/usr/sbin/policy-rc.d"
  inroot() { sudo chroot "$root" /usr/bin/env DEBIAN_FRONTEND=noninteractive "$@"; }
  apt_retry() {
    local mirror
    for mirror in https://archive.ubuntu.com/ubuntu https://mirrors.edge.kernel.org/ubuntu https://ftp.uni-stuttgart.de/ubuntu; do
      sudo sed -i -E "s#https?://(archive\.ubuntu\.com/ubuntu|mirrors\.edge\.kernel\.org/ubuntu|ftp\.uni-stuttgart\.de/ubuntu)#$mirror#g" "$root/etc/apt/sources.list"
      echo "APT mirror: $mirror"
      if inroot apt-get -o Acquire::Retries=3 -o Acquire::https::Timeout=30 -o APT::Update::Error-Mode=any update && inroot apt-get -o Acquire::Retries=3 -o Acquire::https::Timeout=30 "$@"; then
        return 0
      fi
      sleep 5
    done
    return 100
  }
  # Installed target carries both BIOS and EFI bootloader binaries, without writing host disks.
  apt_retry install -y --no-install-recommends grub-pc-bin grub-efi-amd64-bin efibootmgr grub2-common cryptsetup-initramfs os-prober dosfstools e2fsprogs parted btrfs-progs
  sudo install -d "$root/etc/default/grub.d"
  printf 'GRUB_DISTRIBUTOR="FrameOS"\nGRUB_TIMEOUT=5\nGRUB_DISABLE_OS_PROBER=false\n' | sudo tee "$root/etc/default/grub.d/99-frameos.cfg" >/dev/null
  apt_retry install -y calamares zenity mokutil sudo squashfs-tools util-linux xauth gamemode
  inroot dpkg --add-architecture i386
  apt_retry install -y --no-install-recommends wine wine64 wine32:i386 winetricks
  apt_retry install -y --no-install-recommends vulkan-tools mesa-vulkan-drivers mesa-vulkan-drivers:i386 libvulkan1 libvulkan1:i386
  apt_retry install -y --no-install-recommends mangohud
  apt_retry install -y --no-install-recommends libfuse2t64 desktop-file-utils
  # Respect existing power management providers; never install competing daemons.
  if ! inroot dpkg-query -W -f='${Status}\n' power-profiles-daemon tuned-ppd tuned tlp auto-cpufreq 2>/dev/null | grep -q '^install ok installed, optional if unavailable on the target release.
  if inroot apt-cache policy systemd-zram-generator | grep -Eq 'Candidate: [^ (]'; then
    if inroot apt-get -s install --no-install-recommends systemd-zram-generator >/dev/null; then
      apt_retry install -y --no-install-recommends systemd-zram-generator
    fi
  fi
  # Fonts are optional only if the release repository has no usable candidate.
  for pkg in fonts-inter fonts-jetbrains-mono; do
    if inroot apt-cache policy "$pkg" | grep -Eq "Candidate: [^ (]"; then
      if inroot apt-get -s install --no-install-recommends "$pkg" >/dev/null; then
        apt_retry install -y --no-install-recommends "$pkg"
      fi
    fi
  done
  # Optional toolkit bridges: only install candidates that APT can resolve.
  for pkg in adwaita-qt adwaita-qt6 qgnomeplatform-qt5 qgnomeplatform-qt6 libreoffice-gtk3 xdg-desktop-portal-gnome; do
    if inroot apt-cache policy "$pkg" | grep -Eq "Candidate: [^ (]"; then
      if inroot apt-get -s install --no-install-recommends "$pkg" >/dev/null; then
        apt_retry install -y --no-install-recommends "$pkg"
      else echo "Skipping incompatible toolkit package $pkg"; fi
    else echo "Toolkit package unavailable: $pkg"; fi
  done
  inroot test -x /usr/bin/wine
  inroot test -x /usr/bin/calamares
  inroot /usr/bin/python3 -c 'import gi; gi.require_version("Gtk", "4.0"); from gi.repository import Gtk'
  sudo install -d "$root/etc/calamares" "$root/usr/share/calamares/branding"
  sudo cp -a build/installer/. "$root/etc/calamares/"
  sudo python3 build/guard-unpack.py "$root"
  sudo test -s "$root/etc/calamares/modules/mount.conf"
  sudo test -s "$root/etc/calamares/modules/preflight.conf"
  sudo test -s "$root/etc/calamares/branding/frameos/stylesheet.qss"
  sudo test -s "$root/etc/calamares/settings.conf"
  sudo cp -a build/installer/branding/frameos "$root/usr/share/calamares/branding/"
  sudo install -d "$root/usr/share/icons/hicolor/scalable/apps"
  sudo install -m 0644 build/app-icons/*.svg "$root/usr/share/icons/hicolor/scalable/apps/"

  sudo tee "$root/etc/dconf/db/local.d/30-frame-window-controls" >/dev/null <<'EOF'
[org/gnome/desktop/wm/preferences]
button-layout=':minimize,maximize,close'
EOF
  inroot dconf update
  sudo install -D -m 0755 build/cleanup-installed.sh "$root/usr/local/lib/frameos/cleanup-installed.sh"
  sudo install -D -m 0755 build/check-target.py "$root/usr/local/lib/frameos/check-target"
  sudo install -D -m 0755 build/select-packs.py "$root/usr/local/lib/frameos/select-packs"
  sudo install -D -m 0755 build/install-packs.py "$root/usr/local/bin/frameos-install-packs"
  sudo install -m 0644 build/packs.desktop "$root/usr/share/applications/frameos-packs.desktop"
  sudo install -D -m 0755 build/workspace.py "$root/usr/local/bin/frameos-workspace"
  sudo install -m 0644 build/workspace.desktop "$root/usr/share/applications/org.frameos.Workspace.desktop"
  sudo install -D -m 0755 build/adaptive.py "$root/usr/local/bin/frameos-adaptive"
  sudo install -D -m 0644 build/adaptive.desktop "$root/etc/xdg/autostart/frameos-adaptive.desktop"
  sudo install -D -m 0755 build/modes.py "$root/usr/local/bin/frameos-modes"
  sudo install -m 0644 build/modes.desktop "$root/usr/share/applications/org.frameos.Modes.desktop"
  sudo install -d "$root/usr/local/bin" "$root/usr/share/applications" "$root/usr/share/icons/hicolor/scalable/apps"
  sudo install -m 0755 build/launch-installer.sh "$root/usr/local/bin/frameos-install-legacy"
  sudo install -m 0755 build/launch-installer.sh "$root/usr/local/bin/frameos-install"
  sudo install -m 0755 build/welcome-live.py "$root/usr/local/bin/frameos-welcome"
  sudo install -d "$root/etc/xdg/autostart"
  sudo tee "$root/etc/xdg/autostart/frameos-welcome.desktop" >/dev/null <<'EOF'
[Desktop Entry]
Type=Application
Name=Welcome to FrameOS
Exec=/usr/local/bin/frameos-welcome
X-GNOME-Autostart-enabled=true
X-GNOME-Autostart-Delay=0
NoDisplay=true
EOF
  sudo install -m 0644 build/installer.desktop "$root/usr/share/applications/frameos-installer.desktop"
  sudo install -m 0644 build/welcome.desktop "$root/usr/share/applications/org.frameos.LiveWelcome.desktop"
  sudo install -m 0644 build/app-icons/frameos-installer.svg "$root/usr/share/icons/hicolor/scalable/apps/calamares.svg"
  sudo install -m 0644 build/app-icons/frameos-welcome.svg "$root/usr/share/icons/hicolor/scalable/apps/org.frameos.LiveWelcome.svg"
  # Also register icons in the active Fluent theme to avoid missing fallback icons.
  for theme in "$root"/usr/share/icons/Fluent*; do
    [[ -d "$theme" && -f "$theme/index.theme" ]] || continue
    for icon in frameos-installer frameos-welcome org.frameos.LiveWelcome org.frameos.Workspace org.frameos.Modes frameos-packs calamares; do
      src="$root/usr/share/icons/hicolor/scalable/apps/$icon.svg"
      [[ -s "$src" ]] || exit 1
      # hicolor is the standards-defined fallback, regardless of Fluent layout.
      sudo test -s "$src"
    done
  done
  inroot gtk-update-icon-cache -f -t /usr/share/icons/hicolor
  for entry in frameos-installer org.frameos.LiveWelcome org.frameos.Workspace org.frameos.Modes frameos-packs; do
    sudo test -s "$root/usr/share/applications/$entry.desktop"
    icon=$(sudo sed -n 's/^Icon=//p' "$root/usr/share/applications/$entry.desktop")
    sudo test -s "$root/usr/share/icons/hicolor/scalable/apps/$icon.svg"
  done
  sudo install -d "$root/usr/share/gnome-shell/extensions/frame-taskbar@frameos"
  sudo cp -a build/frame-taskbar/. "$root/usr/share/gnome-shell/extensions/frame-taskbar@frameos/"
  sudo cmp build/frame-taskbar/extension.js "$root/usr/share/gnome-shell/extensions/frame-taskbar@frameos/extension.js"
  sudo cmp build/frame-taskbar/metadata.json "$root/usr/share/gnome-shell/extensions/frame-taskbar@frameos/metadata.json"
  sudo install -m 0644 build/frame-desktop.gschema.xml "$root/usr/share/glib-2.0/schemas/org.frameos.desktop.gschema.xml"
  inroot glib-compile-schemas /usr/share/glib-2.0/schemas
  sudo install -m 0644 build/frameui.py "$root/usr/local/bin/frameui.py"
  sudo install -m 0644 build/frame_dialog.py "$root/usr/local/bin/frame_dialog.py"
  bash build/install-frameui-theme.sh "$root"
  sudo install -D -m 0644 build/frame-app.css "$root/usr/share/frameos/frame-app.css"
  sudo install -D -m 0644 build/frame-gtk.css "$root/usr/share/frameos/frame-gtk.css"
  sudo install -D -m 0644 build/frame-gtk4-bubbles.css "$root/usr/share/frameos/frame-gtk4-bubbles.css"
  sudo install -D -m 0755 build/native_style.py "$root/usr/local/bin/native_style.py"
  sudo install -D -m 0644 build/native-style.desktop "$root/etc/xdg/autostart/frameos-native-style.desktop"
  sudo install -m 0755 build/windows-bridge.py "$root/usr/local/bin/frameos-windows-bridge"
  sudo install -m 0644 build/windows-bridge.desktop "$root/usr/share/applications/org.frameos.WindowsBridge.desktop"
  sudo install -m 0755 build/gaming-center.py "$root/usr/local/bin/frameos-gaming-center"
  sudo install -m 0644 build/gaming-center.desktop "$root/usr/share/applications/org.frameos.GamingCenter.desktop"
  sudo install -m 0755 build/linux-apps.py "$root/usr/local/bin/frameos-linux-apps"
  sudo install -m 0644 build/linux-apps.desktop "$root/usr/share/applications/org.frameos.LinuxApps.desktop"
  sudo install -m 0755 build/mac-bridge.py "$root/usr/local/bin/frameos-mac-bridge"
  sudo install -m 0644 build/mac-bridge.desktop "$root/usr/share/applications/org.frameos.MacBridge.desktop"
  sudo install -m 0755 build/android-bridge.py "$root/usr/local/bin/frameos-android-bridge"
  sudo install -m 0644 build/android-bridge.desktop "$root/usr/share/applications/org.frameos.AndroidBridge.desktop"
  apt_retry install -y --no-install-recommends 7zip gnome-disk-utility dmg2img udisks2 gvfs gvfs-backends python3-nautilus
  sudo install -D -m 0644 build/frameos-nautilus.py "$root/usr/share/nautilus-python/extensions/frameos-nautilus.py"
  sudo install -m 0755 build/image-manager.py "$root/usr/local/bin/frameos-image-manager"
  sudo install -m 0644 build/image-manager.desktop "$root/usr/share/applications/org.frameos.ImageManager.desktop"
  sudo install -m 0755 build/mount-image.py "$root/usr/local/bin/frameos-mount-image"
  sudo install -m 0644 build/wine_apps.py "$root/usr/local/bin/wine_apps.py"
  sudo install -m 0755 build/app-manager.py "$root/usr/local/bin/frameos-app-manager"
  sudo install -m 0755 build/wine-launch.py "$root/usr/local/bin/frameos-wine-launch"
  sudo install -m 0644 build/app-manager.desktop "$root/usr/share/applications/org.frameos.ApplicationManager.desktop"
  sudo install -m 0644 build/compat_core.py "$root/usr/local/bin/compat_core.py"
  sudo install -m 0755 build/compat-center.py "$root/usr/local/bin/frameos-compat-center"
  sudo install -m 0644 build/compat-center.desktop "$root/usr/share/applications/org.frameos.CompatibilityCenter.desktop"
  sudo install -m 0755 build/universal-open.py "$root/usr/local/bin/frameos-universal-open"
  sudo install -D -m 0644 build/frameos-mime.xml "$root/usr/share/mime/packages/frameos-mime.xml"
  sudo install -D -m 0644 build/frameos-mimeapps.list "$root/etc/xdg/gnome-mimeapps.list"
  sudo install -D -m 0644 build/frameos-mimeapps.list "$root/etc/xdg/mimeapps.list"
  sudo install -D -m 0644 build/universal-installer.desktop "$root/usr/share/applications/org.frameos.UniversalInstaller.desktop"
  sudo install -D -m 0755 build/open-mac-bundle.sh "$root/etc/skel/.local/share/nautilus/scripts/Open with Mac Bridge"
  inroot update-mime-database /usr/share/mime
  apt_retry install -y --no-install-recommends ubuntu-drivers-common polkitd pkexec pciutils smartmontools libnotify-bin
  sudo install -m 0644 build/update_core.py "$root/usr/local/bin/update_core.py"
  sudo install -m 0755 build/update-center.py "$root/usr/local/bin/frameos-update-center"
  sudo install -m 0644 build/update-center.desktop "$root/usr/share/applications/org.frameos.UpdateCenter.desktop"
  sudo install -D -m 0755 build/update-helper.sh "$root/usr/local/lib/frameos/update-helper"
  sudo install -D -m 0644 build/update-notify.service "$root/usr/lib/systemd/user/frameos-update-notify.service"
  sudo install -D -m 0644 build/update-notify.timer "$root/usr/lib/systemd/user/frameos-update-notify.timer"
  sudo install -D -m 0755 build/update-notify.py "$root/usr/local/bin/frameos-update-notify"
  sudo install -d "$root/etc/systemd/user/timers.target.wants"
  sudo ln -sf /usr/lib/systemd/user/frameos-update-notify.timer "$root/etc/systemd/user/timers.target.wants/frameos-update-notify.timer"
  printf '56\n' | sudo tee "$root/etc/frameos-build" >/dev/null
  sudo install -m 0644 build/recovery_core.py "$root/usr/local/bin/recovery_core.py"
  sudo install -m 0755 build/recovery-center.py "$root/usr/local/bin/frameos-recovery-center"
  sudo install -m 0644 build/recovery-center.desktop "$root/usr/share/applications/org.frameos.RecoveryCenter.desktop"
  sudo install -D -m 0755 build/recovery-helper.sh "$root/usr/local/lib/frameos/recovery-helper"
  sudo install -m 0644 build/frameicons_preferences.py "$root/usr/local/bin/frameicons_preferences.py"
  sudo install -m 0644 build/frameicons_panel.py "$root/usr/local/bin/frameicons_panel.py"
  sudo install -m 0755 build/frame-settings.py "$root/usr/local/bin/frameos-settings"
  sudo install -m 0644 build/frame-settings.desktop "$root/usr/share/applications/org.frameos.Settings.desktop"
  sudo install -D -m 0644 build/horizon-dark.svg "$root/usr/share/backgrounds/frameos/horizon-dark.svg"
  sudo install -D -m 0644 build/horizon-light.svg "$root/usr/share/backgrounds/frameos/horizon-light.svg"
  sudo install -D -m 0644 build/horizon-dark.svg "$root/usr/share/backgrounds/frameos/lock.svg"
  sudo install -D -m 0644 build/horizon-backgrounds.xml "$root/usr/share/gnome-background-properties/frameos-horizon.xml"
  sudo install -m 0644 build/horizon-defaults.conf "$root/etc/dconf/db/local.d/95-frameos-horizon"
  sudo install -D -m 0644 build/frameos-wordmark.svg "$root/usr/share/pixmaps/frameos-wordmark.svg"
  sudo install -D -m 0644 build/frameos-wordmark.svg "$root/usr/share/pixmaps/frameos-login.svg"
  sudo install -d "$root/etc/dconf/db/gdm.d"
  if [[ ! -f "$root/etc/dconf/profile/gdm" ]]; then
    printf 'user-db:user\nsystem-db:gdm\nfile-db:/usr/share/gdm/greeter-dconf-defaults\n' | sudo tee "$root/etc/dconf/profile/gdm" >/dev/null
  fi
  sudo install -m 0644 build/gdm-branding.conf "$root/etc/dconf/db/gdm.d/90-frameos"
  sudo install -m 0644 build/lock-defaults.conf "$root/etc/dconf/db/local.d/90-frameos-lock"
  inroot dconf update
  sudo sed -i -E 's/ \(Development\)//g' "$root/etc/os-release"
  for entry in org.frameos.ThemeStudio org.frameos.Modes org.frameos.UpdateCenter org.frameos.RecoveryCenter org.frameos.CompatibilityCenter org.frameos.ApplicationManager; do
    file="$root/usr/share/applications/$entry.desktop"
    if [[ -f "$file" ]]; then
      sudo sed -i '/^NoDisplay=/d; /^\[Desktop Entry\]/a NoDisplay=true' "$file"
    fi
  done
  inroot update-desktop-database /usr/share/applications
  sudo install -m 0755 build/theme-studio.py "$root/usr/local/bin/frameos-theme-studio"
  sudo install -m 0644 build/theme-studio.desktop "$root/usr/share/applications/org.frameos.ThemeStudio.desktop"
  sudo install -m 0644 build/theme-studio.svg "$root/usr/share/icons/hicolor/scalable/apps/org.frameos.ThemeStudio.svg"
  sudo sed -i '/^NoDisplay=/d; /^\[Desktop Entry\]/a NoDisplay=true' "$root/usr/share/applications/org.frameos.ThemeStudio.desktop"
  inroot gtk-update-icon-cache -f -t /usr/share/icons/hicolor
  sudo install -m 0755 build/desktop-activate.py "$root/usr/local/bin/frameos-desktop-activate"
  sudo install -m 0644 build/desktop-activate.desktop "$root/etc/xdg/autostart/frameos-desktop-activate.desktop"
  # Keep the known working dock until the custom extension reports ENABLED.
  bash build/install-frameicons.sh "$root"
  sudo python3 - "$root/etc/dconf/db/local.d/20-frame-desktop" <<'PYLAYOUT'
import ast,sys,pathlib
p=pathlib.Path(sys.argv[1])
lines=p.read_text().splitlines()
for i,line in enumerate(lines):
 if line.startswith('enabled-extensions='):
  ids=ast.literal_eval(line.split('=',1)[1])
  lines[i]='enabled-extensions='+repr([x for x in ids if x not in {'openbar@neuromorph','openbar@ddevel','kiwimenu@kemma','frame-taskbar@frameos','dash-to-dock@micxgx.gmail.com','ubuntu-dock@ubuntu.com','dash-to-panel@jderose9.github.com','arcmenu@arcmenu.com'}]+['frame-taskbar@frameos'])
# Disable conflicting extensions even when supplied by the GNOME session mode.
for i,line in enumerate(lines):
 if line.startswith('disabled-extensions='):
  lines[i]='disabled-extensions='+repr(['dash-to-dock@micxgx.gmail.com','ubuntu-dock@ubuntu.com','dash-to-panel@jderose9.github.com','openbar@neuromorph','openbar@ddevel','kiwimenu@kemma','arcmenu@arcmenu.com'])
  break
else:
 for i,line in enumerate(lines):
  if line=='[org/gnome/shell]':
   lines.insert(i+1,"disabled-extensions=['dash-to-dock@micxgx.gmail.com','ubuntu-dock@ubuntu.com','dash-to-panel@jderose9.github.com','openbar@neuromorph','openbar@ddevel','kiwimenu@kemma','arcmenu@arcmenu.com']")
   break
lines+=['','[org/frameos/desktop]',"layout='frame'"]
p.write_text('\n'.join(lines)+'\n')
PYLAYOUT
  inroot dconf update
  sudo install -m 0755 build/layout-preview.py "$root/usr/local/bin/frameos-layout-preview"
  sudo install -m 0644 build/layout-preview.desktop "$root/usr/share/applications/org.frameos.LayoutPreview.desktop"
  sudo rm -f "$root/usr/sbin/policy-rc.d"
  bash production/modules/10-identity.sh "$root"
  bash production/modules/20-design-system.sh "$root"
  bash production/modules/30-toolkit-integration.sh "$root"
  bash production/modules/40-display-engine.sh "$root"
  bash production/modules/50-adaptive-ui.sh "$root"
  bash production/modules/55-input-intelligence.sh "$root"
  bash production/modules/60-memory-engine.sh "$root"
  bash production/modules/65-storage-engine.sh "$root"
  bash production/modules/70-power-intelligence.sh "$root"
  inroot update-initramfs -u -k all
  kernel=$(sudo find "$root/boot" -maxdepth 1 -name 'vmlinuz-*' | sort -V | tail -1)
  version=${kernel##*/vmlinuz-}
  sudo cp "$kernel" "$cache/vmlinuz"
  sudo cp "$root/boot/initrd.img-$version" "$cache/initrd"
  inroot dpkg-query -W -f='${Package} ${Version}\n' > "$cache/filesystem.manifest"
  sudo sed -i -E 's#https?://(mirrors\.edge\.kernel\.org/ubuntu|ftp\.uni-stuttgart\.de/ubuntu)#https://archive.ubuntu.com/ubuntu#g' "$root/etc/apt/sources.list"
  inroot apt-get clean
  sudo rm -rf "$root/var/cache/fontconfig/"*.tmp "$root/var/cache/apt/archives/"*.deb
  sudo rm -rf "$root/var/lib/apt/lists/"*
  sudo rm -f "$root/etc/resolv.conf"
  sudo ln -s /run/systemd/resolve/stub-resolv.conf "$root/etc/resolv.conf"
  sudo truncate -s 0 "$root/etc/machine-id"
  for p in run sys proc dev; do sudo umount -R "$root/$p"; done
  sudo du -x -h -d 2 "$root/usr" | sort -hr | head -40 > "$dist/rootfs-size-breakdown.txt" || true
  sudo du -sb "$root" | cut -f1 > "$cache/filesystem.size"
  sudo mksquashfs "$root" "$cache/filesystem.squashfs.tmp" -noappend -comp zstd -Xcompression-level 9 -b 256K -no-progress
  sudo mv "$cache/filesystem.squashfs.tmp" "$cache/filesystem.squashfs"
  sudo chown -R "$(id -u):$(id -g)" "$cache"
fi
mkdir -p "$iso/casper" "$iso/boot/grub" "$iso/.disk"
for f in vmlinuz initrd filesystem.manifest filesystem.squashfs filesystem.size; do ln "$cache/$f" "$iso/casper/$f"; done
printf 'FrameOS Production V2 Part 13 AMD64\n' > "$iso/.disk/info"
cat > "$iso/boot/grub/grub.cfg" <<'EOF'
set default=0
set timeout=5
menuentry "FrameOS" {
 linux /casper/vmlinuz boot=casper username=frameos hostname=frameos ---
 initrd /casper/initrd
}
menuentry "FrameOS safe desktop" {
 linux /casper/vmlinuz boot=casper username=frameos hostname=frameos frameos.safe ---
 initrd /casper/initrd
}
menuentry "FrameOS recovery (text console)" {
 linux /casper/vmlinuz boot=casper username=frameos hostname=frameos nomodeset systemd.unit=multi-user.target ---
 initrd /casper/initrd
}
EOF
(cd "$iso" && find . -type f ! -name md5sum.txt -print0 | sort -z | xargs -0 md5sum > md5sum.txt)
out="$dist/FrameOS-Production-V2-Part13-amd64.iso"
grub-mkrescue -o "$out" "$iso" -- -volid FRAMEOS_1_0
xorriso -indev "$out" -report_el_torito plain > "$dist/boot-report.txt" 2>&1
grep -Eq 'El Torito boot img.*UEFI' "$dist/boot-report.txt"
cp "$cache/filesystem.manifest" "$dist/package-manifest.txt"
stat -c '%s bytes' "$out" > "$dist/size-report.txt"
(cd "$dist" && sha256sum "$(basename "$out")" > SHA256SUMS)
; then
    if inroot apt-cache policy power-profiles-daemon | grep -Eq 'Candidate: [^ (]'; then
      if inroot apt-get -s install --no-install-recommends power-profiles-daemon >/dev/null; then
        apt_retry install -y --no-install-recommends power-profiles-daemon
      fi
    fi
  fi
  # Single ZRAM manager, optional if unavailable on the target release.
  if inroot apt-cache policy systemd-zram-generator | grep -Eq 'Candidate: [^ (]'; then
    if inroot apt-get -s install --no-install-recommends systemd-zram-generator >/dev/null; then
      apt_retry install -y --no-install-recommends systemd-zram-generator
    fi
  fi
  # Fonts are optional only if the release repository has no usable candidate.
  for pkg in fonts-inter fonts-jetbrains-mono; do
    if inroot apt-cache policy "$pkg" | grep -Eq "Candidate: [^ (]"; then
      if inroot apt-get -s install --no-install-recommends "$pkg" >/dev/null; then
        apt_retry install -y --no-install-recommends "$pkg"
      fi
    fi
  done
  # Optional toolkit bridges: only install candidates that APT can resolve.
  for pkg in adwaita-qt adwaita-qt6 qgnomeplatform-qt5 qgnomeplatform-qt6 libreoffice-gtk3 xdg-desktop-portal-gnome; do
    if inroot apt-cache policy "$pkg" | grep -Eq "Candidate: [^ (]"; then
      if inroot apt-get -s install --no-install-recommends "$pkg" >/dev/null; then
        apt_retry install -y --no-install-recommends "$pkg"
      else echo "Skipping incompatible toolkit package $pkg"; fi
    else echo "Toolkit package unavailable: $pkg"; fi
  done
  inroot test -x /usr/bin/wine
  inroot test -x /usr/bin/calamares
  inroot /usr/bin/python3 -c 'import gi; gi.require_version("Gtk", "4.0"); from gi.repository import Gtk'
  sudo install -d "$root/etc/calamares" "$root/usr/share/calamares/branding"
  sudo cp -a build/installer/. "$root/etc/calamares/"
  sudo python3 build/guard-unpack.py "$root"
  sudo test -s "$root/etc/calamares/modules/mount.conf"
  sudo test -s "$root/etc/calamares/modules/preflight.conf"
  sudo test -s "$root/etc/calamares/branding/frameos/stylesheet.qss"
  sudo test -s "$root/etc/calamares/settings.conf"
  sudo cp -a build/installer/branding/frameos "$root/usr/share/calamares/branding/"
  sudo install -d "$root/usr/share/icons/hicolor/scalable/apps"
  sudo install -m 0644 build/app-icons/*.svg "$root/usr/share/icons/hicolor/scalable/apps/"

  sudo tee "$root/etc/dconf/db/local.d/30-frame-window-controls" >/dev/null <<'EOF'
[org/gnome/desktop/wm/preferences]
button-layout=':minimize,maximize,close'
EOF
  inroot dconf update
  sudo install -D -m 0755 build/cleanup-installed.sh "$root/usr/local/lib/frameos/cleanup-installed.sh"
  sudo install -D -m 0755 build/check-target.py "$root/usr/local/lib/frameos/check-target"
  sudo install -D -m 0755 build/select-packs.py "$root/usr/local/lib/frameos/select-packs"
  sudo install -D -m 0755 build/install-packs.py "$root/usr/local/bin/frameos-install-packs"
  sudo install -m 0644 build/packs.desktop "$root/usr/share/applications/frameos-packs.desktop"
  sudo install -D -m 0755 build/workspace.py "$root/usr/local/bin/frameos-workspace"
  sudo install -m 0644 build/workspace.desktop "$root/usr/share/applications/org.frameos.Workspace.desktop"
  sudo install -D -m 0755 build/adaptive.py "$root/usr/local/bin/frameos-adaptive"
  sudo install -D -m 0644 build/adaptive.desktop "$root/etc/xdg/autostart/frameos-adaptive.desktop"
  sudo install -D -m 0755 build/modes.py "$root/usr/local/bin/frameos-modes"
  sudo install -m 0644 build/modes.desktop "$root/usr/share/applications/org.frameos.Modes.desktop"
  sudo install -d "$root/usr/local/bin" "$root/usr/share/applications" "$root/usr/share/icons/hicolor/scalable/apps"
  sudo install -m 0755 build/launch-installer.sh "$root/usr/local/bin/frameos-install-legacy"
  sudo install -m 0755 build/launch-installer.sh "$root/usr/local/bin/frameos-install"
  sudo install -m 0755 build/welcome-live.py "$root/usr/local/bin/frameos-welcome"
  sudo install -d "$root/etc/xdg/autostart"
  sudo tee "$root/etc/xdg/autostart/frameos-welcome.desktop" >/dev/null <<'EOF'
[Desktop Entry]
Type=Application
Name=Welcome to FrameOS
Exec=/usr/local/bin/frameos-welcome
X-GNOME-Autostart-enabled=true
X-GNOME-Autostart-Delay=0
NoDisplay=true
EOF
  sudo install -m 0644 build/installer.desktop "$root/usr/share/applications/frameos-installer.desktop"
  sudo install -m 0644 build/welcome.desktop "$root/usr/share/applications/org.frameos.LiveWelcome.desktop"
  sudo install -m 0644 build/app-icons/frameos-installer.svg "$root/usr/share/icons/hicolor/scalable/apps/calamares.svg"
  sudo install -m 0644 build/app-icons/frameos-welcome.svg "$root/usr/share/icons/hicolor/scalable/apps/org.frameos.LiveWelcome.svg"
  # Also register icons in the active Fluent theme to avoid missing fallback icons.
  for theme in "$root"/usr/share/icons/Fluent*; do
    [[ -d "$theme" && -f "$theme/index.theme" ]] || continue
    for icon in frameos-installer frameos-welcome org.frameos.LiveWelcome org.frameos.Workspace org.frameos.Modes frameos-packs calamares; do
      src="$root/usr/share/icons/hicolor/scalable/apps/$icon.svg"
      [[ -s "$src" ]] || exit 1
      # hicolor is the standards-defined fallback, regardless of Fluent layout.
      sudo test -s "$src"
    done
  done
  inroot gtk-update-icon-cache -f -t /usr/share/icons/hicolor
  for entry in frameos-installer org.frameos.LiveWelcome org.frameos.Workspace org.frameos.Modes frameos-packs; do
    sudo test -s "$root/usr/share/applications/$entry.desktop"
    icon=$(sudo sed -n 's/^Icon=//p' "$root/usr/share/applications/$entry.desktop")
    sudo test -s "$root/usr/share/icons/hicolor/scalable/apps/$icon.svg"
  done
  sudo install -d "$root/usr/share/gnome-shell/extensions/frame-taskbar@frameos"
  sudo cp -a build/frame-taskbar/. "$root/usr/share/gnome-shell/extensions/frame-taskbar@frameos/"
  sudo cmp build/frame-taskbar/extension.js "$root/usr/share/gnome-shell/extensions/frame-taskbar@frameos/extension.js"
  sudo cmp build/frame-taskbar/metadata.json "$root/usr/share/gnome-shell/extensions/frame-taskbar@frameos/metadata.json"
  sudo install -m 0644 build/frame-desktop.gschema.xml "$root/usr/share/glib-2.0/schemas/org.frameos.desktop.gschema.xml"
  inroot glib-compile-schemas /usr/share/glib-2.0/schemas
  sudo install -m 0644 build/frameui.py "$root/usr/local/bin/frameui.py"
  sudo install -m 0644 build/frame_dialog.py "$root/usr/local/bin/frame_dialog.py"
  bash build/install-frameui-theme.sh "$root"
  sudo install -D -m 0644 build/frame-app.css "$root/usr/share/frameos/frame-app.css"
  sudo install -D -m 0644 build/frame-gtk.css "$root/usr/share/frameos/frame-gtk.css"
  sudo install -D -m 0644 build/frame-gtk4-bubbles.css "$root/usr/share/frameos/frame-gtk4-bubbles.css"
  sudo install -D -m 0755 build/native_style.py "$root/usr/local/bin/native_style.py"
  sudo install -D -m 0644 build/native-style.desktop "$root/etc/xdg/autostart/frameos-native-style.desktop"
  sudo install -m 0755 build/windows-bridge.py "$root/usr/local/bin/frameos-windows-bridge"
  sudo install -m 0644 build/windows-bridge.desktop "$root/usr/share/applications/org.frameos.WindowsBridge.desktop"
  sudo install -m 0755 build/gaming-center.py "$root/usr/local/bin/frameos-gaming-center"
  sudo install -m 0644 build/gaming-center.desktop "$root/usr/share/applications/org.frameos.GamingCenter.desktop"
  sudo install -m 0755 build/linux-apps.py "$root/usr/local/bin/frameos-linux-apps"
  sudo install -m 0644 build/linux-apps.desktop "$root/usr/share/applications/org.frameos.LinuxApps.desktop"
  sudo install -m 0755 build/mac-bridge.py "$root/usr/local/bin/frameos-mac-bridge"
  sudo install -m 0644 build/mac-bridge.desktop "$root/usr/share/applications/org.frameos.MacBridge.desktop"
  sudo install -m 0755 build/android-bridge.py "$root/usr/local/bin/frameos-android-bridge"
  sudo install -m 0644 build/android-bridge.desktop "$root/usr/share/applications/org.frameos.AndroidBridge.desktop"
  apt_retry install -y --no-install-recommends 7zip gnome-disk-utility dmg2img udisks2 gvfs gvfs-backends python3-nautilus
  sudo install -D -m 0644 build/frameos-nautilus.py "$root/usr/share/nautilus-python/extensions/frameos-nautilus.py"
  sudo install -m 0755 build/image-manager.py "$root/usr/local/bin/frameos-image-manager"
  sudo install -m 0644 build/image-manager.desktop "$root/usr/share/applications/org.frameos.ImageManager.desktop"
  sudo install -m 0755 build/mount-image.py "$root/usr/local/bin/frameos-mount-image"
  sudo install -m 0644 build/wine_apps.py "$root/usr/local/bin/wine_apps.py"
  sudo install -m 0755 build/app-manager.py "$root/usr/local/bin/frameos-app-manager"
  sudo install -m 0755 build/wine-launch.py "$root/usr/local/bin/frameos-wine-launch"
  sudo install -m 0644 build/app-manager.desktop "$root/usr/share/applications/org.frameos.ApplicationManager.desktop"
  sudo install -m 0644 build/compat_core.py "$root/usr/local/bin/compat_core.py"
  sudo install -m 0755 build/compat-center.py "$root/usr/local/bin/frameos-compat-center"
  sudo install -m 0644 build/compat-center.desktop "$root/usr/share/applications/org.frameos.CompatibilityCenter.desktop"
  sudo install -m 0755 build/universal-open.py "$root/usr/local/bin/frameos-universal-open"
  sudo install -D -m 0644 build/frameos-mime.xml "$root/usr/share/mime/packages/frameos-mime.xml"
  sudo install -D -m 0644 build/frameos-mimeapps.list "$root/etc/xdg/gnome-mimeapps.list"
  sudo install -D -m 0644 build/frameos-mimeapps.list "$root/etc/xdg/mimeapps.list"
  sudo install -D -m 0644 build/universal-installer.desktop "$root/usr/share/applications/org.frameos.UniversalInstaller.desktop"
  sudo install -D -m 0755 build/open-mac-bundle.sh "$root/etc/skel/.local/share/nautilus/scripts/Open with Mac Bridge"
  inroot update-mime-database /usr/share/mime
  apt_retry install -y --no-install-recommends ubuntu-drivers-common polkitd pkexec pciutils smartmontools libnotify-bin
  sudo install -m 0644 build/update_core.py "$root/usr/local/bin/update_core.py"
  sudo install -m 0755 build/update-center.py "$root/usr/local/bin/frameos-update-center"
  sudo install -m 0644 build/update-center.desktop "$root/usr/share/applications/org.frameos.UpdateCenter.desktop"
  sudo install -D -m 0755 build/update-helper.sh "$root/usr/local/lib/frameos/update-helper"
  sudo install -D -m 0644 build/update-notify.service "$root/usr/lib/systemd/user/frameos-update-notify.service"
  sudo install -D -m 0644 build/update-notify.timer "$root/usr/lib/systemd/user/frameos-update-notify.timer"
  sudo install -D -m 0755 build/update-notify.py "$root/usr/local/bin/frameos-update-notify"
  sudo install -d "$root/etc/systemd/user/timers.target.wants"
  sudo ln -sf /usr/lib/systemd/user/frameos-update-notify.timer "$root/etc/systemd/user/timers.target.wants/frameos-update-notify.timer"
  printf '56\n' | sudo tee "$root/etc/frameos-build" >/dev/null
  sudo install -m 0644 build/recovery_core.py "$root/usr/local/bin/recovery_core.py"
  sudo install -m 0755 build/recovery-center.py "$root/usr/local/bin/frameos-recovery-center"
  sudo install -m 0644 build/recovery-center.desktop "$root/usr/share/applications/org.frameos.RecoveryCenter.desktop"
  sudo install -D -m 0755 build/recovery-helper.sh "$root/usr/local/lib/frameos/recovery-helper"
  sudo install -m 0644 build/frameicons_preferences.py "$root/usr/local/bin/frameicons_preferences.py"
  sudo install -m 0644 build/frameicons_panel.py "$root/usr/local/bin/frameicons_panel.py"
  sudo install -m 0755 build/frame-settings.py "$root/usr/local/bin/frameos-settings"
  sudo install -m 0644 build/frame-settings.desktop "$root/usr/share/applications/org.frameos.Settings.desktop"
  sudo install -D -m 0644 build/horizon-dark.svg "$root/usr/share/backgrounds/frameos/horizon-dark.svg"
  sudo install -D -m 0644 build/horizon-light.svg "$root/usr/share/backgrounds/frameos/horizon-light.svg"
  sudo install -D -m 0644 build/horizon-dark.svg "$root/usr/share/backgrounds/frameos/lock.svg"
  sudo install -D -m 0644 build/horizon-backgrounds.xml "$root/usr/share/gnome-background-properties/frameos-horizon.xml"
  sudo install -m 0644 build/horizon-defaults.conf "$root/etc/dconf/db/local.d/95-frameos-horizon"
  sudo install -D -m 0644 build/frameos-wordmark.svg "$root/usr/share/pixmaps/frameos-wordmark.svg"
  sudo install -D -m 0644 build/frameos-wordmark.svg "$root/usr/share/pixmaps/frameos-login.svg"
  sudo install -d "$root/etc/dconf/db/gdm.d"
  if [[ ! -f "$root/etc/dconf/profile/gdm" ]]; then
    printf 'user-db:user\nsystem-db:gdm\nfile-db:/usr/share/gdm/greeter-dconf-defaults\n' | sudo tee "$root/etc/dconf/profile/gdm" >/dev/null
  fi
  sudo install -m 0644 build/gdm-branding.conf "$root/etc/dconf/db/gdm.d/90-frameos"
  sudo install -m 0644 build/lock-defaults.conf "$root/etc/dconf/db/local.d/90-frameos-lock"
  inroot dconf update
  sudo sed -i -E 's/ \(Development\)//g' "$root/etc/os-release"
  for entry in org.frameos.ThemeStudio org.frameos.Modes org.frameos.UpdateCenter org.frameos.RecoveryCenter org.frameos.CompatibilityCenter org.frameos.ApplicationManager; do
    file="$root/usr/share/applications/$entry.desktop"
    if [[ -f "$file" ]]; then
      sudo sed -i '/^NoDisplay=/d; /^\[Desktop Entry\]/a NoDisplay=true' "$file"
    fi
  done
  inroot update-desktop-database /usr/share/applications
  sudo install -m 0755 build/theme-studio.py "$root/usr/local/bin/frameos-theme-studio"
  sudo install -m 0644 build/theme-studio.desktop "$root/usr/share/applications/org.frameos.ThemeStudio.desktop"
  sudo install -m 0644 build/theme-studio.svg "$root/usr/share/icons/hicolor/scalable/apps/org.frameos.ThemeStudio.svg"
  sudo sed -i '/^NoDisplay=/d; /^\[Desktop Entry\]/a NoDisplay=true' "$root/usr/share/applications/org.frameos.ThemeStudio.desktop"
  inroot gtk-update-icon-cache -f -t /usr/share/icons/hicolor
  sudo install -m 0755 build/desktop-activate.py "$root/usr/local/bin/frameos-desktop-activate"
  sudo install -m 0644 build/desktop-activate.desktop "$root/etc/xdg/autostart/frameos-desktop-activate.desktop"
  # Keep the known working dock until the custom extension reports ENABLED.
  bash build/install-frameicons.sh "$root"
  sudo python3 - "$root/etc/dconf/db/local.d/20-frame-desktop" <<'PYLAYOUT'
import ast,sys,pathlib
p=pathlib.Path(sys.argv[1])
lines=p.read_text().splitlines()
for i,line in enumerate(lines):
 if line.startswith('enabled-extensions='):
  ids=ast.literal_eval(line.split('=',1)[1])
  lines[i]='enabled-extensions='+repr([x for x in ids if x not in {'openbar@neuromorph','openbar@ddevel','kiwimenu@kemma','frame-taskbar@frameos','dash-to-dock@micxgx.gmail.com','ubuntu-dock@ubuntu.com','dash-to-panel@jderose9.github.com','arcmenu@arcmenu.com'}]+['frame-taskbar@frameos'])
# Disable conflicting extensions even when supplied by the GNOME session mode.
for i,line in enumerate(lines):
 if line.startswith('disabled-extensions='):
  lines[i]='disabled-extensions='+repr(['dash-to-dock@micxgx.gmail.com','ubuntu-dock@ubuntu.com','dash-to-panel@jderose9.github.com','openbar@neuromorph','openbar@ddevel','kiwimenu@kemma','arcmenu@arcmenu.com'])
  break
else:
 for i,line in enumerate(lines):
  if line=='[org/gnome/shell]':
   lines.insert(i+1,"disabled-extensions=['dash-to-dock@micxgx.gmail.com','ubuntu-dock@ubuntu.com','dash-to-panel@jderose9.github.com','openbar@neuromorph','openbar@ddevel','kiwimenu@kemma','arcmenu@arcmenu.com']")
   break
lines+=['','[org/frameos/desktop]',"layout='frame'"]
p.write_text('\n'.join(lines)+'\n')
PYLAYOUT
  inroot dconf update
  sudo install -m 0755 build/layout-preview.py "$root/usr/local/bin/frameos-layout-preview"
  sudo install -m 0644 build/layout-preview.desktop "$root/usr/share/applications/org.frameos.LayoutPreview.desktop"
  sudo rm -f "$root/usr/sbin/policy-rc.d"
  bash production/modules/10-identity.sh "$root"
  bash production/modules/20-design-system.sh "$root"
  bash production/modules/30-toolkit-integration.sh "$root"
  bash production/modules/40-display-engine.sh "$root"
  bash production/modules/50-adaptive-ui.sh "$root"
  bash production/modules/55-input-intelligence.sh "$root"
  bash production/modules/60-memory-engine.sh "$root"
  bash production/modules/65-storage-engine.sh "$root"
  bash production/modules/70-power-intelligence.sh "$root"
  inroot update-initramfs -u -k all
  kernel=$(sudo find "$root/boot" -maxdepth 1 -name 'vmlinuz-*' | sort -V | tail -1)
  version=${kernel##*/vmlinuz-}
  sudo cp "$kernel" "$cache/vmlinuz"
  sudo cp "$root/boot/initrd.img-$version" "$cache/initrd"
  inroot dpkg-query -W -f='${Package} ${Version}\n' > "$cache/filesystem.manifest"
  sudo sed -i -E 's#https?://(mirrors\.edge\.kernel\.org/ubuntu|ftp\.uni-stuttgart\.de/ubuntu)#https://archive.ubuntu.com/ubuntu#g' "$root/etc/apt/sources.list"
  inroot apt-get clean
  sudo rm -rf "$root/var/cache/fontconfig/"*.tmp "$root/var/cache/apt/archives/"*.deb
  sudo rm -rf "$root/var/lib/apt/lists/"*
  sudo rm -f "$root/etc/resolv.conf"
  sudo ln -s /run/systemd/resolve/stub-resolv.conf "$root/etc/resolv.conf"
  sudo truncate -s 0 "$root/etc/machine-id"
  for p in run sys proc dev; do sudo umount -R "$root/$p"; done
  sudo du -x -h -d 2 "$root/usr" | sort -hr | head -40 > "$dist/rootfs-size-breakdown.txt" || true
  sudo du -sb "$root" | cut -f1 > "$cache/filesystem.size"
  sudo mksquashfs "$root" "$cache/filesystem.squashfs.tmp" -noappend -comp zstd -Xcompression-level 9 -b 256K -no-progress
  sudo mv "$cache/filesystem.squashfs.tmp" "$cache/filesystem.squashfs"
  sudo chown -R "$(id -u):$(id -g)" "$cache"
fi
mkdir -p "$iso/casper" "$iso/boot/grub" "$iso/.disk"
for f in vmlinuz initrd filesystem.manifest filesystem.squashfs filesystem.size; do ln "$cache/$f" "$iso/casper/$f"; done
printf 'FrameOS Production V2 Part 13 AMD64\n' > "$iso/.disk/info"
cat > "$iso/boot/grub/grub.cfg" <<'EOF'
set default=0
set timeout=5
menuentry "FrameOS" {
 linux /casper/vmlinuz boot=casper username=frameos hostname=frameos ---
 initrd /casper/initrd
}
menuentry "FrameOS safe desktop" {
 linux /casper/vmlinuz boot=casper username=frameos hostname=frameos frameos.safe ---
 initrd /casper/initrd
}
menuentry "FrameOS recovery (text console)" {
 linux /casper/vmlinuz boot=casper username=frameos hostname=frameos nomodeset systemd.unit=multi-user.target ---
 initrd /casper/initrd
}
EOF
(cd "$iso" && find . -type f ! -name md5sum.txt -print0 | sort -z | xargs -0 md5sum > md5sum.txt)
out="$dist/FrameOS-Production-V2-Part13-amd64.iso"
grub-mkrescue -o "$out" "$iso" -- -volid FRAMEOS_1_0
xorriso -indev "$out" -report_el_torito plain > "$dist/boot-report.txt" 2>&1
grep -Eq 'El Torito boot img.*UEFI' "$dist/boot-report.txt"
cp "$cache/filesystem.manifest" "$dist/package-manifest.txt"
stat -c '%s bytes' "$out" > "$dist/size-report.txt"
(cd "$dist" && sha256sum "$(basename "$out")" > SHA256SUMS)
