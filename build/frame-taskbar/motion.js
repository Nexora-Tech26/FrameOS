import Clutter from 'gi://Clutter';
import St from 'gi://St';

// Track requested visibility independently of the closing animation.
const states=new WeakMap();
function animated(){return St.Settings.get().enable_animations!==false;}
export function isOpen(actor){return states.get(actor)??actor.visible;}
export function showPanel(actor,focus=null){
 if(!actor)return;
 const already=isOpen(actor);
 if(already&&actor.visible){focus?.grab_key_focus();return;}
 states.set(actor,true);
 actor.remove_all_transitions();
 actor.reactive=true;
 actor.set_pivot_point(0.5,1);
 if(!actor.visible){actor.opacity=0;actor.translation_y=12;actor.scale_x=0.98;actor.scale_y=0.98;}
 actor.show();
 if(animated()&&typeof actor.ease==='function')actor.ease({opacity:255,translation_y:0,scale_x:1,scale_y:1,duration:210,mode:Clutter.AnimationMode.EASE_OUT_CUBIC});
 else {actor.opacity=255;actor.translation_y=0;actor.scale_x=1;actor.scale_y=1;}
 focus?.grab_key_focus();
}
export function hidePanel(actor,immediate=false){
 if(!actor)return;
 if(!isOpen(actor)&&!immediate)return;
 states.set(actor,false);
 actor.remove_all_transitions();
 actor.reactive=false;
 const finish=()=>{if(states.get(actor)===false){actor.hide();actor.opacity=255;actor.translation_y=0;actor.scale_x=1;actor.scale_y=1;}};
 if(immediate||!actor.visible||!animated()||typeof actor.ease!=='function'){finish();return;}
 actor.ease({opacity:0,translation_y:8,scale_x:0.99,scale_y:0.99,duration:150,mode:Clutter.AnimationMode.EASE_IN_QUAD,onComplete:finish});
}
export function appear(actor){
 actor.remove_all_transitions();
 actor.show();actor.reactive=true;
 if(!animated()||typeof actor.ease!=='function'){actor.opacity=255;actor.translation_y=0;return;}
 actor.opacity=0;actor.translation_y=7;
 actor.ease({opacity:255,translation_y:0,duration:180,mode:Clutter.AnimationMode.EASE_OUT_CUBIC});
}
export function resetMotion(actor){
 if(!actor)return;
 states.delete(actor);actor.remove_all_transitions();
 actor.opacity=255;actor.translation_y=0;actor.scale_x=1;actor.scale_y=1;
}
