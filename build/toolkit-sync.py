#!/usr/bin/python3
"""Follow GNOME scheme only for installed FrameUI GTK3 themes."""
import sys
import gi
gi.require_version('Gio','2.0')
from gi.repository import Gio,GLib
from toolkit_core import paired_theme
if '--report' in sys.argv:
    from toolkit_core import report
    print(report())
    raise SystemExit(0)
s=Gio.Settings.new('org.gnome.desktop.interface')
def sync(*_):
    current=s.get_string('gtk-theme')
    chosen=paired_theme(current,s.get_string('color-scheme')=='prefer-dark')
    if chosen!=current and s.is_writable('gtk-theme'):
        s.set_string('gtk-theme',chosen)
s.connect('changed::color-scheme',sync)
s.connect('changed::gtk-theme',sync)
sync()
GLib.MainLoop().run()
