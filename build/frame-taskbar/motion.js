import Clutter from 'gi://Clutter';import Gio from 'gi://Gio';
const states=new WeakMap();let settings=null,frame=null;
function duration(){try{settings??=new Gio.Settings({schema_id:'org.gnome.desktop.interface'});frame??=new Gio.Settings({schema_id:'org.frameos.desktop'});const profile=frame.get_string('ui-effective-profile');return settings.get_boolean('enable-animations')?(profile==='efficiency'?0:profile==='balanced'?100:140):0;}catch(e){return 0;}}
export function isOpen(a){return !!a&&(states.get(a)??a.visible);}
export function showPanel(a,f=null){if(!a)return;states.set(a,true);a.remove_all_transitions();a.reactive=true;const ms=duration();a.opacity=ms?0:255;a.show();if(ms)a.ease({opacity:255,duration:ms,mode:Clutter.AnimationMode.EASE_OUT_QUAD});f?.grab_key_focus();}
export function hidePanel(a){if(!a)return;states.set(a,false);a.remove_all_transitions();a.hide();a.reactive=false;a.opacity=255;}
export function appear(a){if(a){a.opacity=255;a.reactive=true;a.show();}}
export function resetMotion(a){if(a){states.delete(a);a.remove_all_transitions();a.opacity=255;}}
