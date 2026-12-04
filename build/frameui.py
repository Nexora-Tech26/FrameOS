import gi
gi.require_version("Gtk","4.0")
from gi.repository import Gtk,Gdk,GLib
_provider=None
def setup(name,app_id):
 global _provider
 GLib.set_application_name(name)
 GLib.set_prgname(app_id)
 display=Gdk.Display.get_default()
 if display and _provider is None:
  _provider=Gtk.CssProvider()
  _provider.load_from_data(b"""
.frame-root {padding:16px;}
.frame-content {padding:12px;}
.frame-sidebar {padding:8px;min-width:145px;}
.frame-sidebar button {border-radius:10px;}
.frame-settings-sidebar {padding:12px;}
.frame-settings-sidebar row {border-radius:10px;padding:7px;}
.frame-settings-content {padding:10px;}
.frame-caption {font-weight:600;font-size:16px;}
.frame-root .suggested-action {border-radius:10px;}
""")
  Gtk.StyleContext.add_provider_for_display(display,_provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
def bubble(child,kind="frame-content"):
 box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=10);box.add_css_class(kind);box.append(child);return box
def shell(name,content):
 # Each tool has its own header. Avoid repeating a navigation sidebar inside it.
 root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.add_css_class("frame-root")
 body=bubble(content);body.set_hexpand(True);body.set_vexpand(True);root.set_vexpand(True);root.append(body);return root
