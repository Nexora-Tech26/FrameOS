#!/usr/bin/python3
import os,sys,pathlib,subprocess,shutil

def dialog(kind,title,message):
 return subprocess.run(['zenity','--'+kind,'--title='+title,'--text='+message,'--width=480']).returncode==0

def launch(path):
 p=pathlib.Path(path).resolve()
 if not p.exists(): raise ValueError('File not found: '+str(p))
 ext=p.suffix.lower()
 if ext in ('.exe','.msi'):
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
  with (base/'default.log').open('ab') as log:
   rc=subprocess.run(args,cwd=p.parent,env=dict(os.environ,WINEPREFIX=str(prefix)),stdout=log,stderr=subprocess.STDOUT).returncode
  if rc: dialog('error','Wine error','Exit code '+str(rc)+'\nLog: '+str(base/'default.log'))
 elif ext=='.dmg':
  if not dialog('question','Apple disk image','Open the DMG in Archive Manager? Extracting a macOS application does not make it compatible with Linux.'): return
  if shutil.which('file-roller'):
   subprocess.Popen(['file-roller',str(p)])
  else:
   tool=shutil.which('7zz') or shutil.which('7z')
   if not tool: raise ValueError('No supported archive reader installed.')
   dest=subprocess.check_output(['zenity','--file-selection','--directory','--title=Choose extraction directory'],text=True).strip()
   import tempfile
   out=tempfile.mkdtemp(prefix='FrameOS-DMG-',dir=dest)
   rc=subprocess.run([tool,'x','-aos','-o'+out,'--',str(p)]).returncode
   if rc: raise ValueError('DMG extraction failed. Some APFS or encrypted images are unsupported.')
   subprocess.Popen(['nautilus',out])
 else:
  subprocess.Popen(['/usr/local/bin/frameos-mac-bridge',str(p)])

if __name__=='__main__':
 if len(sys.argv)==1: subprocess.Popen(['/usr/local/bin/frameos-windows-bridge'])
 for arg in sys.argv[1:]:
  try: launch(arg)
  except subprocess.CalledProcessError: pass
  except Exception as e: dialog('error','FrameOS App Compatibility',str(e))
