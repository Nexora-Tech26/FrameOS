"""Conservative UI profile selection, no kernel or GPU modifications."""
from pathlib import Path
import os

def hardware():
    try:
        line=next(x for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemTotal:'))
        ram=int(line.split()[1])/1048576
    except (OSError,ValueError,StopIteration,IndexError):ram=None
    return ram,os.cpu_count()

def choose(profile,ram,cpus,battery=False):
    if profile in ('efficiency','balanced','performance'):return profile
    if profile!='auto':return 'balanced'
    if battery or (ram is not None and ram<6) or (cpus is not None and cpus<=2):return 'efficiency'
    if ram is not None and cpus is not None and ram>=15 and cpus>=8:return 'performance'
    return 'balanced'
