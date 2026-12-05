#!/usr/bin/python3
import json,pathlib,gi
gi.require_version("Gio","2.0")
from gi.repository import Gio,GLib
from adaptive_core import hardware,choose
p=pathlib.Path(GLib.get_user_config_dir())/"frameos/workspace.json"
frame=Gio.Settings.new("org.frameos.desktop")
ram,cpus=hardware()
proxy=None

def tick(*_):
    global proxy
    try:
        data=json.loads(p.read_text())
        battery_mode=bool(data.get('adaptive',False))
    except (OSError,ValueError,AttributeError):battery_mode=False
    battery=False
    try:
        if proxy is None:
            proxy=Gio.DBusProxy.new_for_bus_sync(Gio.BusType.SYSTEM,Gio.DBusProxyFlags.DO_NOT_AUTO_START,None,"org.freedesktop.UPower","/org/freedesktop/UPower","org.freedesktop.UPower",None)
        value=proxy.get_cached_property("OnBattery")
        battery=bool(value.unpack()) if value else False
    except GLib.Error:proxy=None
    selected=frame.get_string('ui-profile')
    effective=choose(selected,ram,cpus,battery)
    if battery_mode and battery:effective='efficiency'
    if frame.get_string('ui-effective-profile')!=effective:
        frame.set_string('ui-effective-profile',effective)
    return True
frame.connect('changed::ui-profile',tick)
tick()
GLib.timeout_add_seconds(30,tick)
GLib.MainLoop().run()
