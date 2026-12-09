#!/usr/bin/python3
import gi,subprocess,shutil,os,threading
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from frameui import setup, window_content
from compat_core import PROFILES,load,save,report,tail,diagnose,inspect_windows_file,windows_runtime_report
class Center(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.CompatibilityCenter')
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Compatibility Center','org.frameos.CompatibilityCenter')
  w=Adw.ApplicationWindow(application=self,title='Compatibility Center',default_width=850,default_height=640)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar())
  page=Adw.PreferencesPage();page.set_vexpand(True);root.append(page)
  g=Adw.PreferencesGroup(title='Windows compatibility',description='Profiles apply to future launches from Files. They do not guarantee compatibility.');page.add(g)
  row=Adw.ComboRow(title='Launch profile',model=Gtk.StringList.new(list(PROFILES)))
  selected=load().get('profile','Standard');row.set_selected(list(PROFILES).index(selected) if selected in PROFILES else 0)
  row.connect('notify::selected',lambda r,_:save(list(PROFILES)[r.get_selected()]));g.add(row)
  for label,cmd in [('Application Manager',['frameos-app-manager']),('Windows Bridge',['frameos-windows-bridge']),('Mac Bridge',['frameos-mac-bridge']),('Android Bridge',['frameos-android-bridge'])]:
   b=Gtk.Button(label=label);b.connect('clicked',lambda _,c=cmd:self.launch(c));g.add(b)
  g=Adw.PreferencesGroup(title='Runtime diagnostics');page.add(g)
  self.status=Gtk.Label(xalign=0,wrap=True,selectable=True);g.add(self.status)
  b=Gtk.Button(label='Refresh diagnostic report');b.connect('clicked',self.refresh);g.add(b)
  b=Gtk.Button(label='Copy diagnostic report');b.connect('clicked',lambda *_:w.get_clipboard().set(self.status.get_text()));g.add(b)
  b=Gtk.Button(label='Open Wine log');b.connect('clicked',lambda *_:self.launch(['xdg-open',str(__import__('compat_core').DATA/'wine/default.log')]));g.add(b)
  g=Adw.PreferencesGroup(title='Windows file inspection',description='Read executable headers without launching the file.');page.add(g)
  self.inspection=Gtk.Label(xalign=0,wrap=True,selectable=True);g.add(self.inspection)
  b=Gtk.Button(label='Inspect EXE or MSI');b.connect('clicked',lambda *_:self.choose(w));g.add(b)
  self.refresh();window_content(w,root);w.present()
 def choose(self,w):
  dialog=Gtk.FileChooserNative(title='Inspect Windows file',transient_for=w,action=Gtk.FileChooserAction.OPEN,accept_label='Inspect',cancel_label='Cancel')
  def response(d,result):
   try:
    if result==Gtk.ResponseType.ACCEPT:
     path=d.get_file().get_path()
     if not path:raise ValueError('Select a local file')
     self.inspection.set_text(inspect_windows_file(path))
   except (OSError,ValueError) as e:self.inspection.set_text(str(e))
   finally:d.destroy()
  dialog.connect('response',response);dialog.show()
 def refresh(self,*a):
  log=tail();self.status.set_text(windows_runtime_report()+'\n\n'+report()+'\n\nLast Wine log: '+('available' if log else 'not available')+'\n'+'\n'.join(diagnose(log)))
 def launch(self,args):
  try:subprocess.Popen(args)
  except OSError as e:self.status.set_text(str(e))
Center().run(None)
