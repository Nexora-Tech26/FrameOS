# RC1 Hotfix 1
Build 119 failed at EFI loader present: case-sensitive glob '*.efi' missed BOOTX64.EFI. Match suffix case-insensitively and require nonempty regular file. Test uppercase, lowercase, empty and missing loaders. No validation bypass. Runtime boot remains untested.
