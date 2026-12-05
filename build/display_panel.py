"""FrameOS display controls use native Mutter/GNOME settings."""
import os
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,Gdk,Gio,GLib
from display_core import merge_feature,scale_label

def add_display_page(page,interface):
    group=Adw.PreferencesGroup(title='Display scaling',description='GNOME manages the resolution, orientation and per-monitor scale. Available scales depend on the display and graphics driver.')
    page.add(group)
    row=Adw.ActionRow(title='Session',subtitle=os.environ.get('XDG_SESSION_TYPE','unknown'));group.add(row)
    source=Gio.SettingsSchemaSource.get_default()
    schema=source.lookup('org.gnome.mutter',True) if source else None
    if schema and schema.has_key('experimental-features'):
        key=schema.get_key('experimental-features')
        kind,values=key.get_range().unpack()
        feature='scale-monitor-framebuffer'
        if kind=='flags' and feature in values:
            settings=Gio.Settings.new('org.gnome.mutter')
            row=Adw.ActionRow(title='Fractional scaling',subtitle='Enable additional scales in GNOME Displays. Some XWayland applications may appear less sharp.')
            toggle=Gtk.Switch(valign=Gtk.Align.CENTER,active=feature in settings.get_strv('experimental-features'))
            toggle.set_sensitive(settings.is_writable('experimental-features'))
            def changed(widget,*_):
                old=settings.get_strv('experimental-features')
                new=merge_feature(old,feature,widget.get_active(),values)
                if old!=new and not settings.set_strv('experimental-features',new):
                    widget.set_active(feature in old)
            toggle.connect('notify::active',changed)
            row.add_suffix(toggle);group.add(row)
        else:
            group.add(Adw.ActionRow(title='Fractional scaling',subtitle='Use GNOME Displays; this compositor does not expose the optional FrameOS toggle.'))
    fonts=Adw.PreferencesGroup(title='Text and readability');page.add(fonts)
    row=Adw.ActionRow(title='Text size',subtitle='Independent of monitor resolution.')
    scale=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,0.8,1.5,0.05)
    scale.set_size_request(120,-1);scale.set_draw_value(True);scale.set_digits(2)
    scale.set_value(interface.get_double('text-scaling-factor'))
    scale.connect('value-changed',lambda widget:interface.set_double('text-scaling-factor',widget.get_value()))
    row.add_suffix(scale);fonts.add(row)
    row=Adw.ActionRow(title='Restore default text size')
    reset=Gtk.Button(label='Reset',valign=Gtk.Align.CENTER)
    reset.connect('clicked',lambda *_:(interface.reset('text-scaling-factor'),scale.set_value(interface.get_double('text-scaling-factor'))))
    row.add_suffix(reset);fonts.add(row)
    monitors=Adw.PreferencesGroup(title='Connected displays',description='Logical desktop geometry reported by GTK; fractional compositor scale may differ from GTK integer buffer scale.');page.add(monitors)
    display=Gdk.Display.get_default()
    if display is None:return
    model=display.get_monitors();rows=[]
    def refresh(*_):
        for r in rows:monitors.remove(r)
        rows.clear()
        for i in range(model.get_n_items()):
            m=model.get_item(i);g=m.get_geometry()
            title=m.get_model() or 'Display '+str(i+1)
            refresh_rate=m.get_refresh_rate()
            detail=f'{g.width} × {g.height} logical px · GTK buffer {scale_label(m.get_scale_factor())}'
            if refresh_rate>0:detail+=f' · {refresh_rate/1000:g} Hz'
            r=Adw.ActionRow(title=title,subtitle=detail);monitors.add(r);rows.append(r)
        if not rows:
            r=Adw.ActionRow(title='No displays reported');monitors.add(r);rows.append(r)
    refresh()
    button=Gtk.Button(label='Refresh display information',halign=Gtk.Align.CENTER)
    button.connect('clicked',refresh);monitors.add(button)
    signal=model.connect('items-changed',refresh)
    def detached(widget,*_):
        nonlocal signal
        if widget.get_root() is None and signal:
            model.disconnect(signal);signal=0
    monitors.connect('notify::root',detached)
