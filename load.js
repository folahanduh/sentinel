// Public preview for GitHub Pages: shows the real page in app/ with the snapshot in data/db/.
// The browser version of dev/serve.py. Changes are kept in memory only and vanish on reload.
// Claude and the market connectors exist only inside the claude.ai artifact. live/ adds the live voice.
async function loadSentinel(root,{live=null,fresh}={}){
  const names=['calls','memory','assets','docs','mind','lab'],get=async u=>{const r=await fetch(root+u);if(!r.ok)throw Error(u+' '+r.status);return r};
  const [page,...dbs]=await Promise.all([get('app/index.html').then(r=>r.text()),...names.map(n=>get(`data/db/${n}.json`).then(r=>r.json()))]);
  const DB=Object.fromEntries(names.map((n,i)=>[n,dbs[i]])),cb={},snap=c=>({docs:Object.entries(DB[c]||{}).map(([id,v])=>({id,data:()=>v}))}),hit=c=>(cb[c]||[]).forEach(f=>f(snap(c)));fresh?.(DB);
  const db={collection:c=>({onSnapshot:f=>{(cb[c]=cb[c]||[]).push(f);setTimeout(()=>f(snap(c)),30)}}),doc:p=>{const [c,id]=p.split('/');DB[c]=DB[c]||{};return{get:async()=>({exists:!!DB[c][id],data:()=>DB[c][id]}),set:async v=>{DB[c][id]=v;hit(c)},update:async v=>{DB[c][id]=Object.assign(DB[c][id]||{},v);hit(c)},delete:async()=>{delete DB[c][id];hit(c)}}}};
  window.claude={use:async n=>n=='db'?db:n=='live'?live:null};
  document.open();document.write(page.replace('<head>',`<head><base href="${root}app/">`));document.close();
}
const sentinelFailed=e=>{document.getElementById('s').textContent='Sentinel could not load. Reload the page to try again.';console.error(e)};
