import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw
from hardware_core import report
def add_hardware_page(page):
    group=Adw.PreferencesGroup(title='Hardware Intelligence',description='Identify the exact computer model and check validated hardware profiles.');page.add(group)
    label=Gtk.Label(xalign=0,wrap=True,selectable=True,label=report());group.add(label)
    button=Gtk.Button(label='Refresh hardware identity',halign=Gtk.Align.CENTER)
    button.connect('clicked',lambda *_:label.set_text(report()));group.add(button)
