import assert from 'node:assert/strict';import {connectedDevices} from './frame-taskbar/device-state.js';import fs from 'node:fs';
assert.deepEqual(connectedDevices({a:{'org.bluez.Device1':{Connected:false,Alias:'Off'}},b:{'org.bluez.Device1':{Connected:true,Alias:'Headphones'}}}),[{name:'Headphones',icon:'bluetooth'}]);
assert.deepEqual(connectedDevices({}),[]);
const e=fs.readFileSync(new URL('./frame-taskbar/extension.js',import.meta.url),'utf8');for(const s of ['_startBubble','_connected.actor','frame-app-list frame-bubble','frame-clock frame-bubble'])assert.ok(e.includes(s),s);
console.log('Bubble desktop source and connected-device checks passed');
