import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import St from 'gi://St';

const PREFIX='org.mpris.MediaPlayer2.';
export class ActivityCard {
 constructor(){
  this.actor=new St.BoxLayout({vertical:true,style_class:'frame-connected-card',visible:false});
  this.label=new St.Label({text:'',style_class:'frame-section'});this.actor.add_child(this.label);
  this.button=new St.Button({label:'Play / Pause',style_class:'frame-action',can_focus:true});this.actor.add_child(this.button);
  this.alive=true;this.allowed=true;this.player=null;this.pending=false;this.cancel=new Gio.Cancellable();
  this.button.connect('clicked',()=>{if(this.player)this.player.call('PlayPause',null,Gio.DBusCallFlags.NONE,2000,this.cancel,(p,r)=>{try{p.call_finish(r);}catch(e){if(this.alive)console.warn('Frame Activity: '+e.message);}});});
  this.timer=GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT,3,()=>{if(this.actor.get_parent()?.visible&&this.allowed)this.refresh();return GLib.SOURCE_CONTINUE;});
 }
 setAllowed(allowed){this.allowed=allowed;this.actor.visible=allowed&&!!this.player;if(allowed)this.refresh();}
 refresh(){
  if(!this.alive||this.pending)return;this.pending=true;
  Gio.DBus.session.call('org.freedesktop.DBus','/org/freedesktop/DBus','org.freedesktop.DBus','ListNames',null,new GLib.VariantType('(as)'),Gio.DBusCallFlags.NONE,2000,this.cancel, (bus,res)=>{
   if(!this.alive)return;
   try{const [names]=bus.call_finish(res).deep_unpack();this.inspect(names.filter(n=>n.startsWith(PREFIX)).sort().slice(0,12),0,null);}
   catch(e){this.finish(null);}
  });
 }
 inspect(names,i,fallback){
  if(!this.alive)return;
  if(i>=names.length){this.finish(fallback);return;}
  Gio.DBusProxy.new_for_bus(Gio.BusType.SESSION,Gio.DBusProxyFlags.DO_NOT_AUTO_START,null,names[i],'/org/mpris/MediaPlayer2','org.mpris.MediaPlayer2.Player',this.cancel,(_o,r)=>{
   if(!this.alive)return;
   try{const p=Gio.DBusProxy.new_for_bus_finish(r);const status=p.get_cached_property('PlaybackStatus')?.deep_unpack();if(p.get_name_owner()&&status==='Playing'){this.finish(p);return;}if(p.get_name_owner()&&status==='Paused'&&!fallback)fallback=p;}catch(e){}
   this.inspect(names,i+1,fallback);
  });
 }
 finish(p){
  if(!this.alive)return;this.pending=false;this.player=p;this.actor.visible=this.allowed&&!!p;if(!p)return;
  const meta=p.get_cached_property('Metadata')?.deep_unpack()??{};
  const unpack=v=>v?.deep_unpack?.()??v;
  const title=String(unpack(meta['xesam:title'])??'Media player').slice(0,70);
  const status=p.get_cached_property('PlaybackStatus')?.deep_unpack();
  this.label.text=(status==='Playing'?'Playing: ':'Paused: ')+title;
  this.button.label=status==='Playing'?'Pause':'Play';
  this.button.reactive=Boolean(p.get_cached_property('CanControl')?.deep_unpack()&&p.get_cached_property(status==='Playing'?'CanPause':'CanPlay')?.deep_unpack());
 }
 destroy(){this.alive=false;this.cancel.cancel();if(this.timer)GLib.source_remove(this.timer);this.player=null;this.actor.destroy();}
}
