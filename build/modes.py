#!/usr/bin/python3
import gi, json, pathlib, subprocess
gi.require_version("Gtk","4.0")
gi.require_version("Adw","1")
from gi.repository import Gtk, Adw, Gio
from frameui import setup, shell
uuid="dash-to-dock@micxgx.gmail.com"
class App(Adw.Application):
    def __init__(self): super().__init__(application_id="org.frameos.Modes")
    def do_activate(self):
        setup('System Mode','org.frameos.Modes')
        w=Adw.ApplicationWindow(application=self,title="System Mode",default_width=740,default_height=440)
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=16)
        for edge in ("top","bottom","start","end"): getattr(box,"set_margin_"+edge)(24)
        header=Adw.HeaderBar();header.set_title_widget(Gtk.Label(label='System Mode'))
        title=Gtk.Label(label="System Mode"); title.add_css_class("title-1"); box.append(title)
        self.status=Gtk.Label(wrap=True); box.append(self.status)
        for name,desc in [("Basic","Standard desktop"),("Touch","Touch workflow; choose Touch layout separately"),("Play","Reduced animations for gaming")]:
            b=Gtk.Button(label=name+" — "+desc); b.connect("clicked",self.apply,name); box.append(b)
        root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(header);root.append(shell('System Mode',box));w.set_content(root); w.present()
    def apply(self,button,name):
        try:
            # Modes are independent of desktop layouts. Never enable a competing dock.
            interface=Gio.Settings.new("org.gnome.desktop.interface")
            interface.set_boolean("enable-animations",name!="Play")
            config=pathlib.Path.home()/".config/frameos"
            config.mkdir(parents=True,exist_ok=True)
            (config/"mode.json").write_text(json.dumps({"mode":name}))
            self.status.set_text(name+" mode saved. Desktop layout is independent; Play reduces system animations.")
        except Exception as exc: self.status.set_text(str(exc))
App().run(None)
