#!/usr/bin/python3
import gi,subprocess
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,Gio,GLib,GObject
from frameui import setup, split_content
from native_style import enabled, configure
from toolkit_core import report as toolkit_report
from display_panel import add_display_page
from media_panel import add_media_page
from application_panel import add_application_page
from security_panel import add_security_page
from adaptive_panel import add_adaptive_page
from input_panel import add_input_page
from memory_panel import add_memory_page
from storage_panel import add_storage_page
from power_panel import add_power_page
from driver_panel import add_driver_page
from hardware_panel import add_hardware_page
import threading
SECTIONS=[
 ('Network','network-wireless-symbolic',[('Wi-Fi','Manage wireless connections',['gnome-control-center','wifi']),('Network','Ethernet, VPN and proxy',['gnome-control-center','network'])]),
 ('Bluetooth','bluetooth-symbolic',[('Bluetooth devices','Pair and manage devices',['gnome-control-center','bluetooth'])]),
 ('Display & sound','video-display-symbolic',[('Displays','Resolution, scale and orientation',['gnome-control-center','display']),('Sound','Output, input and volume',['gnome-control-center','sound'])]),
 ('Input','input-keyboard-symbolic',[('Mouse & touchpad','Open native device settings',['gnome-control-center','mouse']),('Keyboard shortcuts','Layout and shortcuts',['gnome-control-center','keyboard'])]),
 ('Appearance','preferences-desktop-wallpaper-symbolic',[]),
 ('Performance','preferences-system-symbolic',[('Power','Battery and power profiles',['gnome-control-center','power']),('Workspace profiles','Work, Focus and Play',['frameos-workspace'])]),
 ('Privacy','security-high-symbolic',[('Privacy settings','Permissions and security',['gnome-control-center','privacy'])]),
 ('Applications','application-x-executable-symbolic',[('Software Store','Browse and install native apps',['gnome-software']),('Linux applications','Local packages, AppImage and Flatpak permissions',['frameos-linux-apps']),('Windows applications','Wine environments and shortcuts',['frameos-app-manager']),('Compatibility','Troubleshoot app launches',['frameos-compat-center'])]),
 ('Updates','software-update-available-symbolic',[('System updates','APT, Flatpak and drivers',['frameos-update-center'])]),
 ('Recovery','system-help-symbolic',[('Recovery and diagnostics','Repair packages and restore configuration',['frameos-recovery-center']),('Disks','Manage storage and SMART health',['gnome-disks']),('Disk images','Mount supported ISO and DMG images',['frameos-image-manager'])]),
 ('About','help-about-symbolic',[('System information','Hardware and operating system',['gnome-control-center','system'] )])]
