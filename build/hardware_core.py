"""Read-only hardware identification. Never guesses a device-specific fix."""
from pathlib import Path
import json
FIELDS=('sys_vendor','product_name','product_version','board_vendor','board_name','board_version')
def identity(root=Path('/sys/class/dmi/id')):
    data={}
    for field in FIELDS:
        try:data[field]=(root/field).read_text().strip()
        except OSError:data[field]=''
    return data
def match_profile(data,profiles):
    for profile in profiles:
        match=profile.get('match',{})
        if not all(match.get(k) for k in ('sys_vendor','product_name','product_version','board_name')):continue
        if all(k in FIELDS and data.get(k)==v for k,v in match.items()):return profile
    return None
def profiles(root=Path('/usr/lib/frameos/hardware/profiles')):
    result=[]
    for p in sorted(root.glob('*.json')):
        try:
            item=json.loads(p.read_text())
            if isinstance(item,dict):result.append(item)
        except (OSError,ValueError):continue
    return result
def family(data):
    vendor=data.get('sys_vendor','').casefold()
    model=data.get('product_name','').casefold()
    if vendor=='microsoft corporation' and model.startswith('surface'):return 'Microsoft Surface'
    if 'xiaomi' in vendor or 'redmi' in vendor:return 'Xiaomi / Redmi'
    return 'Generic PC'
def report():
    data=identity()
    profile=match_profile(data,profiles())
    return '\n'.join([*(k+': '+(v or 'Unavailable') for k,v in data.items()),'Family: '+family(data),'Exact profile: '+(str(profile.get('name','Unnamed')) if profile else 'None — standard Ubuntu drivers'),'Device-specific modifications: none'])
