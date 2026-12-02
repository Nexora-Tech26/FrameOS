#!/usr/bin/python3
"""Frame Installer integration preview. No destructive backend requests."""
import http.client,json,socket,subprocess,threading,gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from frameui import setup,bubble
class UnixHTTP(http.client.HTTPConnection):
 def connect(self):
  self.sock=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)
  self.sock.settimeout(4)
  self.sock.connect('/run/subiquity/socket')
def backend_get(path):
 c=UnixHTTP('localhost',timeout=4)
 try:
  c.request('GET',path)
  response=c.getresponse()
  if response.status!=200:raise RuntimeError('HTTP '+str(response.status))
  return json.loads(response.read(4*1024*1024))
 finally:c.close()
class Installer(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.Installer')
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Frame Installer','org.frameos.Installer')
  w=Adw.ApplicationWindow(application=self,title='Frame Installer',default_width=950,default_height=620)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar(title_widget=Gtk.Label(label='Frame Installer')))
  main=Gtk.Box(spacing=12);main.add_css_class('frame-root');main.set_vexpand(True)
  sidebar=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12);sidebar.set_size_request(190,-1)
  logo=Gtk.Image.new_from_icon_name('frameos-installer');logo.set_pixel_size(64);sidebar.append(logo)
  heading=Gtk.Label(label='FrameOS 1.0');heading.add_css_class('title-2');sidebar.append(heading)
  self.stack=Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE);self.stack.set_hexpand(True);self.stack.set_vexpand(True)
  pages=[('Welcome','Welcome to FrameOS','Prepare your installation. No disks are modified by this preview.'),('Backend','Installation engine','Check the Ubuntu Subiquity service and read its status.'),('Storage','Storage discovery','Read the available disks reported by Subiquity. This screen does not partition or format them.'),('Install','Continue installation','Use the existing FrameOS installer for actual installation. Subiquity write operations are not enabled in this build.')]
  for i,(name,title,description) in enumerate(pages):
   b=Gtk.Button(label=str(i+1)+'   '+name);b.connect('clicked',lambda _,n=name:self.stack.set_visible_child_name(n));sidebar.append(b)
   content=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=16)
   title_label=Gtk.Label(label=title,xalign=0);title_label.add_css_class('title-1');content.append(title_label)
   desc=Gtk.Label(label=description,wrap=True,xalign=0);content.append(desc)
   if name=='Welcome':
    b=Gtk.Button(label='Get started');b.add_css_class('suggested-action');b.connect('clicked',lambda *_:self.stack.set_visible_child_name('Backend'));content.append(b)
   if name in ('Backend','Storage'):
    output=Gtk.Label(label='Not checked',wrap=True,xalign=0,selectable=True)
    scroll=Gtk.ScrolledWindow(vexpand=True);scroll.set_child(output);content.append(scroll)
    b=Gtk.Button(label='Check backend' if name=='Backend' else 'Discover disks')
    b.connect('clicked',self.probe,'/meta/status' if name=='Backend' else '/storage/v2',output);content.append(b)
   if name=='Install':
    b=Gtk.Button(label='Open existing installer (Calamares)');b.add_css_class('suggested-action');b.connect('clicked',self.launch);content.append(b)
    self.status=Gtk.Label(wrap=True);content.append(self.status)
   self.stack.add_named(content,name)
  main.append(bubble(sidebar,'frame-sidebar'));body=bubble(self.stack);body.set_hexpand(True);body.set_vexpand(True);main.append(body);root.append(main);w.set_content(root);w.present()
 def probe(self,b,path,label):
  b.set_sensitive(False);label.set_text('Checking…')
  def work():
   try:
    data=backend_get(path)
    if path=='/storage/v2':
     disks=data.get('disks',[]) if isinstance(data,dict) else []
     msg='\n'.join(str(d.get('path',d.get('id','Disk')))+' — '+str(round(d.get('size',0)/1e9,1))+' GB' for d in disks) or 'No disk data returned.'
    else:msg=json.dumps(data,indent=2,ensure_ascii=False)[:4000]
   except Exception as e:msg='Subiquity unavailable: '+str(e)+'\nThe current ISO uses Calamares.'
   def done():label.set_text(msg);b.set_sensitive(True);return False
   GLib.idle_add(done)
  threading.Thread(target=work,daemon=True).start()
 def launch(self,b):
  b.set_sensitive(False)
  try:p=subprocess.Popen(['/usr/local/bin/frameos-install-legacy'])
  except OSError as e:self.status.set_text(str(e));b.set_sensitive(True);return
  def poll():
   if p.poll() is None:return True
   b.set_sensitive(True);self.status.set_text('Installer exited with status '+str(p.returncode));return False
  GLib.timeout_add(500,poll)
if 'boot=casper' in open('/proc/cmdline').read().split():Installer().run(None)
