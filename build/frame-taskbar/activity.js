import St from 'gi://St';
import {ActivityProviders} from './activity-providers.js';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Clutter from 'gi://Clutter';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {isOpen,showPanel,hidePanel,resetMotion,appear} from './motion.js';
const PREFIX='org.mpris.MediaPlayer2.';
const PATH='/org/mpris/MediaPlayer2';
const IFACE='org.mpris.MediaPlayer2.Player';
export class Activity {
 constructor(closeOthers=()=>{}){
  this._closeOthers=closeOthers;
  this._players=new Map();this._pending=new Set();this._alive=true;this._deadline=0;this._finished=false;
  this.actor=new St.Button({style_class:'frame-activity',can_focus:true,accessible_name:'Activity',visible:false});
  const line=new St.BoxLayout({style_class:'frame-activity-line'});
  this._icon=new St.Icon({icon_name:'audio-x-generic-symbolic',icon_size:18});
  this._label=new St.Label({text:'',y_align:Clutter.ActorAlign.CENTER});
  line.add_child(this._icon);line.add_child(this._label);this.actor.set_child(line);
  this.actor.connect('clicked',()=>this.toggle());
  this.panel=new St.BoxLayout({vertical:true,style_class:'frame-activity-panel',visible:false,reactive:true});
  this._title=new St.Label({style_class:'frame-heading',text:'Activity'});this.panel.add_child(this._title);
  this._detail=new St.Label({style_class:'frame-section',text:''});this.panel.add_child(this._detail);
  this._controls=new St.BoxLayout({style_class:'frame-footer'});this.panel.add_child(this._controls);
  this._mediaButtons=[];
  for(const [label,method] of [['Previous','Previous'],['Play / Pause','PlayPause'],['Next','Next']]){
   const b=new St.Button({label,style_class:'frame-action',can_focus:true});b.connect('clicked',()=>this._command(method));this._controls.add_child(b);this._mediaButtons.push(b);
  }
  const timer=new St.BoxLayout({style_class:'frame-footer'});this.panel.add_child(timer);
  for(const [label,min] of [['1 min',1],['5 min',5],['25 min',25],['Cancel',0]]){
   const b=new St.Button({label,style_class:'frame-action',can_focus:true});b.connect('clicked',()=>{this._deadline=min?GLib.get_monotonic_time()+min*60*1000000:0;this._finished=false;this._refresh();});timer.add_child(b);
  }
  this.panel.connect('key-press-event',(_a,e)=>{if(e.get_key_symbol()===Clutter.KEY_Escape){this.hide();return Clutter.EVENT_STOP;}return Clutter.EVENT_PROPAGATE;});
  Main.uiGroup.add_child(this.panel);this.panel.hide();
  this._bus=Gio.DBus.session;
  this._subscription=this._bus.signal_subscribe('org.freedesktop.DBus','org.freedesktop.DBus','NameOwnerChanged','/org/freedesktop/DBus',null,Gio.DBusSignalFlags.NONE,(_c,_s,_p,_i,_n,v)=>{
   const [name,oldOwner,newOwner]=v.deep_unpack();if(!name.startsWith(PREFIX))return;
   if(oldOwner)this._remove(name);if(newOwner)this._add(name);
  });
  this._bus.call('org.freedesktop.DBus','/org/freedesktop/DBus','org.freedesktop.DBus','ListNames',null,new GLib.VariantType('(as)'),Gio.DBusCallFlags.NONE,3000,null,(c,res)=>{
   try{const [names]=c.call_finish(res).deep_unpack();if(this._alive)for(const n of names)if(n.startsWith(PREFIX))this._add(n);}catch(e){if(this._alive)console.warn('Frame Activity: '+e.message);}
  });
  this._tick=GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT,1,()=>{this._refresh();return GLib.SOURCE_CONTINUE;});
  this._providers=new ActivityProviders();this._refresh();
 }
 _add(name){
  if(!this._alive||this._players.has(name)||this._pending.has(name))return;
  this._pending.add(name);
  Gio.DBusProxy.new(this._bus,Gio.DBusProxyFlags.DO_NOT_AUTO_START,null,name,PATH,IFACE,null,(_s,res)=>{
   try{const proxy=Gio.DBusProxy.new_finish(res);if(!this._alive||!this._pending.delete(name)||!proxy.get_name_owner())return;
    const id=proxy.connect('g-properties-changed',()=>this._refresh());
    this._players.set(name,{proxy,id});this._refresh();
   }catch(e){this._pending.delete(name);if(this._alive)console.warn('Frame Activity player: '+e.message);}
  });
 }
 _remove(name){this._pending.delete(name);const p=this._players.get(name);if(p){p.proxy.disconnect(p.id);this._players.delete(name);}this._refresh();}
 _prop(p,key){return p?.get_cached_property(key)?.deep_unpack();}
 _command(method){const p=this._selected;if(!p)return;p.call(method,null,Gio.DBusCallFlags.NONE,3000,null,(obj,res)=>{try{obj.call_finish(res);}catch(e){if(this._alive)console.warn('Frame Activity command: '+e.message);}});}
 _refresh(){
  if(!this._alive)return;
  const players=[...this._players.values()].map(x=>x.proxy);
  this._selected=players.find(p=>this._prop(p,'PlaybackStatus')==='Playing')??players.find(p=>this._prop(p,'PlaybackStatus')==='Paused')??null;
  const p=this._selected;
  if(this._deadline&&GLib.get_monotonic_time()>=this._deadline){this._deadline=0;this._finished=true;Main.notify('Frame Activity','Timer finished');}
  const seconds=this._deadline?Math.max(0,Math.ceil((this._deadline-GLib.get_monotonic_time())/1000000)):0;
  const time=String(Math.floor(seconds/60))+':'+String(seconds%60).padStart(2,'0');
  const meta=this._prop(p,'Metadata')??{};const unwrap=x=>x?.deep_unpack?x.deep_unpack():x;
  const title=String(unwrap(meta['xesam:title'])??'Media playback');const artists=unwrap(meta['xesam:artist']);const artist=Array.isArray(artists)?artists.join(', '):'';
  const playing=this._prop(p,'PlaybackStatus')==='Playing';
  const external=this._providers?.read()??[];const task=external[0];const visible=Boolean(p||this._deadline||task);
  if(visible&&!this.actor.visible)appear(this.actor);
  else if(!visible&&this.actor.visible){resetMotion(this.actor);this.actor.hide();this.hide();}
  this._icon.icon_name=this._deadline||this._finished?'alarm-symbolic':playing?'media-playback-start-symbolic':'media-playback-pause-symbolic';
  const shorten=(s,n)=>Array.from(s).length>n?Array.from(s).slice(0,n-1).join('')+'…':s;
  this._label.text=task?shorten(task.label+(task.detail?' · '+task.detail:''),32):this._deadline?time:shorten(title,22);if(task)this._icon.icon_name=task.icon;
  this._title.text=task?shorten(task.label,38):p?shorten(title,38):'Activity';
  this._detail.text=[...external.map(t=>t.label+(t.detail?' · '+t.detail:'')),p?(playing?'Playing':'Paused')+(artist?' · '+shorten(artist,32):''):'',this._deadline?'Timer · '+time:''].filter(Boolean).join('\n')||'Start a timer';
  const permissions=['CanGoPrevious','CanControl','CanGoNext'];
  this._mediaButtons.forEach((b,i)=>{b.visible=Boolean(p);b.reactive=Boolean(p&&this._prop(p,permissions[i]));});
 }
 position(m){if(!m)return;const w=Math.min(380,m.width-24);this.panel.set_width(w);this.panel.set_position(m.x+Math.round((m.width-w)/2),Math.max(m.y+30,m.y+m.height-300));}
 toggle(){if(isOpen(this.panel))this.hide();else{this._closeOthers();showPanel(this.panel,this.panel);}}
 hide(){hidePanel(this.panel);}
 destroy(){resetMotion(this.panel);resetMotion(this.actor);this._alive=false;if(this._tick)GLib.source_remove(this._tick);if(this._subscription)this._bus.signal_unsubscribe(this._subscription);for(const {proxy,id} of this._players.values())proxy.disconnect(id);this._players.clear();this._pending.clear();this.panel.destroy();this.actor.destroy();}
}