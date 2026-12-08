import St from 'gi://St';
export class ClipboardCard {
 constructor(){
  this.alive=true;this.allowed=true;this.generation=0;this.items=[];
  this.actor=new St.BoxLayout({vertical:true,style_class:'frame-connected-card'});
  const row=new St.BoxLayout({style_class:'frame-control-row'});this.actor.add_child(row);
  for(const [label,action] of [['Save clipboard',()=>this.capture()],['Clear saved',()=>this.clear()]]){const b=new St.Button({label,style_class:'frame-action',can_focus:true,x_expand:true});row.add_child(b);b.connect('clicked',action);}
  this.list=new St.BoxLayout({vertical:true});this.actor.add_child(this.list);
  this.render();
 }
 setAllowed(v){this.allowed=v;this.actor.visible=v;}
 capture(){const gen=++this.generation;St.Clipboard.get_default().get_text(St.ClipboardType.CLIPBOARD,(_clipboard,value)=>{
  if(!this.alive||gen!==this.generation||typeof value!=='string'||!value.trim()||value.length>16384)return;
  this.items=[value,...this.items.filter(x=>x!==value)].slice(0,8);this.render();
 });}
 clear(){this.generation++;this.items=[];this.render();}
 render(){this.list.destroy_all_children();for(const value of this.items){const b=new St.Button({label:value.replace(/\s+/g,' ').slice(0,48),accessible_name:'Restore saved clipboard item',style_class:'frame-action',can_focus:true});b.connect('clicked',()=>St.Clipboard.get_default().set_text(St.ClipboardType.CLIPBOARD,value));this.list.add_child(b);}}
 destroy(){this.alive=false;this.generation++;this.items=[];this.actor.destroy();}
}
