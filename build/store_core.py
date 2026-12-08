"""Read-only package discovery; no implicit repository or package changes."""
import re
from application_core import run

def search(query,source):
    query=query.strip()
    if not query or len(query)>100:raise ValueError('Enter 1–100 characters')
    if source=='APT':
        rc,out,err=run(['apt-cache','search','--names-only','--',re.escape(query)],30)
        rows=[tuple(line.split(' - ',1)) for line in out.splitlines() if ' - ' in line]
    elif source=='Flatpak':
        rc,out,err=run(['flatpak','search','--columns=application,name,remotes','--',query],45)
        rows=[(parts[0], ' · '.join(parts[1:])) for line in out.splitlines() if len(parts:=line.split('\t'))>=2]
    else:raise ValueError('Unknown source')
    if rc!=0:raise RuntimeError(err or 'Package search failed')
    return rows[:80]
