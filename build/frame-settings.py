#!/usr/bin/python3
import gi,subprocess
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,Gio,GLib
from frameui import setup
SECTIONS=[
 ('Network','network-wireless-symbolic',[('Wi-Fi','Manage wireless connections',['gnome-control-center','wifi']),('Network','Ethernet, VPN and proxy',['gnome-control-center','network'])]),
 ('Bluetooth','bluetooth-symbolic',[('Bluetooth devices','Pair and manage devices',['gnome-control-center','bluetooth'])]),
 ('Display & sound','video-display-symbolic',[('Displays','Resolution, scale and orientation',['gnome-control-center','display']),('Sound','Output, input and volume',['gnome-control-center','sound'])]),
 ('Appearance','preferences-desktop-wallpaper-symbolic',[]),
 ('Performance','preferences-system-symbolic',[('Power','Battery and power profiles',['gnome-control-center','power']),('Workspace profiles','Work, Focus and Play',['frameos-workspace'])]),
 ('Privacy','security-high-symbolic',[('Privacy settings','Permissions and security',['gnome-control-center','privacy'])]),
 ('Applications','application-x-executable-symbolic',[('Installed applications','Manage native Linux apps',['gnome-software']),('Windows applications','Wine environments and shortcuts',['frameos-app-manager']),('Compatibility','Troubleshoot app launches',['frameos-compat-center'])]),
 ('Updates','software-update-available-symbolic',[('System updates','APT, Flatpak and drivers',['frameos-update-center'])]),
 ('Recovery','system-help-symbolic',[('Recovery and diagnostics','Repair packages and restore configuration',['frameos-recovery-center']),('Disks','Manage storage and SMART health',['gnome-disks']),('Disk images','Mount supported ISO and DMG images',['frameos-image-manager'])]),
 ('About','help-about-symbolic',[('System information','Hardware and operating system',['gnome-control-center','system'] )])]
class Settings(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.Settings')
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Settings','org.frameos.Settings')
  self.interface=Gio.Settings.new('org.gnome.desktop.interface');self.frame=Gio.Settings.new('org.frameos.desktop')
  w=Adw.ApplicationWindow(application=self,title='Settings',default_width=940,default_height=680)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar(title_widget=Gtk.Label(label='Settings')))
  split=Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL);split.set_position(240);split.set_vexpand(True);root.append(split)
  side=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8);side.add_css_class('frame-settings-sidebar')
  search=Gtk.SearchEntry(placeholder_text='Search settings');side.append(search)
  self.list=Gtk.ListBox(selection_mode=Gtk.SelectionMode.SINGLE);self.list.add_css_class('navigation-sidebar')
  scroll=Gtk.ScrolledWindow(vexpand=True);scroll.set_child(self.list);side.append(scroll);split.set_start_child(side);split.set_resize_start_child(False);split.set_shrink_start_child(False)
  self.stack=Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE);self.stack.set_hexpand(True);split.set_end_child(self.stack)
  self.rows=[]
  for name,icon,items in SECTIONS:
   row=Gtk.ListBoxRow();box=Gtk.Box(spacing=10);box.append(Gtk.Image.new_from_icon_name(icon));box.append(Gtk.Label(label=name,xalign=0));row.set_child(box);self.list.append(row);self.rows.append((row,name,' '.join(x[0]+' '+x[1] for x in items)))
   page=Adw.PreferencesPage();page.add_css_class('frame-settings-content');group=Adw.PreferencesGroup(title=name);page.add(group)
   for label,desc,cmd in items:self.link(group,label,desc,cmd)
   if name=='Appearance':self.appearance(page,group)
   self.stack.add_named(page,name)
  self.status=Gtk.Label(wrap=True);root.append(self.status)
  self.list.connect('row-selected',lambda _,r:self.stack.set_visible_child_name(self.rows[r.get_index()][1]) if r else None)
  search.connect('search-changed',lambda s:self.filter(s.get_text()))
  self.list.select_row(self.rows[0][0]);w.set_content(root);w.present()
 def filter(self,q):
  q=q.casefold().strip();visible=[]
  for row,name,keywords in self.rows:
   match=q in (name+' '+keywords+(' glass blur dark light dock classic wallpaper animations lock' if name=='Appearance' else '')).casefold();row.set_visible(match)
   if match:visible.append(row)
  if visible:self.list.select_row(visible[0])
  self.status.set_text('' if visible else 'No matching settings')
 def launch(self,cmd):
  try:Gio.Subprocess.new(cmd,Gio.SubprocessFlags.NONE);self.status.set_text('')
  except GLib.Error as e:self.status.set_text(str(e))
 def link(self,g,label,desc,cmd):
  r=Adw.ActionRow(title=label,subtitle=desc);b=Gtk.Button(label='Open',valign=Gtk.Align.CENTER);b.connect('clicked',lambda *_:self.launch(cmd));r.add_suffix(b);g.add(r)
 def appearance(self,page,g):
  for label,mode in [('Light','default'),('Dark','prefer-dark')]:
   r=Adw.ActionRow(title=label);b=Gtk.Button(label='Apply',valign=Gtk.Align.CENTER);b.connect('clicked',lambda _,m=mode:self.interface.set_string('color-scheme',m));r.add_suffix(b);g.add(r)
  layouts=Adw.PreferencesGroup(title='Desktop layout');page.add(layouts)
  for label,key in [('FrameOS','frame'),('Dock','floating'),('Classic','classic')]:
   r=Adw.ActionRow(title=label);b=Gtk.Button(label='Apply',valign=Gtk.Align.CENTER);b.connect('clicked',lambda _,k=key:self.launch(['/usr/local/bin/frameos-desktop-activate',k]));r.add_suffix(b);layouts.add(r)
  effects=Adw.PreferencesGroup(title='Glass & motion');page.add(effects)
  for label,s,key in [('Background blur',self.frame,'glass-blur'),('Animations',self.interface,'enable-animations')]:
   r=Adw.ActionRow(title=label);sw=Gtk.Switch(valign=Gtk.Align.CENTER);s.bind(key,sw,'active',Gio.SettingsBindFlags.DEFAULT);r.add_suffix(sw);effects.add(r)
  for label,key,lo,hi in [('Blur intensity','blur-radius',0,36),('Panel opacity','panel-opacity',45,100),('Taskbar opacity','taskbar-opacity',35,100),('Corner radius','corner-radius',0,36)]:
   r=Adw.ActionRow(title=label);scale=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,lo,hi,1);scale.set_size_request(155,-1);scale.set_draw_value(True);scale.set_value(self.frame.get_int(key));scale.connect('value-changed',lambda s,k=key:self.frame.set_int(k,int(s.get_value())));r.add_suffix(scale);effects.add(r)
  self.link(effects,'Advanced appearance','Icons, cursor and wallpaper',['frameos-theme-studio'])
  self.link(effects,'Wallpaper','Desktop and lock screen background settings',['gnome-control-center','background'])
Settings().run(None)