class Settings(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.Settings')
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Settings','org.frameos.Settings')
  self.interface=Gio.Settings.new('org.gnome.desktop.interface');self.frame=Gio.Settings.new('org.frameos.desktop')
  w=Adw.ApplicationWindow(application=self,title='Settings',default_width=880,default_height=620)
  root=Adw.OverlaySplitView();root.add_css_class('frame-window');root.set_min_sidebar_width(180);root.set_max_sidebar_width(240);root.set_sidebar_width_fraction(0.25)
  content=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);content.add_css_class('frame-window-content');header=Adw.HeaderBar(title_widget=Gtk.Label(label='Settings'));content.append(header)
  
  side=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8);side.add_css_class('frame-settings-sidebar');side.set_vexpand(True)
  heading=Gtk.Label(label='Settings',xalign=0);heading.add_css_class('title-2');side.append(heading)
  search=Gtk.SearchEntry(placeholder_text='Search settings');side.append(search)
  self.list=Gtk.ListBox(selection_mode=Gtk.SelectionMode.SINGLE);self.list.add_css_class('navigation-sidebar')
  scroll=Gtk.ScrolledWindow(vexpand=True);scroll.set_child(self.list);side.append(scroll);root.set_sidebar(side)
  self.stack=Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE);self.stack.set_hexpand(True);self.stack.set_vexpand(True);content.append(self.stack);root.set_content(content);content.set_hexpand(True)
  toggle=Gtk.ToggleButton(icon_name='sidebar-show-symbolic',tooltip_text='Show or hide settings sidebar');header.pack_start(toggle)
  root.bind_property('show-sidebar',toggle,'active',GObject.BindingFlags.BIDIRECTIONAL|GObject.BindingFlags.SYNC_CREATE)
  breakpoint=Adw.Breakpoint.new(Adw.BreakpointCondition.parse('max-width: 720sp'))
  breakpoint.add_setter(root,'collapsed',True);w.add_breakpoint(breakpoint)
  self.rows=[]
  for name,icon,items in SECTIONS:
   row=Gtk.ListBoxRow();box=Gtk.Box(spacing=10);box.append(Gtk.Image.new_from_icon_name(icon));box.append(Gtk.Label(label=name,xalign=0));row.set_child(box);self.list.append(row);self.rows.append((row,name,' '.join(x[0]+' '+x[1] for x in items)))
   page=Adw.PreferencesPage();page.add_css_class('frame-settings-content');group=Adw.PreferencesGroup(title=name);page.add(group)
   for label,desc,cmd in items:self.link(group,label,desc,cmd)
   if name=='Appearance':self.appearance(page,group)
   if name=='Display & sound':
    add_display_page(page,self.interface)
    add_media_page(page)
   if name=='Performance':
    add_adaptive_page(page,self.frame)
    add_memory_page(page)
    add_storage_page(page)
    add_power_page(page)
   if name=='Input':add_input_page(page,w)
   if name=='Applications':add_application_page(page,w)
   if name=='Privacy':add_security_page(page)
   if name=='About':
    add_driver_page(page)
    add_hardware_page(page)
   self.stack.add_named(page,name)
  self.status=Gtk.Label(wrap=True,visible=False);content.append(self.status)
  self.status.connect('notify::label',lambda label,_:label.set_visible(bool(label.get_text())))
  def navigate(_,r):
   if r is None:return
   name=self.rows[r.get_index()][1];self.stack.set_visible_child_name(name);header.set_title_widget(Gtk.Label(label=name))
  self.list.connect('row-selected',navigate)
  self.list.connect('row-activated',lambda *_:root.set_show_sidebar(False) if root.get_collapsed() else None)
  search.connect('search-changed',lambda s:self.filter(s.get_text()))
  action=Gio.SimpleAction.new('search',None)
  action.connect('activate',lambda *_:(root.set_show_sidebar(True),search.grab_focus()))
  w.add_action(action);self.set_accels_for_action('win.search',['<Control>f'])
  self.list.select_row(next(r for r,n,_ in self.rows if n=='Appearance'));split_content(w,root);w.present()
 def filter(self,q):
  tokens=q.casefold().split();visible=[]
  terms={'Appearance':'glass blur dark light oled dock classic wallpaper animations lock icons fluent adaptive accent colors theme','Display & sound':'scale scaling hidpi fractional text font refresh monitor wayland audio microphone pipewire media brightness','Input':'touchpad mouse keyboard touchscreen gestures libinput','Performance':'ram memory zram swap storage ssd trim cpu battery thermal efficiency balanced','Privacy':'firewall ufw apparmor permissions security','Applications':'flatpak flathub snap wine appimage packages','About':'hardware kernel drivers surface xiaomi'}
  for row,name,keywords in self.rows:
   haystack=(name+' '+keywords+' '+terms.get(name,'')).casefold()
   match=all(token in haystack for token in tokens);row.set_visible(match)
   if match:visible.append(row)
  if visible and self.list.get_selected_row() not in visible:self.list.select_row(visible[0])
  self.stack.set_visible(bool(visible))
  self.status.set_text('' if visible else 'No matching settings')
 def launch(self,cmd):
  try:Gio.Subprocess.new(cmd,Gio.SubprocessFlags.NONE);self.status.set_text('')
  except GLib.Error as e:self.status.set_text(str(e))
 def link(self,g,label,desc,cmd):
  r=Adw.ActionRow(title=label,subtitle=desc);r.set_activatable(True);r.add_suffix(Gtk.Image.new_from_icon_name('go-next-symbolic'));r.connect('activated',lambda *_:self.launch(cmd));g.add(r)
 def appearance(self,page,g):
  modes=['default','prefer-dark','prefer-dark']
  color=Adw.ComboRow(title='Color scheme',model=Gtk.StringList.new(['Light','Dark','OLED']))
  color.set_selected((2 if self.frame.get_boolean('oled-palette') else 1) if self.interface.get_string('color-scheme')=='prefer-dark' else 0)
  def select_color(r,*_):
   i=r.get_selected()
   if i>=len(modes):return
   self._changing_color=True
   try:
    self.frame.set_boolean('oled-palette',i==2)
    self.interface.set_string('color-scheme',modes[i])
   finally:self._changing_color=False
  color_handler=color.connect('notify::selected',select_color);g.add(color)
  def sync_color(*_):
   if getattr(self,'_changing_color',False):return
   i=(2 if self.frame.get_boolean('oled-palette') else 1) if self.interface.get_string('color-scheme')=='prefer-dark' else 0
   color.handler_block(color_handler)
   try:color.set_selected(i)
   finally:color.handler_unblock(color_handler)
  self.interface.connect('changed::color-scheme',sync_color)
  self.frame.connect('changed::oled-palette',sync_color)
  adaptive=Adw.PreferencesGroup(title='Frame Colors',description='Optional wallpaper-derived accent colors for supported FrameOS components.');page.add(adaptive)
  row=Adw.ActionRow(title='Adaptive colors',subtitle='Use the current extracted accent when available.')
  switch=Gtk.Switch(valign=Gtk.Align.CENTER);self.frame.bind('adaptive-colors',switch,'active',Gio.SettingsBindFlags.DEFAULT);row.add_suffix(switch);row.set_activatable_widget(switch);adaptive.add(row)
  accent=Adw.ActionRow(title='Current extracted accent');adaptive.add(accent)
  def sync_accent(*_):accent.set_subtitle(self.frame.get_string('adaptive-accent') or 'No accent extracted')
  self.frame.connect('changed::adaptive-accent',sync_accent);sync_accent()
  keys=['frame','floating','classic']
  layout=Adw.ComboRow(title='Desktop layout',model=Gtk.StringList.new(['FrameOS','Dock','Classic']))
  layout.set_selected(keys.index(self.frame.get_string('layout')) if self.frame.get_string('layout') in keys else 0)
  layout.connect('notify::selected',lambda r,_:self.launch(['/usr/local/bin/frameos-desktop-activate',keys[r.get_selected()]]) if r.get_selected()<len(keys) else None);g.add(layout)
  effects=Adw.PreferencesGroup(title='Glass & motion');page.add(effects)
  for label,s,key in [('Background blur',self.frame,'glass-blur'),('Animations',self.interface,'enable-animations')]:
   r=Adw.ActionRow(title=label);sw=Gtk.Switch(valign=Gtk.Align.CENTER);s.bind(key,sw,'active',Gio.SettingsBindFlags.DEFAULT);r.add_suffix(sw);effects.add(r)
  advanced=Adw.ExpanderRow(title='Advanced effects');effects.add(advanced)
  for label,key,lo,hi in [('Blur intensity','blur-radius',0,36),('Panel opacity','panel-opacity',45,100),('Taskbar opacity','taskbar-opacity',35,100),('Corner radius','corner-radius',0,36)]:
   r=Adw.ActionRow(title=label);scale=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,lo,hi,1);scale.set_size_request(100,-1);scale.set_draw_value(True);scale.set_value(self.frame.get_int(key));scale.connect('value-changed',lambda s,k=key:self.frame.set_int(k,int(s.get_value())));r.add_suffix(scale);advanced.add_row(r)
  row=Adw.ActionRow(title='Native application styling',subtitle='Orchis-style sidebars and window controls for supported GTK apps. Reopen applications to apply.');sw=Gtk.Switch(valign=Gtk.Align.CENTER,active=enabled());row.add_suffix(sw);effects.add(row)
  def toggle_native(widget,*_):
   try:configure(widget.get_active());self.status.set_text('Reopen applications to apply the change.')
   except (OSError,UnicodeError) as exc:self.status.set_text(str(exc))
  sw.connect('notify::active',toggle_native)
  toolkit=Adw.PreferencesGroup(title='Application integration',description='GTK3 follows FrameUI when a matching theme is installed. Other toolkits retain their native settings.');page.add(toolkit)
  info=Adw.ActionRow(title='Toolkit diagnostics',subtitle='Check installed Qt, GTK, Flatpak and portal integration.');button=Gtk.Button(label='Check',valign=Gtk.Align.CENTER);info.add_suffix(button);toolkit.add(info)
  def check(*_):
   button.set_sensitive(False)
   def work():
    result=toolkit_report()
    def done():
     button.set_sensitive(True)
     dialog=Adw.MessageDialog(transient_for=self.get_active_window(),heading='Toolkit diagnostics',body=result);dialog.add_response('close','Close');dialog.present();return False
    GLib.idle_add(done)
   threading.Thread(target=work,daemon=True).start()
  button.connect('clicked',check)
  self.link(effects,'Advanced appearance','Icons, cursor and wallpaper',['frameos-theme-studio'])
  self.link(effects,'Wallpaper','Desktop and lock screen background settings',['gnome-control-center','background'])
Settings().run(None)
