"""Native driver diagnostics and explicitly requested driver recommendations."""
import threading
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from driver_core import report,command
def add_driver_page(page):
    group=Adw.PreferencesGroup(title='Universal Drivers',description='Hardware inventory and official Ubuntu driver recommendations. No driver is installed by scanning.');page.add(group)
    row=Adw.ActionRow(title='Hardware diagnostics');group.add(row)
    output=Gtk.Label(xalign=0,wrap=True,selectable=True);output.set_text('Select Scan to inspect hardware.');group.add(output)
    buttons=[]
    def scan(*_,recommend=False):
        for b in buttons:b.set_sensitive(False)
        output.set_text('Scanning…')
        def work():
            try:
                result=report()
                if recommend:
                    data,rc=command(['ubuntu-drivers','devices'])
                    result+='\n\nUbuntu driver recommendations (exit '+str(rc)+'):\n'+data
            except Exception as e:result=str(e)
            def done():
                if group.get_root() is not None:
                    output.set_text(result)
                    for b in buttons:b.set_sensitive(True)
                return False
            GLib.idle_add(done)
        threading.Thread(target=work,daemon=True).start()
    for title,recommend in [('Scan hardware',False),('Check recommended drivers',True)]:
        b=Gtk.Button(label=title);b.connect('clicked',lambda _,r=recommend:scan(recommend=r));group.add(b);buttons.append(b)
    group.add(Adw.ActionRow(title='Driver installation',subtitle='Use Update Center to authorize official Ubuntu driver installation.'))
