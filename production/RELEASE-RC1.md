# FrameOS Production V2 RC1
Candidate build, not a stable release. AMD64, Ubuntu 26.04 base, GNOME/Wayland, FrameUI light/dark/OLED, original Fluent Icons. Desktop layouts FrameOS Dock and Classic retained. FrameSetup is a native GTK4 preflight with Calamares performing actual installation. No universal Windows/macOS compatibility guarantee. No custom hardware quirks for unverified Xiaomi/Surface models.

## Test installation
Use a disposable VM and blank virtual disk, preferably 40–64 GiB and 8 GiB RAM. Verify SHA256SUMS before boot. Boot Live, check both desktop layouts, launch Install FrameOS, finish Calamares, power off, detach ISO and boot installed disk. Never choose an existing personal disk for this test. Test UEFI and BIOS independently. Secure Boot support is not established.

## Diagnostics
- Live installer: ~/.local/state/frameos-installer.log
- Installed target: /var/log/frameos/install-verification.json
- First boot: /var/log/frameos/firstboot.json
- journalctl -b and systemctl --failed
- sudo ufw status verbose

## Known limitations
No full GTK4 rewrite of external Qt/Electron programs. No verified physical hardware matrix, actual install/boot, LUKS or dual boot test results. No confirmed automatic recovery after a kernel hang. App compatibility and GPU features depend on hardware and upstream software. Firewall may require explicit inbound rules. Original Fluent icons retained. Stable publication remains blocked until critical runtime gates pass.
