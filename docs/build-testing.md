# Fast builds
QEMU boot tests and screenshot collection disabled in CI at user request. Retain lightweight syntax/schema checks, ISO boot metadata and SHA256 checks. Cache native desktop rootfs keyed by upstream build inputs. Manual VM testing required; successful ISO build does not verify desktop functionality.
