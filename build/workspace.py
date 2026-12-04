#!/usr/bin/python3
import json, pathlib, os, subprocess, gi
gi.require_version("Gtk","4.0")
gi.require_version("Adw","1")
from gi.repository import Gtk, Adw, Gio, GLib
from frameui import setup, shell, window_content
P=pathlib.Path(GLib.get_user_config_dir())/"frameos"/"workspace.json"
def load():
    try: return json.loads(P.read_text())
    except (OSError,ValueError): return {}
def save(data):
    P.parent.mkdir(parents=True,exist_ok=True)
    tmp=P.with_suffix(".tmp");tmp.write_text(json.dumps(data,indent=2));tmp.replace(P)
def settings(schema): return Gio.Settings.new(schema)
class App(Adw.Application):
    def __init__(self): super().__init__(application_id="org.frameos.Workspace")
    def do_activate(self):
        if self.get_active_window(): self.get_active_window().present();return
        setup('Workspace','org.frameos.Workspace')
        self.data=load()
        w=Adw.ApplicationWindow(application=self,title='Workspace',default_width=900,default_height=640)
        root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);header=Adw.HeaderBar();header.set_title_widget(Gtk.Label(label='Workspace'));root.append(header)
        scroll=Gtk.ScrolledWindow(vexpand=True);root.append(shell('Workspace',scroll))
        content=Adw.PreferencesPage();scroll.set_child(content)
        self.status=Gtk.Label(wrap=True);root.append(self.status)
        group=Adw.PreferencesGroup(title="Profiles",description="Apply a workflow profile to the current desktop.");content.add(group)
        for name in ("Work","Focus","Play","Balanced"):
            row=Adw.ActionRow(title=name);b=Gtk.Button(label="Apply",valign=Gtk.Align.CENTER);b.connect("clicked",self.profile,name);row.add_suffix(b);group.add(row)
        group=Adw.PreferencesGroup(title="Theme Studio & Motion");content.add(group)
        for label,sch,key in [("Animations","org.gnome.desktop.interface","enable-animations"),("Adaptive battery mode","org.gnome.desktop.interface",None)]:
            row=Adw.ActionRow(title=label);sw=Gtk.Switch(valign=Gtk.Align.CENTER);row.add_suffix(sw);group.add(row)
            if key:
                settings(sch).bind(key,sw,"active",Gio.SettingsBindFlags.DEFAULT)
            elif label.startswith("Adaptive"):
                sw.set_active(bool(self.data.get("adaptive")));sw.connect("notify::active",self.adaptive)
        row=Adw.ActionRow(title="Appearance",subtitle="Personalize FrameOS in Theme Studio");b=Gtk.Button(label="Open Theme Studio",valign=Gtk.Align.CENTER);b.connect("clicked",lambda *_:Gio.Subprocess.new(["/usr/local/bin/frameos-theme-studio"],Gio.SubprocessFlags.NONE));row.add_suffix(b);group.add(row)
        group=Adw.PreferencesGroup(title="App Groups",description="Save a group of installed applications and launch them together.");content.add(group)
        self.name=Adw.EntryRow(title="Group name");group.add(self.name)
        self.apps=Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE);self.apps.add_css_class("boxed-list");appscroll=Gtk.ScrolledWindow(min_content_height=180,max_content_height=260,propagate_natural_height=True);appscroll.set_child(self.apps);group.add(appscroll)
        self.checks=[]
        for app in sorted(Gio.AppInfo.get_all(),key=lambda a:a.get_display_name().lower()):
            if not app.should_show() or not app.get_id(): continue
            ch=Gtk.CheckButton(label=app.get_display_name());self.apps.append(ch);self.checks.append((ch,app.get_id()))
        b=Gtk.Button(label="Save group");b.connect("clicked",self.save_group);group.add(b)
        self.groups=Adw.PreferencesGroup(title="Saved groups");content.add(self.groups);self.refresh()
        window_content(w,root);w.present()
    def profile(self,b,name):
        settings("org.gnome.desktop.notifications").set_boolean("show-banners",name not in ("Focus","Play"))
        settings("org.gnome.desktop.interface").set_boolean("enable-animations",name!="Play")
        self.data["profile"]=name;save(self.data);self.status.set_text(name+" profile applied")
    def adaptive(self,sw,*a): self.data["adaptive"]=sw.get_active();save(self.data)
    def theme(self,combo,*a):
        dark=combo.get_selected()==0
        s=settings("org.gnome.desktop.interface");s.set_string("color-scheme","prefer-dark" if dark else "default")
    def save_group(self,*a):
        name=self.name.get_text().strip();ids=[id for ch,id in self.checks if ch.get_active()]
        if not name or not ids: self.status.set_text("Enter a name and choose apps.");return
        self.data.setdefault("groups",{})[name]=ids;save(self.data);self.refresh()
    def refresh(self):
        for row in getattr(self,"rows",[]): self.groups.remove(row)
        self.rows=[]
        for name,ids in self.data.get("groups",{}).items():
            row=Adw.ActionRow(title=name,subtitle=str(len(ids))+" apps")
            for label,callback in [("Launch",self.launch),("Remove",self.remove)]:
                b=Gtk.Button(label=label,valign=Gtk.Align.CENTER);b.connect("clicked",callback,name);row.add_suffix(b)
            self.groups.add(row);self.rows.append(row)
    def launch(self,b,name):
        failed=[]
        for id in self.data["groups"][name]:
            try:
                app=Gio.DesktopAppInfo.new(id)
                if not app or not app.launch([],None): failed.append(id)
            except GLib.Error: failed.append(id)
        self.status.set_text("Could not launch: "+", ".join(failed) if failed else "Group launched")
    def remove(self,b,name): del self.data["groups"][name];save(self.data);self.refresh()
App().run(None)
