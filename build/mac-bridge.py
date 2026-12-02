#!/usr/bin/python3
import gi,os,pathlib,plistlib,struct,shutil,subprocess,threading,webbrowser,sys
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,Gio,GLib
from frameui import setup,bubble
def architectures(p):
 with open(p,'rb') as f:
  h=f.read(8)
  if len(h)!=8:return []
  magic=h[:4]
  if magic in (b'\xcf\xfa\xed\xfe',b'\xce\xfa\xed\xfe',b'\xfe\xed\xfa\xcf',b'\xfe\xed\xfa\xce'):
   return [int.from_bytes(h[4:8],'little' if magic[0] in (0xcf,0xce) else 'big')]
  if magic in (b'\xca\xfe\xba\xbe',b'\xca\xfe\xba\xbf',b'\xbe\xba\xfe\xca',b'\xbf\xba\xfe\xca'):
   endian='big' if magic[0]==0xca else 'little';n=int.from_bytes(h[4:8],endian);size=32 if magic in (b'\xca\xfe\xba\xbf',b'\xbf\xba\xfe\xca') else 20
   if n>64:return []
   return [int.from_bytes(record[:4],endian) for _ in range(n) if len(record:=f.read(size))==size]
 return []
def inspect(path):
 p=pathlib.Path(path).resolve();name=p.name
 if p.is_dir() and p.suffix.lower()=='.app':
  info=p/'Contents/Info.plist'
  if info.stat().st_size>1048576:raise ValueError('Info.plist too large')
  with info.open('rb') as f:data=plistlib.load(f)
  exe=data.get('CFBundleExecutable','')
  if not isinstance(exe,str) or not exe or pathlib.Path(exe).name!=exe or exe in ('.','..'):raise ValueError('Invalid bundle executable')
  name=str(data.get('CFBundleDisplayName',data.get('CFBundleName',name)))
  p=(p/'Contents/MacOS'/exe).resolve()
  if not p.is_relative_to(pathlib.Path(path).resolve()):raise ValueError('Executable points outside bundle')
 if not p.is_file():raise ValueError('Select a Mach-O executable or macOS app bundle')
 arch=architectures(p)
 if not arch:raise ValueError('Not a recognized Mach-O binary')
 return name,p,arch
class MacBridge(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.MacBridge',flags=Gio.ApplicationFlags.HANDLES_OPEN);self.target=None
 def do_open(self,files,n,hint):
  self.do_activate()
  if files:self.select(files[0])
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Mac Bridge','org.frameos.MacBridge')
  w=Adw.ApplicationWindow(application=self,title='Mac Bridge — Experimental',default_width=760,default_height=540)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar(title_widget=Gtk.Label(label='Mac Bridge')))
  main=Gtk.Box(spacing=12);main.add_css_class('frame-root');main.set_vexpand(True)
  side=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12);icon=Gtk.Image.new_from_icon_name('computer-symbolic');icon.set_pixel_size(64);side.append(icon);side.append(Gtk.Label(label='macOS compatibility'));side.append(Gtk.Label(label='Experimental'))
  page=Adw.PreferencesPage();g=Adw.PreferencesGroup(title='Darling runtime',description='Limited macOS compatibility on Linux. Not a security sandbox.');page.add(g)
  self.runtime=Adw.ActionRow(title='Runtime status');g.add(self.runtime)
  for label,cb in [('Refresh runtime status',self.refresh),('Official Darling packages',lambda *_:webbrowser.open('https://github.com/darlinghq/darling/releases')),('Open Darling shell',self.shell),('Run runtime test',self.test)]:
   b=Gtk.Button(label=label);b.connect('clicked',cb);g.add(b)
  g=Adw.PreferencesGroup(title='macOS application');page.add(g)
  self.info=Adw.ActionRow(title='Selected application',subtitle='No file selected');g.add(self.info)
  for label,cb in [('Choose .app folder',lambda *_:self.browse(w,True)),('Choose Mach-O file',lambda *_:self.browse(w,False)),('Run selected executable',self.run)]:
   b=Gtk.Button(label=label);b.connect('clicked',cb);g.add(b)
  self.status=Gtk.Label(wrap=True,selectable=True);main.append(bubble(side,'frame-sidebar'));body=bubble(page);body.set_hexpand(True);main.append(body);root.append(main);root.append(self.status);w.set_content(root);self.refresh();w.present()
 def refresh(self,*a):
  p=shutil.which('darling');self.runtime.set_subtitle(p or 'Not installed — install a compatible official package first')
 def browse(self,w,folder):
  d=Gtk.FileChooserNative.new('Select macOS application',w,Gtk.FileChooserAction.SELECT_FOLDER if folder else Gtk.FileChooserAction.OPEN,'Select','Cancel')
  def done(dialog,response):
   if response==Gtk.ResponseType.ACCEPT:self.select(dialog.get_file())
   dialog.destroy()
  d.connect('response',done);d.show()
 def select(self,file):
  self.target=None
  try:
   name,p,arch=inspect(file.get_path());labels={7:'x86',0x01000007:'x86_64',12:'ARM',0x0100000c:'ARM64'};self.info.set_title(name);self.info.set_subtitle(', '.join(labels.get(x,hex(x)) for x in arch))
   if 0x01000007 not in arch:raise ValueError('No x86_64 slice: this FrameOS build does not provide ARM translation')
   self.target=p;self.status.set_text('Intel-compatible binary detected. Runtime compatibility is not guaranteed.')
  except Exception as e:self.status.set_text(str(e))
 def shell(self,*a):
  if not shutil.which('darling'):self.status.set_text('Install Darling first.');return
  try:subprocess.Popen(['kgx','--','darling','shell'])
  except OSError as e:self.status.set_text(str(e))
 def test(self,*a):self.execute(['darling','shell','uname','-s'])
 def execute(self,args):
  if os.getuid()==0 or not shutil.which('darling'):self.status.set_text('Darling unavailable or running as root.');return
  self.status.set_text('Running…')
  def work():
   try:
    log=pathlib.Path(GLib.get_user_state_dir())/'frameos';log.mkdir(parents=True,exist_ok=True)
    with (log/'darling.log').open('ab') as out:p=subprocess.run(args,stdout=out,stderr=subprocess.STDOUT,timeout=120)
    msg='Exit code '+str(p.returncode)+' · '+str(log/'darling.log')
   except Exception as e:msg=str(e)
   GLib.idle_add(lambda:(self.status.set_text(msg),False)[1])
  threading.Thread(target=work,daemon=True).start()
 def run(self,*a):
  if not self.target:self.status.set_text('Select a compatible executable first.');return
  p=str(self.target)
  d=Adw.MessageDialog(transient_for=self.get_active_window(),heading='Run macOS program?',body='Run only trusted software. Darling may access your user files. GUI programs may fail.\n'+p)
  d.add_response('cancel','Cancel');d.add_response('run','Run');d.set_default_response('cancel');d.set_close_response('cancel');d.connect('response',lambda _,v:self.execute(['darling','shell','/Volumes/SystemRoot'+p]) if v=='run' else None);d.present()
MacBridge().run(sys.argv)
