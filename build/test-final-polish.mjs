import assert from 'node:assert/strict';import {appBudget,panelGeometry} from './frame-taskbar/geometry.js';
for(const width of [640,800,1024,1366,1920,2560])for(const layout of ['frame','classic','floating']){const n=appBudget(width,layout,3);assert.ok(n>=1&&n<=14);}
assert.ok(appBudget(800,'frame')<appBudget(1920,'frame'));
for(const [width,height] of [[640,480],[800,600],[1920,1080],[2520,1680]]){const m={x:-100,y:20,width,height};for(const align of ['left','right','center']){const g=panelGeometry(m,500,510,78,align);assert.ok(g.x>=m.x&&g.x+g.width<=m.x+width);assert.ok(g.y>=m.y&&g.y+g.height<=m.y+height);}}
