#!/usr/bin/python3
import argparse,os,pathlib,re,shutil,subprocess,sys,gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,Gio,GLib
from frameui import setup,bubble
BASE=pathlib.Path(GLib.get_user_data_dir())/'frameos'/'wine'
def prefix(name):
 if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,47}',name):raise ValueError('Use letters, numbers, underscores or hyphens for the prefix.')
 BASE.mkdir(parents=True,exist_ok=True,mode=0o700)
 p=BASE/name
 if p.is_symlink():raise ValueError('Symbolic link prefixes are not supported.')
 return p
class Bridge(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.WindowsBridge',flags=Gio.ApplicationFlags.HANDLES_OPEN);self.file=None
 def do_open(self,files,n,hint):
  self.do_activate()
  if files:self.select(files[0])
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Windows Bridge','org.frameos.WindowsBridge')
  w=Adw.ApplicationWindow(application=self,title='Windows Bridge',default_width=680,default_height=500)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar())
  page=Adw.PreferencesPage();g=Adw.PreferencesGroup(title='Run Windows applications',description='Wine provides compatibility, not a security sandbox. Run only trusted Windows programs.');page.add(g)
  self.path=Adw.ActionRow(title='Windows file',subtitle='No file selected');g.add(self.path)
  b=Gtk.Button(label='Browse',valign=Gtk.Align.CENTER);b.connect('clicked',self.browse,w);self.path.add_suffix(b)
  self.name=Adw.EntryRow(title='Wine prefix');self.name.set_text('default');g.add(self.name)
  self.hud=Gtk.Switch(valign=Gtk.Align.CENTER);row=Adw.ActionRow(title='MangoHud overlay');row.add_suffix(self.hud);g.add(row)
  self.performance=Gtk.Switch(valign=Gtk.Align.CENTER);row=Adw.ActionRow(title='GameMode');row.add_suffix(self.performance);g.add(row)
  for label,cb in [('Install DXVK into prefix',lambda *_:self.runtime('dxvk')),('Install VKD3D into prefix',lambda *_:self.runtime('vkd3d')),('Run selected file',self.run_file),('Wine configuration',lambda *_:self.run(['winecfg'])),('Installed programs',lambda *_:self.run(['wine','uninstaller'])),('Open prefix folder',self.open_prefix)]:
   b=Gtk.Button(label=label);b.connect('clicked',cb);g.add(b)
  self.status=Gtk.Label(wrap=True);root.append(page);root.append(self.status);page.set_vexpand(True);w.set_content(root);w.present()
 def select(self,file):
  p=file.get_path()
  if not p or pathlib.Path(p).suffix.lower() not in ('.exe','.msi') or not pathlib.Path(p).is_file():self.status.set_text('Select a local EXE or MSI file.');return
  self.file=p;self.path.set_subtitle(p);self.status.set_text('Ready. Nothing runs until you confirm.')
 def browse(self,b,w):
  d=Gtk.FileChooserNative.new('Select Windows application',w,Gtk.FileChooserAction.OPEN,'Select','Cancel')
  f=Gtk.FileFilter();f.set_name('Windows programs');f.add_pattern('*.[eE][xX][eE]');f.add_pattern('*.[mM][sS][iI]');d.add_filter(f)
  def done(dialog,response):
   if response==Gtk.ResponseType.ACCEPT:self.select(dialog.get_file())
   dialog.destroy()
  d.connect('response',done);d.show()
 def run_file(self,*a):
  if not self.file:self.status.set_text('Select a file first.');return
  path=self.file
  d=Adw.MessageDialog(transient_for=self.get_active_window(),heading='Run Windows application?',body='Only continue if you trust this file. Wine applications can access your user files.\n'+path)
  d.add_response('cancel','Cancel');d.add_response('run','Run');d.set_default_response('cancel');d.set_close_response('cancel')
  d.connect('response',lambda _,response:self.run(['wine','msiexec','/i',path] if path.lower().endswith('.msi') else ['wine',path]) if response=='run' else None);d.present()
 def runtime(self,verb):
  d=Adw.MessageDialog(transient_for=self.get_active_window(),heading='Install '+verb+'?',body='Winetricks will download components and modify the selected Wine prefix. Close applications using this prefix first. This does not modify Steam Proton prefixes.')
  d.add_response('cancel','Cancel');d.add_response('install','Install');d.set_default_response('cancel');d.set_close_response('cancel');d.connect('response',lambda _,v:self.run(['winetricks',verb]) if v=='install' else None);d.present()
 def run(self,argv):
  try:
   if os.getuid()==0:raise ValueError('Do not run Wine as root.')
   p=prefix(self.name.get_text().strip())
   if not shutil.which(argv[0]):raise ValueError('Wine is not installed.')
   env=dict(os.environ,WINEPREFIX=str(p))
   if argv[0]=='wine' and len(argv)>1 and argv[1].lower().endswith('.exe'):
    if self.hud.get_active():env['MANGOHUD']='1'
    if self.performance.get_active() and shutil.which('gamemoderun'):argv=['gamemoderun']+argv
   log=BASE/(p.name+'.log')
   with log.open('ab') as out:proc=subprocess.Popen(argv,env=env,stdout=out,stderr=subprocess.STDOUT)
   self.status.set_text('Started. Log: '+str(log))
   def poll():
    if proc.poll() is None:return True
    self.status.set_text('Process exited: '+str(proc.returncode)+' · '+str(log));return False
   GLib.timeout_add(1000,poll)
  except Exception as e:self.status.set_text(str(e))
 def open_prefix(self,*a):
  try:
   p=prefix(self.name.get_text().strip());p.mkdir(exist_ok=True);Gio.AppInfo.launch_default_for_uri(p.as_uri(),None)
  except Exception as e:self.status.set_text(str(e))
Bridge().run(sys.argv)
