"""Read-only preflight for FrameSetup. Calamares remains the installation backend."""
import json,subprocess
from pathlib import Path
def live(cmdline):
    return 'boot=casper' in cmdline.split()
def disks(text):
    data=json.loads(text)
    result=[]
    for item in data.get('blockdevices',[]):
        if item.get('type')!='disk':continue
        result.append({'path':str(item.get('path') or ''),'model':str(item.get('model') or 'Unknown model').strip(),'bytes':int(item.get('size') or 0),'transport':str(item.get('tran') or 'unknown'),'readonly':str(item.get('ro')).lower() in ('true','1'),'removable':str(item.get('rm')).lower() in ('true','1')})
    return result
def inspect():
    p=subprocess.run(['lsblk','--json','--bytes','--nodeps','--output','PATH,TYPE,SIZE,MODEL,TRAN,RO,RM'],capture_output=True,text=True,timeout=10,check=True)
    return disks(p.stdout)
def preflight():
    return [('Live session',live(Path('/proc/cmdline').read_text())),('Calamares backend',Path('/usr/bin/calamares').is_file()),('Installer configuration',Path('/etc/calamares/settings.conf').is_file()),('Backend launcher',Path('/usr/local/bin/frameos-install-legacy').is_file()),('Installation image',Path('/cdrom/casper/filesystem.squashfs').is_file()),('Image size metadata',Path('/cdrom/casper/filesystem.size').is_file()),('Target verification',Path('/usr/local/lib/frameos/install-verify').is_file())]
