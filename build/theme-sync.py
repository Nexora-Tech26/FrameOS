#!/usr/bin/python3
import pathlib,shutil,gi
from gi.repository import Gio,GLib
s=Gio.Settings.new("org.gnome.desktop.interface")
theme=s.get_string("gtk-theme")
if theme not in ("Frame-GTK-Dark","Frame-GTK-Light"): raise SystemExit(0)
src=pathlib.Path("/usr/share/themes")/theme/"gtk-4.0"
dst=pathlib.Path(GLib.get_user_config_dir())/"gtk-4.0"
if not (src/"gtk.css").exists(): raise SystemExit(1)
dst.mkdir(parents=True,exist_ok=True)
marker=dst/".frameos-managed"
if not marker.exists() and (dst/"gtk.css").exists():
    backup=dst/"gtk.css.frameos-backup"
    if not backup.exists(): shutil.copy2(dst/"gtk.css",backup)
shutil.copytree(src,dst,dirs_exist_ok=True)
marker.touch()
