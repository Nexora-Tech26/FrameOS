import os,pathlib,subprocess,datetime,tempfile,re
CONFIG=pathlib.Path(os.environ.get('XDG_CONFIG_HOME',str(pathlib.Path.home()/'.config')))/'frameos'
BACKUPS=CONFIG/'backups'
SECTIONS=('frameos','org/gnome/shell','org/gnome/desktop/interface','org/gnome/desktop/wm/preferences')
def run(args,data=None):
 p=subprocess.run(args,input=data,capture_output=True,text=True,env=dict(os.environ,LC_ALL='C'))
 if p.returncode:raise RuntimeError((p.stderr or p.stdout or 'Command failed')[-4000:])
 return p.stdout
def backup():
 BACKUPS.mkdir(parents=True,exist_ok=True,mode=0o700)
 dest=pathlib.Path(tempfile.mkdtemp(prefix=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-'),dir=BACKUPS))
 for section in SECTIONS:(dest/(section.replace('/','_')+'.ini')).write_text(run(['dconf','dump','/'+section+'/']))
 return dest
def list_backups():
 return sorted((p.name for p in BACKUPS.iterdir() if p.is_dir() and not p.is_symlink()),reverse=True) if BACKUPS.exists() else []
def restore(name):
 if name not in list_backups():raise ValueError('Unknown backup')
 p=BACKUPS/name
 data={}
 for section in SECTIONS:
  src=p/(section.replace('/','_')+'.ini')
  if src.is_symlink() or not src.is_file():raise ValueError('Invalid backup')
  data[section]=src.read_text()
 saved=backup()
 for section in SECTIONS:
  run(['dconf','reset','-f','/'+section+'/'])
  run(['dconf','load','/'+section+'/'],data[section])
 return saved
def safe(enable):
 CONFIG.mkdir(parents=True,exist_ok=True)
 marker=CONFIG/'safe-desktop'
 if enable:
  saved=backup();marker.touch(mode=0o600)
  run(['gsettings','set','org.gnome.shell','disable-user-extensions','true'])
  return 'Safe desktop requested. Log out and back in if needed. Backup: '+str(saved)
 marker.unlink(missing_ok=True)
 return run(['/usr/local/bin/frameos-desktop-activate','frame'])
def report():
 sections=[]
 for title,args in [('System',['uname','-srmo']),('Memory',['free','-h']),('Space',['df','-h','-x','tmpfs','-x','devtmpfs']),('Disks',['lsblk','-o','NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS']),('Packages',['dpkg','--audit']),('Failed services',['systemctl','--failed','--no-pager']),('GNOME errors',['journalctl','--user','-b','-p','warning','-n','80','--no-pager'])]:
  try:out=run(args)
  except Exception as e:out=str(e)
  sections.append(title+'\n'+(out or 'No entries'))
 return '\n\n'.join(sections)
def export_report(text):
 folder=pathlib.Path.home()/'FrameOS Reports';folder.mkdir(exist_ok=True)
 fd,p=tempfile.mkstemp(prefix='health-',suffix='.txt',dir=folder)
 with os.fdopen(fd,'w') as stream:stream.write(text)
 return p
