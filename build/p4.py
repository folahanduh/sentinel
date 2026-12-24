import os
t=open('robot4.js').read()
def r(a,b):
    global t
    assert a in t,a[:80]; t=t.replace(a,b)
i=t.index("if(vTone>4.5&&vTone<5.5){");j=t.index("else if(vTone>5.5)",i)
t=t[:i]+"if(vTone>4.5&&vTone<5.5){float g=.62+.38*smoothstep(1.56,1.36,vG.y/14.);c=vec3(1.,.90,.78)*g*(1.5+uAmp*.5);}\n   "+t[j:]
r("uniform vec2 uGaze;uniform vec4 uHot;\n  float ln","uniform vec4 uHot;\n  float ln");r("uGaze:{value:new T.Vector2()},","");r("U.uGaze.value.set(st.px,-st.py);","");r("uniform vec2 uGaze;uniform mat4","uniform mat4")
r("  if(abs(fl-3.)<.1)p+=vec3(uGaze.x*.045,uGaze.y*.02,0.);\n","")
r("float I=(.035+.20*d*d)*t+s*.62*t+r2*.26*t+fr*.50;","float I=(.012+.085*d*d)*t+s*.46*t+r2*.24*t+fr*.62;");r("I*=.80+slice*.75;I+=slice*.045*ao","I*=.62+slice*1.25;I+=slice*.075*ao")
r("vec3(.62,.17,.035),vec3(1.,.50,.17),smoothstep(.02,.34,I)","vec3(.78,.27,.08),vec3(1.,.56,.24),smoothstep(.01,.26,I)")
r("aM.y<1.5?.34:aM.y<2.5?.14","aM.y<1.5?.46:aM.y<2.5?.16")
r(".085+p.c*.0011",".060+p.c*.0007");r("p.used?1.25:.8","p.used?.95:.6");r("1.3,.21,0)","1.0,.13,0)");r("?.75:l.state=='done'?.34:.13,.030","?.6:l.state=='done'?.22:.10,.024")
open('robot4.js','w').write(t)
p=open('page3.html').read()
def cut(a,b): i=p.index(a);return p[i:p.index(b,i)]
think=cut("async function ask(","/* ---------- quick reply");think=think.replace("openMind();rob?.nod();","show('mind');rob?.nod();").replace("rob?.scan();if(voiceOn)","rob?.scan();if(voiceOn)").replace(";rob?.pulse()}","}")
think=think.replace("$('topic').value='';pickId=null;","setQ('');pickId=null;")
brief=cut("const brief=()=>","const speak=").replace("$('topic').value='';","setQ('');show('talk');").replace("$('chat').lastChild.textContent=text;$('chat').scrollTop=1e6","const e=$('body2').querySelector('.said:last-child');if(e)e.textContent=text;$('body2').scrollTop=1e6")
page='''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Sentinel command centre</title>
<meta name="claude:search" content="A quiet, dark decision tool built around Sentinel, a robot shown as an amber hologram. Ask a question and he runs seven separate lines of reasoning: facts, history, for, against, risk, gaps and verdict. Each point he makes glows inside his head and can be read. Ends in a probability you can log and score later. AI assistant, forecast journal and calibration tracker.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@300..600&display=swap">
<style>
:root{color-scheme:dark;--bg:#08080a;--ink:#f3eee9;--soft:#a8a09a;--line:#ffffff1c;--amber:#ffb277;--red:#ff8373}
*{box-sizing:border-box;min-width:0}[hidden]{display:none!important}
html,body{height:100%}body{margin:0;background:var(--bg);color:var(--ink);font:400 16px/1.5 Geist,Inter,system-ui,sans-serif;font-variant-numeric:tabular-nums;overflow:hidden;-webkit-font-smoothing:antialiased}
h1,h2,h3,p,ul{margin:0;padding:0;font-weight:500}ul{list-style:none}
button,textarea{font:inherit;color:inherit}button{white-space:nowrap;background:none;border:0;padding:0 14px;min-height:44px;cursor:pointer;border-radius:22px;transition:background .15s,color .15s}button:hover{background:#ffffff12}
:focus-visible{outline:2px solid var(--amber);outline-offset:2px}
.main{background:var(--ink);color:#141210;font-weight:500;padding:0 20px}.main:hover{background:#fff}.main:disabled{opacity:.4;cursor:default}
a{color:var(--amber);text-decoration-color:#ffb27766;text-underline-offset:3px}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style></head><body>
<style>
#app{position:relative;height:100%;min-height:480px;overflow:hidden}
#body{position:absolute;inset:0;width:100%;height:100%;cursor:grab;touch-action:pan-y}
header{position:absolute;z-index:3;top:0;left:0;right:0;display:flex;align-items:center;gap:4px;padding:16px 20px 16px 26px}
h1{font-size:18px;margin-right:auto}
nav{display:flex;gap:2px}nav button{color:var(--soft)}nav button:hover{color:var(--ink)}nav button[aria-pressed=true]{color:var(--ink);background:#ffffff14}
#kill{color:var(--red);margin-left:10px;padding:0 16px;box-shadow:inset 0 0 0 1px #ff837355}#kill:hover{background:#ff837322}
.tip{position:absolute;left:0;top:0;pointer-events:none;font-size:14px;line-height:1.25;white-space:nowrap;text-shadow:0 0 10px #000,0 0 4px #000;transition:opacity .5s;opacity:0}.tip::before{content:"";position:absolute;left:-13px;top:6px;width:6px;height:6px;border-radius:50%;background:var(--k)}.tip span{display:block;color:var(--soft);font-size:13px}.on .tip{opacity:1}
#tips svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;opacity:0;transition:opacity .5s}#tips.on svg{opacity:1}
</style>
<main id="app"><canvas id="body" role="img" aria-label="Sentinel, a robot shown as a hologram. Drag to turn him."></canvas><div id="tips" aria-hidden="true"><svg id="wire"></svg></div>
<header><h1>Sentinel</h1><nav aria-label="Views"><button id="n-talk" aria-pressed="false">Talk</button><button id="n-mind" aria-pressed="false">Reasoning</button><button id="n-rec" aria-pressed="false">Record</button></nav><button id="kill">Shut down</button></header>
<style>
#panel{position:absolute;z-index:2;right:0;top:0;bottom:0;width:min(54%,640px);padding:88px 34px 176px 0;opacity:0;visibility:hidden;transform:translateX(24px);transition:opacity .4s,transform .5s cubic-bezier(.2,.8,.2,1),visibility .4s;-webkit-mask:linear-gradient(transparent 64px,#000 96px calc(100% - 178px),transparent calc(100% - 138px));mask:linear-gradient(transparent 64px,#000 96px calc(100% - 178px),transparent calc(100% - 138px))}
.open #panel{opacity:1;visibility:visible;transform:none}
#body2{height:100%;overflow-y:auto;padding:12px 14px 40px 14px;scrollbar-width:thin;scrollbar-color:#ffffff26 transparent}
.q{font-size:26px;line-height:1.25;letter-spacing:-.01em;text-wrap:balance;margin-bottom:26px}
.steps{display:flex;gap:5px;margin-bottom:10px}.steps i{flex:1;height:2px;background:#ffffff22}.steps i.done{background:var(--ink)}.steps i.on{background:var(--amber);animation:b 1.2s ease-in-out infinite alternate}.steps i.err{background:var(--red)}@keyframes b{from{opacity:.3}}
.vd{display:grid;grid-template-columns:auto minmax(0,1fr);gap:0 26px;margin-bottom:34px}.vd strong{font-size:84px;line-height:.92;font-weight:300;letter-spacing:-.05em}.vd strong small{font-size:40px;letter-spacing:0;color:var(--soft)}.vd strong em{display:block;font:400 14px/1.3 Geist,Inter,sans-serif;letter-spacing:0;color:var(--soft);margin-top:10px}.vd.no strong em{color:var(--red)}
.vd .a{font-size:19px;line-height:1.42;margin-bottom:12px;font-weight:400}.vd .n,.fine{color:var(--soft);font-size:15px;margin-bottom:8px;font-weight:400}.vd .n b{color:var(--ink);font-weight:500}
details{border-top:1px solid var(--line)}details:last-of-type{border-bottom:1px solid var(--line)}summary{display:grid;grid-template-columns:88px minmax(0,1fr) auto;gap:14px;padding:14px 0;cursor:pointer;list-style:none;align-items:baseline}summary::-webkit-details-marker{display:none}summary h3{font-size:16px;display:flex;align-items:center;gap:9px}summary h3::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--k);flex:none}summary span{color:var(--soft);font-size:15px;line-height:1.4}summary:hover span{color:var(--ink)}
.pt,.call .c{white-space:normal}.pt{display:grid;grid-template-columns:minmax(0,1fr) 46px;gap:14px;width:100%;text-align:left;border-radius:10px;padding:10px 12px;margin-left:-12px;width:calc(100% + 12px);line-height:1.45}.pt em{font-style:normal;color:var(--soft);text-align:right}.pt[aria-pressed=true]{background:#ffffff16}.pt.used span::after{content:"  Decided it";color:var(--amber);font-size:14px;white-space:nowrap}
.src{display:block;font-size:14px;margin:-4px 0 8px;overflow-wrap:anywhere}.src.no{color:var(--red)}
.pts{padding:0 0 14px}.fine{margin-top:22px}
.said{white-space:pre-wrap;overflow-wrap:anywhere;font-size:18px;line-height:1.5;margin-bottom:26px;font-weight:400}.me{color:var(--soft)}
.big{display:flex;gap:44px;margin:4px 0 18px;flex-wrap:wrap}.big div{color:var(--soft);font-size:15px}.big b{display:block;font-size:56px;font-weight:300;letter-spacing:-.04em;line-height:1.05;color:var(--ink)}
.call{border-top:1px solid var(--line);padding:16px 0 10px;display:grid;grid-template-columns:64px minmax(0,1fr);gap:4px 14px}.call b{font-size:22px;font-weight:400}.call .c{text-align:left;padding:0;border-radius:4px;min-height:0;line-height:1.4}.call .c:hover{background:none;text-decoration:underline;text-underline-offset:3px}.call div{grid-column:2;display:flex;align-items:center;gap:4px;color:var(--soft);font-size:15px;flex-wrap:wrap}.call div button{color:var(--ink)}.call .due{color:var(--amber)}
</style>
<section id="panel" aria-label="Details"><div id="body2" tabindex="0" aria-live="polite"></div></section>
<style>
#dock{position:absolute;z-index:3;left:0;right:0;bottom:22px;display:flex;flex-direction:column;align-items:center;gap:12px;padding:0 20px;pointer-events:none}#dock>*{pointer-events:auto;position:relative}#dock::before{content:"";position:absolute;inset:-70px 0 -22px;pointer-events:none;background:linear-gradient(transparent,#08080ad9 42%,#08080a)}
#hint{font-size:24px;line-height:1.25;letter-spacing:-.01em;text-align:center;text-shadow:0 0 18px #000,0 0 8px #000;transition:opacity .3s}.open #hint{display:none}
#status{color:var(--soft);font-size:15px;text-shadow:0 0 10px #000;min-height:0}#status:empty{display:none}
#f{width:min(100%,740px);background:#17161af0;border-radius:28px;box-shadow:inset 0 0 0 1px #ffffff1f,0 18px 60px #000a;padding:8px 8px 8px 20px;display:flex;align-items:flex-end;gap:4px}#f:focus-within{box-shadow:inset 0 0 0 1px #ffffff52,0 18px 60px #000a}
#topic{flex:1;background:none;border:0;outline:0;resize:none;font-size:17px;line-height:1.4;padding:10px 0;height:44px;max-height:140px}#topic::placeholder{color:#a8a09a}
.ic{width:44px;padding:0;display:grid;place-items:center;color:var(--soft)}.ic svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}.ic[aria-pressed=true]{color:var(--amber)}
#ex{display:flex;gap:4px;flex-wrap:wrap;justify-content:center}#ex button{color:#cfc7c0;font-size:15px}#ex button:hover{color:var(--ink)}.open #ex{display:none}
@media(max-width:679px){header{padding:10px 10px 10px 16px;gap:0}nav button{padding:0 10px;font-size:15px}#kill{padding:0 12px;margin-left:4px;font-size:15px}h1{font-size:17px}
#panel{width:100%;top:38%;padding:0 16px 150px;transform:translateY(24px);-webkit-mask:linear-gradient(transparent,#000 26px calc(100% - 150px),transparent calc(100% - 118px));mask:linear-gradient(transparent,#000 26px calc(100% - 150px),transparent calc(100% - 118px));background:linear-gradient(transparent,#08080ae6 60px)}#body2{padding-top:30px}.q{font-size:22px;margin-bottom:18px}.vd{grid-template-columns:1fr;gap:14px}.vd strong{font-size:68px}summary{grid-template-columns:86px minmax(0,1fr)}summary span:last-child{display:none}
#dock{bottom:12px;padding:0 12px;gap:8px}#f{flex-wrap:wrap;padding:6px 6px 6px 16px;border-radius:24px}#topic{flex:1 1 100%;padding-right:12px}#f .main{margin-left:auto}#hint{font-size:21px}#ex button{min-height:38px;font-size:14px;padding:0 8px}#ex button:nth-child(3){display:none}}
@media(max-width:440px){h1{display:none}nav{margin-right:auto}}
</style>
<div id="dock"><p id="hint">What are you deciding?</p><div id="ex"><button>Should I pay for this prop firm challenge?</button><button>Should I hold this trade over the weekend?</button><button>Is this client worth taking on?</button></div><p id="status" role="status"></p>
<form id="f"><textarea id="topic" rows="1" maxlength="1200" aria-label="Your question or decision" placeholder="Add the details that matter"></textarea><button type="button" class="ic" id="mic" hidden aria-pressed="false" aria-label="Dictate"><svg viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg></button><button type="button" class="ic" id="voice" hidden aria-pressed="false" aria-label="Read replies aloud"><svg viewBox="0 0 24 24"><path d="M4 10v4h4l5 4V6L8 10zM17 9a4 4 0 0 1 0 6M19.500 6.500a8 8 0 0 1 0 11"/></svg></button><button type="button" id="quick">Quick reply</button><button class="main" id="decide">Think it through</button></form></div>
</main>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="robot.js"></script>
<script>
{
const $=i=>document.getElementById(i),still=matchMedia('(prefers-reduced-motion:reduce)').matches,el=(t,x,c)=>{const e=document.createElement(t);if(x!==undefined)e.textContent=x;if(c)e.className=c;return e};
/* Seven lines of reasoning: each is its own request to Claude, its own place in his head and its own part of his body */
'''+cut("const LINES=[","let S={").replace("Act as a hostile reviewer.","Act as a hostile reviewer.")
for a,b in (("#6db7d8","#a9dcea"),("#9fb4bd","#7fa9ba"),("#f0b04a","#ffb066"),("#e5574a","#ff6f5c"),("#d17a45","#e09a78"),("#b09ad0","#b9bcc2")): page=page.replace(a,b)
page+='''let S={msgs:[],m:null,killed:false,n:0,view:''},log=[],pickId=null,rob=null,talking=0,voiceOn=false,busy=false,ctl=null,phase='',loading='';
'''+cut("const cap=n=>","const pts=")+cut("const pts=","/* ---------- thinking")+"/* ---------- thinking ---------- */\n"+think+"/* ---------- quick reply ---------- */\n"+brief+r'''const speak=t=>tts?.speak(t.slice(0,1900),{voice:'glassy'}).catch(()=>setTalk(0)),hush=()=>{phase='He is shut down. Start him up first.';draw()},chat=()=>draw();
const setQ=v=>{$('topic').value=v;grow()},grow=()=>{const t=$('topic');t.style.height='44px';t.style.height=Math.min(140,t.scrollHeight)+'px'};
cap('tts').then(t=>{if(!t)return;tts=t;$('voice').hidden=false;t.onState(({state})=>setTalk(state=='speaking'?1:0))});
cap('dictation').then(d=>{if(!d)return;dic=d;$('mic').hidden=false;d.onPartial(({text})=>setQ(text));d.onFinal(({text})=>{setQ(text);d.stop().catch(()=>{})});d.onState(({state})=>$('mic').setAttribute('aria-pressed',state=='listening'))});
$('voice').onclick=()=>{voiceOn=!voiceOn&&!!tts;$('voice').setAttribute('aria-pressed',voiceOn);if(!voiceOn)tts?.stop()};
$('mic').onclick=()=>{if($('mic').getAttribute('aria-pressed')=='true')dic.stop().catch(()=>{});else{dic.start().catch(e=>{if(e?.code=='not_granted')$('mic').hidden=true});tts?.stop()}};
/* ---------- saved record ---------- */
cap('db').then(d=>{if(!d){dbState='Your record is not available in this view, so calls cannot be saved here.';return draw()}db=d;const t=setTimeout(()=>{dbState='Your record is slow to load.';draw()},10000);
 d.collection('calls').onSnapshot(s=>{clearTimeout(t);dbState='';log=s.docs.map(x=>({id:x.id,...x.data()})).sort((a,b)=>a.at<b.at?1:-1);draw()},()=>{clearTimeout(t);dbState='Your record could not be loaded.';draw()})});
async function save(b){const M=S.m;if(!M?.v||M.logged||!db)return;const id='c'+Date.now();b.disabled=true;try{await db.doc('calls/'+id).set({q:M.q,claim:M.v.claim,p:M.v.p,by:M.v.by,at:M.at,ready:M.v.ready,out:null,m:JSON.stringify(M)});M.logged=id;draw()}catch{b.disabled=false;b.textContent='Did not save. Try again'}}
/* ---------- screens ---------- */
const btn=(t,f,c)=>{const b=el('button',t,c);b.type='button';b.onclick=()=>f(b);return b},rich=(b,t)=>{const p=el('p',undefined,'n');p.append(el('b',b+' '),t);return p},dot=t=>t.replace(/[.\s]*$/,'.').replace(/^./,c=>c.toUpperCase()),day=d=>new Date(d+'T12:00').toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'});
function mindView(){const M=S.m;if(!M)return[el('h2','Nothing to reason about yet','q'),el('p','Ask about a real decision and press Think it through. He checks facts on the web, argues both sides, looks for risks and gaps, then commits to a number.','said me')];
 const out=[el('h2',M.q,'q')],v=M.v;if(!v){const s=el('div',undefined,'steps');LINES.forEach(l=>s.append(el('i',undefined,M.l[l.k]?.state||'')));out.push(s,el('p',busy?phase+'.':'He did not finish. Nothing was decided.','fine'));out[2].style.margin='0 0 26px'}
 else{const d=el('div',undefined,'vd'+(v.ready?'':' no')),n=el('strong',String(v.p)),t=el('div');n.append(el('small','%'),el('em',v.ready?'His estimate':'Not ready to decide'));t.append(el('p',v.a,'a'),rich('The claim.',dot(v.claim)+(v.by?' Judge it by '+day(v.by)+'.':'')));if(!v.ready&&v.why)t.append(rich('What is missing.',dot(v.why)));if(v.flip.length)t.append(rich('What would change it.',dot(v.flip.join('; '))));
  if(M.logged)t.append(el('p','Saved to your record.','n'));else if(db)t.append(btn('Save this call',save,'main'));else t.append(el('p',dbState,'n'));d.append(n,t);out.push(d)}
 const used=new Set(v?.used||[]);LINES.slice(0,6).forEach(l=>{const n=M.l[l.k],d=el('details'),s=el('summary'),h=el('h3',l.n);d.style.setProperty('--k',l.c);d.dataset.k=l.k;d.open=!!opened[l.k];d.ontoggle=()=>{opened[l.k]=d.open;rob?.hot(d.open&&!l.h?l.at:null)};
  s.append(h,el('span',!n?'Waiting':n.state=='on'?'Thinking':n.state=='err'?n.err:n.sum||'No summary'),el('span',n?.points.length?String(n.points.length):''));d.append(s);const w=el('div',undefined,'pts');(n?.points||[]).forEach(p=>{const b=btn(undefined,()=>choose(p.id),'pt'+(used.has(p.id)?' used':''));b.dataset.id=p.id;b.setAttribute('aria-pressed',p.id==pickId);b.append(el('span',p.t),el('em',p.c+'%'));w.append(b);if(p.u){const a=el('a',p.ut,'src');a.href=p.u;a.target='_blank';a.rel='noopener';w.append(a)}else if(p.ns)w.append(el('span','No checked source','src no'))});if(n?.points.length)d.append(w);out.push(d)});
 out.push(el('p','Each bright dot in his head is one point above; the size shows how sure he is. This is the reasoning he wrote down, one request per line, not a view inside the AI model. All percentages are his own estimates.','fine'));return out}
function recView(){const D=log.filter(c=>c.out===0||c.out===1),br=D.length?D.reduce((a,c)=>a+(c.p/100-c.out)**2,0)/D.length:null,hit=D.filter(c=>(c.p>=50)==(c.out==1)).length,b=el('div',undefined,'big');
 [[log.length,log.length==1?'call saved':'calls saved'],...(D.length?[[hit+' of '+D.length,'right so far'],[br.toFixed(2),'Brier score']]:[])].forEach(([x,y])=>{const e=el('div');e.append(el('b',String(x)),y);b.append(e)});
 const o=[el('h2','How often he is right','q'),b,el('p',dbState||(D.length<20?`He has not earned trust yet. Judge ${20-D.length} more calls before reading much into this.`:`A Brier score of 0 is perfect and 0.25 is a coin flip. So far he is ${br<.25?'better':'no better'} than guessing.`),'fine')];o[2].style.margin='0 0 26px';
 log.slice(0,80).forEach(c=>{const r=el('div',undefined,'call'),due=c.out==null&&c.by&&c.by<=today(),m=el('div');m.append(el('span',c.out==null?(due?'Ready to judge':c.by?'Judge by '+day(c.by):'Judge any time'):c.out?'It happened':'It did not happen',due?'due':''));const set=(t,v)=>m.append(btn(t,async b=>{b.disabled=true;try{await db.doc('calls/'+c.id).update({out:v})}catch{b.disabled=false;b.textContent='Did not save'}}));if(c.out==null){set('It happened',1);set('It did not',0)}else set('Undo',null);
  r.append(el('b',c.p+'%'),btn(c.claim,()=>{if(busy)return;S.m=JSON.parse(c.m);S.m.logged=c.id;pickId=null;show('mind')},'c'),m);o.push(r)});return o}
const talkView=()=>S.msgs.length?S.msgs.slice(-40).map(m=>el('p',m.t,'said'+(m.me?' me':''))):[el('h2','Nothing said yet','q'),el('p','Use Quick reply for a short answer. It does not check the web.','said me')];
let opened={F:true};const was={},once=(k,v,f)=>{v=JSON.stringify(v);if(was[k]!==v){was[k]=v;f()}};
const show=v=>{S.view=v;if(v=='talk')was.p='';draw();if(v=='talk')$('body2').scrollTop=1e6;else $('body2').scrollTop=0};
function choose(id){pickId=pickId==id?null:id;const k=id[0];if(pickId&&!opened[k]){opened[k]=true;was.p=''}draw();for(const b of document.querySelectorAll('.pt')){const on=b.dataset.id==pickId;b.setAttribute('aria-pressed',on);if(on)b.scrollIntoView({block:'nearest',behavior:still?'auto':'smooth'})}}
function draw(){const M=S.m,v=S.view;$('app').classList.toggle('open',!!v);for(const k of['talk','mind','rec'])$('n-'+k).setAttribute('aria-pressed',v==k);
 $('kill').textContent=S.killed?'Start up':'Shut down';$('decide').disabled=$('quick').disabled=busy;$('status').textContent=loading||(S.killed?phase||'Shut down. Every request has stopped.':busy&&v!='mind'?phase:'');$('hint').hidden=$('ex').hidden=S.killed;
 once('p',v=='mind'?[v,M,busy,phase,!!db,dbState]:v=='rec'?[v,log,dbState]:[v,S.msgs],()=>{const y=$('body2').scrollTop,f=document.activeElement?.dataset?.id;$('body2').replaceChildren(...(v=='mind'?mindView():v=='rec'?recView():v=='talk'?talkView():[]));$('body2').scrollTop=v=='talk'?1e6:y;if(f)$('body2').querySelector(`[data-id="${f}"]`)?.focus({preventScroll:true})});
 const u=new Set(M?.v?.used||[]);once('m',[M?.l,M?.v?.used,pickId,!!rob],()=>rob?.mind(LINES.map(l=>({k:l.k,p:l.p,c:l.c,state:M?.l[l.k]?.state||'',points:(M?.l[l.k]?.points||[]).map(p=>({id:p.id,c:p.c,ns:p.ns,used:u.has(p.id)}))})),pickId));
 const on=v=='mind'&&!!M;rob?.mindOn(on);$('tips').className=on&&!S.killed&&innerWidth>=680?'on':'';const run=LINES.find(l=>M?.l[l.k]?.state=='on'&&!l.h);once('hot',run?.k||'',()=>rob?.hot(run?run.at:null));
 for(const l of LINES.slice(0,6)){const s=M?.l[l.k];tips[l.k].lastChild.textContent=!s?'waiting':s.state=='on'?'thinking':s.state=='err'?'stopped':s.points.length+(s.points.length==1?' point':' points')}rob?.mood(S.killed?'dead':'on')}
const tips={};LINES.slice(0,6).forEach(l=>{const t=el('div',l.n,'tip');t.append(el('span',''));t.style.setProperty('--k',l.c);$('tips').append(t);tips[l.k]=t});
/* names sit in two tidy columns beside his head, joined to their place by a hairline */
function label(){if($('tips').className!='on'||!rob)return;const f=frame(innerWidth,$('app').clientHeight),R=Math.min(f.cx-26,f.cx>300?378:250),q=rob.seats().sort((a,b)=>a[1]-b[1]),L=q.slice(0,3).sort((a,b)=>a[2]-b[2]),Q=q.slice(3).sort((a,b)=>a[2]-b[2]);const wide=f.cx>300,mid=q.reduce((a,b)=>a+b[2],0)/q.length;let s='';[[L,0],[Q,1]].forEach(([g,r])=>g.forEach(([k,x,y],i)=>{const e=tips[k],ty=wide?mid-10+(i-1)*82:f.cy-f.H*.37+i*48,tx=r?f.cx+R-e.offsetWidth:f.cx-R;e.style.transform=`translate(${tx.toFixed(1)}px,${ty.toFixed(1)}px)`;const x1=r?tx-22:tx+e.offsetWidth+8,y1=ty+10;if(wide)s+=`M${x1.toFixed(1)} ${y1.toFixed(1)}L${x.toFixed(1)} ${y.toFixed(1)}`}));$('wire').innerHTML=`<path d="${s}" stroke="#fff" stroke-opacity=".2" fill="none"/>`}
const frame=(W,H)=>{const o=!!S.view,m=S.view=='mind'&&!!S.m,ph=W<680;if(ph)return o?{cx:W/2,cy:H*.23,span:m?4.6:6.4,y:m?.12:-.35,H:H*.5}:{cx:W/2,cy:H*.40,span:Math.max(4.4,2.9*H/W),y:-.7,H};const pw=Math.min(W*.54,640),z=W-pw;return o?{cx:z/2,cy:H*.47,span:Math.max(m?2.75:4.3,(m?1.95:2.6)*H/z),y:m?.12:-.62,H}:{cx:W/2,cy:H*.43,span:Math.max(4.3,2.6*H/W),y:-.72,H}};
$('f').onsubmit=e=>{e.preventDefault();const q=$('topic').value.trim();if(!q)return $('topic').focus();decide(q)};$('quick').onclick=()=>{if(!$('topic').value.trim())return $('topic').focus();talk($('topic').value)};
$('topic').oninput=grow;$('topic').onkeydown=e=>{if(e.key=='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();if(!busy)$('f').requestSubmit()}};
$('ex').onclick=e=>{if(e.target.tagName=='BUTTON'){setQ(e.target.textContent+' ');$('topic').focus()}};
for(const k of['talk','mind','rec'])$('n-'+k).onclick=()=>show(S.view==k?'':k);
$('kill').onclick=()=>{S.killed=!S.killed;phase='';if(S.killed){ctl?.abort();tts?.stop();dic?.stop().catch(()=>{});setTalk(0)}draw()};
async function load(){const SIZE=/*SIZE*/0;try{const q=await fetch('body.json'),rd=q.body.getReader(),parts=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;parts.push(value);n+=value.length;loading=`Projecting him, ${Math.min(99,Math.round(n/SIZE*100))}%`;$('status').textContent=loading}
  rob=await makeRobot($('body'),{data:JSON.parse(await new Blob(parts).text()),still,frame,pick:choose,after:label});loading='';draw();rob.step(0);window.ready=1}catch(e){console.warn('Hologram unavailable',e);loading='';rob=null;draw();$('status').textContent='The hologram could not load here. Everything else still works.'}}
function start(d){if(d?.S){S={...S,...d.S};setQ(d.t||'');if(S.m&&!S.m.v)for(const l of LINES)if(S.m.l[l.k]?.state=='on')S.m.l[l.k]={state:'err',err:'Interrupted',points:[]}}draw();load()}
const hot=window.claude?.hot;hot?.snapshot?.(()=>({S,t:$('topic').value}));hot?.ready?hot.ready(start):start(hot?.data);
}
</script></body></html>
'''
page=page.replace("tell them to press Think it through","tell them to press Think it through")
open('page5.html','w').write(page)
D='../app/'
open(D+'index.html','w').write(page.replace("/*SIZE*/0",str(os.path.getsize('body.json'))));open(D+'robot.js','w').write(t)
