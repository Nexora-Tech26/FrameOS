#!/usr/bin/python3
import sys,subprocess,gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from frameui import setup,bubble, window_content
if 'boot=casper' not in open('/proc/cmdline').read().split():raise SystemExit(0)
class Welcome(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.LiveWelcome')
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Welcome to FrameOS','org.frameos.LiveWelcome')
  w=Adw.ApplicationWindow(application=self,title='Welcome to FrameOS',default_width=620,default_height=470)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=16);root.append(Adw.HeaderBar())
  body=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=16)
  for edge in ('top','bottom','start','end'):getattr(body,'set_margin_'+edge)(24)
  logo=Gtk.Image.new_from_icon_name('org.frameos.LiveWelcome');logo.set_pixel_size(56);body.append(logo)
  heading=Gtk.Label(label='Welcome to FrameOS');heading.add_css_class('title-1');body.append(heading)
  sub=Gtk.Label(label='A familiar desktop, refined.',wrap=True);sub.add_css_class('dim-label');body.append(sub)
  choices=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8);choices.add_css_class('frame-welcome-choices');body.append(choices)
  for title,desc,icon,install in [('Try FrameOS','Explore without changing your disks.','computer-symbolic',False),('Install FrameOS','Set up FrameOS on this computer.','drive-harddisk-symbolic',True)]:
   row=Gtk.Box(spacing=12);row.add_css_class('frame-welcome-row')
   im=Gtk.Image.new_from_icon_name(icon);im.set_pixel_size(28);row.append(im)
   labels=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=3,hexpand=True)
   label=Gtk.Label(label=title,xalign=0);label.add_css_class('heading');labels.append(label)
   label=Gtk.Label(label=desc,xalign=0,wrap=True);label.add_css_class('dim-label');labels.append(label);row.append(labels)
   button=Gtk.Button(label='Install' if install else 'Try',valign=Gtk.Align.CENTER)
   if install:button.add_css_class('suggested-action')
   button.connect('clicked',self.choose,w,install);row.append(button);choices.append(row)
  note=Gtk.Label(label='Before installing, back up your important files.',wrap=True);note.add_css_class('dim-label');body.append(note)
  root.append(body);window_content(w,root);w.present()
 def choose(self,b,w,install):
  if not install:w.close();return
  b.set_sensitive(False)
  try:p=subprocess.Popen(['/usr/local/bin/frameos-install'])
  except OSError as e:
   b.set_sensitive(True);self.error(w,str(e));return
  def poll():
   if p.poll() is None:return True
   b.set_sensitive(True)
   if p.returncode==0:w.close()
   else:self.error(w,'The installer exited with code '+str(p.returncode)+'. See ~/.local/state/frameos-installer.log.')
   return False
  GLib.timeout_add(500,poll)
 def error(self,w,message):
  d=Adw.MessageDialog(transient_for=w,heading='Installer could not complete',body=message)
  d.add_response('close','Close');d.present()
Welcome().run(sys.argv)
