import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import {motionDuration} from './motion-policy.js';
const states=new WeakMap();
let settings=null,frame=null;
function duration(kind){
    try {
        settings??=new Gio.Settings({schema_id:'org.gnome.desktop.interface'});
        frame??=new Gio.Settings({schema_id:'org.frameos.desktop'});
        return motionDuration(kind,settings.get_boolean('enable-animations'),frame.get_string('ui-effective-profile'));
    } catch(e){return 0;}
}
function kindFor(a){
    if(a.has_style_class_name?.('frame-control-panel'))return 'control';
    if(a.has_style_class_name?.('frame-notification-panel'))return 'notifications';
    if(a.has_style_class_name?.('frame-start-menu'))return 'launcher';
    return 'menu';
}
export function isOpen(a){return !!a&&(states.get(a)??a.visible);}
export function showPanel(a,f=null){
    if(!a)return;
    const alreadyOpen=isOpen(a)&&a.visible;
    states.set(a,true);
    a.remove_all_transitions();
    a.reactive=true;
    const ms=duration(kindFor(a));
    if(!alreadyOpen)a.opacity=ms?0:255;
    a.show();
    if(ms)a.ease({opacity:255,duration:ms,mode:Clutter.AnimationMode.EASE_OUT_CUBIC});
    else a.opacity=255;
    f?.grab_key_focus();
}
export function hidePanel(a){
    if(!a)return;
    states.set(a,false);
    a.remove_all_transitions();
    // Immediate hide preserves existing focus, visibility and outside-click contracts.
    a.hide();a.reactive=false;a.opacity=255;
}
export function appear(a){if(a){states.set(a,true);a.remove_all_transitions();a.opacity=255;a.reactive=true;a.show();}}
export function resetMotion(a){if(a){states.delete(a);a.remove_all_transitions();a.opacity=255;}}
