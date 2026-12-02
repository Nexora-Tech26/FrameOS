#!/usr/bin/python3
import time,sys,subprocess,os,pathlib
from gi.repository import Gio,GLib
UUID='frame-taskbar@frameos'
DOCK='dash-to-dock@micxgx.gmail.com'
BARS={'ubuntu-dock@ubuntu.com','openbar@neuromorph','openbar@ddevel','kiwimenu@kemma','dash-to-panel@jderose9.github.com','arcmenu@arcmenu.com'}
def state(uuid):
 try:
  p=Gio.DBusProxy.new_for_bus_sync(Gio.BusType.SESSION,Gio.DBusProxyFlags.NONE,None,'org.gnome.Shell.Extensions','/org/gnome/Shell/Extensions','org.gnome.Shell.Extensions',None)
  d=p.call_sync('GetExtensionInfo',GLib.Variant('(s)',(uuid,)),Gio.DBusCallFlags.NONE,2000,None).unpack()[0]
  return int(d.get('state',0)),str(d.get('error',''))
 except Exception as e:return 0,str(e)
def apply(ids):
 s=Gio.Settings.new('org.gnome.shell')
 s.set_boolean('disable-user-extensions',False)
 if 'disabled-extensions' in s.list_keys():s.set_strv('disabled-extensions',list(set(s.get_strv('disabled-extensions'))-set(ids)|((BARS|{DOCK,UUID})-set(ids))))
 if not s.set_strv('enabled-extensions',list(dict.fromkeys(ids))):raise RuntimeError('settings rejected')
 Gio.Settings.sync()
def select(name):
 s=Gio.Settings.new('org.gnome.shell');layout=Gio.Settings.new('org.frameos.desktop')
 old=s.get_strv('enabled-extensions');base=[x for x in old if x not in BARS|{UUID,DOCK}]
 if name=='touch':name='frame'
 if name not in ('frame','classic','floating'):return False,'Unknown desktop layout'
 # Keep the same extension loaded; change only its internal layout.
 if not layout.set_string('layout',name):return False,'Layout setting rejected'
 Gio.Settings.sync()
 if UUID in old and not any(x in BARS|{DOCK} for x in old) and state(UUID)[0]==1:return True,'Desktop layout applied'
 apply(base+[UUID])
 error=''
 for _ in range(40):
  status,error=state(UUID)
  if status==1:
   apply(base+[UUID])
   time.sleep(1)
   if state(UUID)[0]==1:return True,'Frame taskbar active'
   break
  time.sleep(0.5)
 apply(base+[DOCK])
 return False,'Frame taskbar failed; recovery available through Desktop Layout. '+error
if __name__=='__main__':
 if 'frameos.safe' in open('/proc/cmdline').read().split():sys.exit(0)
 marker=pathlib.Path(os.environ.get('XDG_CONFIG_HOME',str(pathlib.Path.home()/'.config')))/'frameos/safe-desktop'
 if marker.exists() and len(sys.argv)==1:
  Gio.Settings.new('org.gnome.shell').set_boolean('disable-user-extensions',True)
  Gio.Settings.sync();sys.exit(0)
 name=sys.argv[1] if len(sys.argv)>1 else Gio.Settings.new('org.frameos.desktop').get_string('layout')
 ok,msg=select(name);print(msg,flush=True)
 subprocess.run(['logger','-t','frame-desktop',('FRAME_SMOKE_PASS' if ok else 'FRAME_SMOKE_FALLBACK')+' '+msg],check=False)
 sys.exit(0 if ok else 1)
