import threading
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from application_core import remotes,enable_flathub,inventory
def add_application_page(page,window):
    group=Adw.PreferencesGroup(title='Application Platform',description='Prefer Flatpak for additional desktop apps and APT for system packages. Existing Snap applications remain supported.');page.add(group)
    for name,available in inventory():
        group.add(Adw.ActionRow(title=name,subtitle='Available' if available else 'Not detected'))
    row=Adw.ActionRow(title='Flatpak sources',subtitle='Select Refresh');group.add(row)
    refresh=Gtk.Button(label='Refresh',halign=Gtk.Align.CENTER);group.add(refresh)
    enable=Gtk.Button(label='Enable Flathub for my account',halign=Gtk.Align.CENTER);group.add(enable)
    def work(add=False):
        refresh.set_sensitive(False);enable.set_sensitive(False)
        def task():
            msg=''
            try:
                if add:
                    rc,msg=enable_flathub()
                    if rc:msg='Failed: '+msg
                for scope in ('user','system'):
                    rc,items,err=remotes(scope)
                    msg+='\n'+scope+': '+(', '.join(n+' ('+u+')' for n,u in items) if rc==0 and items else 'No remotes' if rc==0 else err or 'Unavailable')
            except Exception as e:msg=str(e)
            def done():
                if group.get_root() is not None:
                    row.set_subtitle(msg.strip());refresh.set_sensitive(True);enable.set_sensitive(True)
                return False
            GLib.idle_add(done)
        threading.Thread(target=task,daemon=True).start()
    refresh.connect('clicked',lambda *_:work())
    def confirm(*_):
        dialog=Adw.MessageDialog(transient_for=window,heading='Enable Flathub?',body='Add the official Flathub source for your user account. No apps are installed automatically.')
        dialog.add_response('cancel','Cancel');dialog.add_response('enable','Enable');dialog.set_default_response('cancel');dialog.set_close_response('cancel')
        dialog.connect('response',lambda _,r:work(True) if r=='enable' else None);dialog.present()
    enable.connect('clicked',confirm)
