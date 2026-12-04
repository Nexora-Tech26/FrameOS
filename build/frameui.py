import gi
gi.require_version("Gtk","4.0")
from gi.repository import Gtk,Gdk,GLib
from pathlib import Path
_provider=None
def setup(name,app_id):
 global _provider
 GLib.set_application_name(name)
 GLib.set_prgname(app_id)
 display=Gdk.Display.get_default()
 if display and _provider is None:
  _provider=Gtk.CssProvider()
  path=Path('/usr/share/frameos/frame-app.css')
  if not path.is_file():path=Path(__file__).with_name('frame-app.css')
  if path.is_file():_provider.load_from_path(str(path))
  Gtk.StyleContext.add_provider_for_display(display,_provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
def bubble(child,kind="frame-content"):
 box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=10);box.add_css_class(kind);box.append(child);return box
def shell(name,content):
 # Each tool has its own header. Avoid repeating a navigation sidebar inside it.
 root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.add_css_class("frame-root")
 body=bubble(content);body.set_hexpand(True);body.set_vexpand(True);root.set_vexpand(True);root.append(body);return root

def window_content(window,root):
 # Keep the native Adw.HeaderBar (drag, double-click, accessibility, window actions).
 # Its native Gtk.WindowControls receive capsule styling; no custom WM emulation.
 outer=Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
 outer.add_css_class('frame-window')
 root.add_css_class('frame-window-content')
 root.set_hexpand(True);root.set_vexpand(True)
 outer.append(root)
 window.set_content(outer)
 return outer

def split_content(window,root):
 root.set_hexpand(True);root.set_vexpand(True);window.set_content(root);return root
