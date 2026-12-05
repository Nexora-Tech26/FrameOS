# Production V2 — Part 1: baseline audit
Baseline: cf91c4a64548ab57e2f7ea9403441720110b7656; Actions run 47440414369 (#95), completed success.
Scope: recursive repository inventory (339 entries, not truncated), active build workflow, part56, base package list, glass, adaptive, theme installer, installer settings, cleanup and two GTK4 installer prototypes. This is a targeted static audit, not a complete line-by-line or hardware audit.

## Confirmed findings
| ID | Evidence | Finding | Owner |
|---|---|---|---|
| A01 | build/part56.sh; build/test-macstyle.py | Left-side window controls explicitly required by current test, contrary to new right-side spec | 4 |
| A02 | build/frame-taskbar/glass.js | Blur conditional requires corner===0; rounded glass is tint only | 4 |
| A03 | build/adaptive.py | Optional battery animation toggle, no hardware performance classification | 9 |
| A04 | build/part56.sh | Live GRUB timeout 5, no quiet splash, text recovery nomodeset, no automatic failure tracking | 17 |
| A05 | build/install-frameui-theme.sh | Unpinned upstream clone; reproducibility risk | 2 |
| A06 | build/part2-packages.txt | snapd included; dependency and Firefox migration audit required | 19 |
| A07 | build/installer/settings.conf | Calamares active, partition/unpackfs/users/bootloader sequence | 21–22 |
| A08 | build/frame-installer.py | Subiquity read-only preview; no actual installation | 21–22 |
| A09 | build/native-installer.py | Legacy GTK4 installer explicitly limited to empty disk, UEFI, Secure Boot disabled; do not activate | 21–22 |
| A10 | build/cleanup-installed.sh | Installed cleanup hides Calamares, retains packages | 22 |
| A11 | .github/workflows/build.yml | Syntax, pure tests, ISO checks; no explicit VM boot/install test | 23 |
| A12 | build/part56.sh | Cache reuse based on existence, not full source fingerprint | 2 |
| A13 | repository tree | No root LICENSE visible; verify distribution and third-party licensing before release | 20 |

## Preserve
Keep GNOME/Wayland, existing taskbar, Dock and Classic, FrameOS layout, controls, notifications, FrameIcons, applications and current bootable baseline. Keep Calamares operational until FrameSetup replacement passes installation tests. No destructive changes in Part 1.

## Hardware acceptance
Target x86-64 systems approximately 2016 onward, including 4 GB RAM and HDD; actual support depends on GPU, firmware and kernel. Surface Pro 4, Xiaomi Book Pro 14 2026, RedmiBook, Intel/AMD/NVIDIA and hybrid graphics require model-specific tests. No unconditional kernel workarounds. Early live boot may require explicit fallback before userspace detection; validate exact DMI and kernel/driver applicability before applying i8042 or display options. Secure Boot, input, display, suspend, Wi-Fi and audio: NOT TESTED. No claim of universal compatibility.

## QA status
Baseline CI build: PASS (reported by GitHub). Physical hardware, VM installation, Secure Boot, GUI visual inspection, performance benchmarks: NOT TESTED. Production release: BLOCKED pending critical acceptance. Part 1 adds a read-only source audit utility; it does not change installed system or build pipeline.
