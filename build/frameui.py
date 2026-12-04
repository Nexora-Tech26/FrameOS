import gi
gi.require_version("Gtk","4.0")
from gi.repository import Gtk,Gdk,GLib
def setup(name,app_id):
 GLib.set_application_name(name)
 GLib.set_prgname(app_id)
 display=Gdk.Display.get_default()
 if display:
  provider=Gtk.CssProvider()
  provider.load_from_data(b"""
.frame-root {padding:12px;}\n.frame-sidebar {padding:14px;}\n.frame-content {padding:18px;}\n.frame-settings-sidebar {padding:12px;}\n.frame-settings-sidebar row {border-radius:12px;padding:8px;}\n.frame-settings-sidebar row:selected {background-color:alpha(@accent_color,0.18);}\n.frame-settings-content {padding:12px;}
.frame-root button {border-radius:14px;}
.frame-root entry {border-radius:14px;}
.frame-sidebar,.frame-content {background-color:alpha(currentColor,0.045);border-radius:24px;padding:18px;box-shadow:0 2px 6px alpha(black,0.08);}
.frame-sidebar button,.frame-content button {border-radius:14px;}
.frame-sidebar {min-width:145px;}
 .frame-caption {font-weight:bold;font-size:17px;}\n.frame-root .suggested-action {border-radius:14px;}
""")
  Gtk.StyleContext.add_provider_for_display(display,provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
def bubble(child,kind="frame-content"):
 box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=10);box.add_css_class(kind);box.append(child);return box
def shell(name,content):
 root=Gtk.Box(spacing=10);root.add_css_class("frame-root")
 sidebar=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12)
 title=Gtk.Label(label=name,xalign=0);title.add_css_class("frame-caption");sidebar.append(title)
 icon=Gtk.Image.new_from_icon_name("preferences-system-symbolic");icon.set_pixel_size(36);sidebar.append(icon)
 sidebar.append(Gtk.Label(label="FrameOS",xalign=0))
 for label,cmd in [("Settings","frameos-settings"),("Workspace","frameos-workspace"),("Disk Images","frameos-image-manager")]:
  if label==name:continue
  from gi.repository import Gio
  b=Gtk.Button(label=label);b.connect("clicked",lambda _b,c=cmd:Gio.Subprocess.new(["/usr/local/bin/"+c],Gio.SubprocessFlags.NONE));sidebar.append(b)
 root.append(bubble(sidebar,"frame-sidebar"))
 body=bubble(content);body.set_hexpand(True);body.set_vexpand(True);root.set_vexpand(True);root.append(body);return root
