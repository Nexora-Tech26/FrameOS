#!/usr/bin/python3
import sys,subprocess,gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
from frameui import setup,bubble
if 'boot=casper' not in open('/proc/cmdline').read().split():raise SystemExit(0)
class Welcome(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.LiveWelcome')
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  setup('Welcome to FrameOS','org.frameos.LiveWelcome')
  w=Adw.ApplicationWindow(application=self,title='Welcome to FrameOS',default_width=820,default_height=540)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=16);root.append(Adw.HeaderBar())
  body=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=20)
  for edge in ('top','bottom','start','end'):getattr(body,'set_margin_'+edge)(24)
  logo=Gtk.Image.new_from_icon_name('org.frameos.LiveWelcome');logo.set_pixel_size(88);body.append(logo)
  heading=Gtk.Label(label='Welcome to FrameOS');heading.add_css_class('title-1');body.append(heading)
  sub=Gtk.Label(label='Make your computer your own. Try the desktop or install FrameOS.',wrap=True);sub.add_css_class('dim-label');body.append(sub)
  cards=Gtk.Box(spacing=16,homogeneous=True);body.append(cards)
  for title,desc,icon,install in [('Try FrameOS','Explore the desktop without changing your disks.','computer-symbolic',False),('Install FrameOS','Set up your computer with FrameOS.','drive-harddisk-symbolic',True)]:
   col=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12);col.set_hexpand(True)
   im=Gtk.Image.new_from_icon_name(icon);im.set_pixel_size(48);col.append(im)
   label=Gtk.Label(label=title);label.add_css_class('title-2');col.append(label)
   label=Gtk.Label(label=desc,wrap=True,justify=Gtk.Justification.CENTER);col.append(label)
   b=Gtk.Button(label=title);b.add_css_class('pill')
   if install:b.add_css_class('suggested-action')
   b.connect('clicked',self.choose,w,install);col.append(b);cards.append(bubble(col))
  note=Gtk.Label(label='Before installing, back up your important files.',wrap=True);note.add_css_class('dim-label');body.append(note)
  root.append(body);w.set_content(root);w.present()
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
