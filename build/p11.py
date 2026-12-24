import os
D='../app/'
p=open('page10.html').read()
def q(a,b):
    global p
    assert a in p,a[:110]; p=p.replace(a,b)
# 3D labels readable
q("m.material.sizeAttenuation=false;","m.material.sizeAttenuation=false;m.renderOrder=9;")
q("const all=[.25,.5,.75,1,1.5,2,3]","const all=(P.U-lo>1.3?[.25,.5,1,2,3]:P.U-lo>.6?[.5,.75,1,1.5]:[.7,.85,1,1.15,1.3])")
q("ya=-.55,pi=.62,di=10.2,","ya=-.95,pi=.72,di=9.6,");q("['At an angle',-.55,.62]","['At an angle',-.95,.72]");q("pi=z;di=10.2;","pi=z;di=9.6;")
q("cam.lookAt(0,.15,0)","cam.lookAt(0,-.05,0)")
# split-safe prices
q("v:g('volume')};if(","v:g('volume')},aj=g('adjusted');if(aj>0&&b.c>0){const f=aj/b.c,z=x=>+(x*f).toFixed(4);b.o=z(b.o);b.h=z(b.h);b.l=z(b.l);b.c=aj}if(")
q("bars(await tool(AV,'TIME_SERIES_WEEKLY',{symbol:sym,datatype:'csv'}))","bars(await tool(AV,'TIME_SERIES_WEEKLY_ADJUSTED',{symbol:sym,datatype:'csv'}))")
q("async function getAsset(","const desplit=d=>{for(let i=1;i<d.length;i++)for(const k of[2,3,4,5,6,7,8,10,15,20,25,50]){const r=d[i-1].c/d[i].c,o=d[i-1].c/d[i].o,n=x=>Math.abs(x-1)<.12,f=n(r/k)&&n(o/k)?k:n(r*k)&&n(o*k)?1/k:0;if(f){for(let j=0;j<i;j++)for(const z of['o','h','l','c'])d[j][z]=+(d[j][z]/f).toFixed(4);break}}return d};\nasync function getAsset(")
q("const d=bars(await tool(AV,'TIME_SERIES_DAILY',{symbol:sym,outputsize:'compact',datatype:'csv'}));if(!d.length)throw","const d=desplit(bars(await tool(AV,'TIME_SERIES_DAILY',{symbol:sym,outputsize:'compact',datatype:'csv'})));if(!d.length)throw")
q(":bars(await tool(AV,'TIME_SERIES_DAILY',{symbol:a.sym,outputsize:'compact',datatype:'csv'}));if(d.length)",":desplit(bars(await tool(AV,'TIME_SERIES_DAILY',{symbol:a.sym,outputsize:'compact',datatype:'csv'})));if(d.length)")
# indexes are followed through their largest fund
q("const desplit=","const FUND={SPY:'S&P 500 fund (SPY)',QQQ:'Nasdaq 100 fund (QQQ)',DIA:'Dow Jones fund (DIA)',GLD:'Gold fund (GLD)',IWM:'Small company fund (IWM)',TLT:'Long US government bond fund (TLT)'},PROXY=[[/s\\s?&?\\s?p\\s?-?500|s and p|\\bspx\\b|\\bspy\\b|stock market/i,'SPY'],[/nasdaq|\\bqqq\\b/i,'QQQ'],[/dow jones|\\bthe dow\\b/i,'DIA'],[/\\bgold\\b/i,'GLD'],[/bitcoin|\\bbtc\\b/i,'BTC'],[/ethereum|\\beth\\b/i,'ETH'],[/solana/i,'SOL']],proxy=t=>(PROXY.find(([r])=>r.test(t||''))||[])[1]||'',symOf=M=>M?.sym||proxy(M?.q)||proxy(M?.v?.claim);\nconst desplit=")
q("if(hit&&kind=='stock'&&oldH(fAt)>120)","if(FUND[sym])name=FUND[sym];if(hit&&kind=='stock'&&!FUND[sym]&&oldH(fAt)>120)")
q('this is mainly about, else empty"}','this is mainly about. For an index use its largest fund: S&P 500 is SPY, Nasdaq is QQQ, Dow is DIA, gold is GLD. Else empty"}')
q("M.want=String(r.j.ticker).toUpperCase()}","M.want=String(r.j.ticker).toUpperCase();if(!M.want)M.want=proxy(q)}")
q("const M=S.m,x=pts().find(p=>p.id==S.pid);if(!x)return mindView();const a=assets[M.sym]","const M=S.m,x=pts().find(p=>p.id==S.pid);if(!x)return mindView();const sy=symOf(M),a=assets[sy]")
q("find(c=>c.sym==M.sym),c=el('div',undefined,'chips');","find(c=>c.sym==sy),c=el('div',undefined,'chips');")
q("if(!a)o.push(el('p','This question is not tied to one stock or coin, so there is no price history to project.','fine'));","if(!a&&sy)c.prepend(btn(`Load ${FUND[sy]||sy} prices`,()=>job('Getting '+sy,g=>getAsset(sy,g,()=>{},0,1))));if(!a&&!sy)o.push(el('p','This question is not tied to one stock or coin, so there is no price history to project.','fine'));")
q("assets[S.m?.sym]?.at,Object.keys(calls_)","assets[symOf(S.m)]?.at,busy,Object.keys(calls_)")
# where the person is, and follow-ups
q("and do not suggest a position size.'","and do not suggest a position size.'+(TZ?` The person\\'s time zone is ${TZ}. Where rules, taxes, products or currency depend on the country, use that country and leave out other countries\\' rules.`:'')")
q("const NO=","const TZ=(()=>{try{return Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch{return''}})();\nconst NO=")
q("You cannot foresee markets or trade.","${TZ?`The person's time zone is ${TZ}; use that country's rules, taxes and products. `:''}When they ask for something simpler, use everyday words, one idea per sentence and no jargon. You cannot foresee markets or trade.")
q("if(k)openAsset(k);else decide(q)}","if(k)openAsset(k);else if(follow(q))talk(q);else decide(q)}")
q("$('f').onsubmit=","const follow=t=>S.msgs.length>0&&t.split(/\\s+/).length<=9&&/^(please )?(simplif|explain (that|this|it)|dumb|shorten|shorter|summari[sz]e|in (simple|plain|short)|eli5|tell me more|go on|what do you mean|what does that mean|are you sure|so (is|what|should)|how so|why\\??$|why (is that|do you|did you)|make it|break it down|which one)/i.test(t);\n$('f').onsubmit=")
# ---------------- his own mind
q("/* ---------- charts ---------- */",r'''/* ---------- his own mind: tests ideas on stored prices whenever the page is open. No Claude calls, no market calls ---------- */
const CONDS=[['it rose more than 10% in a month',(C,i)=>C[i]/C[i-4]>1.1],['it fell more than 10% in a month',(C,i)=>C[i]/C[i-4]<.9],['it was above its 40-week average',(C,i)=>C[i]>avg(C,i,40)],['it was below its 40-week average',(C,i)=>C[i]<avg(C,i,40)],['it was within 3% of its one-year high',(C,i)=>C[i]>.97*top(C,i)],['it was more than 25% below its one-year high',(C,i)=>C[i]<.75*top(C,i)],['it had risen three weeks in a row',(C,i)=>C[i]>C[i-1]&&C[i-1]>C[i-2]&&C[i-2]>C[i-3]],['it had fallen three weeks in a row',(C,i)=>C[i]<C[i-1]&&C[i-1]<C[i-2]&&C[i-2]<C[i-3]],['its swings were larger than in the past year',(C,i)=>vol(C,i,8)>1.25*vol(C,i,52)],['its swings were smaller than in the past year',(C,i)=>vol(C,i,8)<.75*vol(C,i,52)]];
const avg=(C,i,n)=>{let s=0;for(let k=0;k<n;k++)s+=C[i-k];return s/n},top=(C,i)=>{let m=0;for(let k=0;k<52;k++)m=Math.max(m,C[i-k]);return m},vol=(C,i,n)=>{let s=0,t=0;for(let k=0;k<n;k++){const r=Math.log(C[i-k]/C[i-k-1]);s+=r;t+=r*r}return Math.sqrt(Math.max(0,t/n-(s/n)**2))};
/* learn the direction on the first 60% of history, then check it on the last 40% against every shifted version of itself */
function trial(C,ci,h){const f=CONDS[ci][1],s0=53,N=C.length-h,cut=s0+Math.floor((N-s0)*.6),part=(a,b)=>{const m=[],r=[];for(let i=a;i<b;i++){m.push(f(C,i)?1:0);r.push(Math.log(C[i+h]/C[i]))}return{m,r}},eff=(m,r,o=0)=>{let s=0,n=0,t=0;const L=r.length;for(let i=0;i<L;i++){t+=r[i];if(m[(i+o)%L]){s+=r[i];n++}}return n?s/n-t/L:0},ep=m=>{let k=0,l=-1e9;m.forEach((x,i)=>{if(x&&i-l>=h){k++;l=i}});return k},A=part(s0,cut-h),B=part(cut,N),e1=ep(A.m),e2=ep(B.m);if(A.r.length<60||B.r.length<40||e1<5||e2<5)return{c:ci,h,few:1};const a=eff(A.m,A.r),b=eff(B.m,B.r),d=Math.sign(a);let k=0;const L=B.r.length;for(let o=0;o<L;o++)if(d*eff(B.m,B.r,o)>=d*b-1e-12)k++;const pv=k/L;return{c:ci,h,a,b,p:pv,e:e2,ok:d*b>0&&pv<=.05?1:0}}
let lab={},J=[],st={},labReady=false;const HZ=[1,4,13],labKey=a=>a.px.w.length+a.px.w[0].t,labA=()=>Object.values(assets).filter(a=>!a.mine&&a.px?.w?.length>220),labAll=()=>labA().flatMap(a=>(lab[a.sym]?.r||[]).map(r=>({...r,a}))),labLine=r=>`After ${CONDS[r.c][0]}, ${r.a.name} did ${r.a_||r.b>0?'better':'worse'} than usual over the next ${r.h==1?'week':r.h+' weeks'}`;
function study(){if(busy||S.killed||!labReady||document.hidden)return setOwn('');for(const a of labA()){const k=labKey(a);let L=lab[a.sym];if(!L||L.key!=k)L=lab[a.sym]={key:k,r:[]};const n=L.r.length;if(n>=CONDS.length*HZ.length)continue;const ci=Math.floor(n/HZ.length),h=HZ[n%HZ.length];setOwn(`Testing on his own: what ${a.name} did after ${CONDS[ci][0]}`);rob?.wisp(['H','M','C','P'][n%4]);L.r.push(trial(a.px.w.map(b=>b.c),ci,h));L.at=new Date().toISOString();if(db&&(L.r.length%10==0||L.r.length==CONDS.length*HZ.length))db.doc('lab/'+a.sym.replace(/[^A-Z0-9]/g,'_')).set({sym:a.sym,key:k,at:L.at,r:JSON.stringify(L.r)}).catch(()=>{});return draw()}setOwn('')}
const setOwn=t=>{if((S.own||'')!=t){S.own=t;if(!t)settle();draw()}};setInterval(study,3200);
const labText=a=>{const L=lab[a.sym]?.r?.filter(r=>!r.few)||[],H=L.filter(r=>r.ok);return L.length?`His own tests on this history: ${L.length} ideas tried, ${H.length} held up on unseen data (about ${Math.max(1,Math.round(L.length*.05))} would by luck). ${H.map(r=>labLine({...r,a})+` (chance ${Math.round(100*r.p)}%)`).join('. ')}\n`:''};
const watchMind=d=>{d.collection('mind').onSnapshot(s=>{J=[];for(const x of s.docs){const v=x.data();if(x.id=='state'){st=v;if(!!v.killed!=S.killed&&!busy){S.killed=!!v.killed}}else if(v.found)J.push({id:x.id,...v})}J.sort((a,b)=>a.at<b.at?1:-1);draw()},()=>{});d.collection('lab').onSnapshot(s=>{for(const x of s.docs)try{const v=x.data(),o=lab[v.sym];if(!o||o.key!=v.key||o.r.length<30)lab[v.sym]={key:v.key,at:v.at,r:JSON.parse(v.r)}}catch{}setTimeout(()=>labReady=true,1500);draw()},()=>{labReady=true})};
/* a call tied to a price is judged by the price itself */
function autoJudge(){if(!db||S.killed)return;for(const c of log){const t=c.auto;if(c.out!=null||!t||!assets[t.sym]?.px)continue;const P=pxAll(assets[t.sym]);if(!P.length||P[P.length-1].t<t.on)continue;const b=[...P].reverse().find(x=>x.t<=t.on);if(!b||ms(t.on)-ms(b.t)>6*864e5)continue;const v=(t.op=='<'?b.c<t.v:b.c>t.v)?1:0;c.out=v;db.doc('calls/'+c.id).update({out:v,by_data:`Closed at ${b.c} on ${b.t}`}).then(()=>lessonFree(c,v)).catch(()=>{c.out=null})}}
const lessonFree=()=>rob?.flash(0);
function ownView(){const T=labAll().filter(r=>!r.few),H=T.filter(r=>r.ok),few=labAll().length-T.length,o=[el('h2','His own mind','q')],pp=(t,m)=>{const e=el('p',t,'fine');e.style.margin=m||'0 0 14px';o.push(e);return e};o[0].style.marginBottom='12px';
 const now=el('p',S.killed?'Shut down. He is not thinking.':S.own||(labA().length?'Resting. He has tested every idea he has on the prices he holds, and starts again when a new week arrives.':'He needs at least four years of prices to test ideas. Open a ticker and he starts.'),'od');o.push(now);
 if(st.at)pp(`Last thought while this page was closed: ${day(st.at.slice(0,10))}${st.empty>=3?'. He found nothing new three times running, so he is only doing a light check each day':''}.`);
 if(J.length){J.slice(0,S.allJ?200:4).forEach(j=>{const d=el('div',undefined,'row1'),w=el('p');w.append(el('b',j.q));w.append(el('small',[day(j.at.slice(0,10)),j.conf!=null?j.conf+'% sure':'',j.why?'he asked because '+j.why:''].filter(Boolean).join(', ')));const f=el('span',j.found);f.style.cssText='display:block;margin:6px 0 4px';w.append(f);for(const s of(j.src||[]).slice(0,5)){if(!/^https?:/.test(s.u||''))continue;const l=el('a',s.t||host(s.u));l.href=s.u;l.target='_blank';l.rel='noopener';l.style.cssText='display:block;font-size:14px';w.append(l)}if(j.changed)w.append(el('small','What it changed: '+j.changed));if(j.next)w.append(el('small','Next he wants to know: '+j.next));d.style.alignItems='flex-start';d.append(w);o.push(d)});if(J.length>4&&!S.allJ)o.push(btn(`All ${J.length} thoughts`,()=>{S.allJ=1;was.p='';draw()}))}
 if(T.length){const h=el('h3',`${T.length} ideas tested on his own`,'sec');o.push(h);const lk=Math.max(1,Math.round(T.length*.05));pp(`${H.length} held up on prices he had not looked at. About ${lk} would by luck alone, so ${H.length>2*lk?'some of these are probably real, but he cannot say which':'this is close to what luck would give, and he treats them as weak'}.${few?` ${few} more had too few examples to judge.`:''}`);
  const row=r=>{const e=el('div',undefined,'row1'),w=el('p',labLine(r)+'.');w.append(el('small',`${pct(Math.exp(r.b)-1)} against its usual, ${r.e} separate times since ${day(r.a.px.w[53+Math.floor((r.a.px.w.length-r.h-53)*.6)].t)}. ${r.ok?`Chance of this by luck: ${Math.max(1,Math.round(100*r.p))}%`:Math.sign(r.a0??r.b)!=Math.sign(r.b)?'Did not repeat':'Did not hold up'}`));e.append(w);return e};
  H.sort((x,y)=>x.p-y.p).slice(0,8).forEach(r=>o.push(row(r)));const F=T.filter(r=>!r.ok);if(F.length){const d=el('details'),s=el('summary');s.append(el('h3','Ideas that failed'),el('span',''),el('span',String(F.length)));s.style.gridTemplateColumns='minmax(0,1fr) 0 auto';d.style.setProperty('--k','var(--soft)');d.open=!!opened.lab;d.ontoggle=()=>opened.lab=d.open;d.append(s,...F.slice(0,60).map(row));o.push(d)}}
 o.push(el('p',''));o[o.length-1].style.height='26px';return o}
/* ---------- charts ---------- */''')
q("a_||r.b>0","b>0") if False else None
p=p.replace("${r.a_||r.b>0?'better':'worse'}","${r.b>0?'better':'worse'}")
# result object: keep the asset apart from the training effect
p=p.replace("return{c:ci,h,a,b,p:pv,","return{c:ci,h,a0:a,b,p:pv,")
q("(lab[a.sym]?.r||[]).map(r=>({...r,a}))","(lab[a.sym]?.key==labKey(a)?lab[a.sym].r:[]).map(r=>({...r,a}))")
q("watchMem(d);watchAssets(d);","watchMem(d);watchAssets(d);watchMind(d);")
q("log=s.docs.map(x=>({id:x.id,...x.data()})).sort((a,b)=>a.at<b.at?1:-1);draw()}","log=s.docs.map(x=>({id:x.id,...x.data()})).sort((a,b)=>a.at<b.at?1:-1);autoJudge();draw()}")
q("if(!booted){booted=true;boot()}draw()}","if(!booted){booted=true;boot()}autoJudge();draw()}")
q("rough guide, not a forecast.`}))}","rough guide, not a forecast.`}))}")
q("Across all weeks: higher ${Math.round(100*o.all.up)}%, median ${pct(o.all.med)}.`).join('\\n')}\\n`:''}","Across all weeks: higher ${Math.round(100*o.all.up)}%, median ${pct(o.all.med)}.`).join('\\n')}\\n${labText(a)}`:''}")
q("$('kill').onclick=()=>{S.killed=!S.killed;","$('kill').onclick=()=>{S.killed=!S.killed;S.own='';st={...st,killed:S.killed};db?.doc('mind/state').set(st).catch(()=>{});")
q("'Shut down. Every request has stopped.'","'Shut down. Every request has stopped, and he will not think on his own until you start him up.'")
q("busy&&v!='mind'&&v!='chart'?phase:'')","busy&&v!='mind'&&v!='chart'?phase:!v&&S.own?S.own:'')")
q("&&!!M||busy&&!!v;rob?.mindOn(on)","&&!!M||busy&&!!v||!!S.own&&(v=='rec'||!v);rob?.mindOn(on)")
q("return[...o,...V]}","return[...ownView(),...o,...V]}")
q("el('h2','How he is learning','q')","el('h3','How good his calls are','sec')")
q("v=='rec'?[v,log,mem,core.length,","v=='rec'?[v,log,mem,J,st,S.own,S.killed,core.length,")
q("':', from your question'","':m.kind=='self'?', from his own research':', from your question'")
q("btn(c.claim,()=>{if(busy)return;S.m=JSON.parse(c.m)","btn(c.claim+(c.self?' (his own call)':''),()=>{if(busy||!c.m)return;S.m=JSON.parse(c.m)")
q("for(const[a,t]of hits.slice(0,2)){","{let sn='';try{sn=localStorage.sentinelSeen||''}catch{}if(J[0]&&J[0].at>sn){const b=btn('He thought about: '+cutTo(J[0].q,64),()=>{try{localStorage.sentinelSeen=J[0].at}catch{}show('rec')});b.className='al';o.push(b)}}for(const[a,t]of hits.slice(0,2)){")
q("hits.map(h=>h[1]),d]","hits.map(h=>h[1]),d,J[0]?.at,S.view=='rec']")
q("className=on&&!S.killed","className=on&&v&&!S.killed")
q("pi=.72,di=9.6,","pi=.72,di=10.3,");q("pi=z;di=9.6;","pi=z;di=10.3;")
q("and ${Math.round(100*q.d20)}% fall more than a fifth.","and ${q.d20<.01?'fewer than 1':Math.round(100*q.d20)}% fall more than a fifth. Real crashes can be worse than anything in this history.")
q("${T.length} ideas tested on his own","${T.length} idea${T.length==1?'':'s'} tested on his own")
open('page11.html','w').write(p)
open(D+'index.html','w').write(p.replace("/*SIZE*/0",str(os.path.getsize('body.json'))))
