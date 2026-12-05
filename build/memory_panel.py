import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw
from memory_core import report
def add_memory_page(page):
    group=Adw.PreferencesGroup(title='Memory Engine',description='Compressed swap reduces disk paging pressure. Physical swap is retained.');page.add(group)
    rows={}
    for key,label in [('ram_mib','Physical memory'),('available_mib','Available memory'),('swap_mib','Total swap'),('recommended_zram_mib','Recommended ZRAM capacity'),('zram_active','ZRAM status')]:
        row=Adw.ActionRow(title=label);group.add(row);rows[key]=row
    def refresh(*_):
        try:
            values=report()
            for key,row in rows.items():
                v=values[key];row.set_subtitle(('Active' if v else 'Inactive') if key=='zram_active' else f'{v} MiB')
        except OSError:
            for row in rows.values():row.set_subtitle('Unavailable')
    button=Gtk.Button(label='Refresh',halign=Gtk.Align.CENTER);button.connect('clicked',refresh);group.add(button);refresh()
