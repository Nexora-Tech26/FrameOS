"""Native reusable FrameOS widgets."""
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw

def card(title,subtitle=None):
    box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8)
    box.add_css_class('card')
    box.add_css_class('frame-kit-card')
    label=Gtk.Label(label=title,xalign=0,wrap=True)
    label.add_css_class('title-3')
    box.append(label)
    if subtitle:
        label=Gtk.Label(label=subtitle,xalign=0,wrap=True)
        label.add_css_class('dim-label')
        box.append(label)
    return box

def action(label,callback,primary=False):
    button=Gtk.Button(label=label)
    button.add_css_class('pill')
    if primary:button.add_css_class('suggested-action')
    button.connect('clicked',callback)
    return button

def switch_row(title,subtitle,settings,key):
    from gi.repository import Gio
    row=Adw.ActionRow(title=title,subtitle=subtitle)
    switch=Gtk.Switch(valign=Gtk.Align.CENTER)
    settings.bind(key,switch,'active',Gio.SettingsBindFlags.DEFAULT)
    row.add_suffix(switch)
    row.set_activatable_widget(switch)
    return row
