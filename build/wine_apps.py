import os,pathlib,re,json,hashlib,subprocess,tempfile
from compat_core import DATA,CONFIG,PROFILES,environment
BASE=DATA/'wine'
APPS=DATA.parent/'applications'
def prefix(name):
 if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,47}',name):raise ValueError('Invalid prefix name')
 p=BASE/name
 if p.is_symlink():raise ValueError('Symbolic link prefix rejected')
 return p
def prefixes():
 return sorted({'default'}|{p.name for p in BASE.glob('*') if p.is_dir() and not p.is_symlink() and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,47}',p.name)})
def scan(name):
 p=prefix(name);root=p/'drive_c';items=[]
 for folder in ('Program Files','Program Files (x86)'):
  for x in (root/folder).rglob('*'):
   if len(items)>=500:return items
   if x.suffix.lower()!='.exe' or not x.is_file() or x.is_symlink():continue
   if re.search(r'(?i)^(unins|uninstall|setup|install|update|crash|helper)',x.stem):continue
   if not x.resolve().is_relative_to(root.resolve()):continue
   items.append(x.relative_to(root).as_posix())
 return sorted(items)
def key(name,relative):
 return hashlib.sha256((name+'\0'+relative).encode()).hexdigest()[:24]
def target(name,relative):
 root=prefix(name)/'drive_c';p=(root/relative).resolve()
 if not p.is_relative_to(root.resolve()) or p.suffix.lower()!='.exe' or not p.is_file():raise ValueError('Invalid Windows executable')
 return p
def profiles():
 try:
  d=json.loads((CONFIG/'wine-apps.json').read_text())
  return d if isinstance(d,dict) else {}
 except (OSError,ValueError):return {}
def set_profile(name,relative,profile):
 target(name,relative)
 if profile not in PROFILES and profile!='Global':raise ValueError('Invalid profile')
 CONFIG.mkdir(parents=True,exist_ok=True)
 d=profiles();d[key(name,relative)]=profile
 with tempfile.NamedTemporaryFile(mode='w',dir=CONFIG,delete=False) as t:
  json.dump(d,t);tmp=t.name
 os.replace(tmp,CONFIG/'wine-apps.json')
def env(name,relative):
 result=environment()
 p=profiles().get(key(name,relative),'Global')
 if isinstance(p,str) and p in PROFILES:
  for k in {k for v in PROFILES.values() for k in v}: 
   if k in os.environ:result[k]=os.environ[k]
   else:result.pop(k,None)
  result.update(PROFILES[p])
 result['WINEPREFIX']=str(prefix(name))
 return result
def quote(s):
 return '"'+s.replace('\\','\\\\').replace('"','\\"').replace('$','\\$').replace('`','\\`').replace('%','%%')+'"'
def shortcut(name,relative):
 p=target(name,relative)
 ident='frameos-wine-'+key(name,relative)
 APPS.mkdir(parents=True,exist_ok=True)
 title=re.sub(r'[\r\n\\]',' ',p.stem)
 if any(c in relative for c in '\r\n'):raise ValueError('Unsupported filename')
 (APPS/(ident+'.desktop')).write_text('[Desktop Entry]\nType=Application\nName='+title+'\nExec=/usr/local/bin/frameos-wine-launch '+quote(name)+' '+quote(relative)+'\nIcon=application-x-ms-dos-executable\nTerminal=false\nCategories=Utility;\n')
 subprocess.run(['update-desktop-database',str(APPS)],check=False)
def remove_shortcut(name,relative):
 (APPS/('frameos-wine-'+key(name,relative)+'.desktop')).unlink(missing_ok=True)
