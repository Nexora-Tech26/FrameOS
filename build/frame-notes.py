#!/usr/bin/python3
import os
import tempfile
from pathlib import Path
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from frameui import setup,window_content
from framekit import card,action

class Notes(Adw.Application):
    def __init__(self):
        super().__init__(application_id='org.frameos.Notes')
        self.path=Path(GLib.get_user_data_dir())/'frameos'/'notes.txt'
        self.dirty=False
        self.blocked=False
    def do_activate(self):
        if self.get_active_window():
            self.get_active_window().present()
            return
        setup('Frame Notes','org.frameos.Notes')
        w=Adw.ApplicationWindow(application=self,title='Frame Notes',default_width=640,default_height=520)
        root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8)
        header=Adw.HeaderBar(title_widget=Gtk.Label(label='Frame Notes'))
        header.pack_end(action('Save',lambda *_:self.save(),True))
        root.append(header)
        content=card('Personal notes','Stored locally on this device.')
        content.set_margin_start(16);content.set_margin_end(16);content.set_margin_bottom(16)
        root.append(content)
        self.status=Gtk.Label(xalign=0,wrap=True)
        content.append(self.status)
        view=Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR,top_margin=12,bottom_margin=12,left_margin=12,right_margin=12)
        self.buffer=view.get_buffer()
        scroll=Gtk.ScrolledWindow(vexpand=True,hexpand=True)
        scroll.set_child(view);root.append(scroll)
        try:
            if self.path.exists():
                if self.path.stat().st_size>4*1024*1024:raise ValueError('Note exceeds 4 MiB limit')
                self.buffer.set_text(self.path.read_text(encoding='utf-8'))
        except (OSError,UnicodeError,ValueError) as exc:
            self.blocked=True;view.set_editable(False);self.status.set_text('Cannot load note: '+str(exc))
        self.buffer.connect('changed',self.changed)
        w.connect('close-request',lambda *_:self.dirty and not self.save())
        window_content(w,root);w.present()
    def changed(self,*_):
        self.dirty=True;self.status.set_text('Unsaved changes')
    def save(self):
        if self.blocked:return False
        temp=None
        try:
            data=self.buffer.get_text(self.buffer.get_start_iter(),self.buffer.get_end_iter(),True).encode('utf-8')
            if len(data)>4*1024*1024:raise ValueError('Note exceeds 4 MiB limit')
            self.path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=self.path.parent,delete=False) as f:
                temp=f.name;f.write(data);f.flush();os.fsync(f.fileno())
            os.replace(temp,self.path);temp=None
            self.dirty=False;self.status.set_text('Saved locally');return True
        except (OSError,ValueError) as exc:
            self.status.set_text('Save failed: '+str(exc));return False
        finally:
            if temp:
                try:os.unlink(temp)
                except OSError:pass
Notes().run(None)
