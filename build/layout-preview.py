#!/usr/bin/python3
import gi,subprocess
gi.require_version("Gtk","4.0")
from gi.repository import Gtk,Gio,GLib
from frameui import setup
class App(Gtk.Application):
 def __init__(self):super().__init__(application_id="org.frameos.LayoutPreview")
 def do_activate(self):
  setup("Desktop Layout","org.frameos.LayoutPreview")
  w=Gtk.ApplicationWindow(application=self,title="Desktop Layout",default_width=520,default_height=380)
  box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12)
  for edge in ("top","bottom","start","end"):getattr(box,"set_margin_"+edge)(20)
  self.buttons=[]
  for key,label in [("frame","Frame — floating taskbar"),("classic","Classic — full-width taskbar"),("touch","Touch — larger controls"),("floating","Floating — restore GNOME dock")]:
   b=Gtk.Button(label=label);b.connect("clicked",self.apply,key);box.append(b);self.buttons.append(b)
  self.status=Gtk.Label(wrap=True);box.append(self.status);w.set_child(box);w.present()
 def apply(self,b,name):
  for button in self.buttons:button.set_sensitive(False)
  self.status.set_text("Checking GNOME Shell activation…")
  p=Gio.Subprocess.new(["/usr/local/bin/frameos-desktop-activate",name],Gio.SubprocessFlags.STDOUT_PIPE|Gio.SubprocessFlags.STDERR_MERGE)
  def done(proc,res):
   try:
    _,out,_=proc.communicate_utf8_finish(res);self.status.set_text(out.strip())
   except Exception as e:self.status.set_text(str(e))
   for button in self.buttons:button.set_sensitive(True)
  p.communicate_utf8_async(None,None,done)
App().run(None)
