# Material Experience — Part 1

Baseline: 546f9c7c88368506c9ac1c6bffeb26f9c0ea52a6. The recursive tree is complete and lacks production/, while build/production-v2.sh calls its modules. Restore the exact production subtree from dfba7517343ebb72a760aedab8b03539da0394ed, without restoring the deleted website or replacing current build files.

## Migration constraints
- Keep Ubuntu 26.04, GNOME/Mutter/Wayland and existing Calamares until a replacement passes installation tests.
- Frame Taskbar remains the sole custom shell owner; do not activate competing dock/panel extensions. Existing builder already configures disabled extension IDs.
- Replace Orchis/FrameUI only after Material tokens and toolkit fallbacks are ready. Keep original Fluent icons until a replacement is validated.
- Audit shell lifecycle and layout switching before introducing Trilands; avoid simultaneous owners of panel actors and struts.
- Preserve working compatibility handlers and security policies.

## Gates
Verify restored production modules, run existing CI, then boot ISO in UEFI and BIOS, test Dock/Classic switching and notifications, and perform a disposable-disk installation. No runtime tests claimed here.

## Rollback
Revert the Part 1 commit (note: this restores the missing-production defect). For a historical complete source baseline use dfba7517343ebb72a760aedab8b03539da0394ed in a separate checkout. Do not reset main or restore the website.
