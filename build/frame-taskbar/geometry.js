export function appBudget(width,layout,workspaces=1){
 const reserved=layout==='floating'?180:400+(width>=1000&&workspaces>2?Math.min(workspaces,8)*28+24:0);
 return Math.max(1,Math.min(14,Math.floor((width-reserved)/54)));
}
export function panelGeometry(m,w,h,bottom=78,align='right'){
 const margin=8,width=Math.max(1,Math.min(w,m.width-margin*2)),height=Math.max(1,Math.min(h,m.height-bottom-margin));
 const x=m.x+(align==='center'?Math.round((m.width-width)/2):align==='left'?margin:m.width-width-margin);
 return {width,height,x,y:m.y+Math.max(margin,m.height-height-bottom)};
}

export function workAreaReservation(m,barHeight,inset,gap=6){const height=Math.max(1,Math.min(m.height,barHeight+inset+gap));return {x:m.x,y:m.y+m.height-height,width:m.width,height};}
export function glassEligible({normal,dialog,fullscreen,minimized,visible,locked,contrast,enabled}){return enabled&&!locked&&!contrast&&!fullscreen&&!minimized&&visible&&(normal||dialog);}
