"""Read-only power and thermal inventory; never writes firmware or sysfs."""
from pathlib import Path
def read(p):
    try:return p.read_text().strip()
    except OSError:return ''
def number(p):
    try:return int(read(p))
    except ValueError:return None
def battery_health(now,design):
    return round(now/design*100,1) if now is not None and design is not None and now>=0 and design>0 else None
def batteries(root=Path('/sys/class/power_supply')):
    result=[]
    for p in sorted(root.glob('*')):
        if read(p/'type')!='Battery' or read(p/'present')=='0':continue
        health=None
        for prefix in ('energy','charge'):
            health=battery_health(number(p/(prefix+'_full')),number(p/(prefix+'_full_design')))
            if health is not None:break
        cap=number(p/'capacity')
        result.append({'name':p.name,'capacity':cap if cap is not None and 0<=cap<=100 else None,'health':health,'status':read(p/'status') or 'Unknown'})
    return result
def temperatures(root=Path('/sys/class/thermal')):
    result=[]
    for p in sorted(root.glob('thermal_zone*')):
        n=number(p/'temp')
        if n is not None and -40000<=n<=150000:result.append((read(p/'type') or p.name,n/1000))
    return result
