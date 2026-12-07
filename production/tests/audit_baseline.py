#!/usr/bin/env python3
"""Read-only baseline audit. Reports source findings, never hardware pass status."""
import argparse
import json
from pathlib import Path

CHECKS = [
    ("A01", "build/part56.sh", "button-layout='close,minimize,maximize:'"),
    ("A02", "build/frame-taskbar/glass.js", "corner===0"),
    ("A03", "build/adaptive.py", "OnBattery"),
    ("A04", "build/part56.sh", "set timeout=5"),
    ("A05", "build/install-frameui-theme.sh", "git clone --depth 1"),
    ("A06", "build/part2-packages.txt", "snapd"),
    ("A07", "build/installer/settings.conf", "unpackfs"),
    ("A08", "build/frame-installer.py", "No destructive backend requests"),
    ("A09", "build/native-installer.py", "Secure Boot disabled"),
    ("A10", "build/cleanup-installed.sh", "Retain casper"),
    ("A12", "build/part56.sh", 'if [[ ! -s "$cache/filesystem.squashfs"'),
]

def audit(root):
    results = []
    for ident, relative, marker in CHECKS:
        path = root / relative
        try:
            content = path.read_text(encoding="utf-8")
            status = "OBSERVED" if marker in content else "REVIEW"
        except (OSError, UnicodeError):
            status = "UNAVAILABLE"
        results.append({"id": ident, "path": relative, "status": status})
    return {"source_findings": results, "runtime": "NOT TESTED"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    if not (args.root / "build").is_dir():
        parser.error("expected FrameOS repository root")
    print(json.dumps(audit(args.root), indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
