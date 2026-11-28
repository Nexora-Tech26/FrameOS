#!/usr/bin/python3
import os, pathlib, sys, subprocess
target=pathlib.Path(sys.argv[1]).resolve()
if target == pathlib.Path("/") or not os.path.ismount(target):
    sys.exit("Target root is not a separately mounted filesystem.")
image=pathlib.Path("/cdrom/casper/filesystem.squashfs")
size=int(pathlib.Path("/cdrom/casper/filesystem.size").read_text().strip())
st=os.statvfs(target)
available=st.f_bavail*st.f_frsize
required=size+2*1024**3
print(f"Target: {target}; available {available} bytes; minimum {required} bytes; free inodes {st.f_favail}",flush=True)
subprocess.run(["findmnt","-T",str(target)],check=True)
if available<required: sys.exit("Insufficient target free space: increase virtual disk or select a larger root partition.")
if st.f_favail and st.f_favail<100000: sys.exit("Insufficient free inodes on target.")
subprocess.run(["unsquashfs","-s",str(image)],check=True)
