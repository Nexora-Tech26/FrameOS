export function appBudget(width,layout,workspaces=1){
 const reserved=layout==='floating'?180:400+(width>=1000&&workspaces>2?Math.min(workspaces,8)*28+24:0);
 return Math.max(1,Math.min(14,Math.floor((width-reserved)/54)));
}
export function panelGeometry(m,w,h,bottom=78,align='right'){
 const mx=Math.max(1,m.width),my=Math.max(1,m.height);
 const margin=Math.min(8,Math.floor((mx-1)/2),Math.floor((my-1)/2));
 const reserved=Math.min(Math.max(0,bottom),Math.max(0,my-margin-1));
 const width=Math.max(1,Math.min(w,mx-margin*2)),height=Math.max(1,Math.min(h,my-reserved-margin));
 const x=m.x+(align==='center'?Math.round((mx-width)/2):align==='left'?margin:mx-width-margin);
 return {width,height,x,y:m.y+Math.max(margin,my-height-reserved)};
}

export function workAreaReservation(m,barHeight,inset,gap=6){const height=Math.max(1,Math.min(m.height,barHeight+inset+gap));return {x:m.x,y:m.y+m.height-height,width:m.width,height};}
export function glassEligible({normal,dialog,fullscreen,minimized,visible,locked,contrast,enabled}){return enabled&&!locked&&!contrast&&!fullscreen&&!minimized&&visible&&(normal||dialog);}

// Logical monitor coordinates (including negative origins and fractional scaling).
export function barGeometry(m,layout,count){
 const mw=Math.max(1,m.width),mh=Math.max(1,m.height),dock=layout==='floating';
 const inset=layout==='classic'?0:Math.min(12,Math.floor(mh/8));
 const contentHeight=Math.min(54,Math.max(1,mh-inset-6));
 const height=Math.min(mh,contentHeight+inset+6);
 const width=dock?Math.max(1,Math.min(mw-Math.min(28,Math.floor(mw/4)),Math.max(240,Math.max(0,count)*48+150))):mw;
 return {x:m.x+(dock?Math.round((mw-width)/2):0),y:m.y+mh-height,width,height,inset,contentHeight};
}
