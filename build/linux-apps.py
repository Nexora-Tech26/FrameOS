#!/usr/bin/python3
import gi,os,pathlib,re,hashlib,shutil,subprocess,threading,sys
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,Gio,GLib
from frameui import setup,bubble
DATA=pathlib.Path(GLib.get_user_data_dir())
APPS=DATA/'applications'
IMAGES=DATA/'frameos'/'appimages'
def execute(args,timeout=30):
 try:
  p=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
  return p.returncode,(p.stdout+p.stderr).strip()
 except Exception as e:return 1,str(e)
def quote_exec(s):
 return '"'+s.replace('\\','\\\\').replace('"','\\"').replace('$','\\$').replace('`','\\`').replace('%','%%')+'"'
def integrate(path):
 src=pathlib.Path(path)
 if not src.is_file():raise ValueError('File not found')
 with src.open('rb') as f:
  header=f.read(11)
 if not (header.startswith(b'\x7fELF') and header[8:10]==b'AI' and header[10] in (1,2)):raise ValueError('Invalid AppImage header')
 name=re.sub(r'[^A-Za-z0-9 ._-]','_',src.stem)[:100] or 'AppImage'
 h=hashlib.sha256()
 with src.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 ident='frameos-appimage-'+h.hexdigest()[:20]
 IMAGES.mkdir(parents=True,exist_ok=True);APPS.mkdir(parents=True,exist_ok=True)
 target=IMAGES/(ident+'.AppImage');tmp=target.with_suffix('.tmp')
 shutil.copyfile(src,tmp);tmp.chmod(0o700);os.replace(tmp,target)
 entry=APPS/(ident+'.desktop')
 entry.write_text('[Desktop Entry]\nType=Application\nName='+name+'\nExec='+quote_exec(str(target))+'\nIcon=application-x-executable\nTerminal=false\nCategories=Utility;\n')
 execute(['update-desktop-database',str(APPS)])
 return name
