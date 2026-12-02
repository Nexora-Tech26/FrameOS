import Shell from 'gi://Shell';
export class Glass{
 constructor(settings){this.settings=settings;this.items=[];this.ids=['glass-blur','taskbar-opacity','panel-opacity','corner-radius','blur-radius','layout'].map(k=>settings.connect('changed::'+k,()=>this.update()));}
 attach(actor,radius){if(!actor)return;this.items.push({actor,radius});this.apply(actor,radius);}
 apply(actor,radius){try{actor.remove_effect_by_name('frame-glass');const bar=actor.has_style_class_name('frame-taskbar'),contrast=actor.has_style_class_name('frame-contrast'),light=actor.has_style_class_name('frame-light');const alpha=this.settings.get_int(bar?'taskbar-opacity':'panel-opacity')/100;const corner=bar&&['classic','touch'].includes(this.settings.get_string('layout'))?0:this.settings.get_int('corner-radius');const rgb=light?'245,245,245':'38,38,38';actor.set_style(contrast?'':`background-color:rgba(${rgb},${alpha});border-radius:${corner}px;`);if(!contrast&&this.settings.get_boolean('glass-blur')&&Shell.BlurEffect&&Shell.BlurMode?.BACKGROUND!==undefined){const effect=new Shell.BlurEffect({mode:Shell.BlurMode.BACKGROUND,radius:this.settings.get_int('blur-radius'),brightness:0.9});actor.add_effect_with_name('frame-glass',effect);}}catch(e){console.warn('Frame Glass fallback: '+e.message);}}
 update(){for(const {actor,radius} of this.items)this.apply(actor,radius);}
 destroy(){for(const id of this.ids)this.settings.disconnect(id);for(const {actor} of this.items){try{actor.remove_effect_by_name('frame-glass');actor.set_style(null);}catch(e){}}this.items=[];}
}
