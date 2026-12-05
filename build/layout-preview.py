#!/usr/bin/python3
import gi,subprocess
gi.require_version("Gtk","4.0")
gi.require_version("Adw","1")
from gi.repository import Gtk,Adw,Gio,GLib
from frameui import setup,window_content
class App(Adw.Application):
 def __init__(self):super().__init__(application_id="org.frameos.LayoutPreview")
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup("Desktop Layout","org.frameos.LayoutPreview")
  w=Adw.ApplicationWindow(application=self,title="Desktop Layout",default_width=520,default_height=380)
  box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12)
  for edge in ("top","bottom","start","end"):getattr(box,"set_margin_"+edge)(20)
  self.buttons=[]
  for key,label in [("frame","FrameOS — floating taskbar"),("floating","Dock — macOS-like"),("classic","Classic — full-width taskbar")]:
   b=Gtk.Button(label=label);b.connect("clicked",self.apply,key);box.append(b);self.buttons.append(b)
  self.status=Gtk.Label(wrap=True);box.append(self.status);root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar(title_widget=Gtk.Label(label="Desktop Layout")));root.append(box);window_content(w,root);w.present()
 def apply(self,b,name):
  for button in self.buttons:button.set_sensitive(False)
  self.status.set_text("Checking GNOME Shell activation…")
  try:p=Gio.Subprocess.new(["/usr/local/bin/frameos-desktop-activate",name],Gio.SubprocessFlags.STDOUT_PIPE|Gio.SubprocessFlags.STDERR_MERGE)
  except GLib.Error as e:
   self.status.set_text(str(e))
   for button in self.buttons:button.set_sensitive(True)
   return
  def done(proc,res):
   try:
    _,out,_=proc.communicate_utf8_finish(res);self.status.set_text(out.strip())
   except Exception as e:self.status.set_text(str(e))
   for button in self.buttons:button.set_sensitive(True)
  p.communicate_utf8_async(None,None,done)
App().run(None)
