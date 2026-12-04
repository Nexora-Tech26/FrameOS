import gi
gi.require_version("Gtk","4.0")
from gi.repository import Gtk,Gdk,GLib
from gi.repository import Gio
from pathlib import Path
_provider=None
_palette_provider=None
_style_manager=None

def apply_palette(*_):
 if _palette_provider is None or _style_manager is None:return
 if _style_manager.get_high_contrast():
  _palette_provider.load_from_data(b'');return
 dark=_style_manager.get_dark()
 colors={'window_bg_color':'#1c1d22' if dark else '#f0f1f5','window_fg_color':'#f5f5f7' if dark else '#17171b','view_bg_color':'#1c1d22' if dark else '#ffffff','view_fg_color':'#f5f5f7' if dark else '#17171b','card_bg_color':'#303139' if dark else '#ffffff','card_fg_color':'#f5f5f7' if dark else '#17171b','accent_bg_color':'#629bff' if dark else '#1764e8','accent_fg_color':'#101722' if dark else '#ffffff','accent_color':'#9bbdff' if dark else '#1764e8','sidebar_bg_color':'#25272e' if dark else '#e8ebf2','sidebar_fg_color':'#f1f2f6' if dark else '#17191f'}
 _palette_provider.load_from_data(('\\n'.join('@define-color '+k+' '+v+';' for k,v in colors.items())).replace('\\n','\n').encode())
def setup(name,app_id):
 global _provider,_palette_provider,_style_manager
 GLib.set_application_name(name)
 GLib.set_prgname(app_id)
 display=Gdk.Display.get_default()
 if display and _provider is None:
  _provider=Gtk.CssProvider()
  path=Path('/usr/share/frameos/frame-app.css')
  if not path.is_file():path=Path(__file__).with_name('frame-app.css')
  if path.is_file():_provider.load_from_path(str(path))
  Gtk.StyleContext.add_provider_for_display(display,_provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
  try:
   gi.require_version('Adw','1')
   from gi.repository import Adw
   _style_manager=Adw.StyleManager.get_default()
   _palette_provider=Gtk.CssProvider()
   Gtk.StyleContext.add_provider_for_display(display,_palette_provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION+1)
   _style_manager.connect('notify::dark',apply_palette)
   _style_manager.connect('notify::high-contrast',apply_palette)
   apply_palette()
  except Exception as exc:print('FrameUI palette fallback:',exc)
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
