import {ClipboardCard} from './clipboard.js';
import {searchRank} from './search.js';
import {ActivityCard} from './activity.js';
import St from 'gi://St';
import * as SystemActions from 'resource:///org/gnome/shell/misc/systemActions.js';
import GObject from 'gi://GObject';
import Meta from 'gi://Meta';
import {WindowTools} from './window-tools.js';
import {Glass} from './glass.js';
import {barGeometry, appBudget,panelGeometry} from './geometry.js';
const wmCount=wm=>wm?.n_workspaces??1;
import {ConnectedDevices} from './connected.js';
import {containsActor} from './panel-dismiss.js';
import {BannerPosition} from './banner-position.js';
import {NotificationCenter} from './notifications.js';
import Clutter from 'gi://Clutter';
import Shell from 'gi://Shell';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as AppFavorites from 'resource:///org/gnome/shell/ui/appFavorites.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';


import {showPanel,hidePanel,appear,resetMotion} from './motion.js';
export default class FrameTaskbar extends Extension {
 enable() {
   this._signals=[]; this._open=false;this._refreshId=0;this._launchId=0;this._searchId=0;
   this._layoutSettings=new Gio.Settings({schema_id:'org.frameos.desktop'});
   this._layout=this._layoutSettings.get_string('layout');if(this._layout==='touch')this._layout='frame';
   try {
     this._apps=Shell.AppSystem.get_default(); this._favorites=AppFavorites.getAppFavorites();
     this._bar=new St.BoxLayout({style_class:'frame-taskbar',reactive:true});
     this._left=new St.BoxLayout({x_expand:true,y_align:Clutter.ActorAlign.CENTER,style_class:'frame-task-zone'});this._center=new St.BoxLayout({y_align:Clutter.ActorAlign.CENTER,style_class:'frame-center-zone'});this._right=new St.BoxLayout({x_expand:true,y_align:Clutter.ActorAlign.CENTER,x_align:Clutter.ActorAlign.END,style_class:'frame-task-zone'});this._bar.add_child(this._left);this._bar.add_child(this._center);this._bar.add_child(this._right);
     this._start=new St.Button({style_class:'frame-start-button',accessible_name:'Start',can_focus:true,child:new St.Icon({gicon:new Gio.FileIcon({file:Gio.File.new_for_path(this.path+'/logo.svg')}),icon_size:28})});
     this._start.connect('clicked',()=>this._toggle());
     this._start.y_align=Clutter.ActorAlign.CENTER;this._start.x_align=Clutter.ActorAlign.CENTER;const startSlot=new St.BoxLayout({vertical:true,y_align:Clutter.ActorAlign.CENTER,style_class:'frame-bubble frame-start-bubble'});startSlot.add_child(this._start);this._left.add_child(startSlot);this._startBubble=startSlot;
     
     this._list=new St.BoxLayout({style_class:'frame-app-list frame-bubble',x_expand:true});
     this._list.y_align=Clutter.ActorAlign.CENTER;this._left.add_child(this._list);

     this._workspaces=new St.BoxLayout({style_class:'frame-workspaces frame-bubble',y_align:Clutter.ActorAlign.CENTER});this._center.add_child(this._workspaces);
     this._watch(global.workspace_manager,'active-workspace-changed',()=>this._renderWorkspaces());
     this._watch(global.workspace_manager,'notify::n-workspaces',()=>this._renderWorkspaces());
     this._renderWorkspaces();
     this._clock=new St.Button({style_class:'frame-clock frame-bubble',can_focus:true,accessible_name:'Calendar and notifications'});
     this._clock.connect('clicked',()=>{this._hide();this._system?.hide();this._notifications?.toggle();});
     this._nativeSettings=new St.Button({style_class:'frame-app-button frame-bubble',accessible_name:'Quick settings',can_focus:true,child:new St.Icon({icon_name:'emblem-system-symbolic',icon_size:22})});
     this._nativeSettings.connect('clicked',()=>{this._hide();Gio.Subprocess.new(['/usr/local/bin/frameos-settings'],Gio.SubprocessFlags.NONE);});
     this._right.add_child(this._nativeSettings);
     this._connected=new ConnectedDevices(()=>this._closePanels());this._right.add_child(this._connected.actor);
     this._right.add_child(this._clock);
     this._launchpad=new St.Button({style_class:'frame-app-button frame-bubble',can_focus:true,accessible_name:'All applications',child:new St.Icon({icon_name:'view-app-grid-symbolic',icon_size:30})});
     this._launchpad.connect('clicked',()=>{this._hide();this._system?.hide();Main.overview.showApps();});
     this._right.add_child(this._launchpad);
     for(const a of [this._startBubble,this._list,this._workspaces,this._clock,this._nativeSettings,this._connected.actor,this._launchpad])this._sizeBubble(a);
     this._watch(this._layoutSettings,'changed::layout',()=>{if(this._layoutChangeId)return;this._layoutChangeId=GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE,()=>{this._layoutChangeId=0;const previous=this._layout;try{this._closePanels();this._layout=this._layoutSettings.get_string('layout');this._applyLayout();console.log('FRAME_LAYOUT_APPLIED '+this._layout);}catch(err){console.error('FRAME_LAYOUT_ERROR '+err.stack);this._layout=previous;try{this._applyLayout();this._layoutSettings.set_string('layout',previous);}catch(recovery){console.error(recovery.stack);}}return GLib.SOURCE_REMOVE;});});
     Main.layoutManager.addChrome(this._bar,{affectsStruts:true,trackFullscreen:true});
     this._menu=new St.BoxLayout({vertical:true,style_class:'frame-start-menu',reactive:true,visible:false});
     
     this._search=new St.Entry({hint_text:'Search applications…',can_focus:true,style_class:'frame-search'});
     this._menu.add_child(this._search);
     this._activity=new ActivityCard();this._menu.add_child(this._activity.actor);
     this._clipboard=new ClipboardCard();this._menu.add_child(this._clipboard.actor);
     this._section=new St.Label({text:'Pinned applications',style_class:'frame-section'});
     const head=new St.BoxLayout({style_class:'frame-footer'});this._section.x_expand=true;head.add_child(this._section);this._allButton=new St.Button({label:'All apps ›',style_class:'frame-action',can_focus:true});this._allButton.connect('clicked',()=>{this._all=!this._all;this._search.set_text('');this._renderMenu();});head.add_child(this._allButton);this._menu.add_child(head);
     const scroll=new St.ScrollView({style_class:'frame-scroll',overlay_scrollbars:true,y_expand:true});
     this._results=new St.BoxLayout({vertical:true});
     scroll.set_child ? scroll.set_child(this._results) : scroll.add_actor(this._results);this._menu.add_child(scroll);
     const footer=new St.BoxLayout({style_class:'frame-start-footer'});
     const user=new St.BoxLayout({x_expand:true,style_class:'frame-menu-row',y_align:Clutter.ActorAlign.CENTER});
     user.add_child(new St.Icon({icon_name:'avatar-default-symbolic',icon_size:28}));user.add_child(new St.Label({text:GLib.get_real_name(),y_align:Clutter.ActorAlign.CENTER}));footer.add_child(user);
     for(const [icon,label,callback] of [['preferences-system-symbolic','Settings',()=>Gio.Subprocess.new(['/usr/local/bin/frameos-settings'],Gio.SubprocessFlags.NONE)],['system-lock-screen-symbolic','Lock',()=>SystemActions.getDefault().activateLockScreen()],['system-shutdown-symbolic','Power',()=>this._powerMenu()]]){
      const b=new St.Button({child:new St.Icon({icon_name:icon,icon_size:22}),accessible_name:label,can_focus:true,style_class:'frame-action'});b.connect('clicked',()=>{if(label!=='Power')this._hide();try{callback();}catch(e){console.error('Frame Start action: '+e.message);}});footer.add_child(b);
     }
     this._menu.add_child(footer);
     Main.uiGroup.add_child(this._menu);this._menu.hide();
     this._watch(this._search.clutter_text,'text-changed',()=>{if(this._searchId)GLib.source_remove(this._searchId);this._searchId=GLib.timeout_add(GLib.PRIORITY_DEFAULT,100,()=>{this._searchId=0;if(this._open){try{this._renderMenu();}catch(e){console.error('Frame Start search: '+e.stack);}}return GLib.SOURCE_REMOVE;});});
     this._watch(this._menu,'key-press-event',(_a,e)=>{if(e.get_key_symbol()===Clutter.KEY_Escape){this._hide();return Clutter.EVENT_STOP;}return Clutter.EVENT_PROPAGATE;});
     this._watch(this._apps,'app-state-changed',()=>this._queueApps());
     this._watch(this._apps,'installed-changed',()=>this._queueApps());
     this._watch(this._favorites,'changed',()=>this._queueApps());
     this._watch(this._layoutSettings,'changed::start-pins',()=>{if(this._open)this._renderMenu();});
     this._watch(global.display,'notify::focus-window',()=>{this._syncActiveApp();if(global.display.focus_window&&this._open)this._hide();});
     this._watch(global.display,'window-created',()=>this._queueApps());
     this._watch(Main.layoutManager,'monitors-changed',()=>{this._renderWorkspaces();this._renderApps();this._position();});
     this._watch(Main.overview,'showing',()=>this._closePanels());
     this._watch(global.stage,'captured-event',(_stage,event)=>this._outsideEvent(event));
     
     this._tick();this._timer=GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT,15,()=>{this._tick();return GLib.SOURCE_CONTINUE;});
     try{this._banners=new BannerPosition();}catch(e){console.warn(e);}
     this._notifications=new NotificationCenter(()=>{this._hide();this._system?.hide();},()=>this._system?.toggle());
     this._tools=new WindowTools(this);this._glass=new Glass(this._layoutSettings);this._glass.attach(this._bar,18);for(const a of [this._startBubble,this._list,this._workspaces,this._clock,this._nativeSettings,this._launchpad,this._connected.actor])this._glass.attach(a,18);this._glass.attach(this._menu,24);this._glass.attach(this._notifications.panel,24);this._glass.attach(this._tools.panel,16);this._interface=new Gio.Settings({schema_id:'org.gnome.desktop.interface'});this._a11y=new Gio.Settings({schema_id:'org.gnome.desktop.a11y.interface'});this._watch(this._interface,'changed::color-scheme',()=>this._syncTheme());this._watch(this._layoutSettings,'changed::oled-palette',()=>this._syncTheme());this._watch(this._interface,'changed::icon-theme',()=>{this._queueApps();if(this._open)this._renderMenu();});this._watch(this._a11y,'changed::high-contrast',()=>this._syncTheme());this._syncTheme();this._menu.hide();this._notifications.hide();this._applyLayout();
     try{Main.wm.addKeybinding('frame-search',this._layoutSettings,Meta.KeyBindingFlags.NONE,Shell.ActionMode.NORMAL,()=>{if(!this._open)this._toggle();else this._search.grab_key_focus();});this._searchBinding=true;}catch(e){console.warn('Frame Search shortcut: '+e.message);}
     // The standard overlay handler calls Main.overview.toggle(). Intercept that method
     // instead of guessing signal handler IDs. Explicit overview.show() still works.
     this._originalOverviewToggle=Main.overview.toggle;
     this._frameOverviewToggle=()=>{if(!Main.sessionMode.isLocked&&!Main.sessionMode.isGreeter)this._toggle();};
     Main.overview.toggle=this._frameOverviewToggle;
     this._wmSettings=new Gio.Settings({schema_id:'org.gnome.mutter'});
     this._oldOverlay=this._wmSettings.get_string('overlay-key');
     this._wmSettings.set_string('overlay-key','Super_L');
     // Native overlay-key may call show() directly depending on shell release.
     // Block the native handler only if its ID can be identified, before adding ours.
     try{const id=GObject.signal_handler_find(global.display,{signalId:GObject.signal_lookup('overlay-key',Meta.Display.$gtype)});if(id){GObject.signal_handler_block(global.display,id);this._overlaySignal=id;this._watch(global.display,'overlay-key',()=>this._frameOverviewToggle());}}catch(e){console.warn('Frame overlay fallback: '+e.message);}
     this._panelWasVisible=Main.layoutManager.panelBox.visible;this._dash=Main.overview.dash;this._dashWasVisible=this._dash?.visible;this._enforceChrome=()=>{if(this._layout==='floating'||Main.sessionMode.isLocked||Main.sessionMode.isGreeter)return;Main.layoutManager.panelBox.hide();Main.panel.hide();this._dash?.hide();};this._nativePanelWasVisible=Main.panel.visible;this._watch(Main.panel,'notify::visible',()=>{if(Main.panel.visible)this._enforceChrome();});this._watch(Main.layoutManager.panelBox,'notify::visible',()=>{if(Main.layoutManager.panelBox.visible)this._enforceChrome();});if(this._dash)this._watch(this._dash,'notify::visible',()=>{if(this._dash.visible)this._enforceChrome();});this._enforceChrome();this._updateNativePanel();Main.overview.hide();this._closePanels();this._watch(Main.sessionMode,'updated',()=>{this._updateNativePanel();this._closePanels();});
     console.log('FRAME_TASKBAR_CORE_READY');
     // Optional modules must never prevent Start or the taskbar from loading.
     this._generation=(this._generation??0)+1;
     const generation=this._generation;
     import('./system.js').then(({SystemControls})=>{
       if(this._generation!==generation||!this._bar)return;
       this._system=new SystemControls(()=>{this._hide();this._notifications?.hide();},()=>this._notifications?.toggle());
       this._right.insert_child_at_index(this._system.actor,0);this._sizeBubble(this._system.actor);this._system.actor.add_style_class_name('frame-bubble');this._glass.attach(this._system.actor,18);
       this._system.hide();this._system.actor.visible=this._layout!=='floating';this._glass.attach(this._system.panel,24);this._syncTheme();this._nativeSettings.hide();this._position();console.log('FRAME_CONTROL_READY');
     }).catch(e=>console.error('Frame Control Center unavailable: '+e.stack));
     // Keep the native top panel available during preview: its menu anchors remain functional.
   } catch(e){console.error('FRAME_TASKBAR_CORE_ERROR '+e.stack);try{this.disable();}finally{Main.layoutManager.panelBox.show();Main.panel.show();}throw e;}
 }
 _outsideEvent(event){
  const type=event.type();
  const panels=[this._menu,this._system?.panel,this._notifications?.panel,this._tools?.panel].filter(a=>a?.visible);
  if(!panels.length)return Clutter.EVENT_PROPAGATE;
  if(type===Clutter.EventType.KEY_PRESS&&event.get_key_symbol()===Clutter.KEY_Escape){this._closePanels();return Clutter.EVENT_STOP;}
  if(type!==Clutter.EventType.BUTTON_PRESS&&type!==Clutter.EventType.TOUCH_BEGIN)return Clutter.EVENT_PROPAGATE;
  try{
   const [x,y]=event.get_coords();
   const target=global.stage.get_actor_at_pos(Clutter.PickMode.REACTIVE,x,y);
   if(panels.some(p=>containsActor(p,target)))return Clutter.EVENT_PROPAGATE;
   // Preserve the toggle button's own click handling, including switching panels.
   if([this._start,this._clock,this._system?.actor].some(a=>a&&containsActor(a,target)))return Clutter.EVENT_PROPAGATE;
   this._closePanels();
  }catch(err){console.warn('Frame outside click: '+err.message);}
  return Clutter.EVENT_PROPAGATE;
 }
 _syncTheme(){const contrast=this._a11y.get_boolean('high-contrast'),light=this._interface.get_string('color-scheme')!=='prefer-dark';for(const actor of [this._bar,this._startBubble,this._list,this._workspaces,this._clock,this._nativeSettings,this._launchpad,this._connected?.actor,this._system?.actor,this._menu,this._tools?.panel,this._notifications?.panel,this._system?.panel]){if(!actor)continue;actor.remove_style_class_name('frame-light');actor.remove_style_class_name('frame-oled');actor.remove_style_class_name('frame-dark');actor.remove_style_class_name('frame-contrast');if(contrast)actor.add_style_class_name('frame-contrast');else if(light)actor.add_style_class_name('frame-light');else if(this._layoutSettings.get_boolean('oled-palette'))actor.add_style_class_name('frame-oled');else actor.add_style_class_name('frame-dark');}this._glass?.update();}
 _watch(o,s,f){this._signals.push([o,o.connect(s,f)]);}
 _tick(){this._clock.label=GLib.DateTime.new_now_local().format('%H:%M\n%d.%m');}
 _updateNativePanel(){if(Main.sessionMode.isLocked||Main.sessionMode.isGreeter)return;if(this._layout==='floating'){Main.layoutManager.panelBox.show();Main.panel.show();}else this._enforceChrome?.();}
 _applyLayout(){
   const dock=this._layout==='floating';
   for(const cls of ['frame-layout-frame','frame-layout-classic','frame-layout-dock'])this._bar.remove_style_class_name(cls);
   this._bar.add_style_class_name('frame-layout-'+(dock?'dock':this._layout==='classic'?'classic':'frame'));
   const classic=this._layout==='classic';this._left.x_expand=classic;this._right.x_expand=false;this._list.x_expand=classic;this._center.x_expand=!dock;this._center.x_align=Clutter.ActorAlign.CENTER;this._connected?.setAllowed(!dock);this._glass?.update();
   this._list.x_align=dock?Clutter.ActorAlign.CENTER:Clutter.ActorAlign.FILL;
   this._center.visible=!dock;this._clock.visible=!dock;this._nativeSettings.visible=!dock&&!this._system;if(this._system)this._system.actor.visible=!dock;
   this._launchpad.visible=dock;this._updateNativePanel();
   this._position();
   try{this._renderApps();this._position();}catch(e){console.error('Frame apps: '+e.stack);}
   this._bar.show();
   this._bar.queue_relayout();
 }
 _sizeBubble(a){if(!a)return;a.set_height(48);a.y_align=Clutter.ActorAlign.CENTER;}
 _position(){const m=Main.layoutManager.primaryMonitor;if(!m)return;
   const dock=this._layout==='floating',floating=this._layout!=='classic';
   const gbar=barGeometry(m,this._layout,this._list.get_n_children());
   const inset=gbar.inset,h=gbar.contentHeight;
   this._bar.set_size(gbar.width,gbar.height);this._bar.set_position(gbar.x,gbar.y);
   this._system?.position(m);this._notifications?.position(m);this._banners?.update();
   const g=panelGeometry(m,500,510,h+inset+10,dock?'center':'left');
   this._menu.set_size(g.width,g.height);this._menu.set_position(g.x,g.y);
 }
 _renderWorkspaces(){if(!this._workspaces)return;this._workspaces.destroy_all_children();const wm=global.workspace_manager;const active=wm.get_active_workspace_index();this._workspaces.visible=wm.n_workspaces>2&&(Main.layoutManager.primaryMonitor?.width??1024)>=1000;for(let i=0;i<wm.n_workspaces;i++){const b=new St.Button({label:String(i+1),style_class:'frame-workspace-button',can_focus:true,accessible_name:'Workspace '+(i+1)});if(i===active)b.add_style_pseudo_class('checked');b.connect('clicked',()=>{this._closePanels();const w=wm.get_workspace_by_index(i);if(w)w.activate(global.get_current_time());});this._workspaces.add_child(b);}}
 _renderApps(){
   this._tools?.hide();this._list.destroy_all_children();this._appButtons=new Map();
   const apps=[...this._favorites.getFavorites(),...this._apps.get_running()];const ids=new Set();
   const focus=global.display.focus_window;const active=focus?Shell.WindowTracker.get_default().get_window_app(focus):null;
   for(const app of apps){const id=app.get_id();if(ids.has(id))continue;ids.add(id);if(ids.size>appBudget(Main.layoutManager.primaryMonitor?.width??1024,this._layout,wmCount(global.workspace_manager)))break;
     const item=new St.BoxLayout({vertical:true,y_align:Clutter.ActorAlign.CENTER,style_class:'frame-app-item'});
     const b=new St.Button({style_class:'frame-app-button',can_focus:true,y_align:Clutter.ActorAlign.CENTER,x_align:Clutter.ActorAlign.CENTER,accessible_name:app.get_name(),child:app.create_icon_texture(28)});
     this._appButtons.set(id,b);if(active?.get_id()===id)b.add_style_pseudo_class('checked');
     b.connect('clicked',()=>this._launch(app,true));this._tools?.bind(b,app,true);
     b.y_align=Clutter.ActorAlign.CENTER;item.add_child(b);item.add_child(new St.Widget({x_align:Clutter.ActorAlign.CENTER,style_class:app.get_windows().some(w=>!w.skip_taskbar)?'frame-indicator':'frame-indicator empty'}));this._list.add_child(item);
   }
 }
 _syncActiveApp(){const focus=global.display.focus_window;const id=focus?Shell.WindowTracker.get_default().get_window_app(focus)?.get_id():null;for(const [key,b] of this._appButtons??[]){if(key===id)b.add_style_pseudo_class('checked');else b.remove_style_pseudo_class('checked');}}
 _renderMenu(){
   this._results.destroy_all_children();
   const q=this._search.clutter_text.get_text().trim().toLocaleLowerCase();
   this._allButton.label=this._all?'‹ Pinned':'All apps ›';
   this._activity?.setAllowed(!q&&!this._all);this._clipboard?.setAllowed(!q&&!this._all);
   this._section.text=q?'Search results':this._all?'All applications':'Pinned';
   const installed=()=>this._apps.get_installed().filter(i=>i.should_show()).map(i=>this._apps.lookup_app(i.get_id())).filter(Boolean);
   const apps=(q||this._all?installed():this._startApps()).filter(a=>!q||a.get_name().toLocaleLowerCase().includes(q)||a.get_id().toLowerCase().includes(q));
   if(q)apps.sort((a,b)=>searchRank(a.get_name(),a.get_id(),q)-searchRank(b.get_name(),b.get_id(),q)||a.get_name().localeCompare(b.get_name()));
   else if(this._all)apps.sort((a,b)=>a.get_name().localeCompare(b.get_name()));
   if(q){
    const windows=global.display.get_tab_list(Meta.TabList.NORMAL_ALL,null).filter(w=>!w.skip_taskbar&&String(w.get_title()??'').toLocaleLowerCase().includes(q)).slice(0,8);
    if(windows.length){this._results.add_child(new St.Label({text:'Open windows',style_class:'frame-start-subheading'}));for(const w of windows){const b=new St.Button({label:String(w.get_title()??'Window').slice(0,65),style_class:'frame-menu-button',can_focus:true});b.connect('clicked',()=>{this._hide();Main.activateWindow(w);});this._results.add_child(b);}}
   }
   if(!q&&!this._all){
    const columns=Math.max(2,Math.min(5,Math.floor((this._menu.width-32)/84)));
    let row=null;
    apps.slice(0,15).forEach((app,i)=>{if(i%columns===0){row=new St.BoxLayout({style_class:'frame-start-grid-row'});this._results.add_child(row);}row.add_child(this._appTile(app));});
    const recent=this._layoutSettings.get_strv('recent-apps').map(id=>this._apps.lookup_app(id)).filter(Boolean).slice(0,3);
    if(recent.length){
     this._results.add_child(new St.Label({text:'Recent',style_class:'frame-start-subheading'}));
     for(const app of recent)this._results.add_child(this._appRow(app));
    }
   }else{let letter='';for(const app of apps.slice(0,200)){if(!q){const next=app.get_name().slice(0,1).toUpperCase();if(next!==letter){letter=next;this._results.add_child(new St.Label({text:letter,style_class:'frame-start-subheading'}));}}this._results.add_child(this._appRow(app));}}
   if((q||this._all)&&!apps.length&&this._results.get_n_children()===0)this._results.add_child(new St.Label({text:'No applications found',style_class:'frame-section'}));
 }
 _appTile(app){const box=new St.BoxLayout({vertical:true,style_class:'frame-start-tile-content'});box.add_child(app.create_icon_texture(40));const label=new St.Label({text:app.get_name().length>16?app.get_name().slice(0,15)+'…':app.get_name()});box.add_child(label);const b=new St.Button({child:box,style_class:'frame-start-tile',can_focus:true,accessible_name:app.get_name()});b.connect('clicked',()=>this._launch(app,false));this._tools?.bind(b,app,false);return b;}
 _appRow(app){const row=new St.BoxLayout({style_class:'frame-menu-row'});row.add_child(app.create_icon_texture(30));row.add_child(new St.Label({text:app.get_name(),y_align:Clutter.ActorAlign.CENTER,x_expand:true}));const b=new St.Button({child:row,style_class:'frame-menu-button',can_focus:true,accessible_name:app.get_name()});b.connect('clicked',()=>this._launch(app,false));this._tools?.bind(b,app,false);return b;}
 _powerMenu(){this._clipboard?.setAllowed(false);this._activity?.setAllowed(false);this._results.destroy_all_children();this._section.text='Power options';const actions=SystemActions.getDefault();for(const [label,method] of [['Suspend','activateSuspend'],['Restart','activateRestart'],['Shut down','activatePowerOff'],['Log out','activateLogout']]){if(typeof actions[method]!=='function')continue;const b=new St.Button({label,style_class:'frame-menu-button',can_focus:true});b.connect('clicked',()=>{this._hide();try{actions[method]();}catch(e){console.error(e);}});this._results.add_child(b);}const back=new St.Button({label:'Back',style_class:'frame-action'});back.connect('clicked',()=>this._renderMenu());this._results.add_child(back);}
 _toggle(){if(this._open){this._hide();return;}this._system?.hide();this._notifications?.hide();this._tools?.hide();this._all=false;this._search.set_text('');this._open=true;this._start.add_style_pseudo_class('checked');showPanel(this._menu,this._search);try{this._renderMenu();}catch(e){console.error('Frame Start: '+e.stack);this._results.destroy_all_children();const b=new St.Button({label:'Open all applications',style_class:'frame-action',can_focus:true});b.connect('clicked',()=>{this._hide();Main.overview.showApps();});this._results.add_child(b);}}
 _startApps(){const ids=this._layoutSettings.get_strv('start-pins');return ids.length?ids.map(id=>this._apps.lookup_app(id)).filter(Boolean):this._favorites.getFavorites();}
 _closePanels(){this._hide();this._system?.hide();this._notifications?.hide();this._tools?.hide();}
 _hide(){this._open=false;this._start?.remove_style_pseudo_class('checked');hidePanel(this._menu);}
 _queueApps(){if(this._refreshId)return;this._refreshId=GLib.timeout_add(GLib.PRIORITY_DEFAULT,80,()=>{this._refreshId=0;if(this._bar){try{this._renderApps();}catch(e){console.error(e);}}return GLib.SOURCE_REMOVE;});}
 _launch(app,minimize){this._hide();this._notifications?.hide();this._system?.hide();if(this._launchId)return;this._launchId=GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE,()=>{this._launchId=0;try{const focus=global.display.focus_window;const current=focus?Shell.WindowTracker.get_default().get_window_app(focus):null;const windows=app.get_windows().filter(w=>!w.skip_taskbar);if(minimize&&current?.get_id()===app.get_id()&&windows.length===1)windows[0].minimize();else {app.activate();const id=app.get_id();if(id){const old=this._layoutSettings.get_strv('recent-apps');this._layoutSettings.set_strv('recent-apps',[id,...old.filter(x=>x!==id)].slice(0,20));}}}catch(e){console.error(e);}return GLib.SOURCE_REMOVE;});}
 disable(){if(this._searchBinding){Main.wm.removeKeybinding('frame-search');this._searchBinding=false;}this._clipboard?.destroy();this._clipboard=null;this._activity?.destroy();this._activity=null;if(this._originalOverviewToggle&&Main.overview.toggle===this._frameOverviewToggle)Main.overview.toggle=this._originalOverviewToggle;this._originalOverviewToggle=null;if(this._wmSettings&&this._oldOverlay!==undefined){this._wmSettings.set_string('overlay-key',this._oldOverlay);this._oldOverlay=undefined;}this._glass?.destroy();this._glass=null;this._appButtons?.clear();this._connected?.destroy();this._connected=null;this._tools?.destroy();this._tools=null;for(const key of ['_refreshId','_launchId','_layoutChangeId','_searchId'])if(this[key]){GLib.source_remove(this[key]);this[key]=0;}if(this._overlaySignal){try{GObject.signal_handler_unblock(global.display,this._overlaySignal);}catch(e){console.error(e);}this._overlaySignal=0;}try{this._banners?.destroy();}catch(e){console.error(e);}this._banners=null;try{this._notifications?.destroy();}catch(e){console.error(e);}this._notifications=null;this._generation=(this._generation??0)+1;try{this._system?.destroy();}catch(e){console.error(e);}this._system=null;if(this._timer){GLib.source_remove(this._timer);this._timer=0;}for(const [o,id] of this._signals??[]){o.disconnect(id);}this._signals=[];if(this._nativePanelWasVisible!==undefined){Main.panel.visible=this._nativePanelWasVisible;this._nativePanelWasVisible=undefined;}if(this._panelWasVisible!==undefined){Main.layoutManager.panelBox.visible=this._panelWasVisible;this._panelWasVisible=undefined;}if(this._dash&&this._dashWasVisible!==undefined)this._dash.visible=this._dashWasVisible;this._dash=null;for(const actor of [this._menu,this._bar]){if(actor){resetMotion(actor);if(actor===this._bar)Main.layoutManager.removeChrome(actor);actor.destroy();}}this._menu=null;this._bar=null;this._open=false;}
}