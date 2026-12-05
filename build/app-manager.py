#!/usr/bin/python3
import gi,os,subprocess,threading
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from frameui import setup, window_content
from wine_apps import prefixes,prefix,scan,shortcut,remove_shortcut,set_profile,profiles,key,PROFILES
class Manager(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.ApplicationManager');self.generation=0
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Application Manager','org.frameos.ApplicationManager')
  w=Adw.ApplicationWindow(application=self,title='Application Manager',default_width=920,default_height=700)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar())
  page=Adw.PreferencesPage();page.set_vexpand(True);root.append(page)
  g=Adw.PreferencesGroup(title='Windows environments',description='Detected executables are candidates, not a verified list of installed products.');page.add(g)
  self.names=prefixes();self.choice=Adw.ComboRow(title='Wine prefix',model=Gtk.StringList.new(self.names));g.add(self.choice)
  self.new=Adw.EntryRow(title='New prefix name');g.add(self.new)
  for label,cb in [('Create environment',self.create),('Refresh apps',self.refresh),('Uninstall applications',lambda *_:self.command(['wine','uninstaller'])),('Repair / update Wine prefix',lambda *_:self.confirm('Update Wine configuration?','Close all programs in this prefix first.',lambda:self.command(['wineboot','-u']))),('Wine configuration',lambda *_:self.command(['winecfg']))]:
   b=Gtk.Button(label=label);b.connect('clicked',cb);g.add(b)
  self.runtime=Adw.ComboRow(title='Additional component',model=Gtk.StringList.new(['vcrun2022','corefonts','dxvk']));g.add(self.runtime)
  b=Gtk.Button(label='Install selected component');b.connect('clicked',lambda *_:self.confirm('Install component?','Winetricks downloads software and changes this Wine prefix.',lambda:self.command(['winetricks',['vcrun2022','corefonts','dxvk'][self.runtime.get_selected()]])));g.add(b)
  self.group=Adw.PreferencesGroup(title='Detected programs');page.add(self.group);self.rows=[]
  self.status=Gtk.Label(wrap=True);root.append(self.status);window_content(w,root);w.present()
  self.choice.connect('notify::selected',self.refresh);self.refresh()
 def name(self):
  i=self.choice.get_selected()
  if i>=len(self.names):raise ValueError('Select a Wine environment first')
  return self.names[i]
 def confirm(self,title,body,cb):
  d=Adw.MessageDialog(transient_for=self.get_active_window(),heading=title,body=body);d.add_response('cancel','Cancel');d.add_response('ok','Continue');d.set_default_response('cancel');d.set_close_response('cancel');d.connect('response',lambda _,r:cb() if r=='ok' else None);d.present()
 def command(self,args,name=None):
  try:
   if os.getuid()==0:raise ValueError('Do not run Wine as root')
   p=prefix(name or self.name());p.parent.mkdir(parents=True,exist_ok=True)
   proc=subprocess.Popen(args,env=dict(os.environ,WINEPREFIX=str(p)))
   self.status.set_text('Process started')
   def poll():
    if proc.poll() is None:return True
    self.status.set_text('Process exited: '+str(proc.returncode));self.refresh();return False
   GLib.timeout_add(1000,poll)
  except Exception as e:self.status.set_text(str(e))
 def create(self,*a):
  try:
   n=self.new.get_text().strip();p=prefix(n)
   if p.exists():raise ValueError('Prefix already exists')
   p.mkdir(parents=True,mode=0o700);self.names=prefixes();self.choice.set_model(Gtk.StringList.new(self.names));self.choice.set_selected(self.names.index(n));self.command(['wineboot','-i'],n)
  except Exception as e:self.status.set_text(str(e))
 def refresh(self,*a):
  self.generation+=1;generation=self.generation
  try:n=self.name()
  except ValueError as e:self.status.set_text(str(e));return
  for row in self.rows:self.group.remove(row)
  self.rows=[];self.status.set_text('Scanning…')
  def work():
   try:items=scan(n);error=''
   except Exception as e:items=[];error=str(e)
   def done():
    if generation!=self.generation:return False
    for rel in items:
     row=Adw.ExpanderRow(title=rel.rsplit('/',1)[-1],subtitle=rel);self.group.add(row);self.rows.append(row)
     options=['Global',*PROFILES];profile=Adw.ComboRow(title='Compatibility profile',model=Gtk.StringList.new(options));old=profiles().get(key(n,rel),'Global');profile.set_selected(options.index(old) if old in options else 0);profile.connect('notify::selected',lambda r,_,n=n,rel=rel:self.action(set_profile,n,rel,options[r.get_selected()]));row.add_row(profile)
     for label,fn in [('Run',lambda n,rel:subprocess.Popen(['/usr/local/bin/frameos-wine-launch',n,rel])),('Add to Start',shortcut),('Remove Start shortcut',remove_shortcut)]:
      sub=Adw.ActionRow(title=label);b=Gtk.Button(label=label,valign=Gtk.Align.CENTER);b.connect('clicked',lambda _,fn=fn,n=n,rel=rel:self.action(fn,n,rel));sub.add_suffix(b);row.add_row(sub)
    self.status.set_text(error or str(len(items))+' executable candidates');return False
   GLib.idle_add(done)
  threading.Thread(target=work,daemon=True).start()
 def action(self,fn,*args):
  try:fn(*args);self.status.set_text('Action completed')
  except Exception as e:self.status.set_text(str(e))
Manager().run(None)
