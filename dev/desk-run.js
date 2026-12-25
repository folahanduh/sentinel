/* One working session of the paper desk, for the daily run and for the first start. It reads real prices, lets the rules in app/desk.js act on every candle since last time,
   and writes the documents to save. It cannot place an order.
   node dev/desk-run.js <folder>     folder/setups.json is needed; folder/state.json (last state) and folder/assets.jsonl (his stored stock prices, used if the fresh ones do not come) if they exist
   Perpetuals are priced on Bitunix, and Hyperliquid is asked as a second opinion: a coin the two disagree on by more than 2% is left alone until they agree
   Results go to <folder>/out: desk-state.json, candles-<SYMBOL>.json, trades-<id>.json and summary.txt */
const D=require('../app/desk.js'),P=require('../relay/perps.js'),fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const dir=path.resolve(process.argv[2]),out=path.join(dir,'out'),has=f=>fs.existsSync(path.join(dir,f)),text=f=>fs.readFileSync(path.join(dir,f),'utf8'),J=f=>JSON.parse(text(f));
const FROM='Bitunix',CHECK='Hyperliquid',APART=.02;
/* two years of daily closes for a stock, and the last close of each week. Closes are as traded, adjusted for splits */
function stock(s){try{const r=JSON.parse(execFileSync('curl',['-s','-f','-m','20','-A','Mozilla/5.0','https://query1.finance.yahoo.com/v8/finance/chart/'+s+'?range=2y&interval=1d'],{encoding:'utf8',maxBuffer:3e7})).chart.result[0],q=r.indicators.quote[0].close;
  const d=r.timestamp.map((t,i)=>[new Date(t*1000).toISOString().slice(0,10),q[i]&&+q[i].toFixed(4)]).filter(x=>x[1]>0&&Date.parse(x[0])+21*36e5<=Date.now()),w=new Map();for(const x of d)w.set(Math.floor((Date.parse(x[0])/864e5+3)/7),x);return d.length>220?{d:d.slice(-120),w:[...w.values()]}:null}catch{return null}}
(async()=>{const now=Date.now(),{L,stocks=[]}=J('setups.json'),old=has('state.json')?J('state.json'):D.fresh(now),C=[...new Set(L.flatMap(s=>s.coins))],T=[...new Set(L.map(s=>s.tf))],feed={},px={};
for(const tf of T){const r=await P.many(FROM,C,tf,300,now);for(const c of C)feed[c+'|'+tf]=D.fill(r.candles[c]||[],tf)}
/* the last hour both have finished, side by side */
const two=await P.many(CHECK,C,'1h',4,now),apart={},mine=T.includes('1h')?null:(await P.many(FROM,C,'1h',4,now)).candles;
for(const c of C){const a=D.done(mine?mine[c]||[]:feed[c+'|1h'],'1h',now).at(-1),b=a&&(two.candles[c]||[]).find(x=>x[0]==a[0]);if(b)apart[c]=Math.abs(a[4]/b[4]-1)}
const off=C.filter(c=>apart[c]>APART);for(const c of off)for(const tf of T)feed[c+'|'+tf]=[];
Object.assign(px,await P.prices(FROM,C).catch(()=>({})));for(const c of off)delete px[c];for(const c of C){const b=feed[c+'|15m']||feed[c+'|1h'];if(!px[c]&&b?.length)px[c]=b.at(-1)[4]}
const A=has('assets.jsonl')?text('assets.jsonl').split('\n').filter(x=>x.startsWith('{')).map(x=>JSON.parse(x)).filter(x=>x.data?.j).map(x=>JSON.parse(x.data.j)):[];
const S=[];for(const s of stocks){const f=stock(s.sym),a=A.find(a=>a.sym==s.sym)?.px;if(f)S.push({...s,...f,fresh:1});else if(a?.w&&a.d)S.push({...s,w:a.w.map(b=>[b.t,b.c]),d:a.d.map(b=>[b.t,b.c])})}
for(const s of S)px[s.sym]=s.d.at(-1)[1];
const r=D.step(old,L,feed,now),k=D.stocks(r.st,S,now),all=[...r.closed,...k.filter(x=>x.id)].filter(x=>x.money),v=D.mark(r.st,px,now);
fs.mkdirSync(out,{recursive:true});const put=(f,x)=>fs.writeFileSync(path.join(out,f),JSON.stringify(x));
put('desk-state.json',r.st);
for(const c of C)if(T.some(tf=>feed[c+'|'+tf].length))put('candles-'+c+'.json',{sym:c,src:FROM,at:now,j:JSON.stringify(Object.fromEntries(T.map(tf=>[tf,D.done(feed[c+'|'+tf],tf,now).slice(-300)])))});
for(const x of S)if(x.fresh)put('candles-'+x.sym+'.json',{sym:x.sym,at:now,j:JSON.stringify({w:x.w,d:x.d})});
for(const x of all)put('trades-'+x.id+'.json',x);
const list=a=>a.join(', ')||'none',wide=Object.entries(apart).filter(x=>!off.includes(x[0])).sort((a,b)=>b[1]-a[1])[0],say=[`Checked ${C.length} coins on ${FROM} and ${S.length} stocks at ${new Date(now).toISOString()}.`,
 (wide?`${CHECK} agrees: at most ${(100*wide[1]).toFixed(2)}% apart, on ${wide[0]}.`:`${CHECK} did not answer, so the prices have no second opinion today.`)+(off.length?` Left alone because the two disagree: ${off.map(c=>`${c} by ${(100*apart[c]).toFixed(1)}%`).join(', ')}.`:''),`Worth $${v.toFixed(2)} on paper, balance $${r.st.bal.toFixed(2)}. ${r.st.n} closed so far, ${r.st.won} won.`,
 `Opened with paper money: ${list(r.opened.filter(x=>x.money).map(x=>x.id))}.`,`Closed with paper money: ${list(all.map(x=>`${x.id} (${x.why}, $${x.pnl.toFixed(2)})`))}.`,`Followed without money: ${r.st.open.filter(x=>!x.money).length} open.`,`Stocks: ${list([...k.map(x=>x.sym||x.c+' sold'),...Object.keys(r.st.ask).map(s=>s+' waiting for the next close')])}.`];
for(const x of r.st.learn)if(x.at>(old.seen||now))say.push('Learned: '+x.t);
for(const s of stocks){const x=S.find(x=>x.sym==s.sym);say.push(x?`${s.sym} last closed at ${x.d.at(-1)[1]} on ${x.d.at(-1)[0]}${x.fresh?'':' (stored price, no fresh one came)'}.`:`No price for ${s.sym}, so nothing was done with it.`)}
if(r.wait.length)say.push('Prices missing, he will catch up: '+list(r.wait));
fs.writeFileSync(path.join(out,'summary.txt'),say.join('\n')+'\n');console.log(say.join('\n'))})().catch(e=>{console.error('The desk run stopped, and nothing should be saved from it:',e.message);process.exit(1)});
