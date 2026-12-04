import Clutter from 'gi://Clutter';
import Meta from 'gi://Meta';
import Shell from 'gi://Shell';
import St from 'gi://St';
import GLib from 'gi://GLib';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {glassEligible} from './geometry.js';

// Separate backdrop actor below the window. Never blur the window's text.
// No global compositor debug flags, redraw changes or window-manager patches.
export class WindowGlass {
 constructor(settings,a11y){
  this.settings=settings;this.a11y=a11y;this.items=new Map();this.ids=[];this.pending=0;this.alive=true;this.warned=false;
  try{
   for(const k of ['window-glass','window-opacity','window-blur','window-blur-radius'])this.watch(settings,'changed::'+k,()=>this.queue());
   this.watch(a11y,'changed::high-contrast',()=>this.queue());
   this.watch(global.display,'window-created',()=>this.queue());
   // Do not react to our own sibling restacking; opacity does not need it.
   this.watch(Main.sessionMode,'updated',()=>this.queue());
   this.watch(Main.overview,'showing',()=>this.queue());
   this.watch(Main.overview,'hidden',()=>this.queue());
   this.watch(global.window_manager,'map',()=>this.queue());
   this.watch(global.window_manager,'minimize',()=>this.queue());
   this.watch(global.window_manager,'unminimize',()=>this.queue());
   this.watch(global.window_manager,'destroy',()=>this.queue());
   this.queue();
  }catch(e){this.destroy();throw e;}
 }
 watch(o,s,cb){this.ids.push([o,o.connect(s,cb)]);}
 queue(){if(!this.alive||this.pending)return;this.pending=GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE,()=>{this.pending=0;if(this.alive)this.sync();return GLib.SOURCE_REMOVE;});}
 add(actor){
  const w=actor.meta_window;if(!w)return;
  const item={actor,w,opacity:actor.opacity,back:null,radius:-1,ids:[],applied:false};
  this.items.set(actor,item);
  const connect=(o,s,cb)=>{try{item.ids.push([o,o.connect(s,cb)]);}catch(e){}};
  connect(w,'position-changed',()=>this.queue());connect(w,'size-changed',()=>this.queue());
  connect(w,'notify::fullscreen',()=>this.queue());connect(w,'notify::minimized',()=>this.queue());
  connect(actor,'notify::visible',()=>this.queue());connect(actor,'destroy',()=>this.remove(actor,true));
 }
 backdrop(item,radius){
  if(item.radius===radius&&item.back)return;
  this.clearBackdrop(item);
  const actor=item.actor,parent=actor.get_parent();if(parent!==global.window_group||radius<=0||!Shell.BlurEffect)return;
  let back=null;
  try{
   back=new St.Widget({reactive:false,can_focus:false,style:'background-color:rgba(0,0,0,0.01);',clip_to_allocation:true});
   let effect;try{effect=new Shell.BlurEffect({mode:Shell.BlurMode.BACKGROUND,sigma:radius,brightness:1.0});}catch(e){effect=new Shell.BlurEffect({mode:Shell.BlurMode.BACKGROUND,radius,brightness:1.0});}
   back.add_effect_with_name('frame-window-backdrop',effect);
   parent.insert_child_below(back,actor);item.back=back;item.radius=radius;
  }catch(e){back?.destroy();if(!this.warned){this.warned=true;console.warn('Frame window blur fallback: '+e.message);}}
 }
 clearBackdrop(item){if(item.back){item.back.destroy();item.back=null;}item.radius=-1;}
 restore(item){this.clearBackdrop(item);if(item.applied){try{item.actor.opacity=item.opacity;}catch(e){}item.applied=false;}}
 remove(actor,destroyed=false){const item=this.items.get(actor);if(!item)return;this.items.delete(actor);this.clearBackdrop(item);if(!destroyed&&item.applied)try{actor.opacity=item.opacity;}catch(e){}for(const [o,id] of item.ids)try{o.disconnect(id);}catch(e){}}
 sync(){
  const actors=global.get_window_actors(),live=new Set(actors);
  for(const actor of this.items.keys())if(!live.has(actor))this.remove(actor);
  for(const actor of actors)if(!this.items.has(actor))this.add(actor);
  const enabled=this.settings.get_boolean('window-glass'),contrast=this.a11y.get_boolean('high-contrast'),locked=Main.sessionMode.isLocked||Main.sessionMode.isGreeter||Main.overview.visible;
  const opacity=Math.round(255*this.settings.get_int('window-opacity')/100),radius=0; // Backdrop insertion is suspended pending compositor runtime verification.
  for(const item of this.items.values()){
   try{
    const {actor,w}=item,type=w.get_window_type();
    if(!glassEligible({normal:type===Meta.WindowType.NORMAL,dialog:type===Meta.WindowType.DIALOG||type===Meta.WindowType.MODAL_DIALOG,fullscreen:w.is_fullscreen(),minimized:w.minimized,visible:actor.visible,locked,contrast,enabled})||actor.get_parent()!==global.window_group){this.restore(item);continue;}
    if(!item.applied){item.opacity=actor.opacity;item.applied=true;}
    const target=Math.min(item.opacity,opacity);if(actor.opacity!==target)actor.opacity=target;
    if(radius>0){this.backdrop(item,radius);if(item.back){const r=w.get_frame_rect();item.back.set_position(r.x,r.y);item.back.set_size(r.width,r.height);const parent=actor.get_parent();if(item.back.get_parent()===parent)parent.set_child_below_sibling(item.back,actor);}}
    else this.clearBackdrop(item);
   }catch(e){this.restore(item);if(!this.warned){this.warned=true;console.warn('Frame window effect: '+e.message);}}
  }
 }
 destroy(){this.alive=false;if(this.pending){GLib.source_remove(this.pending);this.pending=0;}for(const [o,id] of this.ids)try{o.disconnect(id);}catch(e){}this.ids=[];for(const actor of [...this.items.keys()])this.remove(actor);}
}
