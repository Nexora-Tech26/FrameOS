#!/usr/bin/python3
import gi,os,pathlib,shutil,subprocess,threading,webbrowser,sys
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,Gio,GLib
from frameui import setup,bubble,window_content
import platform,zipfile
class Android(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.AndroidBridge',flags=Gio.ApplicationFlags.HANDLES_OPEN);self.apk=None;self.busy=False
 def do_open(self,files,n,hint):
  self.do_activate()
  if files:self.select(files[0])
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Android Bridge','org.frameos.AndroidBridge')
  w=Adw.ApplicationWindow(application=self,title='Android Bridge',default_width=760,default_height=610)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar(title_widget=Gtk.Label(label='Android Bridge')))
  main=Gtk.Box(spacing=12);main.add_css_class('frame-root');main.set_vexpand(True)
  side=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12);im=Gtk.Image.new_from_icon_name('phone-symbolic');im.set_pixel_size(64);side.append(im);side.append(Gtk.Label(label='Waydroid'))
  page=Adw.PreferencesPage();g=Adw.PreferencesGroup(title='Android environment',description='Wayland and compatible kernel binder support are required.');page.add(g)
  for label,cb in [('Installation instructions',lambda *_:webbrowser.open('https://docs.waydro.id/usage/install-on-desktops')),('Start Android session',self.start),('Open Android desktop',lambda *_:self.run(['waydroid','show-full-ui'])),('Stop Android session',lambda *_:self.run(['waydroid','session','stop'])),('Refresh diagnostics',self.diagnose),('List Android apps',lambda *_:self.run(['waydroid','app','list']))]:
   b=Gtk.Button(label=label);b.connect('clicked',cb);g.add(b)
  g=Adw.PreferencesGroup(title='Install APK');page.add(g)
  self.selected=Adw.ActionRow(title='APK file',subtitle='No file selected');g.add(self.selected)
  b=Gtk.Button(label='Browse',valign=Gtk.Align.CENTER);b.connect('clicked',self.browse,w);self.selected.add_suffix(b)
  b=Gtk.Button(label='Install selected APK');b.add_css_class('suggested-action');b.connect('clicked',self.install);g.add(b)
  self.status=Gtk.Label(wrap=True,selectable=True,xalign=0);scroll=Gtk.ScrolledWindow(min_content_height=100);scroll.set_child(self.status);g.add(scroll)
  main.append(bubble(side,'frame-sidebar'));body=bubble(page);body.set_hexpand(True);main.append(body);root.append(main);window_content(w,root);w.present();self.diagnose()
 def select(self,file):
  self.apk=None;self.selected.set_subtitle('No file selected')
  p=file.get_path()
  if not p or not pathlib.Path(p).is_file() or pathlib.Path(p).suffix.lower()!='.apk':self.status.set_text('Select a local APK');return
  try:
   with zipfile.ZipFile(p) as archive:
    names=archive.namelist()
    if 'AndroidManifest.xml' not in names:raise ValueError('Missing AndroidManifest.xml')
    abis=sorted({n.split('/')[1] for n in names if n.startswith('lib/') and len(n.split('/'))>2 and n.endswith('.so')})
   self.apk=p;self.selected.set_subtitle(p)
   self.status.set_text('APK native ABIs: '+(', '.join(abis) if abis else 'None detected')+'; signature not verified.')
  except (OSError,ValueError,zipfile.BadZipFile) as e:self.status.set_text(str(e))
 def browse(self,b,w):
  d=Gtk.FileChooserNative.new('Select APK',w,Gtk.FileChooserAction.OPEN,'Select','Cancel');f=Gtk.FileFilter();f.set_name('Android APK');f.add_pattern('*.apk');d.add_filter(f)
  def done(dialog,r):
   if r==Gtk.ResponseType.ACCEPT:self.select(dialog.get_file())
   dialog.destroy()
  d.connect('response',done);d.show()
 def start(self,*a):
  if not shutil.which('waydroid'):self.status.set_text('Install and initialize Waydroid first.');return
  try:subprocess.Popen(['waydroid','session','start'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);self.status.set_text('Session start requested; refresh diagnostics to verify.')
  except OSError as e:self.status.set_text(str(e))
 def diagnose(self,*a):
  info='Session: '+os.environ.get('XDG_SESSION_TYPE','unknown')+'\nBinder devices: '+', '.join(str(p) for p in pathlib.Path('/dev').glob('*binder*'))+'\n'
  info+='Host architecture: '+platform.machine()+'\n'
  info+='Wayland socket variable: '+('present' if os.environ.get('WAYLAND_DISPLAY') else 'absent')+'\n'
  info+='Binderfs: '+('listed' if 'binder' in pathlib.Path('/proc/filesystems').read_text() else 'not listed')+'\n' if pathlib.Path('/proc/filesystems').is_file() else ''
  info+='DRM render nodes: '+(', '.join(str(p) for p in pathlib.Path('/dev/dri').glob('renderD*')) or 'none detected')+'\n'
  info+='These indicators do not prove Android compatibility.\n'
  if not shutil.which('waydroid'):self.status.set_text(info+'Waydroid not installed. Use official installation instructions.');return
  self.run(['waydroid','status'],info)
 def run(self,args,prefix=''):
  if self.busy:return
  if not shutil.which(args[0]):self.status.set_text('Waydroid not installed.');return
  self.busy=True;self.status.set_text('Working…')
  def work():
   try:
    p=subprocess.run(args,capture_output=True,text=True,timeout=180);msg=prefix+'Exit '+str(p.returncode)+'\n'+(p.stdout+p.stderr)[-8000:]
   except Exception as e:msg=prefix+str(e)
   def done():self.busy=False;self.status.set_text(msg);return False
   GLib.idle_add(done)
  threading.Thread(target=work,daemon=True).start()
 def install(self,*a):
  if self.busy:return
  if not self.apk:self.status.set_text('Choose APK first.');return
  p=self.apk;d=Adw.MessageDialog(transient_for=self.get_active_window(),heading='Install Android application?',body='Only install trusted APK files. Android session must be running.\n'+p);d.add_response('cancel','Cancel');d.add_response('install','Install');d.set_default_response('cancel');d.set_close_response('cancel');d.connect('response',lambda _,v:self.run(['waydroid','app','install',p]) if v=='install' else None);d.present()
Android().run(sys.argv)
