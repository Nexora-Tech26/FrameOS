#!/usr/bin/python3
import pathlib,gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,Gio,GLib
from frameui import setup, shell, window_content
class Studio(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.ThemeStudio')
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Theme Studio','org.frameos.ThemeStudio')
  self.s=Gio.Settings.new('org.gnome.desktop.interface')
  self.a=Gio.Settings.new('org.gnome.desktop.a11y.interface')
  self.frame=Gio.Settings.new('org.frameos.desktop')
  w=Adw.ApplicationWindow(application=self,title='Theme Studio',default_width=850,default_height=650)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar(title_widget=Gtk.Label(label='Theme Studio')))
  scroll=Gtk.ScrolledWindow(vexpand=True);page=Adw.PreferencesPage();scroll.set_child(page);root.append(shell('Theme Studio',scroll))
  self.status=Gtk.Label(wrap=True);root.append(self.status)
  g=Adw.PreferencesGroup(title='Appearance',description='Choose the visual character of FrameOS.');page.add(g)
  for label,mode in [('Light','default'),('Dark','prefer-dark'),('OLED','oled'),('High contrast','contrast')]:
   row=Adw.ActionRow(title=label);b=Gtk.Button(label='Apply',valign=Gtk.Align.CENTER);b.connect('clicked',self.mode,mode);row.add_suffix(b);g.add(row)
  g=Adw.PreferencesGroup(title='Advanced themes',description='Choose from themes actually installed on this computer. GTK4/libadwaita applications may ignore legacy GTK themes.');page.add(g)
  home=pathlib.Path.home()
  for label,key,dirs,marker in [('Icons','icon-theme',[pathlib.Path('/usr/share/icons'),home/'.icons',home/'.local/share/icons'],'index.theme'),('Cursor','cursor-theme',[pathlib.Path('/usr/share/icons'),home/'.icons',home/'.local/share/icons'],'cursors'),('Applications (GTK3)','gtk-theme',[pathlib.Path('/usr/share/themes'),home/'.themes',home/'.local/share/themes'],'gtk-3.0')]:
   names=sorted({p.name for d in dirs if d.is_dir() for p in d.iterdir() if (p/marker).exists()}|{self.s.get_string(key)})
   row=Adw.ActionRow(title=label);dd=Gtk.DropDown.new_from_strings(names);dd.set_selected(names.index(self.s.get_string(key)));dd.connect('notify::selected',lambda d,_p,k=key,n=names:self.s.set_string(k,n[d.get_selected()]));row.add_suffix(dd);g.add(row)
  row=Adw.ActionRow(title='Shell theme',subtitle='Frame Glass is built into Frame Taskbar. External shell themes are not applied automatically.');g.add(row)
  g=Adw.PreferencesGroup(title='Desktop layouts');page.add(g)
  for key,label in [('frame','FrameOS'),('floating','Dock'),('classic','Classic')]:
   row=Adw.ActionRow(title=label);b=Gtk.Button(label='Apply',valign=Gtk.Align.CENTER);b.connect('clicked',self.layout,key);row.add_suffix(b);g.add(row)
  g=Adw.PreferencesGroup(title='Motion and effects');page.add(g)
  row=Adw.ActionRow(title='System animations');sw=Gtk.Switch(valign=Gtk.Align.CENTER);self.s.bind('enable-animations',sw,'active',Gio.SettingsBindFlags.DEFAULT);row.add_suffix(sw);g.add(row)
  row=Adw.ActionRow(title='Glass blur',subtitle='Enable background blur. Disable if your GPU or VM is unstable.');blur=Gtk.Switch(valign=Gtk.Align.CENTER);Gio.Settings.new('org.frameos.desktop').bind('glass-blur',blur,'active',Gio.SettingsBindFlags.DEFAULT);row.add_suffix(blur);g.add(row)
  g=Adw.PreferencesGroup(title='Frame Glass',description='Changes apply immediately to Frame Shell.');page.add(g)
  for label,key,lo,hi in [('Taskbar opacity','taskbar-opacity',35,100),('Menu opacity','panel-opacity',45,100),('Corner radius','corner-radius',0,36),('Blur radius','blur-radius',0,36)]:
   row=Adw.ActionRow(title=label);scale=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,lo,hi,1);scale.set_size_request(155,-1);scale.set_draw_value(True);scale.set_value(self.frame.get_int(key));scale.connect('value-changed',lambda s,k=key:self.frame.set_int(k,int(s.get_value())));row.add_suffix(scale);g.add(row)
  row=Adw.ActionRow(title='Reset Glass settings');b=Gtk.Button(label='Reset',valign=Gtk.Align.CENTER);b.connect('clicked',self.reset_glass);row.add_suffix(b);g.add(row)
  g=Adw.PreferencesGroup(title='Wallpaper');page.add(g)
  row=Adw.ActionRow(title='Choose wallpaper',subtitle='Use a local image for both light and dark modes');b=Gtk.Button(label='Browse',valign=Gtk.Align.CENTER);b.connect('clicked',self.wallpaper,w);row.add_suffix(b);g.add(row)
  window_content(w,root);w.present()
 def reset_glass(self,*a):
  for key in ('glass-blur','taskbar-opacity','panel-opacity','corner-radius','blur-radius'):self.frame.reset(key)
  self.status.set_text('Glass defaults restored; reopen Theme Studio to refresh sliders.')
 def wallpaper(self,b,w):
  dialog=Gtk.FileChooserNative.new('Choose wallpaper',w,Gtk.FileChooserAction.OPEN,'Open','Cancel')
  f=Gtk.FileFilter();f.set_name('Images');f.add_pixbuf_formats();dialog.add_filter(f)
  def selected(d,response):
   if response==Gtk.ResponseType.ACCEPT:
    uri=d.get_file().get_uri();s=Gio.Settings.new('org.gnome.desktop.background');s.set_string('picture-uri',uri);s.set_string('picture-uri-dark',uri);self.status.set_text('Wallpaper applied')
   d.destroy()
  dialog.connect('response',selected);dialog.show()
 def mode(self,b,mode):
  self.a.set_boolean('high-contrast',mode=='contrast')
  if mode!='contrast':
   self.frame.set_boolean('oled-palette',mode=='oled')
   self.s.set_string('color-scheme','prefer-dark' if mode=='oled' else mode)
  self.status.set_text('Appearance applied')
 def layout(self,b,key):
  b.set_sensitive(False)
  p=Gio.Subprocess.new(['/usr/local/bin/frameos-desktop-activate',key],Gio.SubprocessFlags.STDOUT_PIPE|Gio.SubprocessFlags.STDERR_MERGE)
  def done(proc,res):
   try:_,out,_=proc.communicate_utf8_finish(res);self.status.set_text(out.strip())
   except Exception as e:self.status.set_text(str(e))
   b.set_sensitive(True)
  p.communicate_utf8_async(None,None,done)
Studio().run(None)
