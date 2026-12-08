#!/usr/bin/python3
import threading
import subprocess
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from frameui import setup,window_content
from framekit import action
from store_core import search

class Store(Adw.Application):
    def __init__(self):
        super().__init__(application_id='org.frameos.Store')
        self.busy=False
    def do_activate(self):
        if self.get_active_window():
            self.get_active_window().present();return
        setup('Frame Store','org.frameos.Store')
        w=Adw.ApplicationWindow(application=self,title='Frame Store',default_width=760,default_height=620)
        root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12)
        header=Adw.HeaderBar(title_widget=Gtk.Label(label='Frame Store'))
        header.pack_end(action('GNOME Software',self.open_software))
        root.append(header)
        bar=Gtk.Box(spacing=8,margin_start=16,margin_end=16)
        self.entry=Gtk.SearchEntry(hexpand=True,placeholder_text='Search packages')
        self.source=Gtk.DropDown.new_from_strings(['APT','Flatpak'])
        self.go=action('Search',self.start,True)
        for widget in (self.entry,self.source,self.go):bar.append(widget)
        root.append(bar)
        self.entry.connect('activate',self.start)
        self.status=Gtk.Label(label='Choose a source and search. Installation is handled by GNOME Software.',wrap=True,xalign=0,margin_start=16,margin_end=16)
        root.append(self.status)
        self.results=Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        self.results.add_css_class('boxed-list')
        scroll=Gtk.ScrolledWindow(vexpand=True,margin_start=16,margin_end=16,margin_bottom=16)
        scroll.set_child(self.results);root.append(scroll)
        window_content(w,root);w.present()
    def open_software(self,*_):
        try:subprocess.Popen(['gnome-software'])
        except OSError as exc:self.status.set_text(str(exc))
    def start(self,*_):
        if self.busy:return
        query=self.entry.get_text().strip()
        if not query:return
        source=['APT','Flatpak'][self.source.get_selected()]
        self.busy=True;self.hold();self.go.set_sensitive(False);self.status.set_text('Searching '+source+'…')
        def worker():
            try:rows=search(query,source);error=''
            except Exception as exc:rows=[];error=str(exc)
            GLib.idle_add(self.finish,rows,error,source)
        threading.Thread(target=worker,daemon=True).start()
    def finish(self,rows,error,source):
        try:
            while child:=self.results.get_first_child():self.results.remove(child)
            for name,description in rows:
                row=Adw.ActionRow(title=GLib.markup_escape_text(name),subtitle=GLib.markup_escape_text(description[:400]))
                self.results.append(row)
            self.status.set_text(error or f'{source}: {len(rows)} results (maximum 80)')
        finally:
            self.busy=False;self.go.set_sensitive(True);self.release()
        return GLib.SOURCE_REMOVE
Store().run(None)
