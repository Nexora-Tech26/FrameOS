#!/usr/bin/env python3
import gi
gi.require_version("Gtk","4.0")
from gi.repository import Gtk,Gio
UUID="frame-taskbar@frameos"
CONFLICTS=("dash-to-dock@micxgx.gmail.com","openbar@neuromorph","openbar@ddevel","kiwimenu@kemma")
class App(Gtk.Application):
 def __init__(self): super().__init__(application_id="org.frameos.LayoutPreview")
 def do_activate(self):
  self.settings=Gio.Settings.new("org.gnome.shell")
  w=Gtk.ApplicationWindow(application=self,title="Desktop Layout",default_width=450,default_height=250)
  box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=15)
  for edge in ("top","bottom","start","end"): getattr(box,"set_margin_"+edge)(24)
  box.append(Gtk.Label(label="Choose your desktop layout"))
  self.status=Gtk.Label(wrap=True);box.append(self.status)
  for title,mode in [("Frame Taskbar — preview",True),("Restore Floating GNOME layout",False)]:
   b=Gtk.Button(label=title);b.connect("clicked",self.apply,mode);box.append(b)
  w.set_child(box);w.present()
 def apply(self,b,frame):
  import pathlib,json
  p=pathlib.Path.home()/".config/frameos/layout-backup.json"
  ids=self.settings.get_strv("enabled-extensions")
  if frame:
   if UUID not in ids:
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps([x for x in ids if x in CONFLICTS]))
   ids=[x for x in ids if x not in CONFLICTS and x!=UUID]+[UUID]
  else:
   ids=[x for x in ids if x!=UUID]
   try: restore=json.loads(p.read_text())
   except (OSError,ValueError): restore=[x for x in CONFLICTS if pathlib.Path("/usr/share/gnome-shell/extensions",x).is_dir() and x!="openbar@neuromorph"]
   ids+= [x for x in restore if x in CONFLICTS and x not in ids]
  self.settings.set_strv("enabled-extensions",ids)
  self.status.set_text("Layout requested. Log out and back in if needed.")
App().run(None)
