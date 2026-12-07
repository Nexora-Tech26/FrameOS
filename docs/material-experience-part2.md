# Part 2 — Boot branding increment
Live GRUB now names Try FrameOS, Safe Graphics, Advanced Options and conditional UEFI firmware settings. Installation remains available from live Welcome; no unimplemented direct-install boot flag is advertised. Plymouth uses the existing spinner backend with Material palette wordmark, retaining password prompts. Existing GDM and lock branding are preserved. No signed boot chain changes.
Test: grub-script-check, boot BIOS/UEFI, inspect Plymouth startup/shutdown and encrypted disk prompts, verify GDM login and lock. Actual graphical tests pending. Full custom animation, direct installer boot, GRUB graphical theme and Fastfetch integration remain pending.
Rollback: revert this commit.
