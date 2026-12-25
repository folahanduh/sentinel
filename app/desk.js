/* The paper trading desk. Pure rules and sums, no page and no network, so the private page, the daily run, the history tests and the unit tests all use this one file.
   Nothing here can reach an exchange or place a real order. A decision uses finished candles only, and every result counts fees, slippage and funding. */
(g=>{
const TF={'15m':9e5,'1h':36e5,'4h':144e5,'1D':864e5},FEE=.0006,MAKER=.0002,SLIP=.0002,FUND=.0001/288e5;   // market order, limit order, slippage, funding for each millisecond held
const START=1000,RISK=.005,MAXOPEN=8,MAXSIZE=3,GOAL=90,BENCH=100,STOCKFEE=.0015,STOCKS=4,SLICE=.15,WEEKS=40;   // paper dollars, share of the balance one stop may lose, positions at once, all of them together as a multiple of the balance, win-rate goal, trades before a setup is judged; stock costs a side, holdings, share of the balance each, average
/* a candle is [open time, open, high, low, close, volume], oldest first */
const done=(b,tf,now)=>b.filter(x=>x[0]+TF[tf]<=now);
function join(a,b){const m=new Map(a.map(x=>[x[0],x]));for(const x of b)m.set(x[0],x);return[...m.values()].sort((p,q)=>p[0]-q[0])}
/* an exchange leaves a candle out when nobody traded. Inside one answer that is a flat candle, not a hole */
function fill(b,tf){const o=[];for(const x of b){const p=o.at(-1);if(p)for(let t=p[0]+TF[tf];t<x[0];t+=TF[tf])o.push([t,p[4],p[4],p[4],p[4],0]);o.push(x)}return o}
/* the candles that follow on from the last one with no hole between them */
const whole=(b,tf)=>{let i=b.length-1;while(i>0&&b[i][0]-b[i-1][0]==TF[tf])i--;return b.slice(i)};
function ind(b){const n=b.length,atr=new Float64Array(n),f=new Float64Array(n),s=new Float64Array(n),rsi=new Float64Array(n),vol=new Float64Array(n);let a=0,e=0,w=0,up=0,dn=0,vs=0;
 for(let i=0;i<n;i++){const[,,h,l,c,v]=b[i],p=i?b[i-1][4]:c,tr=Math.max(h-l,Math.abs(h-p),Math.abs(l-p)),d=c-p,k=i<14?1/(i+1):1/14;a+=(tr-a)*k;atr[i]=a;up+=(Math.max(d,0)-up)*k;dn+=(Math.max(-d,0)-dn)*k;rsi[i]=up+dn?100*up/(up+dn):50;e=i?e+(c-e)*2/51:c;w=i?w+(c-w)*2/201:c;f[i]=e;s[i]=w;vs+=v;if(i>=20)vs-=b[i-20][5];vol[i]=vs/Math.min(20,i+1)}
 return{atr,f,s,rsi,vol}}
const WARM=220,SHORT=40,warm=S=>S.type=='dip'||S.type=='breakout'?WARM:SHORT;   // candles needed before a signal counts
/* does this setup fire on the close of candle i? 1 is long, -1 is short, 0 is no */
function signal(S,b,I,i){if(i<warm(S))return 0;const[,o,h,l,c,v]=b[i],A=I.atr[i-1];if(!(A>0))return 0;
 if(S.type=='momentum'){const m=(c-b[i-S.n][4])/A;return m>=S.x?1:m<=-S.x?-1:0}
 if(S.type=='fade'){const m=(c-o)/A;return m>=S.x?-1:m<=-S.x?1:0}
 if(S.type=='wick'){const r=h-l;if(r<S.x*A||v<2*I.vol[i-1])return 0;const lo=(Math.min(o,c)-l)/r,hi=(h-Math.max(o,c))/r;return lo>=.5?1:hi>=.5?-1:0}
 if(S.type=='dip'){const t=I.f[i]>I.s[i]?1:-1,r=I.rsi[i],q=I.rsi[i-1];return t>0&&r<=S.x&&q>S.x?1:t<0&&r>=100-S.x&&q<100-S.x?-1:0}
 if(S.type=='breakout'){let hi=-1/0,lo=1/0;for(let k=i-S.n;k<i;k++){hi=Math.max(hi,b[k][2]);lo=Math.min(lo,b[k][3])}const t=I.f[i]>I.s[i]?1:-1;return c>hi&&(t>0||!S.x)?1:c<lo&&(t<0||!S.x)?-1:0}
 return 0}
/* a new position from a signal on the close of candle i */
function enter(S,b,I,i,side){const c=b[i][4],A=I.atr[i],e=c*(1+side*SLIP),t=b[i][0]+TF[S.tf];return{side,e,at:t,stop:e-side*S.stop*A,target:e+side*S.target*A,until:t+S.hold*TF[S.tf]}}
/* does this finished candle close the position? If it touched both the stop and the target, the stop counts */
function leave(P,x,tf){const[t,o,h,l,c]=x,end=t+TF[tf],s=P.side;
 if(s>0?l<=P.stop:h>=P.stop){const p=s>0?Math.min(P.stop,o):Math.max(P.stop,o);return{x:p*(1-s*SLIP),end,why:'stop'}}
 if(s>0?h>=P.target:l<=P.target)return{x:P.target,end,why:'target'};
 return end>=P.until?{x:c*(1-s*SLIP),end,why:'time'}:null}
/* result as a share of the position's size, after costs */
const cost=(P,q)=>FEE+(q.why=='target'?MAKER:FEE)*q.x/P.e+FUND*Math.max(0,q.end-P.at);
const gain=(P,q)=>P.side*(q.x/P.e-1)-cost(P,q);
/* ---------- the account ---------- */
const fresh=now=>({v:1,start:now,bal:START,n:0,won:0,last:[],at:{},open:[],hold:{},ask:{},week:{},watched:[],score:{},mode:{},skips:0,learn:[],gaps:[],curve:[]});
const modeOf=(st,S)=>st.mode[S.id]||S.mode,pc=v=>(v>=0?'made ':'lost ')+Math.abs(100*v).toFixed(2)+'%';
/* what a finished trade teaches: a setup that loses over 100 trades is rested, and 100 good ones bring it back. On older prices 100 beat 20 and 50, which mostly measured luck. It is judged on money after fees, never on how often it wins */
function learn(st,L,x){const S=L.find(s=>s.id==x.s);if(!S)return;const k=st.score[x.s]=st.score[x.s]||{n:0,w:0,r:0,last:[]};k.n++;k.w+=x.r>0;k.r+=x.r;k.last=[...k.last,[x.end/864e5|0,x.r]].slice(-BENCH);if(k.last.length<BENCH)return;
 const net=k.last.reduce((a,b)=>a+b[1],0),by={};for(const[d,r]of k.last)by[d]=(by[d]||0)+r;const rest=net-Math.max(0,...Object.values(by)),won=k.last.filter(b=>b[1]>0).length,to=modeOf(st,S)=='money'?net<0?'watch':'':rest>0?'money':'';if(!to)return;
 st.mode[x.s]=to;k.last=[];st.learn=[...st.learn,{at:x.end,s:x.s,to,t:to=='watch'?`${S.name} is rested. Its last ${BENCH} trades won ${won} times but ${pc(net/BENCH)} each after fees. He keeps following it without money.`:`${S.name} trades again. Followed without money, its last ${BENCH} trades ${pc(net/BENCH)} each after fees, and it does not depend on one good day.`}].slice(-60)}
/* works through every candle that finished since last time, in order. Same prices in, same trades out, so it is safe to run twice.
   L is the list of setups, data is {'BTC|1h':candles}. If a price series has a hole he waits up to two days for it, then notes what he missed */
function step(old,L,data,now){const st=JSON.parse(JSON.stringify(old)),opened=[],closed=[],wait=[],X={},ev=[],patience=2*864e5;
 for(const tf in TF){const N=L.filter(s=>s.tf==tf),C=[...new Set(N.flatMap(s=>s.coins))];if(!C.length)continue;const W=TF[tf],want=Math.floor(now/W)*W,from=st.at[tf]??=Math.floor(st.start/W)*W;if(want<=from)continue;let to=want;
  for(const c of C){const k=c+'|'+tf,b=whole(done(data[k]||[],tf,now),tf),end=b.length?b.at(-1)[0]+W:0,holds=b.length&&b[0][0]<=from;if(holds&&end>=want){X[k]={b,I:ind(b)};continue}
   if(now-from<patience){wait.push(k);if(holds){X[k]={b,I:ind(b)};to=Math.min(to,end)}else to=from}else{if(b.length)X[k]={b,I:ind(b)};st.gaps=[...st.gaps,{k,from,to:holds?end:b.length?Math.min(b[0][0],want):want}].slice(-40)}}
  for(let t=from+W;t<=to;t+=W)ev.push([t,tf]);st.at[tf]=to}
 ev.sort((a,b)=>a[0]-b[0]||TF[a[1]]-TF[b[1]]);
 for(const[T,tf]of ev){const W=TF[tf],find=c=>{const x=X[c+'|'+tf];if(!x)return null;const i=(T-W-x.b[0][0])/W;return i>=0&&i<x.b.length?{...x,i}:null};
  for(const P of st.open.filter(p=>p.tf==tf&&p.at<T)){const x=find(P.c),q=x&&leave(P,x.b[x.i],tf);if(!q)continue;st.open.splice(st.open.indexOf(P),1);const r=gain(P,q),pnl=P.size*r;if(P.money){st.bal+=pnl;st.n++;st.won+=r>0;st.last=[...st.last,r>0?1:0].slice(-50)}
   const o={...P,x:q.x,end:q.end,why:q.why,fee:P.size*cost(P,q),r,pnl,bal:st.bal};closed.push(o);if(!P.money)st.watched=[...st.watched,{s:P.s,c:P.c,side:P.side,at:P.at,end:q.end,r}].slice(-40);learn(st,L,o)}
  for(const S of L)if(S.tf==tf&&modeOf(st,S)!='off')for(const c of S.coins){if(st.open.some(p=>p.s==S.id&&p.c==c))continue;const x=find(c),d=x&&signal(S,x.b,x.I,x.i);if(!d)continue;
   const P=enter(S,x.b,x.I,x.i,d),M=st.open.filter(p=>p.money),size=st.bal*Math.min(1,RISK/(Math.abs(P.e-P.stop)/P.e+2*FEE)),skip=modeOf(st,S)!='money'?'':M.some(p=>p.c==c)?`already in ${c}`:M.length>=MAXOPEN?`${MAXOPEN} trades already open`:M.reduce((a,p)=>a+p.size,size)>MAXSIZE*st.bal?'enough at stake already':0;
   const o={id:`${S.id}-${c}-${T/6e4}`,s:S.id,c,tf,...P,size,money:skip===0?1:0,...(skip?{skip}:{})};if(skip)st.skips++;st.open.push(o);opened.push(o)}}
 return{st,opened,closed,wait}}
/* long-term stock holdings, looked at once a week. A company is bought when its week closes above its 40 week average and sold after two weekly closes below; a whole-market fund is bought and simply held.
   A decision waits for the next daily close and pays that price, never one from before he decided. a is {sym,name,fund,w:[[date,close]],d:[[date,close]]}, oldest first */
const friday=d=>{const t=Date.parse(d);return t+(5-new Date(t).getUTCDay())*864e5+22*36e5},shut=d=>Date.parse(d)+21*36e5;
function stocks(st,A,now){const out=[];for(const a of A){const o=st.ask[a.sym],bar=o&&a.d.find(x=>shut(x[0])>o.at&&shut(x[0])<=now);
 if(bar){delete st.ask[a.sym];const T=shut(bar[0]);if(o.buy){st.hold[a.sym]={name:a.name,e:bar[1]*(1+STOCKFEE),at:T,size:st.bal*SLICE};out.push({sym:a.sym,name:a.name,why:'bought',...st.hold[a.sym]})}
  else{const h=st.hold[a.sym],x=bar[1]*(1-STOCKFEE),r=x/h.e-1,pnl=h.size*r;st.bal+=pnl;st.n++;st.won+=r>0;st.last=[...st.last,r>0?1:0].slice(-50);delete st.hold[a.sym];out.push({id:`stock-${a.sym}-${T/6e4}`,s:'stock',c:a.sym,name:a.name,side:1,e:h.e,at:h.at,x,end:T,size:h.size,fee:2*STOCKFEE*h.size,r,pnl,bal:st.bal,money:1,why:'below'})}}
 const w=a.w.filter(x=>friday(x[0])<now),n=w.length;if(st.ask[a.sym]||n<WEEKS+2||st.week[a.sym]==w[n-1][0])continue;st.week[a.sym]=w[n-1][0];
 const above=k=>w[k][1]>w.slice(k-WEEKS+1,k+1).reduce((s,x)=>s+x[1],0)/WEEKS,h=st.hold[a.sym];
 if(!h&&(a.fund||above(n-1))&&Object.keys(st.hold).length+Object.values(st.ask).filter(x=>x.buy).length<STOCKS)st.ask[a.sym]={buy:1,at:now,name:a.name};
 else if(h&&!a.fund&&!above(n-1)&&!above(n-2))st.ask[a.sym]={buy:0,at:now,name:a.name}}
 return out}
/* what it is all worth now. px is {BTC:price}; anything without a price counts at what it cost */
const openGain=(p,px)=>px[p.c]?p.size*(p.side*(px[p.c]/p.e-1)-FEE):0;
const worth=(st,px)=>st.bal+st.open.filter(p=>p.money).reduce((s,p)=>s+openGain(p,px),0)+Object.entries(st.hold).reduce((s,[k,h])=>s+(px[k]?h.size*(px[k]/h.e-1):0),0);
/* one point a day for the line of what it has all been worth */
const mark=(st,px,now)=>{const d=new Date(now).toISOString().slice(0,10),v=worth(st,px);st.curve=[...st.curve.filter(x=>x.d!=d),{d,v:+v.toFixed(2)}].slice(-500);st.seen=now;return v};
g.Desk={TF,FEE,MAKER,SLIP,FUND,START,RISK,MAXOPEN,MAXSIZE,GOAL,BENCH,STOCKFEE,WEEKS,WARM,done,join,fill,whole,ind,signal,enter,leave,cost,gain,fresh,modeOf,learn,step,stocks,openGain,worth,mark};
if(typeof module!='undefined')module.exports=g.Desk;
})(globalThis);
