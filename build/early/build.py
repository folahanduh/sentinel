old=open('v0.html').read()
logic=old[old.index("const NAMES="):old.index("/* 3D core")]
for a,b in [("core?.skills(S.skills.length)","core?.skills(S.skills.length)"),
 ("#ff9a52","#ff9140"),("h=120,L=S.line","h=110,L=S.line")]: logic=logic.replace(a,b)
logic=logic.replace("Skills it has grown","Skills he has grown");logic=logic.replace("fast:false};","fast:false,msgs:[]};",1)
logic=logic.replace("tree();core?.mode(S.mode);","tree();core?.mode(S.mode);calls();",1)
head='''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Sentinel command centre</title>
<meta name="claude:search" content="Clickable preview of a command centre for Sentinel, an autonomous self-improving software agent shown as a 3D armoured robot. Talk to it by text or voice, turn it, explode its armour, switch to hologram view, send a mission and press Kill. Dark film-style HUD with glowing orange wireframe. AI robot assistant and mission control mock-up with simulated figures.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira:wdth,wght@75..125,300..800&display=swap">
<style>
:root{color-scheme:dark;--bg:#050b0d;--ink:#e4eef0;--soft:#9db4ba;--line:#31474e;--ember:#ff9140;--blue:#2b7596;--red:#e5383b}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:radial-gradient(circle,#ffffff14 1px,transparent 1.2px) 0 0/16px 16px,radial-gradient(60% 60% at 50% 35%,#123036 0,#091619 55%,var(--bg) 100%) fixed var(--bg);color:var(--ink);font:400 16px/1.42 Saira,"Segoe UI",sans-serif;font-variant-numeric:tabular-nums;overflow-x:clip}
h1,h2,p,ul,dl,dd{margin:0;padding:0}ul{list-style:none}
h2{font-size:15px;font-weight:600;font-stretch:112%;color:var(--soft);margin-bottom:8px}
button,input{font:inherit;color:inherit;min-height:44px;border-radius:0}
button{background:#10262c;border:1px solid #42606a;padding:0 14px;cursor:pointer;font-weight:600}
button:hover{background:#1b3a43}button[aria-pressed=true]{border-color:var(--ember);color:var(--ember)}
:focus-visible{outline:2px solid var(--ember);outline-offset:2px}
.main{background:var(--ember);border-color:var(--ember);color:#190d04}.main:hover{background:#ffb07a}
.note{color:var(--soft);font-size:14px}[hidden]{display:none!important}
.pan{padding:14px;background:linear-gradient(var(--soft),var(--soft)) 0 0/14px 1px,linear-gradient(var(--soft),var(--soft)) 0 0/1px 14px,linear-gradient(var(--soft),var(--soft)) 100% 0/14px 1px,linear-gradient(var(--soft),var(--soft)) 100% 0/1px 14px,linear-gradient(var(--soft),var(--soft)) 0 100%/14px 1px,linear-gradient(var(--soft),var(--soft)) 0 100%/1px 14px,linear-gradient(var(--soft),var(--soft)) 100% 100%/14px 1px,linear-gradient(var(--soft),var(--soft)) 100% 100%/1px 14px,#07141899;background-repeat:no-repeat}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style></head><body>
<style>
#app{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px;padding:0 max(16px,1.6vw) 16px}
header{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:8px 24px;align-items:center;padding-top:12px}
h1{font-size:32px;line-height:1.05;font-weight:700;font-stretch:125%}
#state{font-weight:600;color:var(--ember)}.sp{margin-left:auto}header div{display:flex;flex-wrap:wrap;gap:8px}
#kill{background:var(--red);border-color:var(--red);color:#fff;font-weight:800;font-stretch:115%;padding:0 26px}#kill:hover{background:#ff5154}
#stage{grid-column:1/-1;height:min(74vh,600px);position:relative}
#stage canvas{position:absolute;inset:0;width:100%!important;height:100%!important;touch-action:pan-y;cursor:grab;mask:linear-gradient(#000 84%,transparent 97%),linear-gradient(90deg,transparent,#000 12% 88%,transparent);mask-composite:intersect;-webkit-mask-composite:source-in}
#lead{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.call{position:absolute;font-size:14px;line-height:1.25;color:var(--soft);pointer-events:none;width:128px}.call b{display:block;color:var(--ink);font-size:16px;font-stretch:112%}.call.rt{right:0}
#view{position:absolute;left:0;right:0;bottom:0;display:flex;gap:8px;justify-content:center;flex-wrap:wrap}
#think{position:absolute;left:0;right:0;bottom:54px;text-align:center;text-wrap:balance;pointer-events:none;text-shadow:0 0 8px #050b0d,0 0 8px #050b0d}
#left,#right{display:flex;flex-direction:column;gap:16px}
@media(max-width:640px){#view button{font-size:14px;padding:0 9px}#app{grid-template-columns:minmax(0,1fr)}#stage{height:500px}#right{order:1}#left{order:2}#foot{order:3}}
@media(min-width:1040px){#app{grid-template-columns:292px minmax(0,1fr) 340px;min-height:100vh;grid-template-rows:auto minmax(520px,1fr) auto}
#stage{grid-column:2;grid-row:2;height:auto}#left{grid-column:1;grid-row:2}#right{grid-column:3;grid-row:2}}
</style>
<div id="app">
<header><h1>Sentinel</h1><span id="state" role="status">Evolving</span><span id="gen"></span><span id="money"></span>
<div class="sp"><button id="pause">Pause</button><button id="speed" aria-pressed="false">Speed up</button><button id="kill">KILL</button></div></header>
<div id="stage"><svg id="lead" aria-hidden="true"></svg>
<div class="call" id="c0" style="top:5%"></div><div class="call" id="c1" style="top:38%"></div><div class="call rt" id="c2" style="top:9%"></div><div class="call rt" id="c3" style="top:64%"></div>
<p id="think"></p><div id="view"><button id="explode" aria-pressed="false">Explode armour</button><button id="holo" aria-pressed="false">Hologram</button><button id="face">Face me</button></div></div>
<style>
#goal{font-size:21px;line-height:1.2;font-weight:600;margin-bottom:10px}
.m{display:grid;grid-template-columns:78px 1fr 44px;gap:10px;align-items:center;padding:3px 0}
.m i,.r i{display:block;height:9px;border:1px solid #42606a;position:relative}
.m b,.r b{position:absolute;inset:1px auto 1px 0;background:repeating-linear-gradient(90deg,var(--blue) 0 5px,transparent 5px 7px);transition:width .5s}.m .c b,.win b{background:repeating-linear-gradient(90deg,var(--ember) 0 5px,transparent 5px 7px)}
.m span:last-child{text-align:right}
#contract dl{display:grid;grid-template-columns:72px 1fr;gap:8px 10px;margin:0 0 14px;font-size:15px}#contract dt{color:var(--soft)}
#budget{width:90px;background:var(--bg);border:1px solid #42606a;padding:0 10px}
.row{display:flex;flex-wrap:wrap;gap:8px}
.r{padding:5px 0}.r p{display:flex;justify-content:space-between;gap:10px;margin-bottom:4px;font-size:15px}.r span{color:var(--soft)}
.r.win p,.r.win span{color:var(--ember)}.r.dead{opacity:.65}.r u{position:absolute;top:-4px;bottom:-4px;width:2px;background:#fff}
#skills{display:flex;flex-wrap:wrap;gap:6px}#skills button{font-size:14px;font-weight:500;padding:0 9px}
</style>
<section id="left">
<div class="pan" id="mission"><h2>Current mission</h2><p id="goal"></p><div id="bars"></div><p class="note" id="stall" style="margin-top:6px"></p></div>
<div class="pan" id="contract" hidden><h2>Sentinel wants to do this</h2><p id="cgoal" style="font-size:20px;line-height:1.2;font-weight:600;margin-bottom:12px"></p>
<dl><dt>Wins by</dt><dd id="cscore"></dd><dt>Must not</dt><dd id="crule"></dd><dt><label for="budget">Budget $</label></dt><dd><input id="budget" type="number" min="1" max="500" value="10"></dd></dl>
<div class="row"><button class="main" id="ok">Approve mission</button><button id="no">Reject</button></div></div>
<div class="pan"><h2>Rivals this generation</h2><div id="rivals"></div><p class="note">White line: the champion to beat</p></div>
<div class="pan"><h2 id="sh"></h2><div id="skills"></div><p class="note" id="sinfo" style="margin-top:8px">Pick a skill to find its shard.</p></div>
</section>
<style>
#talk{flex:1;display:flex;flex-direction:column}
#chat{flex:1 1 0;min-height:230px;max-height:560px;overflow-y:auto;display:flex;flex-direction:column;gap:12px;padding-right:4px}
#chat p{white-space:pre-wrap;overflow-wrap:anywhere}#chat .me{align-self:flex-end;background:#16343d;padding:8px 12px;max-width:88%}#chat a{color:var(--ember);display:block;font-size:14px;margin-top:4px}
#asks{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0}#asks button{font-size:14px;font-weight:500;padding:0 10px}
#f{display:flex;flex-direction:column;gap:8px}#topic{width:100%;background:#050b0d;border:1px solid #5b7f8a;padding:0 12px;min-height:50px}#topic::placeholder{color:#9db4ba}
#f .row .main{flex:1}
</style>
<section id="right"><div class="pan" id="talk"><h2>Talk to Sentinel</h2><div id="chat" aria-live="polite" tabindex="0" aria-label="Conversation"></div>
<div id="asks"><button>What should you build first?</button><button>How sure can you be about Bitcoin this week?</button></div>
<form id="f"><input id="topic" aria-label="Message or mission topic" autocomplete="off" maxlength="600" placeholder="Ask him, or give him a mission">
<div class="row"><button class="main">Talk</button><button type="button" id="send">Set mission</button></div>
<div class="row"><button type="button" id="mic" hidden aria-pressed="false">Speak</button><button type="button" id="voice" hidden aria-pressed="false">Voice off</button><button type="button" id="web" hidden aria-pressed="false">Live web off</button></div></form></div></section>
<style>
#foot{grid-column:1/-1;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,270px),1fr));gap:16px}
#tree{display:block;width:100%;height:110px}#tree text{fill:var(--soft);font-size:13px}
#log li{font-size:15px;color:var(--soft);padding:4px 0;border-top:1px solid #1d3239}#log li:first-child{color:var(--ink);border:0}
#calls{display:grid;grid-template-columns:repeat(20,1fr);gap:3px;margin:8px 0}#calls i{height:12px;background:#24414a}#calls i.y{background:var(--ember)}
#sim{grid-column:1/-1}@media(min-width:1040px){#foot{grid-template-columns:1.5fr 1fr 1fr}}
</style>
<section id="foot"><div class="pan"><h2>Family tree: every version, by score</h2><svg id="tree" role="img" aria-label="Champion score rising over generations, with losing versions branching off below"></svg></div>
<div class="pan"><h2>What he is learning</h2><ul id="log"></ul></div>
<div class="pan"><h2>Forecast record</h2><p><b id="fr" style="font-size:22px"></b></p><div id="calls" aria-hidden="true"></div><p class="note">A coin flip gets about 50. Every call is logged, including the wrong ones.</p></div>
<p class="note" id="sim">Preview: the conversation is live, but missions, scores, spending and forecasts are simulated.</p></section>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
{
const $=i=>document.getElementById(i),R=Math.random,still=matchMedia('(prefers-reduced-motion:reduce)').matches;
'''
bot=r'''
let talking=0,voiceOn=false,webOn=false;
function calls(){const off=S.mode=='killed';[['Memory',S.gen+' generations'],['Eyes',off?'Offline':'On 4 rivals'],['Sleep ring',S.stall+' of 20 lit'],['Voice',off?'Cut':voiceOn?'Speaking aloud':'Text only']].forEach(([a,b],i)=>{const e=$('c'+i);e.textContent=b;const h=document.createElement('b');h.textContent=a;e.prepend(h)});core?.ring(S.stall)}
/* 3D body: every plate is a curved slab with a glowing outline */
function make(){
 const T=THREE,st=$('stage'),TAU=Math.PI*2,F=Math.PI/2,ren=new T.WebGLRenderer({antialias:true,alpha:true});ren.setPixelRatio(Math.min(devicePixelRatio,2));ren.outputEncoding=T.sRGBEncoding;ren.toneMapping=T.ACESFilmicToneMapping;st.prepend(ren.domElement);
 const el=ren.domElement;el.setAttribute('role','img');el.setAttribute('aria-label','Sentinel, an armoured robot bust you can turn by dragging');
 const sc=new T.Scene(),cam=new T.PerspectiveCamera(30,1,.1,60),env=new T.Scene();
 env.add(new T.Mesh(new T.SphereGeometry(20,24,16),new T.MeshBasicMaterial({color:0x04090b,side:T.BackSide})));
 [[0xa9d6e6,7,-9,6,8,1.6,10],[0xe2f2f7,9,8,8,7,1.2,8],[0x3d7c93,4,12,0,-2,3,12],[0xff8030,6,-8,-7,4,6,1.5],[0xffffff,5,0,12,3,7,1.4]].forEach(([c,p,x,y,z,w,h])=>{const m=new T.Mesh(new T.BoxGeometry(w,h,.2),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(p)}));m.position.set(x,y,z);m.lookAt(0,0,0);env.add(m)});
 sc.environment=new T.PMREMGenerator(ren).fromScene(env,.03).texture;
 const mat=(c,r)=>new T.MeshStandardMaterial({color:c,metalness:1,roughness:r,transparent:true}),steel=[mat(0x8fa0a8,.27),mat(0x66777f,.34),mat(0x46555c,.4)],dark=mat(0x1b2529,.42);
 const lineA=new T.LineBasicMaterial({color:new T.Color(0xff8b38).convertSRGBToLinear(),toneMapped:false,transparent:true,opacity:.75}),lineB=new T.LineBasicMaterial({color:new T.Color(0xff8b38).convertSRGBToLinear(),toneMapped:false,transparent:true,opacity:.13});
 const all=[],holoMats=[...steel,dark];
 const at=(p,t,r)=>new T.Vector3(-r*Math.cos(p)*Math.sin(t),r*Math.cos(t),r*Math.sin(p)*Math.sin(t));
 /* u is the angle from dead ahead, t the angle down from the crown */
 function slab(par,w,u0,u1,t0,t1,r0,r1,m,o={}){
  const bev=o.b??.06,g=new T.BoxGeometry(1,1,1,8,8,1),a=g.attributes.position,uc=(u0+u1)/2,tc=(t0+t1)/2,sk=o.skew||0;
  const P=(x,y,z,k)=>w(at(F+uc+x*(u1-u0)*k+sk*y*(uc<0?-1:1),tc-y*(t1-t0)*k,z));
  for(let i=0;i<a.count;i++){const z=a.getZ(i)>0,v=P(a.getX(i),a.getY(i),z?r1:r0,z?1-bev:1);a.setXYZ(i,v.x,v.y,v.z)}
  const c=P(0,0,(r0+r1)/2,1),n0=P(0,0,1.3,1).sub(P(0,0,.7,1)).normalize();g.translate(-c.x,-c.y,-c.z);g.computeVertexNormals();
  const q=new T.Mesh(g,m);q.position.copy(c);q.userData={c,d:n0,k:.6+rnd()*.8,f:rnd()*6};par.add(q);
  if(!o.bare){const A=[],B=[],k=1-bev,z=r1+.004,N=6,seg=(L,x0,y0,x1,y1)=>{for(let i=0;i<N;i++)for(const s of[i/N,(i+1)/N]){const v=P(x0+(x1-x0)*s,y0+(y1-y0)*s,z,k).sub(c);L.push(v.x,v.y,v.z)}};
   seg(A,-.5,-.5,.5,-.5);seg(A,.5,-.5,.5,.5);seg(A,.5,.5,-.5,.5);seg(A,-.5,.5,-.5,-.5);for(const s of[-.3,-.1,.1,.3]){seg(B,s,-.5,s,.5);seg(B,-.5,s,.5,s)}
   [[A,lineA],[B,lineB]].forEach(([L,M])=>{const h=new T.BufferGeometry();h.setAttribute('position',new T.Float32BufferAttribute(L,3));q.add(new T.LineSegments(h,M))})}
  if(!o.fixed)all.push(q);return q}
 const pair=(par,w,u0,u1,...a)=>[slab(par,w,u0,u1,...a),slab(par,w,-u1,-u0,...a)];
 let seed=11;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
 const B=new T.Group(),H=new T.Group(),V=new T.Vector3();sc.add(B);B.add(H);H.position.y=-.95;const HO=new T.Group();HO.position.y=.95;H.add(HO);
 const hw=v=>{const y=v.y,d=Math.max(0,-y),q=Math.hypot(v.x,v.z)||1,sq=1+.13*Math.pow(Math.abs(2*v.x*v.z)/(q*q),2);v.x*=.76*sq*(1-.2*d*d)*(1+.1*Math.max(0,.5-Math.abs(y-.1)));v.z*=(v.z>0?.9+.1*d:1.02-.32*d)*sq;v.y*=y>0?1.06:1.2;return v};
 /* skull */
 pair(HO,hw,.02,1.55,.06,.4,.98,1.03,steel[1]);pair(HO,hw,1.59,3.12,.06,.4,.97,1.02,steel[2]);
 pair(HO,hw,.02,.42,.43,.84,1,1.05,steel[1]);pair(HO,hw,.45,1.1,.43,.9,.98,1.04,steel[0]);pair(HO,hw,1.13,2.1,.43,1.02,.97,1.03,steel[2]);pair(HO,hw,2.13,3.12,.43,1.08,.96,1.02,steel[1]);
 pair(HO,hw,.02,.3,.87,1.16,1,1.07,steel[2]);pair(HO,hw,.13,.88,1.0,1.25,1.02,1.12,steel[0],{skew:.2});pair(HO,hw,.93,1.5,.95,1.42,.98,1.05,steel[1]);pair(HO,hw,1.53,2.3,1.05,1.6,.96,1.02,steel[2]);pair(HO,hw,2.33,3.12,1.11,1.7,.95,1.01,steel[1]);
 pair(HO,hw,1.2,1.62,1.45,1.95,.99,1.07,steel[0]);
 /* face */
 slab(HO,hw,-.1,.1,1.18,1.52,1,1.1,steel[1],{b:.12});slab(HO,hw,-.13,.13,1.55,1.86,1,1.12,steel[0],{b:.25});
 pair(HO,hw,.16,.55,1.55,1.8,.98,1.06,steel[1],{skew:-.1});pair(HO,hw,.58,1.17,1.47,1.86,.98,1.07,steel[0],{skew:-.16});pair(HO,hw,.17,.66,1.83,1.97,.96,1.03,steel[2]);pair(HO,hw,.69,1.2,1.9,2.24,.95,1.02,steel[1],{skew:-.08});pair(HO,hw,1.65,2.4,1.64,2.15,.93,1,steel[2]);
 pair(HO,hw,.49,.67,2.0,2.24,.95,1.03,steel[2]);pair(HO,hw,.5,1.15,2.27,2.6,.96,1.04,steel[0]);pair(HO,hw,1.2,1.95,2.2,2.6,.92,.99,steel[2]);slab(HO,hw,-.46,.46,2.42,2.68,.99,1.09,steel[1]);
 const lin=c=>new T.Color(c).convertSRGBToLinear(),basic=c=>new T.MeshBasicMaterial({color:lin(c),toneMapped:false,transparent:true}),ice=basic(0xcdf3ff),fire=basic(0xff7a28),pupil=basic(0xffffff);
 slab(HO,hw,-1,1,1.16,1.56,.92,.94,dark,{fixed:1,bare:1});
 const eyes=pair(HO,hw,.17,.62,1.3,1.44,.965,1.0,ice,{fixed:1,bare:1,skew:.2}),orbs=eyes.map(e=>{const m=new T.Mesh(new T.SphereGeometry(.05,16,12),pupil);m.scale.z=.5;HO.add(m);m.userData.c=e.userData.c.clone().addScaledVector(e.userData.d,.03);return m});
 slab(HO,hw,-.46,.46,2.0,2.4,.92,.94,fire,{fixed:1,bare:1});const slats=[];for(let i=0;i<9;i++){const u=-.46+i*.103;slats.push(slab(HO,hw,u,u+.086,2.01,2.38,.98,1.05,i%2?steel[1]:steel[2],{b:.14}))}
 /* brain: 260 neurons, visible when the armour opens */
 const NP=[],LP=[];for(let i=0;i<260;i++){const v=new T.Vector3(rnd()-.5,rnd()-.5,rnd()-.5).normalize().multiplyScalar(.25+.5*rnd());v.x*=.72;v.y=v.y*.95+.12;NP.push(v)}
 NP.forEach((v,i)=>NP.map((o,j)=>[o.distanceToSquared(v),j]).sort((a,b)=>a[0]-b[0]).slice(1,4).forEach(([,j])=>j>i&&LP.push(v,NP[j])));
 const brain=new T.Group(),nm=new T.PointsMaterial({color:lin(0xffc08a),size:.045,toneMapped:false,transparent:true,blending:T.AdditiveBlending,depthWrite:false}),lm=new T.LineBasicMaterial({color:lin(0xff8b38),toneMapped:false,transparent:true,blending:T.AdditiveBlending,depthWrite:false});brain.add(new T.Points(new T.BufferGeometry().setFromPoints(NP),nm),new T.LineSegments(new T.BufferGeometry().setFromPoints(LP),lm));HO.add(brain);
 const seam=new T.Mesh(new T.SphereGeometry(.915,40,28),new T.MeshBasicMaterial({color:0x6b2406,transparent:true}));{const a=seam.geometry.attributes.position;for(let i=0;i<a.count;i++){hw(V.fromBufferAttribute(a,i));a.setXYZ(i,V.x,V.y,V.z)}}HO.add(seam);
 /* neck */
 const col=(r,y0,y1,m)=>{for(let i=0;i<10;i++){const w=v=>{const l=Math.hypot(v.x,v.z)||1;return new T.Vector3(v.x/l*r*(Math.hypot(v.x,v.y,v.z)),y0+(y1-y0)*(v.y+.3)/.6,v.z/l*r*Math.hypot(v.x,v.y,v.z)*.9-.05)};slab(B,w,i*TAU/10,(i+.88)*TAU/10,1.266,1.875,.95,1.04,m,{b:.08})}};
 col(.4,-1.24,-.95,dark);col(.44,-1.42,-1.26,steel[2]);col(.52,-1.6,-1.44,dark);
 /* chest and shoulders */
 const cw=v=>{v.x*=1.62;v.y=v.y*1.3-2.8;v.z=v.z*.74-.1;return v};
 pair(B,cw,.05,.75,.5,.86,.98,1.05,steel[0]);pair(B,cw,.82,1.6,.5,.9,.97,1.04,steel[1]);pair(B,cw,1.66,3.08,.45,.95,.96,1.02,steel[2]);
 pair(B,cw,.05,.52,.92,1.42,1,1.08,steel[1],{skew:.1});pair(B,cw,.6,1.2,.92,1.5,.98,1.06,steel[0],{skew:.1});pair(B,cw,.05,.6,1.49,2,.97,1.04,steel[2]);pair(B,cw,.68,1.3,1.56,2.1,.95,1.02,steel[1]);pair(B,cw,1.9,3.08,1,1.9,.95,1,steel[2]);
 const rib=new T.Mesh(new T.SphereGeometry(.92,32,24),seam.material);rib.scale.set(1.62,1.25,.74);rib.position.set(0,-2.8,-.1);B.add(rib);
 for(const s of[-1,1]){const sw=v=>{v.applyAxisAngle(new T.Vector3(0,0,1),-s*.5);v.x=v.x*.66+s*1.5;v.y=v.y*.6-2.42;v.z=v.z*.7-.05;return v};
  for(let i=0;i<4;i++){slab(B,sw,i*F+.04,(i+1)*F-.04,.08,.7,.98,1.06,steel[(i+1)%3]);slab(B,sw,i*F+.04,(i+1)*F-.04,.76,1.3,.96,1.03,steel[i%3]);slab(B,sw,i*F+.04,(i+1)*F-.04,1.36,2.1,.88,.95,dark)}}
 /* ring behind him: one segment lights for each generation without a gain */
 const RG=new T.Group(),ticks=[];sc.add(RG);RG.position.set(0,.05,-.9);for(let i=0;i<20;i++){const m=new T.Mesh(new T.RingGeometry(1.62,1.74,10,1,F-(i+.92)*TAU/20,TAU/20*.84),new T.MeshBasicMaterial({color:0x24505e,side:T.DoubleSide,toneMapped:false,transparent:true,opacity:.75}));RG.add(m);ticks.push(m)}
 const thin=new T.Mesh(new T.RingGeometry(1.8,1.81,96),new T.MeshBasicMaterial({color:0x4f8797,transparent:true,opacity:.6}));RG.add(thin);
 const key=new T.DirectionalLight(0xcfeaf3,1.1);key.position.set(3,5,6);sc.add(key);const under=new T.PointLight(0xff7a2a,2.2,6,2);under.position.set(0,-1.5,1.6);sc.add(under);
 const sats=new T.Group();sats.rotation.set(.16,0,-.1);sats.position.y=-.55;sc.add(sats);
 const chip=n=>{sats.clear();for(let i=0;i<n;i++){const o=new T.Group(),m=new T.Mesh(new T.OctahedronGeometry(.06),new T.MeshStandardMaterial({color:0x8fa0a8,metalness:1,roughness:.3,emissive:0xff6a1a}));o.add(m);o.rotation.y=i*TAU/n;m.position.x=2.05;sats.add(o)}};
 const goal={evolving:[0,1],scouting:[.05,1.2],waiting:[0,1],hibernating:[0,.16],paused:[0,.5],killed:[0,0]};
 let md='evolving',open=0,ex=0,exT=0,ho=0,hoT=0,pw=1,by=-.3,bx=0,byT=null,px=0,py=0,hx=0,hy=0,drag=null,pul=0,amp=0,nod=0,blink=1,clock=0,last=0;
 el.onpointerdown=e=>{drag=[e.clientX,e.clientY];byT=null;el.setPointerCapture(e.pointerId)};el.onpointermove=e=>{if(!drag)return;by+=(e.clientX-drag[0])*.008;bx=Math.max(-.45,Math.min(.45,bx+(e.clientY-drag[1])*.004));drag=[e.clientX,e.clientY];poke()};el.onpointerup=el.onpointercancel=()=>drag=null;
 addEventListener('pointermove',e=>{const r=el.getBoundingClientRect();px=Math.max(-1,Math.min(1,(e.clientX-r.left-r.width/2)/600));py=Math.max(-1,Math.min(1,(e.clientY-r.top-r.height*.35)/500))});
 const poke=()=>still&&frame(0);
 const anchors=[[H,-.35,1.95,.35],[H,-.36,1.3,.85],[RG,1.5,.75,0],[H,.3,.4,.8]];
 function size(){const w=st.clientWidth,h=st.clientHeight;if(!w||!h)return;ren.setSize(w,h,false);cam.aspect=w/h;const d=1.98/Math.tan(15*Math.PI/180),fit=1.95/Math.tan(15*Math.PI/180)/cam.aspect;cam.position.set(0,-.58,Math.max(d,fit)+.4);cam.updateProjectionMatrix();frame(0)}
 function leads(){const w=st.clientWidth,h=st.clientHeight,show=w>620;let s='';anchors.forEach(([g,x,y,z],i)=>{const e=$('c'+i);e.hidden=!show;if(!show)return;V.set(x,y,z);g.localToWorld(V);V.project(cam);const X=(V.x+1)/2*w,Y=(1-V.y)/2*h,l=i<2,ex=l?e.offsetLeft+e.offsetWidth-18:e.offsetLeft-8,ey=e.offsetTop+12;s+=`<path d="M${ex} ${ey}H${ex+(l?26:-26)}L${X.toFixed(1)} ${Y.toFixed(1)}" fill="none" stroke="#9db4ba" opacity=".7"/><circle cx="${X.toFixed(1)}" cy="${Y.toFixed(1)}" r="4" fill="none" stroke="#ff9140" stroke-width="1.5"/>`});$('lead').innerHTML=s}
 function frame(now){const dt=Math.min(.05,(now-last)/1000||0);last=now;clock+=dt;const k=still?1:1-Math.exp(-dt*4),g=goal[md]||goal.evolving,dead=md=='killed',low=md=='hibernating';
  open+=(g[0]-open)*k;pw+=(g[1]-pw)*k;ex+=(exT-ex)*k;ho+=(hoT-ho)*k;pul*=Math.exp(-dt*2);nod*=Math.exp(-dt*3);if(byT!==null){by+=(byT-by)*k;bx+=-bx*k;if(Math.abs(by-byT)<.002)byT=null}
  const t=clock,al=dead||low?0:1;amp+=((talking&&!dead?.35+.65*Math.abs(Math.sin(t*9)*Math.sin(t*5.3+1)):0)-amp)*(still?1:Math.min(1,dt*18));
  hx+=((dead?.42:low?.3:py*.24*al+Math.sin(t*.5)*.02+amp*.03)+nod*.25*Math.sin(nod*9)-hx)*k;hy+=((al?px*.5:0)-hy)*k;B.rotation.set(bx,by,0);B.position.y=Math.sin(t*.9)*.012*al;H.rotation.set(hx,hy,dead?.08:0);
  all.forEach(m=>{const u=m.userData;m.position.copy(u.c).addScaledVector(u.d,(open+.008*Math.sin(t*1.3+u.f)*al+pul*.12)*u.k+ex*(.12+u.k*.3))});
  slats.forEach((m,i)=>{const a=amp*(.5+.5*Math.sin(t*13+i*1.9));m.position.addScaledVector(m.userData.d,a*.07);m.scale.y=1-a*.45});
  blink=al&&!still&&(t%4.3)<.13?.08:1;const lid=dead||low?.12:blink;eyes.forEach(e=>e.scale.y=lid);orbs.forEach(o=>{o.position.copy(o.userData.c);o.position.x+=px*.07*al;o.position.y-=py*.02*al;o.scale.y=lid;o.visible=al>0});
  ice.color.setRGB(.5,.87,1).multiplyScalar(Math.max(.05,pw));fire.color.setRGB(1,.42,.12).multiplyScalar((.32+amp*1.1)*pw+.02);seam.material.color.setRGB(.16,.035,.006).multiplyScalar(pw*(.8+pul*3)+.02);seam.material.opacity=1-Math.max(ho,ex)*.97;seam.material.depthWrite=Math.max(ho,ex)<.4;nm.opacity=lm.opacity=Math.max(ho,ex)*pw;brain.visible=nm.opacity>.02;brain.rotation.y=t*.15;under.intensity=(2.2+amp*2)*pw;
  holoMats.forEach(m=>{m.opacity=1-ho*.86;m.depthWrite=ho<.5});lineA.opacity=(.2+.55*pw)*(1+pul*.3);lineB.opacity=(.05+.08*pw)+ho*.3*Math.max(.3,pw);
  sats.rotation.y+=dt*.12*pw;sats.children.forEach((o,i)=>{const m=o.children[0];m.material.emissiveIntensity=(i==pick?3:.35)*pw;m.scale.setScalar(i==pick?2:1)});ren.render(sc,cam);leads()}
 const sz=new ResizeObserver(size);sz.observe(st);if(!still)(function run(n){frame(n);requestAnimationFrame(run)})(0);
 return{mode:m=>{md=m;poke()},pulse:()=>pul=1,nod:()=>nod=1,skills:chip,poke,ring:n=>ticks.forEach((m,i)=>{const on=i<n;m.material.color.set(on?0xff9140:0x24505e).convertSRGBToLinear();m.material.opacity=on?1:.7}),explode:v=>{exT=v;poke()},holo:v=>{hoT=v;poke()},face:()=>{byT=0;px=py=0;if(still){by=bx=0;byT=null}poke()}}
}
/* conversation */
const cap=n=>window.claude?.use?window.claude.use(n).catch(()=>null):Promise.resolve(null);
const wait=(p,ms)=>Promise.race([p,new Promise(r=>setTimeout(r,ms,null))]);
const pSample=cap('sample');let tts=null,dic=null,ctl=null,busy=false;
pSample.then(async s=>{try{if((await s?.limits?.())?.webSearch)$('web').hidden=false}catch{}});
cap('tts').then(t=>{if(!t)return;tts=t;$('voice').hidden=false;t.onState(({state})=>{talking=state=='speaking'?1:0})});
cap('dictation').then(d=>{if(!d)return;dic=d;$('mic').hidden=false;d.onPartial(({text})=>$('topic').value=text);d.onFinal(({text})=>{$('topic').value=text;d.stop().catch(()=>{});setVoice(true);talk(text)});d.onState(({state})=>{const on=state=='listening';$('mic').setAttribute('aria-pressed',on);$('mic').textContent=on?'Listening':'Speak'})});
function setVoice(v){voiceOn=v&&!!tts;$('voice').textContent=voiceOn?'Voice on':'Voice off';$('voice').setAttribute('aria-pressed',voiceOn);if(!voiceOn)tts?.stop();calls()}
function bubble(m){const p=document.createElement('p');p.className=m.me?'me':'';p.textContent=m.t;(m.src||[]).forEach(s=>{if(!/^https?:\/\//.test(s.url))return;const a=document.createElement('a');a.href=s.url;a.target='_blank';a.rel='noopener';a.textContent=s.title||s.url;p.append(a)});return p}
function chat(){$('chat').replaceChildren(...S.msgs.map(bubble));$('chat').scrollTop=1e6}
const brief=()=>`You are Sentinel, an autonomous digital robot for finance and technology, speaking with the person who is building you. Voice: calm, precise, a little dry, formidable but on their side. An original character; do not imitate a film character.
Rules: answer in under 90 words of plain spoken sentences, no markdown or lists. Be truthful. Never claim to be conscious, all-knowing or able to foresee markets. For any market question give a scenario with a rough probability, say what would prove it wrong, and do not tell the person what to buy, sell or bet. If you have no live data, say so. This page is a preview: you cannot trade, run code or act outside it, and the board below is simulated, so say that if asked about its results. If they want work done, tell them to press Set mission.
Board (simulated): state ${S.mode}; mission "${S.goal}"; generation ${S.gen}; champion ${S.champ.toFixed(2)} against baseline ${S.base.toFixed(2)}; ${S.stall} of 20 generations without a gain; skills: ${S.skills.map(s=>s[0]).join(', ')}.`;
async function talk(t){t=t.trim();if(!t||busy)return;if(S.mode=='killed'){S.think='He cannot hear you. Press Restart first.';return draw()}
 busy=true;$('topic').value='';S.msgs.push({me:1,t});const a={t:'Thinking'};S.msgs.push(a);chat();core?.nod();ctl=new AbortController();const mine=ctl;
 try{const s=await wait(pSample,20000);if(!s)throw{code:'none'};
  const h=S.msgs.slice(0,-1).filter(m=>!m.x).slice(-10).map(m=>({role:m.me?'user':'assistant',content:m.t}));while(h.length&&h[0].role!='user')h.shift();h[0]={role:'user',content:brief()+'\n\nConversation starts.\n\n'+h[0].content};
  const r=await s(h,{cache:false,signal:mine.signal,...(webOn?{webSearch:true}:{}),onText:({text})=>{if(mine.signal.aborted)return;a.t=text;if(!voiceOn)talking=1;$('chat').lastChild.textContent=text;$('chat').scrollTop=1e6}});
  a.t=r.text;a.src=(r.sources||[]).slice(0,4);talking=0;chat();if(voiceOn)tts.speak(r.text.slice(0,1900),{voice:'glassy'}).catch(()=>{talking=0})
 }catch(e){talking=0;a.x=1;a.t=mine.signal.aborted?'Cut off.':e?.code=='none'?'My voice is not connected in this view. Open the page in Claude while signed in.':e?.code=='not_granted'?'You have not allowed this page to use Claude, so I cannot answer.':e?.code=='rate_limited'?'Too many requests. Wait a minute, then ask again.':'That reply failed. Ask me again.';chat()}
 busy=false}
$('f').onsubmit=e=>{e.preventDefault();talk($('topic').value)};
$('asks').onclick=e=>{if(e.target.tagName=='BUTTON')talk(e.target.textContent)};
$('voice').onclick=()=>setVoice(!voiceOn);$('web').onclick=()=>{webOn=!webOn;$('web').textContent=webOn?'Live web on':'Live web off';$('web').setAttribute('aria-pressed',webOn)};
$('mic').onclick=()=>{if($('mic').getAttribute('aria-pressed')=='true')dic.stop().catch(()=>{});else{tts?.stop();dic.start().catch(e=>{if(e?.code=='not_granted')$('mic').hidden=true})}};
$('send').onclick=()=>{const t=$('topic').value.trim();if(!t){$('topic').placeholder='Type a finance or tech topic first';return $('topic').focus()}if(S.mode=='killed'){S.think='Sentinel is off. Press Restart first.';return draw()}
 const m=MISSIONS.find(m=>m[0].test(t))||[0,'Build the best working tool for: '+t,'Hidden tests passed','Use outside accounts or real money'];S.next=['',...m.slice(1)];S.mode='scouting';S.step=0;S.think='Reading about the topic';say('Topic received: '+t);S.msgs.push({t:'Mission topic received. I will research it, then ask for your approval.',x:1});chat();$('topic').value='';core?.nod();draw();loop()};
const tog=(b,f)=>$(b).onclick=()=>{const v=$(b).getAttribute('aria-pressed')!='true';$(b).setAttribute('aria-pressed',v);f(v)};
tog('explode',v=>{core?.explode(v?1:0);$('explode').textContent=v?'Close armour':'Explode armour'});tog('holo',v=>core?.holo(v?1:0));$('face').onclick=()=>core?.face();
function start(d){
 if(d?.S){S=d.S;S.msgs=S.msgs||[];$('topic').value=d.t||''}else{for(let i=0;i<14;i++){fresh();judge();if(S.mode!='evolving')S.mode='evolving'}S.think='Four rivals are writing their own version.';fresh();S.msgs=[{t:'I am Sentinel. Ask me anything about markets or technology, or give me a mission. I will tell you how sure I am, and when I am guessing.',x:1}]}
 try{core=make();core.skills(S.skills.length)}catch(e){console.warn('3D body unavailable',e)}
 const hit=[...Array(100)].map((_,i)=>(i*37%100)<58);$('fr').textContent='58 of 100 calls right';$('calls').innerHTML=hit.map(h=>`<i class="${h?'y':''}"></i>`).join('');
 chat();draw();loop();
}
'''
tail=old[old.index("$('ok').onclick"):]
tail=tail.replace("S.mode='killed';S.think=","S.mode='killed';ctl?.abort();tts?.stop();dic?.stop().catch(()=>{});talking=0;S.think=",1).replace("Pick a skill to find it on the core.","Pick a skill to find its shard.")
open('../app/index.html','w').write(head+logic+bot+tail)
