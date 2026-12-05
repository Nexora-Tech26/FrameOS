"""Read-only block inventory and conservative I/O policy."""
import re
from pathlib import Path
PHYSICAL=re.compile(r'^(?:sd[a-z]+|nvme[0-9]+n[0-9]+)$')
def schedulers(text):
    names=text.split()
    current=next((x[1:-1] for x in names if x.startswith('[') and x.endswith(']')),None)
    return current,[x.strip('[]') for x in names]
def choose(name,rotational,available,transport=''):
    if not PHYSICAL.fullmatch(name) or transport.lower() not in ('ata','sata','nvme'):return None
    if name.startswith('nvme'):
        if transport!='nvme' or rotational!='0':return None
        preferred=('none','mq-deadline')
    elif transport in ('ata','sata') and rotational in ('0','1'):
        preferred=('mq-deadline',) if rotational=='0' else ('bfq','mq-deadline')
    else:return None
    return next((x for x in preferred if x in available),None)
def read(path,default=''):
    try:return path.read_text().strip()
    except OSError:return default
def inventory(root=Path('/sys/block')):
    result=[]
    for dev in sorted(root.glob('*')):
        if not PHYSICAL.fullmatch(dev.name) and not re.fullmatch(r'mmcblk[0-9]+',dev.name):continue
        queue=dev/'queue'
        rotation=read(queue/'rotational')
        kind='NVMe' if dev.name.startswith('nvme') else 'eMMC/SD' if dev.name.startswith('mmc') else 'HDD' if rotation=='1' else 'Non-rotational' if rotation=='0' else 'Unknown'
        current,available=schedulers(read(queue/'scheduler'))
        sectors=read(dev/'size','0')
        discard=read(queue/'discard_max_bytes','0')
        result.append({'name':dev.name,'model':read(dev/'device/model',dev.name),'kind':kind,'bytes':int(sectors)*512 if sectors.isdigit() else 0,'scheduler':current or 'Unavailable','available':available,'discard':discard.isdigit() and int(discard)>0})
    return result
