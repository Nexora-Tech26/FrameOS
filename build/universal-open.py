#!/usr/bin/python3
import os,sys,pathlib,subprocess,shutil
from compat_core import environment,diagnose,tail

def dialog(kind,title,message):
 return subprocess.run(['zenity','--'+kind,'--title='+title,'--text='+message,'--width=480']).returncode==0

def route(path):
 ext=pathlib.Path(path).suffix.lower()
 if ext in ('.exe','.msi'):return 'windows'
 if ext in ('.dmg','.iso'):return 'image'
 if ext=='.deb':return 'deb'
 if ext=='.appimage':return 'appimage'
 if ext in ('.flatpak','.flatpakref'):return 'flatpak'
 if ext=='.apk':return 'android'
 if ext=='.app':return 'mac'
 return 'unknown'

def is_macho(p):
 with p.open('rb') as stream:magic=stream.read(4)
 return magic.hex() in ('cffaedfe','cefaedfe','feedfacf','feedface','cafebabe','cafebabf','bebafeca','bfbafeca')

def launch(path):
 p=pathlib.Path(path).resolve()
 if not p.exists(): raise ValueError('File not found: '+str(p))
 ext=p.suffix.lower()
 kind=route(p)
 if kind=='windows':
  if os.getuid()==0: raise ValueError('Wine must not run as root.')
  if p.name.lower().startswith('rufus') and ext=='.exe':
   if dialog('question','Rufus compatibility','Rufus needs Windows USB and disk APIs. Wine is not a reliable way to write boot media. Open GNOME Disks instead?'):
    subprocess.Popen(['gnome-disks'])
   return
  if not shutil.which('wine'): raise ValueError('Wine is not installed.')
  if not dialog('question','Run with Wine','Windows application: '+p.name+'\nOnly run trusted software. Wine can access your files.'): return
  base=pathlib.Path(os.environ.get('XDG_DATA_HOME',str(pathlib.Path.home()/'.local/share')))/'frameos/wine'
  base.mkdir(parents=True,exist_ok=True,mode=0o700)
  prefix=base/'default'
  if prefix.is_symlink(): raise ValueError('Invalid Wine prefix.')
  args=['wine','msiexec','/i',str(p)] if ext=='.msi' else ['wine',str(p)]
  with (base/'default.log').open('wb') as log:
   rc=subprocess.run(args,cwd=p.parent,env=dict(environment(),WINEPREFIX=str(prefix)),stdout=log,stderr=subprocess.STDOUT).returncode
  if rc and dialog('question','Wine diagnostic','Exit code '+str(rc)+'\n'+'\n'.join(diagnose(tail()))+'\nOpen Compatibility Center?'):
   subprocess.Popen(['/usr/local/bin/frameos-compat-center'])
  elif rc: dialog('error','Wine error','Exit code '+str(rc)+'\nLog: '+str(base/'default.log'))
 elif kind=='image':
  subprocess.Popen(['/usr/local/bin/frameos-mount-image',str(p)])

 elif kind=='deb':
  subprocess.Popen(['gnome-software','--local-filename='+str(p)])
 elif kind=='flatpak':
  subprocess.Popen(['gnome-software','--local-filename='+str(p)])
 elif kind=='appimage':
  with p.open('rb') as src:header=src.read(11)
  if not (header.startswith(b'\x7fELF') and header[8:10]==b'AI' and header[10] in (1,2)):raise ValueError('Invalid AppImage header')
  if dialog('question','Run AppImage','Run trusted application '+p.name+'?'):
   p.chmod(p.stat().st_mode | 0o100)
   subprocess.Popen([str(p)],cwd=p.parent)
 elif kind=='android':
  subprocess.Popen(['/usr/local/bin/frameos-android-bridge',str(p)])
 elif kind=='mac' or (p.is_file() and is_macho(p)):
  subprocess.Popen(['/usr/local/bin/frameos-mac-bridge',str(p)])
 else:raise ValueError('Unsupported file format')

if __name__=='__main__':
 if len(sys.argv)==1: subprocess.Popen(['/usr/local/bin/frameos-windows-bridge'])
 for arg in sys.argv[1:]:
  try: launch(arg)
  except subprocess.CalledProcessError: pass
  except Exception as e: dialog('error','FrameOS App Compatibility',str(e))
