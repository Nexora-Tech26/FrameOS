import assert from 'node:assert/strict';import {workAreaReservation,glassEligible} from './frame-taskbar/geometry.js';
const m={x:100,y:50,width:1366,height:768};
for(const inset of [0,12]){const r=workAreaReservation(m,54,inset);assert.equal(r.y+r.height,m.y+m.height);assert.equal(r.width,m.width);assert.equal(r.height,60+inset);}
const state={normal:true,dialog:false,fullscreen:false,minimized:false,visible:true,locked:false,contrast:false,enabled:true};
assert.ok(glassEligible(state));for(const key of ['fullscreen','minimized','locked','contrast'])assert.ok(!glassEligible({...state,[key]:true}));assert.ok(!glassEligible({...state,visible:false}));assert.ok(!glassEligible({...state,enabled:false}));assert.ok(!glassEligible({...state,normal:false}));
