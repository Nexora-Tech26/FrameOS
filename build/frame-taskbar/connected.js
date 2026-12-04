import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import St from 'gi://St';
import Clutter from 'gi://Clutter';
import {connectedDevices} from './device-state.js';
export class ConnectedDevices {
 constructor(close){this.alive=true;this.allowed=true;this.devices=[];this.pending=false;this.cancel=new Gio.Cancellable();
 this.actor=new St.Button({style_class:'frame-bubble frame-connected-button',can_focus:true,visible:false,accessible_name:'Connected Bluetooth devices',y_align:Clutter.ActorAlign.CENTER});
 this.actor.set_child(new St.Icon({icon_name:'bluetooth-active-symbolic',icon_size:18}));
 this.actor.connect('clicked',()=>{close();try{Gio.Subprocess.new(['gnome-control-center','bluetooth'],Gio.SubprocessFlags.NONE);}catch(e){console.warn(e.message);}});
 this.refresh();this.timer=GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT,10,()=>{this.refresh();return GLib.SOURCE_CONTINUE;});
 }
 setAllowed(allowed){this.allowed=allowed;this.sync();}
 sync(){this.actor.visible=this.allowed&&this.devices.length>0;this.actor.accessible_name=this.devices.length?'Connected: '+this.devices.map(d=>d.name).join(', '):'Connected Bluetooth devices';}
 refresh(){if(!this.alive||this.pending)return;this.pending=true;
 Gio.DBus.system.call('org.bluez','/','org.freedesktop.DBus.ObjectManager','GetManagedObjects',null,null,Gio.DBusCallFlags.NO_AUTO_START,3000,this.cancel,(bus,res)=>{
 if(!this.alive)return;this.pending=false;try{const [objects]=bus.call_finish(res).deep_unpack();this.devices=connectedDevices(objects);}catch(e){this.devices=[];}this.sync();
 });}
 destroy(){this.alive=false;this.cancel.cancel();if(this.timer)GLib.source_remove(this.timer);this.actor.destroy();}
}
