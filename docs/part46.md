# Part 46 — Final Polish
Fix focus-only taskbar rebuilds, re-evaluate icon budget on monitor changes, bound panel geometry, hide workspace bubble on narrow monitors, remove blur effects from hidden surfaces, update Settings category title, harden native CSS reading and symlink preflight. Existing tests plus geometry and lifecycle source checks. No GUI or physical StarBook testing. Earlier builds 43 and 44 were cancelled by later pushes, not verified successes. Do not tag RC until ISO build and live/installed manual tests pass.

## Release gate
- [ ] BIOS and UEFI boot, live desktop
- [ ] Calamares install in disposable VM, reboot and login
- [ ] FrameOS/Dock/Classic switching without logout or crash
- [ ] 800x600, 1366x768, HiDPI and multi-monitor; no overlap
- [ ] Light/dark/high contrast, keyboard focus, reduced animations
- [ ] Open/close panels with Escape, outside click, app focus; verify Wayland
- [ ] Bluetooth, audio, battery, Wi-Fi, suspend/resume
- [ ] Native Files/Disks/Software and custom Settings, CSS toggle
- [ ] Lock/unlock and GDM branding, no authentication regression
- [ ] Real StarBook Horizon hardware validation before compatibility claims
