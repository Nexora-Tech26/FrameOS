import assert from 'node:assert/strict';
import {panelGeometry} from '../../build/frame-taskbar/geometry.js';
for(const [width,height] of [[1,1],[12,40],[640,480],[1024,768],[1536,864],[1920,1080]]){
 for(const align of ['left','center','right']){
  const m={x:-1920,y:-20,width,height};
  const g=panelGeometry(m,500,510,78,align);
  assert.ok(g.x>=m.x&&g.x+g.width<=m.x+width);
  assert.ok(g.y>=m.y&&g.y+g.height<=m.y+height);
 }
}
console.log('Display geometry checks passed');
