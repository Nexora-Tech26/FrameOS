"""Memory policy and read-only diagnostics."""
from pathlib import Path
def size_mib(ram_mib):
    if ram_mib<=0:raise ValueError('Invalid RAM size')
    return min(ram_mib//2,8192)
def meminfo(path=Path('/proc/meminfo')):
    result={}
    for line in path.read_text().splitlines():
        key,_,value=line.partition(':')
        parts=value.split()
        if parts and parts[0].isdigit():result[key]=int(parts[0])
    return result
def report():
    m=meminfo()
    total=m.get('MemTotal',0)//1024
    swaps=Path('/proc/swaps').read_text().splitlines()[1:]
    return {'ram_mib':total,'available_mib':m.get('MemAvailable',0)//1024,'swap_mib':m.get('SwapTotal',0)//1024,'recommended_zram_mib':size_mib(total) if total else 0,'zram_active':any(x.split()[0].startswith('/dev/zram') for x in swaps if x.split())}
