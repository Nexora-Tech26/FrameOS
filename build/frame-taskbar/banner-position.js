import Clutter from 'gi://Clutter';import * as Main from 'resource:///org/gnome/shell/ui/main.js';
export class BannerPosition{
 constructor(){this.tray=Main.messageTray;this.bin=this.tray?._bannerBin;if(!this.bin)return;this.old={align:this.bin.x_align,translation:this.bin.translation_y};this.ids=[];this.busy=false;for(const key of ['notify::allocation','notify::x-align'])try{this.ids.push(this.bin.connect(key,()=>this.update()));}catch(e){}this.update();}
 update(){if(!this.bin||this.busy)return;this.busy=true;try{const m=Main.layoutManager.primaryMonitor;if(!m)return;this.bin.x_align=Clutter.ActorAlign.END;const h=this.bin.height;if(h>0){const [x,y]=this.bin.get_transformed_position();const base=y-this.bin.translation_y;const offset=m.y+m.height-86-h-base;if(Number.isFinite(offset)&&Math.abs(this.bin.translation_y-offset)>1)this.bin.translation_y=offset;}}catch(e){console.warn('Frame banner positioning: '+e.message);}finally{this.busy=false;}}
 destroy(){if(!this.bin)return;for(const id of this.ids)this.bin.disconnect(id);this.bin.x_align=this.old.align;this.bin.translation_y=this.old.translation;this.bin=null;}
}
