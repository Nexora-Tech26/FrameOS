import {panelGeometry} from './geometry.js';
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
  this._batteryIcon=new St.Icon({icon_name:'battery-missing-symbolic',icon_size:17,visible:false});icons.add_child(this._batteryIcon);this._btIcon=new St.Icon({icon_name:'bluetooth-active-symbolic',icon_size:17,visible:false});icons.add_child(this._btIcon);
  this.actor.set_child(icons);this.actor.connect('clicked',()=>this.toggle());
  this.panel=new St.BoxLayout({vertical:true,style_class:'frame-control-panel',reactive:true,visible:false});
  const header=new St.BoxLayout({style_class:'frame-control-row'});
  header.add_child(new St.Label({text:'Control Center',style_class:'frame-heading',x_expand:true,y_align:Clutter.ActorAlign.CENTER}));
  const notificationButton=new St.Button({child:new St.Icon({icon_name:'preferences-system-notifications-symbolic',icon_size:20}),accessible_name:'Notification Center',style_class:'frame-action',can_focus:true});
  notificationButton.connect('clicked',()=>{this.hide();openNotifications?.();});header.add_child(notificationButton);
  const settingsButton=new St.Button({child:new St.Icon({icon_name:'preferences-system-symbolic',icon_size:20}),accessible_name:'Settings',style_class:'frame-action',can_focus:true});
  settingsButton.connect('clicked',()=>this._launch(['frameos-settings']));header.add_child(settingsButton);this.panel.add_child(header);
  this._networkLabel=new St.Label({text:'Checking connection…',style_class:'frame-section'});this.panel.add_child(this._networkLabel);
  const bodyScroll=new St.ScrollView({overlay_scrollbars:true,y_expand:true,style_class:'frame-control-scroll'});const body=new St.BoxLayout({vertical:true,style_class:'frame-control-body'});bodyScroll.set_child(body);this.panel.add_child(bodyScroll);this._body=body;
  const tiles=new St.BoxLayout({style_class:'frame-control-row'});body.add_child(tiles);
  this._wifi=this._tile(tiles,'network-wireless-symbolic','Wi-Fi',()=>this._toggleWifi());
  this._bt=this._tile(tiles,'bluetooth-symbolic','Bluetooth',()=>this._setBluetooth());
  this._dndSettings=new Gio.Settings({schema_id:'org.gnome.desktop.notifications'});
  this._dnd=this._tile(tiles,'notifications-disabled-symbolic','Focus',()=>this._dndSettings.set_boolean('show-banners',!this._dndSettings.get_boolean('show-banners')));
  this._connect(this._dndSettings,'changed::show-banners',()=>this._refresh());
  const radios=new St.BoxLayout({style_class:'frame-control-row'});body.add_child(radios);
  this._shortcut(radios,'network-wireless-symbolic','Wi-Fi networks',()=>this._launch(['gnome-control-center','wifi']));
  this._shortcut(radios,'bluetooth-symbolic','Bluetooth devices',()=>this._launch(['gnome-control-center','bluetooth']));
  const more=new St.BoxLayout({style_class:'frame-control-row'});body.add_child(more);
  this._shortcut(more,'network-vpn-symbolic','Network & VPN',()=>this._launch(['gnome-control-center','network']));
  this._shortcut(more,'display-brightness-symbolic','Display',()=>this._launch(['gnome-control-center','display']));
  const appearance=new St.BoxLayout({style_class:'frame-control-row'});body.add_child(appearance);
  this._interface=new Gio.Settings({schema_id:'org.gnome.desktop.interface'});
  this._frame=new Gio.Settings({schema_id:'org.frameos.desktop'});
  this._dark=this._tile(appearance,'weather-clear-night-symbolic','Dark',()=>this._interface.set_string('color-scheme',this._interface.get_string('color-scheme')==='prefer-dark'?'default':'prefer-dark'));
  this._oled=this._tile(appearance,'display-brightness-symbolic','OLED',()=>{const enabled=!this._frame.get_boolean('oled-palette');if(enabled)this._interface.set_string('color-scheme','prefer-dark');this._frame.set_boolean('oled-palette',enabled);});
  this._adaptive=this._tile(appearance,'preferences-desktop-wallpaper-symbolic','Adaptive',()=>this._frame.set_boolean('adaptive-colors',!this._frame.get_boolean('adaptive-colors')));
  this._connect(this._interface,'changed::color-scheme',()=>this._refresh());
  for(const key of ['oled-palette','adaptive-colors'])this._connect(this._frame,'changed::'+key,()=>this._refresh());
  const radios2=new St.BoxLayout({style_class:'frame-control-row'});body.add_child(radios2);
  this._airplane=this._tile(radios2,'airplane-mode-symbolic','Airplane',()=>this._toggleAirplane());
  this._shortcut(radios2,'network-wireless-hotspot-symbolic','Hotspot settings',()=>this._launch(['gnome-control-center','wifi']));
  this._audioCard=new St.BoxLayout({vertical:true,style_class:'frame-connected-card'});
  body.add_child(this._audioCard);
  
  const sound=new St.BoxLayout({style_class:'frame-control-row'});this._audioCard.add_child(sound);
  this._mute=new St.Button({style_class:'frame-action',label:'Mute',can_focus:true});sound.add_child(this._mute);
  this._mute.connect('clicked',()=>{if(this._sink)this._sink.change_is_muted(!this._sink.is_muted);});
  this._slider=new Slider.Slider(0);this._slider.x_expand=true;sound.add_child(this._slider);
  this._slider.connect('notify::value',()=>{if(!this._syncing&&this._sink){this._sink.volume=Math.round(this._slider.value*this._mixer.get_vol_max_norm());this._sink.push_volume();}});
  this._audioLabel=new St.Label({text:'No output device',style_class:'frame-section'});this._audioCard.add_child(this._audioLabel);
  const audioSettings=new St.Button({label:'Sound devices',style_class:'frame-connected-action',can_focus:true});
  audioSettings.connect('clicked',()=>this._launch(['gnome-control-center','sound']));this._audioCard.add_child(audioSettings);
  const micRow=new St.BoxLayout({style_class:'frame-control-row'});this._audioCard.add_child(micRow);
  this._micMute=new St.Button({label:'Mute mic',style_class:'frame-action',can_focus:true});micRow.add_child(this._micMute);
  this._micMute.connect('clicked',()=>{if(this._source)this._source.change_is_muted(!this._source.is_muted);});
  this._micSlider=new Slider.Slider(0);this._micSlider.x_expand=true;micRow.add_child(this._micSlider);
  this._micSlider.connect('notify::value',()=>{if(!this._syncing&&this._source){this._source.volume=Math.round(this._micSlider.value*this._mixer.get_vol_max_norm());this._source.push_volume();}});
  this._micLabel=new St.Label({text:'No input device',style_class:'frame-section'});this._audioCard.add_child(this._micLabel);
  this._batteryLabel=new St.Label({text:'',style_class:'frame-section',visible:false});body.add_child(this._batteryLabel);
  const powerCard=new St.BoxLayout({vertical:true,style_class:'frame-connected-card'});body.add_child(powerCard);this._powerCard=powerCard;powerCard.hide();
  powerCard.add_child(new St.Label({text:'Power profile',style_class:'frame-section'}));
  this._profileButtons=new Map();const profiles=new St.BoxLayout({style_class:'frame-control-row'});powerCard.add_child(profiles);
  for(const [id,label] of [['power-saver','Saver'],['balanced','Balanced'],['performance','Performance']]){
   const b=new St.Button({label,style_class:'frame-action',can_focus:true,x_expand:true});b.connect('clicked',()=>this._setProfile(id));profiles.add_child(b);this._profileButtons.set(id,b);this._state(b,false,false);
  }
  this._initPowerProfiles(0);
  const footer=new St.BoxLayout({style_class:'frame-control-row'});body.add_child(footer);
  this._shortcut(footer,'battery-good-symbolic','Power settings',()=>this._launch(['gnome-control-center','power']));
  this._shortcut(footer,'preferences-system-symbolic','All settings',()=>this._launch(['frameos-settings']));
  Main.uiGroup.add_child(this.panel);this.panel.hide();
  this.panel.connect('key-press-event',(_a,e)=>{if(e.get_key_symbol()===Clutter.KEY_Escape){this.hide();return Clutter.EVENT_STOP;}return Clutter.EVENT_PROPAGATE;});
  try{this._mixer=Volume.getMixerControl();this._connect(this._mixer,'default-sink-changed',()=>this._bindSink());this._bindSink();this._connect(this._mixer,'default-source-changed',()=>this._bindSource());this._bindSource();}catch(e){console.warn('Frame sound: '+e.message);}
  import('gi://UPowerGlib').then(({default:UPower})=>{if(!this._alive)return;this._upower=UPower;this._power=new UPower.Client();this._battery=this._power.get_display_device();this._connect(this._battery,'notify',()=>this._refresh());this._refresh();}).catch(e=>console.warn('Frame battery: '+e.message));
  import('gi://NM').then(({default:NM})=>{if(!this._alive)return;this._nmLib=NM;NM.Client.new_async(null,(_o,res)=>{try{const client=NM.Client.new_finish(res);if(!this._alive)return;this._nm=client;this._connect(client,'notify::wireless-enabled',()=>this._refresh());this._connect(client,'notify::connectivity',()=>this._refresh());this._connect(client,'notify::primary-connection',()=>this._refresh());this._refresh();}catch(e){if(this._alive)console.warn('Frame network: '+e.message);}});}).catch(e=>console.warn('Frame network import: '+e.message));
  Gio.DBusProxy.new_for_bus(Gio.BusType.SESSION,Gio.DBusProxyFlags.DO_NOT_AUTO_START,null,'org.gnome.SettingsDaemon.Rfkill','/org/gnome/SettingsDaemon/Rfkill','org.gnome.SettingsDaemon.Rfkill',null,(_o,res)=>{try{const p=Gio.DBusProxy.new_for_bus_finish(res);if(!this._alive)return;this._rfkill=p;this._connect(p,'g-properties-changed',()=>this._refresh());this._refresh();}catch(e){if(this._alive)console.warn('Frame Bluetooth: '+e.message);}});
  this._refresh();
 }
 _shortcut(parent,icon,label,action){const box=new St.BoxLayout({style_class:'frame-control-link-content'});box.add_child(new St.Icon({icon_name:icon,icon_size:16}));box.add_child(new St.Label({text:label,y_align:Clutter.ActorAlign.CENTER}));const b=new St.Button({child:box,style_class:'frame-control-link',x_expand:true,can_focus:true,accessible_name:label});b.connect('clicked',action);parent.add_child(b);return b;}
 _toggleWifi(){if(!this._nm){this._launch(['gnome-control-center','wifi']);return;}try{this._nm.wireless_enabled=!this._nm.wireless_enabled;}catch(e){this._launch(['gnome-control-center','wifi']);}}
 _launch(cmd){this.hide();try{Gio.Subprocess.new(cmd,Gio.SubprocessFlags.NONE);}catch(e){Main.notify('FrameOS',e.message);}}
 _initPowerProfiles(index){
  const endpoints=[['org.freedesktop.UPower.PowerProfiles','/org/freedesktop/UPower/PowerProfiles'],['net.hadess.PowerProfiles','/net/hadess/PowerProfiles']];
  if(!this._alive||index>=endpoints.length)return;
  const [name,path]=endpoints[index];
  Gio.DBusProxy.new_for_bus(Gio.BusType.SYSTEM,Gio.DBusProxyFlags.DO_NOT_AUTO_START,null,name,path,name,null,(_o,res)=>{
   if(!this._alive)return;
   try{const p=Gio.DBusProxy.new_for_bus_finish(res);if(!p.get_name_owner()||!p.get_cached_property('Profiles')){this._initPowerProfiles(index+1);return;}this._profiles=p;this._profileInterface=name;this._connect(p,'g-properties-changed',()=>this._refreshProfiles());this._refreshProfiles();}
   catch(e){this._initPowerProfiles(index+1);}
  });
 }
 _refreshProfiles(){if(!this._alive)return;const active=this._profiles?.get_cached_property('ActiveProfile')?.deep_unpack();const list=this._profiles?.get_cached_property('Profiles')?.deep_unpack()??[];const available=new Set(list.map(p=>p.Profile?.deep_unpack?.()??p.Profile));this._powerCard.visible=available.size>0;for(const [id,b] of this._profileButtons){b.visible=available.has(id);this._state(b,id===active,available.has(id));}}
 _setProfile(id){if(!this._profiles)return;this._profiles.call('org.freedesktop.DBus.Properties.Set',new GLib.Variant('(ssv)',[this._profileInterface,'ActiveProfile',new GLib.Variant('s',id)]),Gio.DBusCallFlags.NONE,5000,null,(p,r)=>{try{p.call_finish(r);}catch(e){if(this._alive)Main.notify('Power profile',e.message);}});}
 _connect(o,s,f){this._signals.push([o,o.connect(s,f)]);}
 _tile(parent,icon,label,action){const box=new St.BoxLayout({vertical:true,style_class:'frame-tile-content'});box.add_child(new St.Icon({icon_name:icon,icon_size:20}));const text=new St.Label({text:label});box.add_child(text);const b=new St.Button({child:box,style_class:'frame-control-tile',can_focus:true,x_expand:true});b.connect('clicked',action);parent.add_child(b);return b;}
 _state(b,on,available=true){b.reactive=available;b.opacity=available?255:125;if(on)b.add_style_pseudo_class('checked');else b.remove_style_pseudo_class('checked');}
 _rf(name){return this._rfkill?.get_cached_property(name)?.deep_unpack();}
 _setBluetooth(){if(!this._rfkill||!this._rf('BluetoothHasAirplaneMode')||this._rf('BluetoothHardwareAirplaneMode')){this._launch(['gnome-control-center','bluetooth']);return;}this._rfkill.call('org.freedesktop.DBus.Properties.Set',new GLib.Variant('(ssv)',['org.gnome.SettingsDaemon.Rfkill','BluetoothAirplaneMode',new GLib.Variant('b',!this._rf('BluetoothAirplaneMode'))]),Gio.DBusCallFlags.NONE,3000,null,(p,res)=>{try{p.call_finish(res);}catch(e){if(this._alive)Main.notify('Bluetooth',e.message);}});}
 _toggleAirplane(){
  if(!this._rfkill||!this._rf('HasAirplaneMode')||this._rf('HardwareAirplaneMode'))return;
  this._rfkill.call('org.freedesktop.DBus.Properties.Set',new GLib.Variant('(ssv)',['org.gnome.SettingsDaemon.Rfkill','AirplaneMode',new GLib.Variant('b',!this._rf('AirplaneMode'))]),Gio.DBusCallFlags.NONE,3000,null,(p,r)=>{try{p.call_finish(r);}catch(e){if(this._alive)Main.notify('Airplane mode',e.message);}});
 }
 _bindSource(){if(this._source)for(const id of this._sourceSignals??[])this._source.disconnect(id);this._sourceSignals=[];this._source=this._mixer?.get_default_source();if(this._source)for(const signal of ['notify::volume','notify::is-muted'])this._sourceSignals.push(this._source.connect(signal,()=>this._refresh()));this._refresh();}
 _bindSink(){if(this._sink)for(const id of this._sinkSignals??[])this._sink.disconnect(id);this._sinkSignals=[];this._sink=this._mixer?.get_default_sink();if(this._sink)for(const s of ['notify::volume','notify::is-muted'])this._sinkSignals.push(this._sink.connect(s,()=>this._refresh()));this._refresh();}
 _refresh(){if(!this._alive)return;
  const wifi=Boolean(this._nm?.wireless_enabled);const wifiAvailable=Boolean(this._nm?.get_devices().some(d=>d.get_device_type()===this._nmLib.DeviceType.WIFI));this._state(this._wifi,wifi,true);this._wifi.accessible_name=wifiAvailable?'Toggle Wi-Fi':'Open Wi-Fi settings';
  const primary=this._nm?.get_primary_connection();const type=primary?.get_connection_type();
  this._networkIcon.icon_name=type==='802-3-ethernet'?'network-wired-symbolic':type==='802-11-wireless'?'network-wireless-signal-good-symbolic':wifi?'network-wireless-acquiring-symbolic':'network-offline-symbolic';
  this._networkLabel.text=primary?(primary.get_id?.()??'Connected'):(wifi?'Wi-Fi enabled · not connected':'No active connection');
  const btAvailable=Boolean(this._rf('BluetoothHasAirplaneMode'));this._btIcon.visible=btAvailable&&!this._rf('BluetoothAirplaneMode')&&!this._rf('BluetoothHardwareAirplaneMode');this._state(this._bt,btAvailable&&!this._rf('BluetoothAirplaneMode')&&!this._rf('BluetoothHardwareAirplaneMode'),true);this._bt.accessible_name=btAvailable?'Toggle Bluetooth':'Open Bluetooth settings';
  this._state(this._dnd,!this._dndSettings.get_boolean('show-banners'));
  const dark=this._interface.get_string('color-scheme')==='prefer-dark';
  this._state(this._dark,dark);this._state(this._oled,dark&&this._frame.get_boolean('oled-palette'));this._state(this._adaptive,this._frame.get_boolean('adaptive-colors'));
  this._state(this._airplane,Boolean(this._rf('AirplaneMode')),Boolean(this._rf('HasAirplaneMode'))&&!this._rf('HardwareAirplaneMode'));
  const source=this._source;const mic=source?Math.max(0,Math.min(1,source.volume/this._mixer.get_vol_max_norm())):0;
  this._syncing=true;this._micSlider.value=mic;this._micSlider.reactive=Boolean(source);this._micMute.reactive=Boolean(source);this._micMute.label=source?.is_muted?'Unmute mic':'Mute mic';this._syncing=false;
  this._micLabel.text=source?((source.get_description?.()??'Audio input')+' · '+Math.round(mic*100)+'%'):'No input device';
  const sink=this._sink;const v=sink?Math.max(0,Math.min(1,sink.volume/this._mixer.get_vol_max_norm())):0;const muted=!sink||sink.is_muted;
  this._syncing=true;this._slider.value=v;this._slider.reactive=Boolean(sink);this._mute.reactive=Boolean(sink);this._mute.label=muted?'Unmute':'Mute';this._syncing=false;
  this._audioLabel.text=sink?((sink.get_description?.()??'Audio output')+' · '+Math.round(v*100)+'%'):'No output device';
  this._volumeIcon.icon_name=muted||v===0?'audio-volume-muted-symbolic':v<0.34?'audio-volume-low-symbolic':v<0.67?'audio-volume-medium-symbolic':'audio-volume-high-symbolic';
  const present=Boolean(this._battery?.is_present)&&this._battery?.kind===this._upower?.DeviceKind.BATTERY;this._batteryIcon.visible=present;this._batteryLabel.visible=present;
  if(present){const pct=Math.round(this._battery.percentage);const charging=this._battery.state===this._upower.DeviceState.CHARGING;this._batteryIcon.icon_name='battery-level-'+Math.max(0,Math.min(100,Math.round(pct/10)*10))+(charging?'-charging':'')+'-symbolic';this._batteryLabel.text='Battery · '+pct+'%'+(charging?' · Charging':'');}
 }
 position(m){if(!m)return;this._monitor=m;const w=Math.min(400,m.width-24);const g=panelGeometry(m,w,590,88);this.panel.set_size(g.width,g.height);this.panel.set_position(g.x,g.y);}
 toggle(){if(isOpen(this.panel)){this.hide();return;}this._closeOthers();this._refresh();this._refreshProfiles();this.position(this._monitor);showPanel(this.panel,this.panel);}
 hide(){hidePanel(this.panel);}
 destroy(){resetMotion(this.panel);this._alive=false;if(this._source)for(const id of this._sourceSignals??[])this._source.disconnect(id);if(this._sink)for(const id of this._sinkSignals??[])this._sink.disconnect(id);for(const [o,id] of this._signals)o.disconnect(id);this.panel.destroy();this.actor.destroy();}
}