#!/usr/bin/python3
import time,subprocess,gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,GLib
class Clock(Adw.Application):
 def __init__(self):super().__init__(application_id='org.frameos.ActivityClock');self.started=None;self.deadline=None
 def publish(self,*args):subprocess.run(['/usr/local/bin/frameos-activity',*args],check=False)
 def do_activate(self):
  if self.get_active_window():self.get_active_window().present();return
  w=Adw.ApplicationWindow(application=self,title='Activity Clock',default_width=440,default_height=320)
  root=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=16);root.append(Adw.HeaderBar())
  self.display=Gtk.Label(label='00:00');self.display.add_css_class('title-1');root.append(self.display)
  self.minutes=Gtk.SpinButton.new_with_range(1,1440,1);self.minutes.set_value(5);root.append(self.minutes)
  for label,cb in [('Start timer (minutes)',self.timer),('Start stopwatch',self.stopwatch),('Stop / reset',self.stop)]:
   b=Gtk.Button(label=label);b.connect('clicked',cb);root.append(b)
  w.set_content(root);w.connect('close-request',lambda *_:self.closing());GLib.timeout_add_seconds(1,self.tick);w.present()
 def timer(self,*a):
  self.stop();s=int(self.minutes.get_value())*60;self.deadline=time.monotonic()+s;self.publish('clock','--kind','timer','--label','Timer','--seconds',str(s),'--ttl',str(s));self.tick()
 def stopwatch(self,*a):
  self.stop();self.started=time.monotonic();self.publish('clock','--kind','stopwatch','--label','Stopwatch','--elapsed','0','--ttl','86400');self.tick()
 def stop(self,*a):
  self.started=self.deadline=None;self.publish('clock','--clear');self.display.set_text('00:00')
 def tick(self):
  if self.deadline is not None:
   s=max(0,int(self.deadline-time.monotonic()+.999))
   if not s:self.stop();self.display.set_text('Time is up!')
  elif self.started is not None:s=int(time.monotonic()-self.started)
  else:return True
  if self.deadline is not None or self.started is not None:self.display.set_text(f'{s//60:02}:{s%60:02}')
  return True
 def closing(self):self.stop();return False
Clock().run(None)