class Apps(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.LinuxApps',flags=Gio.ApplicationFlags.HANDLES_OPEN);self.busy=False;self.path=None
 def do_open(self,files,n,hint):
  self.do_activate()
  if files:self.select(files[0])
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Linux Applications','org.frameos.LinuxApps')
  w=Adw.ApplicationWindow(application=self,title='Linux Applications',default_width=850,default_height=620)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar(title_widget=Gtk.Label(label='Linux Applications')))
  main=Gtk.Box(spacing=12);main.add_css_class('frame-root');main.set_vexpand(True)
  side=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12);stack=Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE);stack.set_vexpand(True)
  for n in ('Install','Installed','Permissions'):
   b=Gtk.Button(label=n);b.connect('clicked',lambda _,name=n:stack.set_visible_child_name(name));side.append(b)
  self.stack=stack
  main.append(bubble(side,'frame-sidebar'));body=bubble(stack);body.set_hexpand(True);main.append(body)
  for name in ('Install','Installed','Permissions'):
   page=Adw.PreferencesPage();g=Adw.PreferencesGroup(title=name);page.add(g);stack.add_named(page,name)
   if name=='Install':
    self.selected=Adw.ActionRow(title='Local package',subtitle='Choose DEB, AppImage, Flatpak bundle or reference');g.add(self.selected)
    b=Gtk.Button(label='Browse',valign=Gtk.Align.CENTER);b.connect('clicked',self.browse,w);self.selected.add_suffix(b)
    b=Gtk.Button(label='Install / Integrate');b.add_css_class('suggested-action');b.connect('clicked',self.install_file);g.add(b)
    for title,desc,cmd in [('GNOME Software','Browse applications and manage packages',['gnome-software']),('Snap Store','Browse Snap applications',['xdg-open','https://snapcraft.io/store']),('Flathub','Browse Flatpak applications',['xdg-open','https://flathub.org'])]:
     row=Adw.ActionRow(title=title,subtitle=desc);b=Gtk.Button(label='Open',valign=Gtk.Align.CENTER);b.connect('clicked',lambda _,c=cmd:self.launch(c));row.add_suffix(b);g.add(row)
   elif name=='Installed':
    self.installed=Adw.PreferencesGroup(title='Installed applications');page.add(self.installed)
    self.rows=[]
    b=Gtk.Button(label='Refresh application list');b.connect('clicked',self.refresh);g.add(b)
   else:
    self.appid=Adw.EntryRow(title='Flatpak application ID');g.add(self.appid)
    for title,action in [('Inspect permissions','show'),('Disable network access','network'),('Reset user overrides','reset')]:
     b=Gtk.Button(label=title);b.connect('clicked',lambda _,a=action:self.permission(a));g.add(b)
    self.perm=Gtk.Label(wrap=True,selectable=True,xalign=0);g.add(self.perm)
  self.status=Gtk.Label(wrap=True);root.append(main);root.append(self.status);w.set_content(root);w.present()
 def launch(self,args):
  try:subprocess.Popen(args)
  except OSError as e:self.status.set_text(str(e))
 def select(self,file):
  p=file.get_path()
  self.path=None;self.selected.set_subtitle('No valid package selected')
  if not p or not pathlib.Path(p).is_file() or pathlib.Path(p).suffix.lower() not in ('.deb','.appimage','.flatpak','.flatpakref'):
   self.status.set_text('Select a supported local package.');return
  self.path=p;self.selected.set_subtitle(p);self.stack.set_visible_child_name('Install')
 def browse(self,b,w):
  d=Gtk.FileChooserNative.new('Choose package',w,Gtk.FileChooserAction.OPEN,'Select','Cancel')
  f=Gtk.FileFilter();f.set_name('Linux applications')
  for p in ('*.deb','*.AppImage','*.appimage','*.flatpak','*.flatpakref'):f.add_pattern(p)
  d.add_filter(f)
  def done(dialog,response):
   if response==Gtk.ResponseType.ACCEPT:self.select(dialog.get_file())
   dialog.destroy()
  d.connect('response',done);d.show()
 def confirm(self,title,body,callback):
  d=Adw.MessageDialog(transient_for=self.get_active_window(),heading=title,body=body)
  d.add_response('cancel','Cancel');d.add_response('apply','Continue');d.set_default_response('cancel');d.set_close_response('cancel')
  d.connect('response',lambda _,r:callback() if r=='apply' else None);d.present()
 def work(self,fn,done=None):
  if self.busy:return
  self.busy=True;self.status.set_text('Working…')
  def task():
   try:rc,msg=fn()
   except Exception as e:rc,msg=1,str(e)
   def finish():
    self.busy=False;self.status.set_text(('Completed: ' if rc==0 else 'Failed: ')+msg[-500:])
    if done:done(rc,msg)
    return False
   GLib.idle_add(finish)
  threading.Thread(target=task,daemon=True).start()
 def install_file(self,*a):
  if not self.path:return
  p=self.path;ext=pathlib.Path(p).suffix.lower()
  if ext=='.deb':
   self.confirm('Open package installer?','Install only trusted packages. GNOME Software handles authorization and dependencies.',lambda:self.launch(['gnome-software','--local-filename='+p]))
  elif ext=='.appimage':
   self.confirm('Integrate AppImage?','Copy into your user application folder and create a Start menu entry. The application will not run automatically.',lambda:self.work(lambda:(0,integrate(p))))
  else:
   self.confirm('Install Flatpak?','Install this package for the current user. Review its source and requested permissions.',lambda:self.work(lambda:execute(['flatpak','install','--user','--noninteractive','-y',p],1800)))
 def refresh(self,*a):
  if self.busy:return
  for row in self.rows:self.installed.remove(row)
  self.rows=[]
  def scan():
   records=[]
   rc,out=execute(['flatpak','list','--app','--columns=application,name,installation'])
   if rc==0:
    for l in out.splitlines():
     cols=l.split('\t')
     if len(cols)>=3:records.append((cols[1],cols[0],cols[2]))
   for f in sorted(APPS.glob('frameos-appimage-*.desktop')):
    target=IMAGES/(f.stem+'.AppImage')
    if target.is_file():records.append((next((l[5:] for l in f.read_text().splitlines() if l.startswith('Name=')),f.stem),f.stem,'appimage'))
   rc,out=execute(['snap','list'])
   if rc==0:
    for l in out.splitlines()[1:]:
     cols=l.split()
     if cols:records.append((cols[0],cols[0],'snap'))
   return 0,records
  self.busy=True
  def task():
   try:_,records=scan();error=''
   except Exception as exc:records=[];error=str(exc)
   def done():
    self.busy=False
    for name,ident,scope in records:
     row=Adw.ActionRow(title=name,subtitle=scope+' · '+ident)
     if scope in ('user','appimage'):
      b=Gtk.Button(label='Remove',valign=Gtk.Align.CENTER);b.connect('clicked',lambda _,i=ident,s=scope:self.remove_app(i,s));row.add_suffix(b)
     self.installed.add(row);self.rows.append(row)
    self.status.set_text(error or str(len(records))+' Flatpak, Snap and integrated AppImage entries. System DEB packages are managed in GNOME Software.');return False
   GLib.idle_add(done)
  threading.Thread(target=task,daemon=True).start()
 def remove_app(self,ident,scope):
  def remove():
   if scope=='user':return execute(['flatpak','uninstall','--user','--noninteractive','-y',ident],1800)
   if not re.fullmatch(r'frameos-appimage-[a-f0-9]{20}',ident):return 1,'Invalid entry'
   (APPS/(ident+'.desktop')).unlink(missing_ok=True);(IMAGES/(ident+'.AppImage')).unlink(missing_ok=True)
   execute(['update-desktop-database',str(APPS)]);return 0,'AppImage removed'
  self.confirm('Remove '+ident+'?','Application data is not deleted.',lambda:self.work(remove,lambda *_:self.refresh()))
 def permission(self,action):
  ident=self.appid.get_text().strip()
  if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*(?:\.[A-Za-z0-9_-]+){2,}',ident):self.status.set_text('Enter a valid Flatpak application ID.');return
  if action=='show':
   self.work(lambda:execute(['flatpak','info','--show-permissions',ident]),lambda _,msg:self.perm.set_text(msg));return
  args=['flatpak','override','--user','--unshare=network',ident] if action=='network' else ['flatpak','override','--user','--reset',ident]
  self.confirm('Change Flatpak permissions?','Applies to this application for your user account. Restart the application afterward.',lambda:self.work(lambda:execute(args)))
Apps().run(sys.argv)
