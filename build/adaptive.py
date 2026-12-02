#!/usr/bin/python3
import json,pathlib,gi
gi.require_version("Gio","2.0")
from gi.repository import Gio,GLib
p=pathlib.Path(GLib.get_user_config_dir())/"frameos/workspace.json"
s=Gio.Settings.new("org.gnome.desktop.interface")
saved=None;proxy=None
def tick():
 global saved,proxy
 try:enabled=json.loads(p.read_text()).get("adaptive",False)
 except (OSError,ValueError,AttributeError):enabled=False
 battery=False
 if enabled:
  try:
   if proxy is None:proxy=Gio.DBusProxy.new_for_bus_sync(Gio.BusType.SYSTEM,Gio.DBusProxyFlags.DO_NOT_AUTO_START,None,"org.freedesktop.UPower","/org/freedesktop/UPower","org.freedesktop.UPower",None)
   value=proxy.get_cached_property("OnBattery");battery=bool(value.unpack()) if value else False
  except GLib.Error:proxy=None
 if enabled and battery:
  if saved is None:saved=s.get_boolean("enable-animations")
  if s.get_boolean("enable-animations"):s.set_boolean("enable-animations",False)
 elif saved is not None:
  s.set_boolean("enable-animations",saved);saved=None
 return True
tick();GLib.timeout_add_seconds(30,tick);GLib.MainLoop().run()
