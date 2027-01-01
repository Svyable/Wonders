// Replay the production rendering functions; no synthetic records enter materials.json.
import fs from 'node:fs';
import assert from 'node:assert/strict';
const read=p=>fs.readFileSync(new URL('../source/'+p,import.meta.url),'utf8');
const production=JSON.parse(read('materials.json'));
const template=read('template.html');
const escapeSource=template.match(/function escapeHtml\([^\n]+/)[0];
const renderer=read('materials_layer.js');
const make=data=>new Function('MATERIALS',escapeSource+'\n'+renderer+'\nreturn {materialDetails,materialBody};')(data);
const fixture={records:[{id:'control',scope:'Synthetic fixture',context:'<unsafe>',claims:[
  {material:'<stone>',use:'Named use',kind:'stone',evidence:'documented',sources:[{label:'Source',url:'https://example.org/'}],
   origin:{status:'unknown',locality:null,note:'Not established'}}
]}]};
const f=make(fixture);
const unknown=f.materialDetails('absent');
assert.match(unknown,/No reviewed material record/);
assert.doesNotMatch(unknown,/Documented source locality|Likely source locality/);
const html=f.materialDetails('control');
assert.match(html,/^<details class="materials-panel">/);
assert.match(html,/&lt;unsafe&gt;|&lt;stone&gt;/);
assert.match(html,/Origin not established/);
assert.doesNotMatch(html,/Transport evidence/);
const p=make(production);
for(const r of production.records){
  const html=p.materialDetails(r.id);
  assert.equal((html.match(/<article class="material-claim">/g)||[]).length,r.claims.length,r.id);
  assert.match(html,/^<details class="materials-panel">/);
  for(const c of r.claims){
    assert.ok(html.includes(c.sources[0].url.replace(/&/g,'&amp;')),r.id);
  }
}
console.log('Native materials rendering: unknown, escaped fixture, collapsed drawer and all reviewed record links PASS');
