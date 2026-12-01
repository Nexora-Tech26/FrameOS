#!/usr/bin/env python3
import gi,pathlib
gi.require_version("Gtk","4.0")
from gi.repository import Gtk,Gio,GLib
from frameui import setup
PANEL="dash-to-panel@jderose9.github.com"
MENU="arcmenu@arcmenu.com"
DOCK="dash-to-dock@micxgx.gmail.com"
BARS=("openbar@neuromorph","openbar@ddevel")
EXT=pathlib.Path("/usr/share/gnome-shell/extensions")
CONFLICTS={PANEL,MENU,DOCK,*BARS,"kiwimenu@kemma","frame-taskbar@frameos"}
def extsettings(uuid,schema):
 source=Gio.SettingsSchemaSource.new_from_directory(str(EXT/uuid/"schemas"),Gio.SettingsSchemaSource.get_default(),False)
 s=source.lookup(schema,False)
 return Gio.Settings.new_full(s,None,None)
class App(Gtk.Application):
 def __init__(self):super().__init__(application_id="org.frameos.LayoutPreview")
 def do_activate(self):
  setup("Desktop Layout","org.frameos.LayoutPreview")
  self.shell=Gio.Settings.new("org.gnome.shell")
  self.layout=Gio.Settings.new("org.frameos.desktop")
  w=Gtk.ApplicationWindow(application=self,title="Desktop Layout",default_width=520,default_height=420)
  box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12)
  for edge in ("top","bottom","start","end"):getattr(box,"set_margin_"+edge)(20)
  for name,label in [("classic","Classic — taskbar and Start"),("frame","Frame — taskbar and Start (compact)"),("floating","Floating — topbar and dock"),("touch","Touch — large fixed dock")]:
   b=Gtk.Button(label=label);b.connect("clicked",self.apply,name);box.append(b)
  self.status=Gtk.Label(wrap=True);box.append(self.status)
  b=Gtk.Button(label="Recover dock");b.connect("clicked",self.apply,"floating");box.append(b)
  w.set_child(box);w.present()
 def apply(self,b,name):
  try:
   ids=[x for x in self.shell.get_strv("enabled-extensions") if x not in CONFLICTS]
   if name in ("classic","frame"):
    desired=[PANEL,MENU]
    s=extsettings(PANEL,"org.gnome.shell.extensions.dash-to-panel")
    if "panel-size" in s.list_keys():s.set_int("panel-size",48 if name=="frame" else 52)
   else:
    desired=[DOCK,MENU]
    if name=="floating":desired += [x for x in BARS if (EXT/x).is_dir()][:1]
    s=extsettings(DOCK,"org.gnome.shell.extensions.dash-to-dock")
    for k,v in {"extend-height":name=="touch","dock-fixed":True,"autohide":False,"intellihide":False,"show-apps-at-top":False}.items():
     if k in s.list_keys():s.set_boolean(k,v)
    if "dash-max-icon-size" in s.list_keys():s.set_int("dash-max-icon-size",56 if name=="touch" else 40)
   for x in desired:
    if not (EXT/x/"metadata.json").is_file():raise RuntimeError("Missing "+x)
   self.shell.set_boolean("disable-user-extensions",False)
   if "disabled-extensions" in self.shell.list_keys():self.shell.set_strv("disabled-extensions",[x for x in self.shell.get_strv("disabled-extensions") if x not in desired])
   self.shell.set_strv("enabled-extensions",ids+desired)
   self.layout.set_string("layout",name);Gio.Settings.sync()
   self.status.set_text("Selected "+name+". Log out and back in if necessary.")
  except Exception as e:self.status.set_text(str(e))
App().run(None)
