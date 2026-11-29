#!/usr/bin/python3
import pathlib,sys,ast
root=pathlib.Path(sys.argv[1])
paths=list(root.glob("usr/lib/*/calamares/modules/unpackfs/main.py"))
if len(paths)!=1: raise SystemExit("Expected one Calamares unpackfs module")
p=paths[0]; s=p.read_text()
marker="def run():"
if s.count(marker)!=1: raise SystemExit("Unknown unpackfs API")
s=s.replace(marker,"def _frameos_original_run():",1)
s += """
def run():
    import os
    import subprocess
    target = libcalamares.globalstorage.value("rootMountPoint")
    if not target or not os.path.ismount(target) or os.path.realpath(target) == "/":
        return ("No target root partition", "Choose Erase disk on a disposable test disk, or assign an ext4 partition to /. No data was copied to RAM.")
    fs = subprocess.run(["findmnt", "-n", "-o", "FSTYPE", "-M", target], capture_output=True, text=True)
    if fs.returncode or fs.stdout.strip() not in ("ext4",):
        return ("Invalid target filesystem", "FrameOS requires a mounted ext4 root partition.")
    result = subprocess.run(["/usr/local/lib/frameos/check-target", target], capture_output=True, text=True)
    if result.returncode:
        return ("Target validation failed", result.stdout + result.stderr)
    return _frameos_original_run()
"""
ast.parse(s);p.write_text(s)
