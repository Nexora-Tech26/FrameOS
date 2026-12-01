#!/usr/bin/env python3
import gi, json, pathlib
gi.require_version("Gtk","4.0")
from gi.repository import Gtk,Gio,GLib
from frameui import setup, bubble, shell
UUID="frame-taskbar@frameos"
DOCK="dash-to-dock@micxgx.gmail.com"
BARS=("openbar@neuromorph","openbar@ddevel")
KIWI="kiwimenu@kemma"
CONFLICTS=(DOCK,*BARS,KIWI)
EXT=pathlib.Path("/usr/share/gnome-shell/extensions")
BACKUP=pathlib.Path.home()/".config/frameos/layout-backup.json"
LAYOUTS=[("frame","Frame","Floating taskbar, Start on the left, live activities."),("classic","Classic","Full-width bottom taskbar, left-aligned applications."),("floating","Floating","GNOME top panel and a separate floating dock."),("touch","Touch","Full-width fixed taskbar with larger, centered app controls.")]
class App(Gtk.Application):
 def __init__(self): super().__init__(application_id="org.frameos.LayoutPreview")
 def do_activate(self):
  setup('Desktop Layout','org.frameos.LayoutPreview')
  self.shell=Gio.Settings.new("org.gnome.shell")
  self.layout=Gio.Settings.new("org.frameos.desktop")
  w=Gtk.ApplicationWindow(application=self,title="Desktop Layout",default_width=640,default_height=520)
  header=Gtk.HeaderBar();w.set_titlebar(header)
  box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=16)
  for edge in ("top","bottom","start","end"): getattr(box,"set_margin_"+edge)(24)
  title=Gtk.Label(label="Choose your desktop");title.add_css_class("title-1");box.append(title)
  grid=Gtk.Grid(column_homogeneous=True,row_homogeneous=True,column_spacing=12,row_spacing=12);box.append(grid)
  self.buttons={}
  for i,(key,name,desc) in enumerate(LAYOUTS):
   card=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8)
   icon=Gtk.Image.new_from_icon_name("view-grid-symbolic" if key=="touch" else "video-display-symbolic");icon.set_pixel_size(40);card.append(icon)
   label=Gtk.Label(label=name);label.add_css_class("title-2");card.append(label)
   detail=Gtk.Label(label=desc,wrap=True,justify=Gtk.Justification.CENTER);detail.set_max_width_chars(28);card.append(detail)
   b=Gtk.Button(child=card);b.set_size_request(200,145);b.connect("clicked",self.apply,key);grid.attach(b,i%2,i//2,1,1);self.buttons[key]=b
  self.status=Gtk.Label(wrap=True);box.append(self.status)
  self.update()
  reset=Gtk.Button(label="Restore native GNOME (disable Frame desktop extensions)");reset.connect("clicked",self.recover);box.append(reset)
  w.set_child(shell('Desktop Layout',box));w.present()
 def update(self):
  current=self.layout.get_string("layout")
  active=self.shell.get_strv("enabled-extensions")
  for key,b in self.buttons.items():
   if key==current and (key=="floating" and DOCK in active or key!="floating" and UUID in active): b.add_css_class("suggested-action")
   else: b.remove_css_class("suggested-action")
 def apply(self,b,key):
  try:
   ids=self.shell.get_strv("enabled-extensions")
   if key!="floating":
    if UUID not in ids:
     BACKUP.parent.mkdir(parents=True,exist_ok=True)
     BACKUP.write_text(json.dumps([x for x in ids if x in CONFLICTS]))
    self.layout.set_string("layout",key)
    ids=[x for x in ids if x not in CONFLICTS and x!=UUID]+[UUID]
   else:
    ids=[x for x in ids if x!=UUID and x not in CONFLICTS]
    try: prior=json.loads(BACKUP.read_text())
    except (OSError,ValueError): prior=[]
    candidates=[x for x in prior if x in CONFLICTS and (EXT/x).is_dir()]
    if DOCK not in candidates and (EXT/DOCK).is_dir(): candidates.append(DOCK)
    if not any(x in BARS for x in candidates):
     for x in BARS:
      if (EXT/x).is_dir(): candidates.append(x);break
    if KIWI not in candidates and (EXT/KIWI).is_dir(): candidates.append(KIWI)
    ids+=list(dict.fromkeys(candidates))
    self.layout.set_string("layout",key)
   self.shell.set_boolean("disable-user-extensions",False)
   disabled=self.shell.get_strv('disabled-extensions')
   self.shell.set_strv('disabled-extensions',[x for x in disabled if x not in ids])
   if not self.shell.set_strv("enabled-extensions",ids): raise RuntimeError("GNOME settings rejected the change")
   Gio.Settings.sync();self.update()
   self.status.set_text(key.title()+" requested; checking GNOME Shell…")
   GLib.timeout_add(1800,self.verify,key)

  except Exception as exc: self.status.set_text(str(exc))
 def verify(self,key):
  if key=="floating": self.status.set_text("Floating selected. Check dock and top panel.");return False
  try:
   proxy=Gio.DBusProxy.new_for_bus_sync(Gio.BusType.SESSION,Gio.DBusProxyFlags.NONE,None,"org.gnome.Shell.Extensions","/org/gnome/Shell/Extensions","org.gnome.Shell.Extensions",None)
   result=proxy.call_sync("GetExtensionInfo",GLib.Variant("(s)",(UUID,)),Gio.DBusCallFlags.NONE,2000,None).unpack()[0]
   state=result.get("state",0)
   if hasattr(state,"unpack"):state=state.unpack()
   if state==1:self.status.set_text(key.title()+" active in GNOME Shell.")
   else:self.status.set_text("Taskbar not active: "+str(result.get("error",""))+" (state "+str(state)+"). Use Restore native GNOME if needed.")
  except Exception as e:self.status.set_text("Could not verify extension: "+str(e))
  return False
 def recover(self,b):
  self.shell.set_strv("enabled-extensions",[x for x in self.shell.get_strv("enabled-extensions") if x not in (*CONFLICTS,UUID)])
  self.layout.set_string("layout","floating");Gio.Settings.sync();self.update();self.status.set_text("Native GNOME restored. Log out and back in if needed.")
App().run(None)
