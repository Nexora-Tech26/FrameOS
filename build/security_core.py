"""Read-only security inventory; no privilege escalation or policy modifications."""
from pathlib import Path
import subprocess
def read(path):
    try:return Path(path).read_text().strip()
    except OSError:return None
def command(args):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=5)
        return p.stdout.strip() if p.returncode==0 else None
    except (OSError,subprocess.TimeoutExpired):return None
def parse_setting(text,key):
    if text is None:return None
    for line in text.splitlines():
        k,sep,v=line.partition('=')
        if sep and k.strip()==key:return v.strip().strip('"').strip("'")
    return None
def report():
    aa=read('/sys/module/apparmor/parameters/enabled')
    aslr=read('/proc/sys/kernel/randomize_va_space')
    ufw=parse_setting(read('/etc/ufw/ufw.conf'),'ENABLED')
    return [
        ('Firewall configured',{'yes':'Enabled in configuration','no':'Disabled in configuration'}.get(ufw,'Unknown')),
        ('Firewall service',command(['systemctl','is-active','ufw.service']) or 'Inactive or unavailable'),
        ('AppArmor kernel support',{'Y':'Enabled','N':'Disabled'}.get(aa,'Unknown')),
        ('AppArmor service',command(['systemctl','is-active','apparmor.service']) or 'Inactive or unavailable'),
        ('Address space randomization',{'2':'Full','1':'Partial','0':'Disabled'}.get(aslr,'Unknown')),
        ('Secure Boot',command(['mokutil','--sb-state']) or 'Unavailable'),
        ('APT authentication','Signature verification required by FrameOS package policy')
    ]
