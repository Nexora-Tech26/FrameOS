"""Native read-only storage diagnostics."""
import threading,subprocess
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from storage_core import inventory
def add_storage_page(page):
    group=Adw.PreferencesGroup(title='Storage Engine',description='Local physical disk inventory. Discard capability is not proof that TRIM reaches every filesystem.');page.add(group)
    row=Adw.ActionRow(title='Periodic TRIM',subtitle='Check timer status');group.add(row)
    button=Gtk.Button(label='Refresh',halign=Gtk.Align.CENTER);group.add(button)
    rows=[]
    def refresh(*_):
        button.set_sensitive(False)
        def work():
            disks=inventory()
            try:
                p=subprocess.run(['systemctl','is-enabled','fstrim.timer'],capture_output=True,text=True,timeout=3)
                status=p.stdout.strip() or 'Unavailable'
            except (OSError,subprocess.TimeoutExpired):status='Unavailable'
            def done():
                button.set_sensitive(True)
                if group.get_root() is None:return False
                row.set_subtitle(status)
                for item in rows:group.remove(item)
                rows.clear()
                for disk in disks:
                    subtitle=f"{disk['kind']} · {disk['bytes']/10**9:.1f} GB · {disk['scheduler']} · Discard: "+('supported' if disk['discard'] else 'not reported')
                    item=Adw.ActionRow(title=disk['model']+' ('+disk['name']+')',subtitle=subtitle);group.add(item);rows.append(item)
                if not rows:
                    item=Adw.ActionRow(title='No supported disk interfaces reported');group.add(item);rows.append(item)
                return False
            GLib.idle_add(done)
        threading.Thread(target=work,daemon=True).start()
    button.connect('clicked',refresh)
