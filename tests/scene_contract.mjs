// Exercise the actual native scene engine, not a second approximate implementation.
import fs from 'node:fs';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const read=name=>JSON.parse(fs.readFileSync(new URL('../source/'+name+'.json',import.meta.url),'utf8'));
const portals=read('portals'), sites=read('sites');
const code=fs.readFileSync(new URL('../source/timeportal_engine.js',import.meta.url),'utf8');
const colors=code.slice(code.indexOf('const TP_COLORS ='),code.indexOf('let tp ='));
const sceneCode=code.slice(code.indexOf('function tpScene('),code.indexOf('function tpDraw('));
const factory=new Function('PORTALS',colors+'\nconst PORTAL_MAP=new Map(PORTALS.map(p=>[p.id,p]));const tpClamp=(v,a,b)=>Math.max(a,Math.min(b,v));function tpLerp(a,b,t){return a+(b-a)*t}\n'+sceneCode+'\nreturn tpScene;');
const scene=factory(portals);
let authored=0,frames=0;const sceneHashes=new Set();
for (const p of portals){
 const hashes=[];
 for (const t of [0,1,2]){
  const raw=scene(p.id,t);
  assert.ok(raw.faces.length>raw.baseFaceCount,p.id+' empty geometry');
  assert.ok(raw.faces.length<30000,p.id+' geometry unexpectedly unbounded');
  assert.ok(raw.faces.every(f=>f.points.length>=3&&f.points.every(pt=>pt.length===3&&pt.every(Number.isFinite))),p.id+' invalid geometry');
  hashes.push(crypto.createHash('sha256').update(JSON.stringify(raw.faces.slice(raw.baseFaceCount))).digest('hex'));frames++;
 }
 if(p.scene){
  authored++;
  assert.equal(new Set(hashes).size,3,p.id+' phase geometry not visibly distinct');
  const geometry=hashes.join(':');assert.ok(!sceneHashes.has(geometry),p.id+' repeated authored scene');sceneHashes.add(geometry);
 }
}
assert.equal(sites.length,portals.length+2);
console.log('Native scene replay:',frames,'phase geometries,',authored,'distinct authored sites, all finite/nonempty');
