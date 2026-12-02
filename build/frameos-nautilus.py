import gi,os,pathlib,subprocess
gi.require_version('Nautilus','4.0')
from gi.repository import GObject,Nautilus,Gio
def action_for(path):
 ext=pathlib.Path(path).suffix.lower()
 if ext in ('.exe','.msi'):return 'Run with Wine'
 if ext in ('.iso','.dmg'):return 'Mount disk image'
 if ext=='.app':return 'Open macOS application'
 if ext in ('.deb','.flatpak','.flatpakref','.appimage','.apk'):return 'Open with FrameOS'
 return None
class FrameFiles(GObject.GObject,Nautilus.MenuProvider):
 def _item(self,ident,label,command):
  item=Nautilus.MenuItem(name='FrameOS::'+ident,label=label,tip=label)
  item.connect('activate',lambda *_:subprocess.Popen(command))
  return item
 def get_file_items(self,files):
  if len(files)!=1:return []
  path=files[0].get_location().get_path()
  if not path:return []
  label=action_for(path)
  if not label:return []
  items=[self._item('open',label,['/usr/local/bin/frameos-universal-open',path])]
  if pathlib.Path(path).suffix.lower() in ('.exe','.msi'):
   items.append(self._item('compat','Compatibility Center',['/usr/local/bin/frameos-compat-center']))
   items.append(self._item('apps','Application Manager',['/usr/local/bin/frameos-app-manager']))
  if pathlib.Path(path).suffix.lower() in ('.iso','.dmg'):
   items.append(self._item('images','Manage disk images',['/usr/local/bin/frameos-image-manager']))
  return items
 def get_background_items(self,folder):
  return [self._item('images-bg','Manage disk images',['/usr/local/bin/frameos-image-manager'])]
