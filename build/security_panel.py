import threading
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from security_core import report
def add_security_page(page):
    group=Adw.PreferencesGroup(title='Production Security',description='Read-only security checks. Service activity does not prove that every firewall rule or application sandbox is effective.');page.add(group)
    button=Gtk.Button(label='Refresh security status',halign=Gtk.Align.CENTER);group.add(button)
    rows=[]
    def refresh(*_):
        button.set_sensitive(False)
        def work():
            try:result=report()
            except Exception as e:result=[('Diagnostics error',str(e))]
            def done():
                if group.get_root() is not None:
                    for r in rows:group.remove(r)
                    rows.clear()
                    for name,state in result:
                        r=Adw.ActionRow(title=name,subtitle=state);group.add(r);rows.append(r)
                    button.set_sensitive(True)
                return False
            GLib.idle_add(done)
        threading.Thread(target=work,daemon=True).start()
    button.connect('clicked',refresh)
