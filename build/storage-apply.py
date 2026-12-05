#!/usr/bin/python3
"""Udev helper, only changes a physical local disk's supported scheduler."""
import os,sys,subprocess
from pathlib import Path
from storage_core import PHYSICAL,read,schedulers,choose
def main():
    if os.geteuid()!=0 or len(sys.argv)!=2:return 2
    name=sys.argv[1]
    if not PHYSICAL.fullmatch(name):return 0
    if Path('/etc/frameos/storage-policy.disabled').exists():return 0
    dev=Path('/sys/block')/name
    # Avoid removable devices, USB, RAID, device mapper, virtual and network disks.
    if read(dev/'removable')!='0' or not (dev/'device').exists():return 0
    try:
        p=subprocess.run(['udevadm','info','--query=property','--path='+str(dev.resolve())],capture_output=True,text=True,timeout=2)
        props=dict(line.split('=',1) for line in p.stdout.splitlines() if '=' in line)
        if p.returncode:return 0
        if name.startswith('nvme'):
            transport='nvme' if '/pci' in str(dev.resolve()) and '/nvme/' in str(dev.resolve()) else ''
        else:
            transport='ata' if props.get('ID_ATA')=='1' and props.get('ID_BUS')=='ata' else ''
        if '/usb' in str(dev.resolve()) or props.get('ID_BUS')=='usb':return 0
        path=dev/'queue/scheduler'
        current,available=schedulers(read(path))
        preferred=choose(name,read(dev/'queue/rotational'),available,transport)
        if preferred and preferred!=current:path.write_text(preferred+'\n')
    except (OSError,subprocess.TimeoutExpired):return 0
    return 0
if __name__=='__main__':raise SystemExit(main())
