"""Native settings for adaptive visual effects."""
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw
from adaptive_core import hardware
def add_adaptive_page(page,frame):
    group=Adw.PreferencesGroup(title='Adaptive UI',description='Adjust Frame Shell effects without changing desktop layout or global animation preferences.');page.add(group)
    keys=['auto','efficiency','balanced','performance']
    labels=['Automatic','Efficiency','Balanced','Performance']
    row=Adw.ComboRow(title='Visual performance',model=Gtk.StringList.new(labels));group.add(row)
    row.set_selected(keys.index(frame.get_string('ui-profile')))
    row.connect('notify::selected',lambda r,_:frame.set_string('ui-profile',keys[r.get_selected()]) if r.get_selected()<len(keys) else None)
    status=Adw.ActionRow(title='Active profile');group.add(status)
    def refresh(*_):status.set_subtitle(frame.get_string('ui-effective-profile').capitalize())
    sig=frame.connect('changed::ui-effective-profile',refresh);refresh()
    def detached(widget,*_):
        nonlocal sig
        if widget.get_root() is None and sig:frame.disconnect(sig);sig=0
    group.connect('notify::root',detached)
    ram,cpus=hardware()
    group.add(Adw.ActionRow(title='Detected resources',subtitle=('%.1f GiB RAM'%ram if ram is not None else 'RAM unknown')+' · '+str(cpus or 'unknown')+' logical CPUs'))
    group.add(Adw.ActionRow(title='Efficiency',subtitle='No Frame Shell blur or panel fade; opaque surfaces.'))
    group.add(Adw.ActionRow(title='Balanced',subtitle='Short panel fades and limited blur where supported.'))
    group.add(Adw.ActionRow(title='Performance',subtitle='Requested blur and standard panel animations.'))
