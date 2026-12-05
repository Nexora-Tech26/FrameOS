#!/usr/bin/env bash
set -Eeuo pipefail
cd "$(dirname "$0")/.."
mode=build
case "${1:-}" in
 "") ;;
 --dry-run) mode=plan ;;
 --validate-only) mode=validate ;;
 --help) echo "Usage: production/build-production.sh [--dry-run|--validate-only|--help]"; exit 0 ;;
 *) echo "Unsupported option: $1" >&2; exit 2 ;;
esac
[[ $# -le 1 ]] || exit 2
for f in production/modules/*.sh build/production-v2.sh; do bash -n "$f"; done
python3 production/tests/audit_baseline.py
python3 production/tests/test_design.py
python3 production/tests/test_polish.py
python3 production/tests/test_native_gtk.py
python3 production/tests/test_experience.py
python3 production/tests/test_toolkits.py
python3 production/tests/test_display.py
python3 production/tests/test_adaptive.py
python3 production/tests/test_input.py
python3 production/tests/test_memory.py
python3 production/tests/test_storage.py
python3 production/tests/test_power.py
python3 production/tests/test_drivers.py
python3 production/tests/test_hardware.py
python3 production/tests/test_firstboot.py
python3 production/tests/test_frameboot.py
python3 production/tests/test_media.py
python3 production/tests/test_app_platform.py
python3 production/tests/test_security.py
python3 production/tests/test_framesetup.py
python3 production/tests/test_install_engine.py
python3 production/tests/test_qa.py
node --experimental-default-type=module production/tests/test_display.mjs
if [[ "$mode" == validate ]]; then exit 0; fi
if [[ "$mode" == plan ]]; then
 echo "Preflight -> existing desktop pipeline -> production identity -> ISO -> checksum and boot validation"
 exit 0
fi
mkdir -p .build-cache
exec 9>.build-cache/production.lock
flock -n 9 || { echo "Another production build is running" >&2; exit 1; }
bash production/modules/00-preflight.sh
# Fingerprint actual tracked file contents (including local edits) and reject untracked build inputs.
[[ -z "$(git ls-files --others --exclude-standard -- build production)" ]] || { echo "Untracked build inputs; commit or remove them" >&2; exit 1; }
export FRAMEOS_SOURCE_HASH=$(git ls-files -z -- build production | sort -z | xargs -0 sha256sum | sha256sum | cut -d' ' -f1)
trap 'echo "Production build failed at line $LINENO" >&2' ERR
bash build/production-v2.sh
(cd dist && sha256sum -c SHA256SUMS)
grep -Eq 'El Torito boot img.*BIOS' dist/boot-report.txt
grep -Eq 'El Torito boot img.*UEFI' dist/boot-report.txt
printf 'source=%s\npart=23\nboot_catalog=validated\nruntime=NOT TESTED\n' "$FRAMEOS_SOURCE_HASH" > dist/production-report.txt
