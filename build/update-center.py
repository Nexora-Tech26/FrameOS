#!/usr/bin/python3
import gi,os,subprocess,threading,shutil,pathlib,urllib.request,json
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from frameui import setup, window_content
from update_core import packages,flatpaks,history,version,command
class Center(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.UpdateCenter');self.busy=False
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Frame Update Center','org.frameos.UpdateCenter')
  w=Adw.ApplicationWindow(application=self,title='Frame Update Center',default_width=920,default_height=700)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar())
  page=Adw.PreferencesPage();page.set_vexpand(True);root.append(page)
  g=Adw.PreferencesGroup(title='System updates',description='FrameOS Part '+version()+' · Ubuntu APT packages');page.add(g)
  self.summary=Adw.ActionRow(title='Available updates',subtitle='Not checked');g.add(self.summary)
  self.details=Gtk.Label(xalign=0,wrap=True,selectable=True);g.add(self.details)
  self.buttons=[]
  for label,cb in [('Check for updates',lambda:self.work(self.check)),('Refresh package index',lambda:self.privileged('refresh')),('Install system updates',lambda:self.confirm('Install system updates?','APT will update packages from configured repositories. Save your work first.',lambda:self.privileged('upgrade')))]:
   self.button(g,label,cb)
  g=Adw.PreferencesGroup(title='Application updates',description='Flatpak applications and GNOME Software');page.add(g)
  self.button(g,'Check Flatpak updates',lambda:self.work(lambda:flatpaks() or 'No user Flatpak updates reported'))
  self.button(g,'Update user Flatpak apps',lambda:self.confirm('Update Flatpak applications?','Updates installed user applications from configured remotes.',lambda:self.work(lambda:command(['flatpak','update','--user','-y'],3600))))
  self.button(g,'Open GNOME Software',lambda:subprocess.Popen(['gnome-software']))
  g=Adw.PreferencesGroup(title='Hardware & drivers',description='Ubuntu hardware detection and recommended drivers');page.add(g)
  self.button(g,'Detect GPU and recommended drivers',lambda:self.work(lambda:command(['lspci','-nnk'])+'\n'+command(['ubuntu-drivers','devices'],120)))
  self.button(g,'Install recommended proprietary drivers',lambda:self.confirm('Install recommended drivers?','Ubuntu selects applicable drivers. A reboot or Secure Boot enrollment may be needed.',lambda:self.privileged('drivers')))
  g=Adw.PreferencesGroup(title='FrameOS releases & history');page.add(g)
  self.button(g,'Check published FrameOS release',lambda:self.work(self.release))
  self.button(g,'Open release downloads',lambda:subprocess.Popen(['xdg-open','https://github.com/Nexora-Tech26/FrameOS/releases']))
  self.button(g,'Show APT history',lambda:self.work(history))
  self.button(g,'Check reboot requirement',lambda:self.work(lambda:'Restart required' if pathlib.Path('/run/reboot-required').exists() else 'No APT reboot flag'))
  self.status=Gtk.Label(wrap=True,xalign=0);root.append(self.status)
  self.output=Gtk.TextView(editable=False,monospace=True,wrap_mode=Gtk.WrapMode.WORD_CHAR);scroll=Gtk.ScrolledWindow(min_content_height=130,max_content_height=220);scroll.set_child(self.output);root.append(scroll)
  window_content(w,root);w.present()
 def button(self,g,label,cb):
  b=Gtk.Button(label=label);b.connect('clicked',lambda *_:self.safe(cb));g.add(b);self.buttons.append(b)
 def safe(self,cb):
  try:cb()
  except Exception as e:self.status.set_text(str(e))
 def confirm(self,title,body,cb):
  d=Adw.MessageDialog(transient_for=self.get_active_window(),heading=title,body=body);d.add_response('cancel','Cancel');d.add_response('ok','Continue');d.set_default_response('cancel');d.set_close_response('cancel');d.connect('response',lambda _,r:self.safe(cb) if r=='ok' else None);d.present()
 def work(self,fn):
  if self.busy:return
  self.busy=True;self.status.set_text('Working…')
  for b in self.buttons:b.set_sensitive(False)
  def task():
   try:out=fn();ok=True
   except Exception as e:out=str(e);ok=False
   def done():
    self.busy=False
    for b in self.buttons:b.set_sensitive(True)
    self.status.set_text('Completed' if ok else 'Failed');self.output.get_buffer().set_text(str(out));return False
   GLib.idle_add(done)
  threading.Thread(target=task,daemon=True).start()
 def check(self):
  rows=packages();security=sum(r[3] for r in rows)
  def display():
   self.summary.set_subtitle(str(len(rows))+' packages · '+str(security)+' security-labelled');self.details.set_text('\n'.join(r[0]+'  '+r[2] for r in rows[:12]));return False
  GLib.idle_add(display)
  return '\n'.join('  '.join(r[:3])+(' [security]' if r[3] else '') for r in rows) or 'No upgrade candidates in local package index.'
 def privileged(self,action):
  self.work(lambda:command(['pkexec','/usr/local/lib/frameos/update-helper',action],3600))
 def release(self):
  req=urllib.request.Request('https://api.github.com/repos/Nexora-Tech26/FrameOS/releases/latest',headers={'User-Agent':'FrameOS-Update-Center'})
  try:
   with urllib.request.urlopen(req,timeout=15) as response:data=json.load(response)
   return 'Published release: '+str(data.get('tag_name','Unknown'))+'\n'+str(data.get('html_url',''))+'\nInstalled Part: '+version()+'\nRelease comparison and in-place FrameOS updates require a signed component repository.'
  except Exception as e:raise RuntimeError('No published release could be retrieved: '+str(e))
Center().run(None)
