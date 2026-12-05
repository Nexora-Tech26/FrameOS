"""GTK4/libadwaita media controls. No capture, recording or permission overrides."""
import threading
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from media_core import snapshot,set_default
def add_media_page(page):
    group=Adw.PreferencesGroup(title='Media Engine',description='PipeWire audio, Bluetooth audio and desktop portal diagnostics.');page.add(group)
    status=Adw.ActionRow(title='Media status',subtitle='Select Refresh');group.add(status)
    refresh_button=Gtk.Button(label='Refresh',halign=Gtk.Align.CENTER);group.add(refresh_button)
    audio=Adw.PreferencesGroup(title='Audio devices',description='Choose the default playback or recording device. Existing streams may retain their current device.');page.add(audio)
    services_group=Adw.PreferencesGroup(title='Media services',description='Service activity alone does not confirm screen sharing works.');page.add(services_group)
    rows=[]
    def refresh(*_,target=None):
        refresh_button.set_sensitive(False)
        for g,r in rows:r.set_sensitive(False)
        def work():
            message=''
            try:
                if target:
                    ok,msg=set_default(*target);message='Default device updated' if ok else 'Change failed: '+msg
                services,devices,defaults=snapshot()
            except Exception as e:
                services,devices,defaults={},{},{};message=str(e)
            def done():
                if group.get_root() is None:return False
                for g,r in rows:g.remove(r)
                rows.clear()
                for kind,title in [('sinks','Output'),('sources','Input')]:
                    data=devices.get(kind,{})
                    if not data.get('ok'):
                        r=Adw.ActionRow(title=title,subtitle=data.get('error') or 'Unavailable');audio.add(r);rows.append((audio,r));continue
                    for device in data['items']:
                        name=device['name'];key=kind[:-1]
                        active=name==defaults.get(key)
                        r=Adw.ActionRow(title=device['description'],subtitle=title+' · '+device['state'])
                        b=Gtk.Button(label='Default' if active else 'Select',sensitive=not active,valign=Gtk.Align.CENTER)
                        b.connect('clicked',lambda _,k=key,n=name:refresh(target=(k,n)))
                        r.add_suffix(b);audio.add(r);rows.append((audio,r))
                for name,state in services.items():
                    r=Adw.ActionRow(title=name,subtitle=state);services_group.add(r);rows.append((services_group,r))
                status.set_subtitle(message or 'Diagnostics refreshed')
                refresh_button.set_sensitive(True)
                return False
            GLib.idle_add(done)
        threading.Thread(target=work,daemon=True).start()
    refresh_button.connect('clicked',refresh)
