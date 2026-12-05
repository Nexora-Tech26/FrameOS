"""Native input preferences, guarded by installed GSettings schemas."""
import threading
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,Gio,GLib
from input_core import inventory

def schema_settings(name):
    source=Gio.SettingsSchemaSource.get_default()
    schema=source.lookup(name,True) if source else None
    return (Gio.Settings.new(name),schema) if schema else (None,None)

def switch(group,settings,schema,key,label):
    if not schema or not schema.has_key(key):return
    if schema.get_key(key).get_value_type().dup_string()!='b':return
    row=Adw.ActionRow(title=label)
    widget=Gtk.Switch(valign=Gtk.Align.CENTER)
    settings.bind(key,widget,'active',Gio.SettingsBindFlags.DEFAULT)
    row.add_suffix(widget);group.add(row)

def speed(group,settings,schema):
    if not schema or not schema.has_key('speed'):return
    row=Adw.ActionRow(title='Pointer speed')
    widget=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,-1,1,0.1)
    widget.set_size_request(120,-1);widget.set_draw_value(True)
    settings.bind('speed',widget.get_adjustment(),'value',Gio.SettingsBindFlags.DEFAULT)
    row.add_suffix(widget);group.add(row)

def add_input_page(page,window):
    for title,kind,options in (
        ('Touchpad','touchpad',[('tap-to-click','Tap to click'),('natural-scroll','Natural scrolling'),('two-finger-scrolling-enabled','Two-finger scrolling'),('disable-while-typing','Disable while typing')]),
        ('Mouse','mouse',[('natural-scroll','Natural scrolling'),('left-handed','Left-handed buttons')])):
        group=Adw.PreferencesGroup(title=title);page.add(group)
        settings,schema=schema_settings('org.gnome.desktop.peripherals.'+kind)
        for key,label in options:switch(group,settings,schema,key,label)
        speed(group,settings,schema)
    group=Adw.PreferencesGroup(title='Keyboard');page.add(group)
    settings,schema=schema_settings('org.gnome.desktop.peripherals.keyboard')
    switch(group,settings,schema,'repeat','Repeat keys')
    group=Adw.PreferencesGroup(title='Gestures and touch',description='GNOME handles native Wayland gestures and touch events. Haptic feedback depends on hardware and driver support.');page.add(group)
    group.add(Adw.ActionRow(title='Three-finger gestures',subtitle='Use GNOME overview and workspace navigation where supported.'))
    group=Adw.PreferencesGroup(title='Detected input devices',description='Read-only udev inventory; device names and categories, not keystrokes or event contents.');page.add(group)
    row=Adw.ActionRow(title='Device inventory',subtitle='Select Refresh to scan.')
    button=Gtk.Button(label='Refresh',valign=Gtk.Align.CENTER);row.add_suffix(button);group.add(row)
    rows=[]
    def refresh(*_):
        button.set_sensitive(False)
        def work():
            result=inventory()
            def done():
                button.set_sensitive(True)
                if group.get_root() is None:return False
                for item in rows:group.remove(item)
                rows.clear()
                for name,kind in result:
                    item=Adw.ActionRow(title=name,subtitle=kind);group.add(item);rows.append(item)
                row.set_subtitle(str(len(result))+' input interfaces detected')
                return False
            GLib.idle_add(done)
        threading.Thread(target=work,daemon=True).start()
    button.connect('clicked',refresh)
