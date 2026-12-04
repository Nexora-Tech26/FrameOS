#!/usr/bin/python3
import gi,threading,subprocess
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from frameui import setup, window_content
from recovery_core import backup,list_backups,restore,safe,report,export_report,run
class Recovery(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.RecoveryCenter');self.busy=False
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Frame Recovery','org.frameos.RecoveryCenter')
  w=Adw.ApplicationWindow(application=self,title='Frame Recovery & System Health',default_width=920,default_height=720)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);root.append(Adw.HeaderBar())
  page=Adw.PreferencesPage();page.set_vexpand(True);root.append(page);self.buttons=[]
  g=Adw.PreferencesGroup(title='System health',description='Local diagnostics; reports can contain paths and device details. Review before sharing.');page.add(g)
  self.button(g,'Run diagnostics',lambda:self.work(report))
  self.button(g,'Export displayed report',lambda:self.work(lambda:export_report(self.last)))
  self.button(g,'Open Disks / SMART health',lambda:subprocess.Popen(['gnome-disks']))
  self.button(g,'Scan SMART-capable devices',lambda:self.work(lambda:run(['pkexec','/usr/local/lib/frameos/recovery-helper','disks'])))
  g=Adw.PreferencesGroup(title='Desktop recovery',description='Backups include selected dconf settings, not personal files or a complete system image.');page.add(g)
  self.button(g,'Create configuration backup',lambda:self.work(backup))
  self.names=list_backups();self.selection=Adw.ComboRow(title='Restore backup',model=Gtk.StringList.new(self.names));g.add(self.selection)
  self.button(g,'Restore selected backup',self.restore_selected)
  self.button(g,'Enable safe desktop',lambda:self.confirm('Enable safe desktop?','Back up settings and disable GNOME extensions for this account.',lambda:self.work(lambda:safe(True))))
  self.button(g,'Restore FrameOS layout',lambda:self.confirm('Restore FrameOS layout?','Re-enable the FrameOS desktop extension and select the FrameOS layout.',lambda:self.work(lambda:safe(False))))
  g=Adw.PreferencesGroup(title='Package maintenance');page.add(g)
  for label,action in [('Finish interrupted package configuration','configure'),('Repair dependencies (no package removal)','dependencies'),('Clean downloaded APT cache','clean')]:
   self.button(g,label,lambda label=label,action=action:self.confirm(label+'?','Administrator authorization required. Save work before package maintenance.',lambda:self.work(lambda:run(['pkexec','/usr/local/lib/frameos/recovery-helper',action]))))
  self.status=Gtk.Label(xalign=0,wrap=True);root.append(self.status)
  self.output=Gtk.TextView(editable=False,monospace=True,wrap_mode=Gtk.WrapMode.WORD_CHAR);sc=Gtk.ScrolledWindow(min_content_height=170);sc.set_child(self.output);root.append(sc);self.last=''
  window_content(w,root);w.present()
 def button(self,g,label,cb):
  b=Gtk.Button(label=label);b.connect('clicked',lambda *_:self.guard(cb));g.add(b);self.buttons.append(b)
 def guard(self,cb):
  try:cb()
  except Exception as e:self.status.set_text(str(e))
 def confirm(self,title,body,cb):
  d=Adw.MessageDialog(transient_for=self.get_active_window(),heading=title,body=body);d.add_response('cancel','Cancel');d.add_response('ok','Continue');d.set_default_response('cancel');d.set_close_response('cancel');d.connect('response',lambda _,r:self.guard(cb) if r=='ok' else None);d.present()
 def restore_selected(self):
  i=self.selection.get_selected()
  if i>=len(self.names):self.status.set_text('No backup selected');return
  n=self.names[i];self.confirm('Restore settings?','Current settings will be backed up first.',lambda:self.work(lambda:'Previous settings saved at '+str(restore(n))))
 def work(self,fn):
  if self.busy:return
  self.busy=True;self.status.set_text('Working…')
  for b in self.buttons:b.set_sensitive(False)
  def task():
   try:out=str(fn() or 'Completed');ok=True
   except Exception as e:out=str(e);ok=False
   def done():
    self.busy=False;self.last=out;self.output.get_buffer().set_text(out);self.status.set_text('Completed' if ok else 'Failed')
    self.names=list_backups();self.selection.set_model(Gtk.StringList.new(self.names))
    for b in self.buttons:b.set_sensitive(True)
    return False
   GLib.idle_add(done)
  threading.Thread(target=task,daemon=True).start()
Recovery().run(None)
