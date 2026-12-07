import {resolvePalette} from './palette.js';
import Shell from 'gi://Shell';import GLib from 'gi://GLib';
export class Glass{
 constructor(settings){this.settings=settings;this.items=[];this.pending=0;this.ids=['glass-blur','taskbar-opacity','panel-opacity','corner-radius','blur-radius','layout','ui-effective-profile','adaptive-colors','adaptive-accent'].map(k=>settings.connect('changed::'+k,()=>this.queue()));}
 attach(actor,radius){if(!actor||this.items.some(item=>item.actor===actor))return;const item={actor,radius,last:null};this.items.push(item);item.visibility=actor.connect('notify::visible',()=>this.queue());this.apply(item);}
 queue(){if(this.pending)return;this.pending=GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE,()=>{this.pending=0;this.update();return GLib.SOURCE_REMOVE;});}
 apply(item){try{
 const {actor}=item,root=actor.has_style_class_name('frame-taskbar'),bubble=actor.has_style_class_name('frame-bubble'),classic=this.settings.get_string('layout')==='classic';
 const contrast=actor.has_style_class_name('frame-contrast'),light=actor.has_style_class_name('frame-light');
 const surface=!(root&&!classic)&&!(bubble&&classic);
 const requestedAlpha=this.settings.get_int(root||bubble?'taskbar-opacity':'panel-opacity')/100;
 const corner=root&&classic?0:bubble?Math.min(18,this.settings.get_int('corner-radius')):this.settings.get_int('corner-radius');
 const mode=light?'light':actor.has_style_class_name('frame-oled')?'oled':'dark';
 const palette=resolvePalette(mode,this.settings.get_boolean('adaptive-colors'),this.settings.get_string('adaptive-accent'));
 const rgb=palette.surface.slice(1).match(/../g).map(x=>parseInt(x,16)).join(',');
 const profile=this.settings.get_string('ui-effective-profile');
 const requestedRadius=this.settings.get_int('blur-radius');
 const radius=profile==='efficiency'?0:profile==='balanced'?Math.min(requestedRadius,16):requestedRadius;
 // Shell.BlurEffect paints the rectangular actor allocation on some GPUs.\n // Keep blur off rounded surfaces rather than expose square translucent corners.\n const blur=surface&&actor.visible&&radius>0&&corner===0&&!contrast&&this.settings.get_boolean('glass-blur')&&Shell.BlurEffect&&Shell.BlurMode?.BACKGROUND!==undefined;
 // Rounded translucent surfaces use a more opaque tint to suppress wallpaper bleed.
 const alpha=profile==='efficiency'?1:corner>0?Math.max(requestedAlpha,0.84):requestedAlpha;
 const style=!surface?'background-color:transparent;border-color:transparent;box-shadow:none;':contrast?'':`background-color:rgba(${rgb},${alpha});border-radius:${corner}px;`;
 const key=JSON.stringify([style,!!blur,blur?radius:0]);if(item.last===key)return;
 actor.remove_effect_by_name('frame-glass');actor.set_style(style);
 if(blur){let effect;try{effect=new Shell.BlurEffect({mode:Shell.BlurMode.BACKGROUND,sigma:radius,brightness:1.0});}catch(e){effect=new Shell.BlurEffect({mode:Shell.BlurMode.BACKGROUND,radius,brightness:1.0});}actor.add_effect_with_name('frame-glass',effect);}
 item.last=key;
 }catch(e){console.warn('Frame Glass fallback: '+e.message);}}
 update(){for(const item of this.items)this.apply(item);}
 destroy(){if(this.pending){GLib.source_remove(this.pending);this.pending=0;}for(const id of this.ids)this.settings.disconnect(id);for(const {actor,visibility} of this.items){try{actor.disconnect(visibility);actor.remove_effect_by_name('frame-glass');actor.set_style(null);}catch(e){}}this.items=[];}
}
