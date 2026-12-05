#!/usr/bin/python3
"""Native FrameSetup preflight and explicit Calamares handoff."""
import subprocess,threading,sys,os
from pathlib import Path
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from frameui import setup,split_content
from framesetup_core import live,inspect,preflight
class FrameSetup(Adw.Application):
    def __init__(self):
        super().__init__(application_id='org.frameos.FrameSetup')
        self.index=0;self.child=None;self.checked=False;self.scanning=False
    def do_activate(self):
        if self.get_active_window():self.get_active_window().present();return
        setup('FrameSetup','org.frameos.FrameSetup')
        self.w=Adw.ApplicationWindow(application=self,title='FrameSetup',default_width=950,default_height=650)
        self.w.connect('close-request',lambda *_: self.child is not None)
        split=Adw.OverlaySplitView();split.set_min_sidebar_width(180);split.set_max_sidebar_width(240)
        side=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=14);side.add_css_class('frame-settings-sidebar')
        for edge in ('top','bottom','start','end'):getattr(side,'set_margin_'+edge)(16)
        logo=Gtk.Image.new_from_icon_name('frameos-installer');logo.set_pixel_size(52);side.append(logo)
        title=Gtk.Label(label='FrameSetup');title.add_css_class('title-2');side.append(title)
        self.steps=[]
        for i,name in enumerate(('Welcome','System check','Storage overview','Review')):
            r=Gtk.Label(label=f'{i+1:02}   {name}',xalign=0);r.set_margin_top(8);side.append(r);self.steps.append(r)
        split.set_sidebar(side)
        content=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);header=Adw.HeaderBar(title_widget=Gtk.Label(label='Install FrameOS'));content.append(header)
        toggle=Gtk.Button(icon_name='sidebar-show-symbolic');toggle.connect('clicked',lambda *_:split.set_show_sidebar(not split.get_show_sidebar()));header.pack_start(toggle)
        self.stack=Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE,vexpand=True);content.append(self.stack)
        for i,(title,description) in enumerate((
            ('Welcome to FrameOS','Prepare your computer for installation. Back up important data before continuing.'),
            ('System check','Verify the live session and available installation engine.'),
            ('Storage overview','Review detected disks. This screen does not select, partition or format a disk.'),
            ('Ready to continue','Calamares will open for language, keyboard, timezone, partitioning, account creation and the final installation confirmation. No settings have been applied yet.'))):
            page=Adw.PreferencesPage();group=Adw.PreferencesGroup(title=title,description=description);page.add(group)
            if i==0:
                row=Adw.ActionRow(title='Native FrameSetup',subtitle='GTK4 · libadwaita · FrameUI');group.add(row)
            elif i==1:
                self.check_label=Gtk.Label(xalign=0,wrap=True,selectable=True,label='Not checked');group.add(self.check_label)
                b=Gtk.Button(label='Check system');b.connect('clicked',lambda *_:self.check());group.add(b)
            elif i==2:
                self.disk_label=Gtk.Label(xalign=0,wrap=True,selectable=True,label='Not scanned');group.add(self.disk_label)
                self.scan_button=Gtk.Button(label='Scan disks');self.scan_button.connect('clicked',lambda *_:self.scan());group.add(self.scan_button)
            else:
                self.consent=Gtk.CheckButton(label='I understand that partitioning is handled by Calamares.')
                self.consent.connect('toggled',lambda *_:self.sync());group.add(self.consent)
            self.stack.add_named(page,str(i))
        self.status=Gtk.Label(xalign=0,wrap=True);self.status.set_margin_start(20);self.status.set_margin_end(20);content.append(self.status)
        footer=Gtk.Box(spacing=10,halign=Gtk.Align.END)
        for edge in ('top','bottom','start','end'):getattr(footer,'set_margin_'+edge)(16)
        self.back=Gtk.Button(label='Back');self.back.connect('clicked',lambda *_:self.navigate(self.index-1));footer.append(self.back)
        self.next=Gtk.Button(label='Continue');self.next.add_css_class('suggested-action');self.next.connect('clicked',self.advance);footer.append(self.next);content.append(footer)
        split.set_content(content)
        bp=Adw.Breakpoint.new(Adw.BreakpointCondition.parse('max-width: 720sp'));bp.add_setter(split,'collapsed',True);self.w.add_breakpoint(bp)
        split_content(self.w,split);self.navigate(0);self.w.present()
    def sync(self):
        self.back.set_sensitive(self.index>0 and self.child is None)
        self.next.set_label('Open installer' if self.index==3 else 'Continue')
        self.next.set_sensitive(self.child is None and (self.index!=1 or self.checked) and (self.index!=2 or not self.scanning) and (self.index!=3 or self.consent.get_active()))
    def navigate(self,i):
        if not 0<=i<=3:return
        self.index=i;self.stack.set_visible_child_name(str(i))
        for j,r in enumerate(self.steps):
            r.remove_css_class('heading');r.remove_css_class('dim-label');r.add_css_class('heading' if j==i else 'dim-label')
        self.sync()
        if i==1:self.check()
        if i==2:self.scan()
    def check(self):
        try:
            checks=preflight();self.checked=all(ok for _,ok in checks)
            self.check_label.set_text('\n'.join(name+': '+('Ready' if ok else 'Unavailable') for name,ok in checks))
        except OSError as e:self.checked=False;self.check_label.set_text(str(e))
        self.sync()
    def scan(self):
        if self.scanning:return
        self.scanning=True;self.scan_button.set_sensitive(False);self.sync()
        def work():
            try:
                data=inspect();msg='\n\n'.join(f"{d['path']} · {d['model']}\n{d['bytes']/1e9:.1f} GB · {d['transport']}"+(' · read-only' if d['readonly'] else '')+(' · removable' if d['removable'] else '') for d in data) or 'No disk interfaces reported.'
            except Exception as e:msg=str(e)
            def done():
                self.disk_label.set_text(msg);self.scanning=False;self.scan_button.set_sensitive(True);self.sync();return False
            GLib.idle_add(done)
        threading.Thread(target=work,daemon=True).start()
    def advance(self,*_):
        if self.index<3:self.navigate(self.index+1);return
        if not self.checked or not self.consent.get_active() or self.child:return
        self.check()
        if not self.checked:self.status.set_text('Preflight failed. Return to System check.');return
        try:self.child=subprocess.Popen(['/usr/local/bin/frameos-install-legacy'])
        except OSError as e:self.status.set_text(str(e));return
        self.status.set_text('Calamares is open. Complete or cancel installation there.');self.sync()
        def poll():
            if self.child.poll() is None:return True
            rc=self.child.returncode;self.child=None
            self.status.set_text(f'Installer exited with status {rc}. Check Calamares for installation outcome.');self.sync();return False
        GLib.timeout_add(500,poll)
if __name__=='__main__':
    if os.geteuid()==0 or not live(Path('/proc/cmdline').read_text()):sys.exit(1)
    sys.exit(FrameSetup().run(sys.argv))
