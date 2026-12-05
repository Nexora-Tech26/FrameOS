#!/usr/bin/python3
"""Called by Calamares inside the mounted installation target after bootloader."""
import os,sys,json,datetime
from pathlib import Path
from install_verify_core import validate
from firstboot_core import atomic_json
def main():
    if os.geteuid()!=0:return 2
    # In chroot, /proc/cmdline still describes Live. Require separate target root
    # and marker prepared by the existing target cleanup, not a Live root.
    if not Path('/var/lib/frameos/hardware/install-prepared').is_file():
        print('Missing target preparation marker',flush=True);return 1
    if Path('/etc/xdg/autostart/frameos-welcome.desktop').exists():
        print('Refusing to verify a live system',flush=True);return 1
    checks=validate(Path('/'),Path('/sys/firmware/efi').is_dir())
    for name,ok in checks.items():print(('PASS ' if ok else 'FAIL ')+name,flush=True)
    result={'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'status':'verified-files' if all(checks.values()) else 'failed','boot_tested':False}
    atomic_json('/var/log/frameos/install-verification.json',result)
    if not all(checks.values()):return 1
    atomic_json('/var/lib/frameos/hardware/installed',{'status':'verified-files'})
    Path('/var/lib/frameos/hardware/install-prepared').unlink()
    return 0
if __name__=='__main__':sys.exit(main())
