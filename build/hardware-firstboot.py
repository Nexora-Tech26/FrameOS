#!/usr/bin/python3
"""One-shot diagnostic, no package, firmware or kernel changes."""
import os,sys,subprocess,datetime,platform
from pathlib import Path
from firstboot_core import eligible,atomic_json
from hardware_core import identity,family,profiles,match_profile
from driver_core import pci_inventory,usb_inventory
from memory_core import report as memory_report
from storage_core import inventory
from input_core import inventory as inputs
from power_core import batteries,temperatures
STATE=Path('/var/lib/frameos/hardware')
LOG=Path('/var/log/frameos/firstboot.json')
def main():
    if os.geteuid()!=0:return 2
    fstype=subprocess.check_output(['findmnt','-n','-o','FSTYPE','/'],text=True,timeout=5).strip()
    if not eligible(Path('/proc/cmdline').read_text(),fstype,(STATE/'installed').is_file(),(STATE/'firstboot-complete.json').is_file()):return 0
    data=identity()
    profile=match_profile(data,profiles())
    result={'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'kernel':platform.release(),'identity':data,'family':family(data),'profile':profile.get('name') if profile else None,'changes_applied':False,'sections':{}}
    failed=[]
    for name,fn in [('pci',pci_inventory),('usb',usb_inventory),('memory',memory_report),('storage',inventory),('input',inputs),('batteries',batteries),('temperatures',temperatures)]:
        try:result['sections'][name]={'status':'collected','data':fn()}
        except Exception as exc:
            result['sections'][name]={'status':'error','error':str(exc)}
            failed.append(name)
    result['status']='partial' if failed else 'collected'
    atomic_json(LOG,result)
    if failed:return 1
    atomic_json(STATE/'firstboot-complete.json',{'timestamp':result['timestamp'],'status':'collected'})
    return 0
if __name__=='__main__':sys.exit(main())
