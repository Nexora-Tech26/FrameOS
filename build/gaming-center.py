#!/usr/bin/python3
import gi,os,shutil,subprocess,pathlib,threading,webbrowser
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from frameui import setup,bubble
APPS=[('Steam','com.valvesoftware.Steam','steam'),('Heroic Games Launcher','com.heroicgameslauncher.hgl','heroic'),('Lutris','net.lutris.Lutris','lutris'),('ProtonUp-Qt','net.davidotek.pupgui2','protonup-qt')]
def command(args,timeout=10):
 try:
  p=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
  return p.returncode,(p.stdout+p.stderr).strip()
 except Exception as e:return 1,str(e)
class Gaming(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.GamingCenter');self.busy=False
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Frame Gaming Center','org.frameos.GamingCenter')
  w=Adw.ApplicationWindow(application=self,title='Frame Gaming Center',default_width=850,default_height=660)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar(title_widget=Gtk.Label(label='Frame Gaming Center')))
  main=Gtk.Box(spacing=12);main.add_css_class('frame-root');main.set_vexpand(True)
  side=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12)
  icon=Gtk.Image.new_from_icon_name('applications-games-symbolic');icon.set_pixel_size(64);side.append(icon)
  stack=Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE);stack.set_vexpand(True);stack.set_hexpand(True)
  for name in ('Launchers','Compatibility','Graphics','Diagnostics'):
   b=Gtk.Button(label=name);b.connect('clicked',lambda _,n=name:stack.set_visible_child_name(n));side.append(b)
  main.append(bubble(side,'frame-sidebar'));body=bubble(stack);body.set_hexpand(True);main.append(body)
  for name in ('Launchers','Compatibility','Graphics','Diagnostics'):
   page=Adw.PreferencesPage();g=Adw.PreferencesGroup(title=name);page.add(g);stack.add_named(page,name)
   if name=='Launchers':
    for title,appid,exe in APPS:
     row=Adw.ActionRow(title=title,subtitle='Install from Flathub or open existing installation')
     b=Gtk.Button(label='Open / Install',valign=Gtk.Align.CENTER);b.connect('clicked',self.open_app,appid,exe);row.add_suffix(b);g.add(row)
   elif name=='Compatibility':
    for title,desc,url in [('Proton','Steam compatibility tools and official game support','https://partner.steamgames.com/doc/steamhardware/proton'),('Anti-cheat','Check game-specific EAC and BattlEye support. No bypass or spoofing.','https://areweanticheatyet.com/'),('ProtonDB','Community compatibility reports','https://www.protondb.com/'),('Steam Deck Verified','Official compatibility information','https://www.steamdeck.com/en/verified')]:
     row=Adw.ActionRow(title=title,subtitle=desc);b=Gtk.Button(label='Open',valign=Gtk.Align.CENTER);b.connect('clicked',lambda _,u=url:webbrowser.open(u));row.add_suffix(b);g.add(row)
    row=Adw.ActionRow(title='Proton logging',subtitle='Set PROTON_LOG=1 %command% in Steam launch options for troubleshooting.');g.add(row)
   elif name=='Graphics':
    for title,desc,options in [('Balanced','Default Proton graphics backend','%command%'),('Performance','GameMode with FPS overlay','gamemoderun mangohud %command%'),('Compatibility','Use WineD3D OpenGL instead of DXVK','PROTON_USE_WINED3D=1 %command%'),('Troubleshooting','Enable Proton log','PROTON_LOG=1 %command%')]:
     row=Adw.ActionRow(title=title,subtitle=desc);b=Gtk.Button(label='Copy Steam options',valign=Gtk.Align.CENTER);b.connect('clicked',lambda btn,o=options:self.copy_options(btn,o));row.add_suffix(b);g.add(row)
    row=Adw.ActionRow(title='DXVK / VKD3D',subtitle='Steam Proton includes its own graphics runtimes. For standalone Wine prefixes, use Windows Bridge. Flatpak Steam needs compatible overlay extensions; host commands may not be visible.');g.add(row)
    b=Gtk.Button(label='Open Windows Bridge');b.connect('clicked',lambda *_:subprocess.Popen(['/usr/local/bin/frameos-windows-bridge']));g.add(b)
   else:
    b=Gtk.Button(label='Run diagnostics');b.connect('clicked',self.diagnose);g.add(b)
    self.report=Gtk.Label(label='Not checked',selectable=True,wrap=True,xalign=0);g.add(self.report)
  self.status=Gtk.Label(wrap=True);root.append(main);root.append(self.status);w.set_content(root);w.present()
 def copy_options(self,b,options):
  b.get_clipboard().set(options);self.status.set_text('Copied: '+options+' — paste into Steam game launch options.')
 def open_app(self,b,appid,exe):
  if self.busy:return
  if shutil.which(exe):
   try:subprocess.Popen([exe]);self.status.set_text('Opening '+exe)
   except OSError as e:self.status.set_text(str(e))
   return
  self.busy=True;b.set_sensitive(False)
  def check():
   installed=command(['flatpak','info',appid])[0]==0
   def done():
    self.busy=False;b.set_sensitive(True)
    if installed:subprocess.Popen(['flatpak','run',appid]);return False
    d=Adw.MessageDialog(transient_for=self.get_active_window(),heading='Install launcher?',body='Download '+appid+' from Flathub. Internet and free disk space are required.')
    d.add_response('cancel','Cancel');d.add_response('install','Install');d.set_default_response('cancel');d.set_close_response('cancel');d.connect('response',lambda _,v:self.install(b,appid) if v=='install' else None);d.present();return False
   GLib.idle_add(done)
  threading.Thread(target=check,daemon=True).start()
 def install(self,b,appid):
  if self.busy:return
  self.busy=True;b.set_sensitive(False);self.status.set_text('Installing '+appid+'…')
  def work():
   rc,msg=command(['flatpak','remote-add','--user','--if-not-exists','flathub','https://flathub.org/repo/flathub.flatpakrepo'],60)
   if rc==0:rc,msg=command(['flatpak','install','--user','--noninteractive','-y','flathub',appid],1800)
   def done():
    self.busy=False;b.set_sensitive(True);self.status.set_text('Installed. Click again to open.' if rc==0 else 'Installation failed: '+msg[-600:]);return False
   GLib.idle_add(done)
  threading.Thread(target=work,daemon=True).start()
 def diagnose(self,b):
  b.set_sensitive(False);self.report.set_text('Checking…')
  def work():
   lines=[]
   for title,args in [('MangoHud',['mangohud','--version']),('Wine',['wine','--version']),('Vulkan',['vulkaninfo','--summary']),('GPU',['lspci','-nnk']),('GameMode',['gamemoded','-t']),('32-bit architecture',['dpkg','--print-foreign-architectures']),('Flatpak launchers',['flatpak','list','--app','--columns=application'])]:
    rc,msg=command(args,20)
    if title=='GPU':msg='\n'.join(l for l in msg.splitlines() if any(x in l.lower() for x in ('vga','3d controller','display controller','kernel driver in use')))
    lines.append(title+(' — OK' if rc==0 else ' — Check required')+'\n'+msg[:1800])
   lines.append('Anti-cheat: game-specific support must be verified with the publisher. A working Vulkan device does not guarantee anti-cheat compatibility.')
   def done():self.report.set_text('\n\n'.join(lines));b.set_sensitive(True);return False
   GLib.idle_add(done)
  threading.Thread(target=work,daemon=True).start()
Gaming().run(None)
