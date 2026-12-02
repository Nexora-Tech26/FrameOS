import St from 'gi://St';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Clutter from 'gi://Clutter';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as Slider from 'resource:///org/gnome/shell/ui/slider.js';
import * as Volume from 'resource:///org/gnome/shell/ui/status/volume.js';


import {isOpen,showPanel,hidePanel,resetMotion} from './motion.js';
export class SystemControls {
 constructor(closeOthers,openNotifications=null){
  this._signals=[];this._alive=true;this._syncing=false;this._closeOthers=closeOthers;
  this.actor=new St.Button({style_class:'frame-system-button',can_focus:true,accessible_name:'Control Center'});
  const icons=new St.BoxLayout({style_class:'frame-system-icons'});
  this._networkIcon=new St.Icon({icon_name:'network-offline-symbolic',icon_size:17});icons.add_child(this._networkIcon);
  this._volumeIcon=new St.Icon({icon_name:'audio-volume-muted-symbolic',icon_size:17});icons.add_child(this._volumeIcon);
  this._batteryIcon=new St.Icon({icon_name:'battery-missing-symbolic',icon_size:17,visible:false});icons.add_child(this._batteryIcon);
  this.actor.set_child(icons);this.actor.connect('clicked',()=>this.toggle());
  this.panel=new St.BoxLayout({vertical:true,style_class:'frame-control-panel',reactive:true,visible:false});
  const header=new St.BoxLayout({style_class:'frame-control-row'});
  header.add_child(new St.Label({text:'Control Center',style_class:'frame-heading',x_expand:true,y_align:Clutter.ActorAlign.CENTER}));
  const notificationButton=new St.Button({child:new St.Icon({icon_name:'preferences-system-notifications-symbolic',icon_size:20}),accessible_name:'Notification Center',style_class:'frame-action',can_focus:true});
  notificationButton.connect('clicked',()=>{this.hide();openNotifications?.();});header.add_child(notificationButton);this.panel.add_child(header);
  this._networkLabel=new St.Label({text:'Checking connection…',style_class:'frame-section'});this.panel.add_child(this._networkLabel);
  const tiles=new St.BoxLayout({style_class:'frame-control-row'});this.panel.add_child(tiles);
  this._wifi=this._tile(tiles,'network-wireless-symbolic','Wi-Fi',()=>{if(this._nm)this._nm.wireless_enabled=!this._nm.wireless_enabled;});
  this._bt=this._tile(tiles,'bluetooth-symbolic','Bluetooth',()=>this._setBluetooth());
  this._dndSettings=new Gio.Settings({schema_id:'org.gnome.desktop.notifications'});
  this._dnd=this._tile(tiles,'notifications-disabled-symbolic','Focus',()=>this._dndSettings.set_boolean('show-banners',!this._dndSettings.get_boolean('show-banners')));
  this._connect(this._dndSettings,'changed::show-banners',()=>this._refresh());
  this._audioCard=new St.BoxLayout({vertical:true,style_class:'frame-connected-card'});
  this.panel.add_child(this._audioCard);
  this._audioCard.add_child(new St.Label({text:'Sound',style_class:'frame-section'}));
  const sound=new St.BoxLayout({style_class:'frame-control-row'});this._audioCard.add_child(sound);
  this._mute=new St.Button({style_class:'frame-action',label:'Mute',can_focus:true});sound.add_child(this._mute);
  this._mute.connect('clicked',()=>{if(this._sink)this._sink.change_is_muted(!this._sink.is_muted);});
  this._slider=new Slider.Slider(0);this._slider.x_expand=true;sound.add_child(this._slider);
  this._slider.connect('notify::value',()=>{if(!this._syncing&&this._sink){this._sink.volume=Math.round(this._slider.value*this._mixer.get_vol_max_norm());this._sink.push_volume();}});
  this._audioLabel=new St.Label({text:'No output device',style_class:'frame-section'});this._audioCard.add_child(this._audioLabel);
  const audioSettings=new St.Button({label:'Sound devices',style_class:'frame-connected-action',can_focus:true});
  audioSettings.connect('clicked',()=>this._launch(['gnome-control-center','sound']));this._audioCard.add_child(audioSettings);
  this._batteryLabel=new St.Label({text:'',style_class:'frame-section',visible:false});this.panel.add_child(this._batteryLabel);
  const links=new St.BoxLayout({style_class:'frame-control-row'});this.panel.add_child(links);
  for(const [label,cmd] of [['Settings',['gnome-control-center']],['Network',['gnome-control-center','wifi']],['Bluetooth',['gnome-control-center','bluetooth']]]){
   const b=new St.Button({label,style_class:'frame-action',can_focus:true,x_expand:true});links.add_child(b);b.connect('clicked',()=>{this.hide();try{Gio.Subprocess.new(cmd,Gio.SubprocessFlags.NONE);}catch(e){Main.notify('FrameOS',e.message);}});
  }
  const powerCard=new St.BoxLayout({vertical:true,style_class:'frame-connected-card'});this.panel.add_child(powerCard);
  powerCard.add_child(new St.Label({text:'Power profile',style_class:'frame-section'}));
  this._profileButtons=new Map();const profiles=new St.BoxLayout({style_class:'frame-control-row'});powerCard.add_child(profiles);
  for(const [id,label] of [['power-saver','Saver'],['balanced','Balanced'],['performance','Performance']]){
   const b=new St.Button({label,style_class:'frame-action',can_focus:true,x_expand:true});b.connect('clicked',()=>this._setProfile(id));profiles.add_child(b);this._profileButtons.set(id,b);this._state(b,false,false);
  }
  Gio.DBusProxy.new_for_bus(Gio.BusType.SYSTEM,Gio.DBusProxyFlags.DO_NOT_AUTO_START,null,'net.hadess.PowerProfiles','/net/hadess/PowerProfiles','net.hadess.PowerProfiles',null,(_o,res)=>{try{const p=Gio.DBusProxy.new_for_bus_finish(res);if(!this._alive)return;this._profiles=p;this._connect(p,'g-properties-changed',()=>this._refreshProfiles());this._refreshProfiles();}catch(e){if(this._alive)console.warn('Frame power profiles: '+e.message);}});
  const maintenance=new St.BoxLayout({style_class:'frame-control-row'});this.panel.add_child(maintenance);
  for(const [label,cmd] of [['Updates',['frameos-update-center']],['Recovery',['frameos-recovery-center']],['Apps',['frameos-app-manager']]]){
   const b=new St.Button({label,style_class:'frame-action',can_focus:true,x_expand:true});b.connect('clicked',()=>this._launch(cmd));maintenance.add_child(b);
  }
  Main.uiGroup.add_child(this.panel);this.panel.hide();
  this.panel.connect('key-press-event',(_a,e)=>{if(e.get_key_symbol()===Clutter.KEY_Escape){this.hide();return Clutter.EVENT_STOP;}return Clutter.EVENT_PROPAGATE;});
  try{this._mixer=Volume.getMixerControl();this._connect(this._mixer,'default-sink-changed',()=>this._bindSink());this._bindSink();}catch(e){console.warn('Frame sound: '+e.message);}
  import('gi://UPowerGlib').then(({default:UPower})=>{if(!this._alive)return;this._upower=UPower;this._power=new UPower.Client();this._battery=this._power.get_display_device();this._connect(this._battery,'notify',()=>this._refresh());this._refresh();}).catch(e=>console.warn('Frame battery: '+e.message));
  import('gi://NM').then(({default:NM})=>{if(!this._alive)return;this._nmLib=NM;NM.Client.new_async(null,(_o,res)=>{try{const client=NM.Client.new_finish(res);if(!this._alive)return;this._nm=client;this._connect(client,'notify::wireless-enabled',()=>this._refresh());this._connect(client,'notify::connectivity',()=>this._refresh());this._connect(client,'notify::primary-connection',()=>this._refresh());this._refresh();}catch(e){if(this._alive)console.warn('Frame network: '+e.message);}});}).catch(e=>console.warn('Frame network import: '+e.message));
  Gio.DBusProxy.new_for_bus(Gio.BusType.SESSION,Gio.DBusProxyFlags.DO_NOT_AUTO_START,null,'org.gnome.SettingsDaemon.Rfkill','/org/gnome/SettingsDaemon/Rfkill','org.gnome.SettingsDaemon.Rfkill',null,(_o,res)=>{try{const p=Gio.DBusProxy.new_for_bus_finish(res);if(!this._alive)return;this._rfkill=p;this._connect(p,'g-properties-changed',()=>this._refresh());this._refresh();}catch(e){if(this._alive)console.warn('Frame Bluetooth: '+e.message);}});
  this._refresh();
 }
 _launch(cmd){this.hide();try{Gio.Subprocess.new(cmd,Gio.SubprocessFlags.NONE);}catch(e){Main.notify('FrameOS',e.message);}}
 _refreshProfiles(){if(!this._alive)return;const active=this._profiles?.get_cached_property('ActiveProfile')?.deep_unpack();const list=this._profiles?.get_cached_property('Profiles')?.deep_unpack()??[];const available=new Set(list.map(p=>p.Profile?.deep_unpack?.()??p.Profile));for(const [id,b] of this._profileButtons)this._state(b,id===active,available.has(id));}
 _setProfile(id){if(!this._profiles)return;this._profiles.call('org.freedesktop.DBus.Properties.Set',new GLib.Variant('(ssv)',['net.hadess.PowerProfiles','ActiveProfile',new GLib.Variant('s',id)]),Gio.DBusCallFlags.NONE,5000,null,(p,r)=>{try{p.call_finish(r);}catch(e){if(this._alive)Main.notify('Power profile',e.message);}});}
 _connect(o,s,f){this._signals.push([o,o.connect(s,f)]);}
 _tile(parent,icon,label,action){const box=new St.BoxLayout({vertical:true,style_class:'frame-tile-content'});box.add_child(new St.Icon({icon_name:icon,icon_size:24}));const text=new St.Label({text:label});box.add_child(text);const b=new St.Button({child:box,style_class:'frame-control-tile',can_focus:true,x_expand:true});b.connect('clicked',action);parent.add_child(b);return b;}
 _state(b,on,available=true){b.reactive=available;b.opacity=available?255:125;if(on)b.add_style_pseudo_class('checked');else b.remove_style_pseudo_class('checked');}
 _rf(name){return this._rfkill?.get_cached_property(name)?.deep_unpack();}
 _setBluetooth(){if(!this._rfkill||!this._rf('BluetoothHasAirplaneMode')||this._rf('BluetoothHardwareAirplaneMode'))return;this._rfkill.call('org.freedesktop.DBus.Properties.Set',new GLib.Variant('(ssv)',['org.gnome.SettingsDaemon.Rfkill','BluetoothAirplaneMode',new GLib.Variant('b',!this._rf('BluetoothAirplaneMode'))]),Gio.DBusCallFlags.NONE,3000,null,(p,res)=>{try{p.call_finish(res);}catch(e){if(this._alive)Main.notify('Bluetooth',e.message);}});}
 _bindSink(){if(this._sink)for(const id of this._sinkSignals??[])this._sink.disconnect(id);this._sinkSignals=[];this._sink=this._mixer?.get_default_sink();if(this._sink)for(const s of ['notify::volume','notify::is-muted'])this._sinkSignals.push(this._sink.connect(s,()=>this._refresh()));this._refresh();}
 _refresh(){if(!this._alive)return;
  const wifi=Boolean(this._nm?.wireless_enabled);const wifiAvailable=Boolean(this._nm?.get_devices().some(d=>d.get_device_type()===this._nmLib.DeviceType.WIFI));this._state(this._wifi,wifi,wifiAvailable);
  const primary=this._nm?.get_primary_connection();const type=primary?.get_connection_type();
  this._networkIcon.icon_name=type==='802-3-ethernet'?'network-wired-symbolic':type==='802-11-wireless'?'network-wireless-signal-good-symbolic':wifi?'network-wireless-acquiring-symbolic':'network-offline-symbolic';
  this._networkLabel.text=primary?(primary.get_id?.()??'Connected'):(wifi?'Wi-Fi enabled · not connected':'No active connection');
  const btAvailable=Boolean(this._rf('BluetoothHasAirplaneMode'));this._state(this._bt,btAvailable&&!this._rf('BluetoothAirplaneMode')&&!this._rf('BluetoothHardwareAirplaneMode'),btAvailable&&!this._rf('BluetoothHardwareAirplaneMode'));
  this._state(this._dnd,!this._dndSettings.get_boolean('show-banners'));
  const sink=this._sink;const v=sink?Math.max(0,Math.min(1,sink.volume/this._mixer.get_vol_max_norm())):0;const muted=!sink||sink.is_muted;
  this._syncing=true;this._slider.value=v;this._slider.reactive=Boolean(sink);this._mute.reactive=Boolean(sink);this._mute.label=muted?'Unmute':'Mute';this._syncing=false;
  this._audioLabel.text=sink?((sink.get_description?.()??'Audio output')+' · '+Math.round(v*100)+'%'):'No output device';
  this._volumeIcon.icon_name=muted||v===0?'audio-volume-muted-symbolic':v<0.34?'audio-volume-low-symbolic':v<0.67?'audio-volume-medium-symbolic':'audio-volume-high-symbolic';
  const present=Boolean(this._battery?.is_present)&&this._battery?.kind===this._upower?.DeviceKind.BATTERY;this._batteryIcon.visible=present;this._batteryLabel.visible=present;
  if(present){const pct=Math.round(this._battery.percentage);const charging=this._battery.state===this._upower.DeviceState.CHARGING;this._batteryIcon.icon_name='battery-level-'+Math.max(0,Math.min(100,Math.round(pct/10)*10))+(charging?'-charging':'')+'-symbolic';this._batteryLabel.text='Battery · '+pct+'%'+(charging?' · Charging':'');}
 }
 position(m){if(!m)return;this._monitor=m;const w=Math.min(430,m.width-24);this.panel.set_width(w);const h=this.panel.get_preferred_height(w)[1];this.panel.set_position(m.x+m.width-w-14,m.y+Math.max(8,m.height-h-86));}
 toggle(){if(isOpen(this.panel)){this.hide();return;}this._closeOthers();this._refresh();this._refreshProfiles();this.position(this._monitor);showPanel(this.panel,this.panel);}
 hide(){hidePanel(this.panel);}
 destroy(){resetMotion(this.panel);this._alive=false;if(this._sink)for(const id of this._sinkSignals??[])this._sink.disconnect(id);for(const [o,id] of this._signals)o.disconnect(id);this.panel.destroy();this.actor.destroy();}
}