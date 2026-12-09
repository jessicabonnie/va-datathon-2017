// Fetch pinned U.S. Atlas 3.0.1 boundaries and retain only Virginia.
 // Run: node portfolio/vendor-boundaries.cjs [optional local source JSON]
 // The input is the projected Census 2017 counties-albers-10m file.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const URL = 'https://cdn.jsdelivr.net/npm/us-atlas@3.0.1/counties-albers-10m.json';
const html = fs.readFileSync(path.join(__dirname,'strategy-map.html'),'utf8');
const rows = JSON.parse(html.match(/const data=(\{.*\});\nfunction ward/)[1]).rows;
async function main(){
 const source = process.argv[2] ? fs.readFileSync(process.argv[2]) :
  Buffer.from(await (async()=>{const r=await fetch(URL,{signal:AbortSignal.timeout(60000)});if(!r.ok)throw Error('Boundary fetch failed: '+r.status);return r.arrayBuffer()})());
 const t=JSON.parse(source);
 assert.equal(t.type,'Topology');
 const g=t.objects.counties.geometries.filter(g=>String(g.id).padStart(5,'0').startsWith('51'));
 assert.equal(new Set(g.map(x=>x.id)).size,g.length);
 const expected=new Set(rows.map(r=>r.id));
 const actual=new Set(g.map(x=>String(x.id).padStart(5,'0')));
 assert.deepEqual([...actual].sort(),[...expected].sort(),'Boundary coverage differs from archived localities');
 const arcs=[], index=new Map();
 function mapArcs(x){
  if(Array.isArray(x))return x.map(mapArcs);
  assert(Number.isInteger(x));
  const i=x<0?~x:x;
  assert(t.arcs[i]?.length>=2);
  if(!index.has(i)){index.set(i,arcs.length);arcs.push(t.arcs[i])}
  return x<0?~index.get(i):index.get(i);
 }
 const geometries=g.map(x=>{assert(['Polygon','MultiPolygon'].includes(x.type));return {...x,arcs:mapArcs(x.arcs)}});
 const out={type:'Topology',transform:t.transform,objects:{counties:{type:'GeometryCollection',geometries}},arcs,
 source:{url:URL,sha256:crypto.createHash('sha256').update(source).digest('hex'),description:'U.S. Atlas 3.0.1; 2017 Census cartographic county boundaries; projected Albers USA; Virginia subset'}};
 const dest=path.join(__dirname,'virginia-2017-albers.json');
 fs.writeFileSync(dest,JSON.stringify(out)+'\n');
 console.log('Boundary coverage:',g.length,'of',rows.length,'; arcs:',arcs.length,'; source sha256:',out.source.sha256);
 console.log('Written:',dest);
}
main().catch(e=>{console.error(e);process.exitCode=1});
