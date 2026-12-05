#!/usr/bin/python3
import gi,subprocess,threading,json,pathlib,re
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from frameui import setup, window_content
class Images(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.ImageManager');self.generation=0
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Disk Images','org.frameos.ImageManager')
  w=Adw.ApplicationWindow(application=self,title='FrameOS Disk Images',default_width=760,default_height=540)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar())
  page=Adw.PreferencesPage();page.set_vexpand(True);root.append(page)
  g=Adw.PreferencesGroup(title='Disk images',description='Images are mounted read-only. Use GNOME Disks for safe unmount and detach.');page.add(g)
  for label,cb in [('Mount image',lambda *_:self.pick(w)),('Refresh mounted images',self.refresh),('Manage / eject in Disks',lambda *_:subprocess.Popen(['gnome-disks']))]:
   b=Gtk.Button(label=label);b.connect('clicked',cb);g.add(b)
  self.group=Adw.PreferencesGroup(title='Mounted image volumes');page.add(self.group);self.rows=[]
  self.status=Gtk.Label(wrap=True);root.append(self.status);window_content(w,root);w.present();self.refresh()
 def pick(self,w):
  d=Gtk.FileChooserNative.new('Choose disk image',w,Gtk.FileChooserAction.OPEN,'Mount','Cancel')
  f=Gtk.FileFilter();f.set_name('Disk images')
  for pat in ('*.[dD][mM][gG]','*.[iI][sS][oO]'):f.add_pattern(pat)
  d.add_filter(f)
  def done(dialog,response):
   if response==Gtk.ResponseType.ACCEPT:
    p=dialog.get_file().get_path()
    if p:
     proc=subprocess.Popen(['/usr/local/bin/frameos-mount-image',p])
     def poll():
      if proc.poll() is None:return True
      self.refresh();return False
     GLib.timeout_add(1000,poll)
   dialog.destroy()
  d.connect('response',done);d.show()
 def refresh(self,*a):
  self.generation+=1;generation=self.generation
  for row in self.rows:self.group.remove(row)
  self.rows=[];self.status.set_text('Checking mounted images…')
  def work():
   try:
    data=json.loads(subprocess.check_output(['lsblk','-J','-p','-o','NAME,TYPE,FSTYPE,MOUNTPOINT,LABEL'],text=True))
    items=[]
    def visit(nodes,loop=False):
     for x in nodes:
      active=loop or x['type']=='loop'
      m=x.get('mountpoint')
      if active and m and x.get('fstype') not in ('squashfs',) and not m.startswith('/snap/'):items.append((x.get('label') or x['name'],m,x['name']))
      visit(x.get('children',[]),active)
    visit(data['blockdevices']);err=''
   except Exception as e:items=[];err=str(e)
   def done():
    if generation!=self.generation:return False
    for row in self.rows:self.group.remove(row)
    self.rows=[]
    for title,m,device in items:
     row=Adw.ActionRow(title=title,subtitle=device+' · '+m)
     b=Gtk.Button(label='Open in Files',valign=Gtk.Align.CENTER);b.connect('clicked',lambda _,m=m:subprocess.Popen(['nautilus',m]));row.add_suffix(b);self.group.add(row);self.rows.append(row)
    self.status.set_text(err or str(len(items))+' mounted loop volumes');return False
   GLib.idle_add(done)
  threading.Thread(target=work,daemon=True).start()
Images().run(None)
