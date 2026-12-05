"""Native power profile selection with existing system authorization."""
import threading,subprocess,shutil
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from power_core import batteries,temperatures
PROFILES={'power-saver':'Power Saver','balanced':'Balanced','performance':'Performance'}
def ctl(*args):
    return subprocess.run(['powerprofilesctl',*args],capture_output=True,text=True,timeout=5,check=True).stdout
def add_power_page(page):
    group=Adw.PreferencesGroup(title='Power Intelligence',description='Uses the system power profile provider. Available profiles depend on hardware.');page.add(group)
    row=Adw.ActionRow(title='Active system profile',subtitle='Select Refresh to check');group.add(row)
    buttons={}
    status=Adw.ActionRow(title='Power service');group.add(status)
    def refresh(*_,target=None):
        for b in buttons.values():b.set_sensitive(False)
        refresh_button.set_sensitive(False)
        def work():
            available=[];active='Unknown';error=''
            try:
                if target:ctl('set',target)
                text=ctl('list')
                available=[x for x in PROFILES if any(line.strip().lstrip('*').strip()==x+':' for line in text.splitlines())]
                active=ctl('get').strip()
            except (OSError,subprocess.SubprocessError) as e:error=str(e)
            bs=batteries();ts=temperatures()
            def done():
                if group.get_root() is None:return False
                row.set_subtitle(PROFILES.get(active,active))
                status.set_subtitle(error or 'Available')
                for k,b in buttons.items():b.set_sensitive(k in available);b.set_label('Active' if k==active else 'Apply')
                refresh_button.set_sensitive(True)
                for r in readings:sensors.remove(r)
                readings.clear()
                for b in bs:
                    charge='Unknown' if b['capacity'] is None else str(b['capacity'])+'%'
                    health='Unknown' if b['health'] is None else str(b['health'])+'%'
                    r=Adw.ActionRow(title=b['name'],subtitle=charge+' · '+b['status']+' · Estimated health '+health);sensors.add(r);readings.append(r)
                for name,temp in ts:
                    r=Adw.ActionRow(title=name,subtitle=f'{temp:.1f} °C');sensors.add(r);readings.append(r)
                if not readings:
                    r=Adw.ActionRow(title='No battery or thermal zones reported');sensors.add(r);readings.append(r)
                return False
            GLib.idle_add(done)
        threading.Thread(target=work,daemon=True).start()
    for key,label in PROFILES.items():
        r=Adw.ActionRow(title=label);b=Gtk.Button(label='Apply',valign=Gtk.Align.CENTER,sensitive=False);b.connect('clicked',lambda _,k=key:refresh(target=k));r.add_suffix(b);group.add(r);buttons[key]=b
    refresh_button=Gtk.Button(label='Refresh',halign=Gtk.Align.CENTER);refresh_button.connect('clicked',refresh);group.add(refresh_button)
    sensors=Adw.PreferencesGroup(title='Battery and temperatures',description='Kernel-reported sensors. Battery health is an estimate, not a calibration.');page.add(sensors);readings=[]
