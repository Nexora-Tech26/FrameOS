import Shell from 'gi://Shell';
export class Glass{
 constructor(settings){this.settings=settings;this.items=[];this.id=settings.connect('changed::glass-blur',()=>this.update());}
 attach(actor,radius){if(!actor)return;this.items.push({actor,radius});this.apply(actor,radius);}
 apply(actor,radius){try{actor.remove_effect_by_name('frame-glass');if(this.settings.get_boolean('glass-blur')&&Shell.BlurEffect&&Shell.BlurMode?.BACKGROUND!==undefined){const effect=new Shell.BlurEffect({mode:Shell.BlurMode.BACKGROUND,radius,brightness:0.9});actor.add_effect_with_name('frame-glass',effect);}}catch(e){console.warn('Frame Glass fallback: '+e.message);}}
 update(){for(const {actor,radius} of this.items)this.apply(actor,radius);}
 destroy(){this.settings.disconnect(this.id);for(const {actor} of this.items){try{actor.remove_effect_by_name('frame-glass');}catch(e){}}this.items=[];}
}
