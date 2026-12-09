// Run: node portfolio/test-strategy-map.cjs
// Tests the exact canonical HTML implementation, not a separately maintained copy.
// The reference uses the Lance-Williams distance update rather than centroid merging.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.join(__dirname,'strategy-map.html'),'utf8');
const json = html.match(/const data=(\{.*\});\nfunction ward/);
assert(json, 'embedded data not found');
const data = JSON.parse(json[1]);
const code = html.slice(html.indexOf('function ward('),html.indexOf('function shapes('));
const ward = vm.runInNewContext(code+';ward');
assert.equal(data.rows.length,133);
assert.equal(new Set(data.rows.map(r=>r.id)).size,133);
assert.equal(data.features.length,5);
assert(data.rows.every(r=>r.v.length===5&&r.v.every(Number.isFinite)&&!('outcome' in r)));
function independent(rows,selected,k){
 const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
 const mu=selected.map(j=>mean(rows.map(r=>r.v[j])));
 const sd=selected.map((j,q)=>Math.sqrt(mean(rows.map(r=>(r.v[j]-mu[q])**2)))||1);
 const z=rows.map(r=>selected.map((j,q)=>(r.v[j]-mu[q])/sd[q]));
 const nn=z.length;
 const dist=Array.from({length:nn},(_,i)=>Float64Array.from({length:nn},(_,j)=>z[i].reduce((s,p,q)=>s+(p-z[j][q])**2,0)/2));
 let alive=Array.from({length:nn},(_,i)=>i),g=z.map((_,i)=>[i]);
 while(alive.length>k){
  let best=Infinity,a,b;
  for(let i=0;i<alive.length;i++)for(let j=i+1;j<alive.length;j++){
   const ai=alive[i],bi=alive[j];
   if(dist[ai][bi]<best){best=dist[ai][bi];a=ai;b=bi}
  }
  const m=g[a].length,n=g[b].length;
  for(const c of alive){
   if(c===a||c===b)continue;
   const q=g[c].length;
   dist[a][c]=dist[c][a]=((m+q)*dist[a][c]+(n+q)*dist[b][c]-q*best)/(m+n+q);
  }
  g[a]=g[a].concat(g[b]);alive=alive.filter(c=>c!==b);
 }
 return alive.map(i=>g[i]);
}
function signature(groups){return groups.map(g=>g.slice().sort((a,b)=>a-b).join(',')).sort().join('|')}
let total=0;
for(let mask=1;mask<32;mask++){
 const sel=[0,1,2,3,4].filter(j=>mask&(1<<j));
 for(let k=2;k<=6;k++){
  const got=ward(data.rows,sel,k).map(g=>g.ids),expected=independent(data.rows,sel,k);
  assert.equal(got.length,k);
  assert.equal(got.flat().length,133);
  assert.equal(new Set(got.flat()).size,133);
  assert.equal(signature(got),signature(expected),`Partition mismatch mask=${mask}, k=${k}`);
  total++;
 }
}
assert.equal(total,155);
assert.equal(JSON.stringify(ward(data.rows,[0,1,2],5).map(g=>g.ids.length)),'[33,21,33,30,16]');
console.log('155 exact partition comparisons passed; default sizes reproduced. This tests computation, not epidemiological validity or browser rendering.');
