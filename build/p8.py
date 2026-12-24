import os
D='../app/'
p=open('page7.html').read()
def q(a,b):
    global p
    assert a in p,a[:110]; p=p.replace(a,b)
def cut(a,b,new):
    global p
    i=p.index(a);j=p.index(b,i);p=p[:i]+new+p[j:]
q("const L=s.split(/\\r?\\n/),i=","const b0=s.search(/[[{]/),b1=Math.max(s.lastIndexOf('}'),s.lastIndexOf(']'));if(b0>0&&!/^\"?(timestamp|date|time)\"?,/im.test(s)){try{return bars(JSON.parse(s.slice(b0,b1+1)),dep+1)}catch{return[]}}const L=s.split(/\\r?\\n/),i=")
cut("let mcpP=null;async function prices(","async function getNews(",r'''const AV='Alpha Vantage MCP Server',CC='Crypto.com',COINS=new Set('BTC ETH SOL XRP DOGE BNB ADA AVAX LINK SUI PEPE SHIB DOT LTC BCH TRX TON NEAR APT ARB OP UNI AAVE ATOM HBAR XLM ICP FIL INJ SEI WIF BONK HYPE CRO ONDO TAO RENDER FET JUP ENA TIA'.split(' '));
let mcpP=null,avLast=0,avQ=Promise.resolve();const known={};
/* one call to a connected source. Alpha Vantage answers errors as ordinary replies, and its free key allows one call a second and 25 a day */
async function tool(server,name,args){mcpP=mcpP||cap('mcp');const m=await wait(mcpP,8000);if(!m)throw{code:'none'};
 if(!known[server]){let L;try{L=await m.listTools(server)}catch(e){throw{code:e?.code||'none'}}known[server]=(L.servers.find(s=>s.server==server)||L.servers[0])?.tools||[]}
 const T=known[server].find(t=>t.name.toLowerCase()==name.toLowerCase());if(!T){delete known[server];throw{code:'server_not_connected'}}
 const go=async()=>{if(server==AV){const w=avLast+1300-Date.now();if(w>0)await new Promise(r=>setTimeout(r,w));avLast=Date.now()}const r=await m.callTool(server,T.name,args);let x=r.payload;if(typeof x=='string'&&/^\s*\{/.test(x))try{x=JSON.parse(x)}catch{}const er=x?.error||x?.Information||x?.Note||x?.['Error Message'];if(er)throw{code:/premium endpoint/i.test(er.message||er)?'premium':/rate|limit|per day|per second/i.test((er.type||'')+(er.message||er))?'limit':'empty',msg:String(er.message||er)};return x??r.content};
 const run=async()=>{try{return await go()}catch(e){if(e.code=='limit'&&server==AV){await new Promise(r=>setTimeout(r,2200));return go()}throw e}};
 if(server!=AV)return run();const mine=avQ.then(run,run);avQ=mine.catch(()=>{});return mine}
const oldH=t=>t?(Date.now()-Date.parse(t))/36e5:1e9,okSym=s=>/^[A-Z][A-Z0-9.\-]{0,11}$/.test(s);
async function crypto(sym){const b=sym.replace(/[-_\/]?(USDT|USD)$/,'');let d=[],src='';for(const i of[b+'_USD',b+'_USDT',b+'USD-PERP']){try{d=bars(await tool(CC,'get_candlestick',{instrument_name:i,timeframe:'1D'}))}catch(e){if(['none','server_not_connected','needs_reauth'].includes(e?.code))throw e}if(d.length){src=CC;break}}if(!d.length)throw{code:'empty'};return{b,d,src}}
const qn=v=>v==null||v===''||v=='None'?null:isFinite(+v)?+v:null;
/* company figures as filed, from Alpha Vantage */
async function filings(sym){const inc=(await tool(AV,'INCOME_STATEMENT',{symbol:sym}))?.quarterlyReports||[],out=[],cur=inc[0]?.reportedCurrency||'USD',add=(n,u,f,g,note)=>{const pts=[];for(const r of[...inc].reverse()){const v=g(r),d=dayOf(r.fiscalDateEnding);if(v!==null&&d)pts.push({d,v,ok:2})}if(pts.length>1)out.push({n,u,f,off:note,pts})};
 add('Revenue',cur,'quarterly',r=>qn(r.totalRevenue),'As reported');add('Net income',cur,'quarterly',r=>qn(r.netIncome),'As reported');add('Operating margin','%','quarterly',r=>{const a=qn(r.operatingIncome),b=qn(r.totalRevenue);return a!==null&&b?Math.round(1000*a/b)/10:null},'Calculated as operating income divided by revenue');
 try{const e=(await tool(AV,'EARNINGS',{symbol:sym}))?.quarterlyEarnings||[],pts=[];for(const r of[...e].reverse()){const v=qn(r.reportedEPS),x=qn(r.estimatedEPS),d=dayOf(r.fiscalDateEnding);if(v!==null&&d)pts.push({d,v,ok:2,t:x===null?'':`Analysts expected $${x.toFixed(2)}, ${v>x?'so it beat':v<x?'so it missed':'so it matched'}`})}if(pts.length>1)out.push({n:'Earnings per share',u:cur,f:'quarterly',off:'As reported',pts})}catch(e){if(e?.code!='empty')throw e}return out}
async function getAsset(q0,sig,say,more){let sym=q0.toUpperCase().replace(/^\$/,''),kind='',name='',px=null,why='',web=[];const T=new Date().toISOString(),base=()=>assets[sym],dead=()=>{if(sig.aborted)throw{code:'stopped'}};
 say('Getting exact prices for '+q0);
 const asCoin=async()=>{const c=await crypto(sym);sym=c.b;kind='crypto';px={src:c.src,d:c.d,w:base()?.px?.w||[],wAt:base()?.px?.wAt,at:T};dead();if(oldH(px.wAt)>72)try{const w=bars(await tool(AV,'DIGITAL_CURRENCY_WEEKLY',{symbol:sym,market:'USD',datatype:'csv'}));if(w.length){px.w=w.slice(-560);px.wAt=T;px.src='Crypto.com and Alpha Vantage'}}catch{}};
 const asStock=async()=>{const o=base()?.px;if(o&&oldH(o.at)<4&&o.src=='Alpha Vantage'){px=o;kind='stock';return}const d=bars(await tool(AV,'TIME_SERIES_DAILY',{symbol:sym,outputsize:'compact',datatype:'csv'}));if(!d.length)throw{code:'empty'};kind='stock';px={src:'Alpha Vantage',d,w:o?.w||[],wAt:o?.wAt,at:T};dead();if(oldH(px.wAt)>72)try{px.w=bars(await tool(AV,'TIME_SERIES_WEEKLY',{symbol:sym,datatype:'csv'})).slice(-1100);px.wAt=T}catch{}};
 const attempt=async f=>{try{await f();return true}catch(e){if(sig.aborted)throw e;why=e?.code=='empty'?why||'empty':e?.code||'error';return false}};
 const coin=/[-_\/]?(USDT|USD)$/.test(sym)&&sym.length>4||COINS.has(sym);let hit=false;
 if(okSym(sym)){hit=coin?await attempt(asCoin):await attempt(asStock);if(!hit&&why=='empty')hit=coin?await attempt(asStock):await attempt(asCoin)}
 if(!hit&&(why=='empty'||!okSym(sym)))try{say('Looking up '+q0);const s=await tool(AV,'SYMBOL_SEARCH',{keywords:q0,datatype:'csv'}),L=String(typeof s=='string'?s:'').trim().split(/\r?\n/).slice(1).map(l=>l.split(',')).filter(l=>l.length>5),b=L.find(l=>/United States/i.test(l.join()))||L[0];if(b&&+b[b.length-1]>.5){sym=b[0].toUpperCase();name=base()?.name||b[1].replace(/\s+-?\s*(class|ordinary|common|series).*$/i,'').replace(/,?\s+(inc|corp|ltd|plc|co)\.?$/i,'');why='';hit=await attempt(asStock)}}catch(e){if(sig.aborted)throw e;if(e?.code)why=e.code}
 dead();const o=base();let series=(o?.series||[]).filter(s=>s.off),fAt=o?.fAt;
 if(hit&&kind=='stock'&&oldH(fAt)>120){say('Getting reported earnings for '+sym);try{const f=await filings(sym);if(f.length){series=f;fAt=T}}catch(e){if(sig.aborted)throw e;if(e?.code=='limit')why='limit'}dead()}
 let drop=0;const old=(o?.series||[]).filter(s=>!s.off);if(!hit||more){const g=await gather(more?`${o?.name||sym} (${sym})`:q0,sig,say,series.map(s=>s.n).concat(hit?['Share price']:[]));if(!hit){sym=g.sym;name=g.name;kind=g.kind;series=(base()?.series||[]).filter(s=>s.off);px=base()?.px||null}web=g.series.filter(s=>!series.some(x=>x.n.toLowerCase()==s.n.toLowerCase()));drop=g.drop}else web=old;
 const p0=base(),a={sym,name:name||p0?.name||sym,kind,at:T,fAt,drop:drop||(!hit||more?0:p0?.drop||0),series:[...series,...web],news:p0?.news||[],newsAt:p0?.newsAt,px,pxWhy:hit?why=='limit'?'limit':'':why};
 assets[sym]=a;S.sym=sym;draw();say('Reading the latest news on '+a.name);let fresh=[];try{fresh=await getNews(a,sig)}catch(e){if(sig.aborted){ownAsset(a);throw e}a.newsErr=1}ownAsset(a);react(fresh);return a}
''')
# the web gatherer is now a helper that returns verified series only
i=p.index("async function getAsset(q,sig,say){say('Collecting reported numbers");j=p.index("/* he turns red on bearish news",i)
g=p[i:j]
g=g.replace("async function getAsset(q,sig,say){","async function gather(q,sig,say,skip=[]){").replace("Quarterly figures are dated at quarter end.","${skip.length?'Already covered, do not send: '+skip.join(', ')+'. Send other useful series such as segment revenue, customers, users, margins, cash or market share.':''} Quarterly figures are dated at quarter end.")
g=g.replace(",news:assets[sym]?.news||[],newsAt:assets[sym]?.newsAt,px:assets[sym]?.px};","};").replace("const px=prices(sym,a.kind),flat=","const flat=")
k=g.index(" const P=await px;");g=g[:k]+" say(`${flat.filter(x=>x.p.ok==2).length} numbers matched on both readings`);return a}\n"
p=p[:i]+g+p[j:]
q('Reply with JSON only: {"items":[{"t":"what happened, at most 20 words"','Reply with JSON only: {"name":"the asset\'s short common name","items":[{"t":"what happened, at most 20 words"')
q("fresh=[];\n for(const x of(Array.isArray(r.j.items)","fresh=[];if(a.name==a.sym&&r.j.name)a.name=cutTo(r.j.name,60);\n for(const x of(Array.isArray(r.j.items)")
# web search is needed for news only; connected prices work without it
q("if(!web)throw{code:'noweb'};await getAsset(q,ctl.signal,t=>{phase=t;draw()})}","await getAsset(q,ctl.signal,t=>{phase=t;draw()},more)}");q("async function openAsset(q){","async function openAsset(q,more){")
q("S.err=ctl.signal.aborted?'Stopped.':","S.err=ctl.signal.aborted||e?.code=='stopped'?'Stopped.':");q("const s=await wait(pS,20000);if(!s)throw{code:'none'};let web=false;try{web=!!(await s.limits?.())?.webSearch}catch{}await getAsset(q,ctl","await getAsset(q,ctl")
# chart wording
q("solid:x.ok==2,bad:x.x!==undefined,note:x.ok==2?'Matched on two readings'","solid:x.ok==2,bad:x.x!==undefined,note:s.off?x.t||'':x.ok==2?'Matched on two readings'")
q("note:`${two} of","ranges:s.off&&s.pts.length>10?[['3Y',3*366*864e5],['All',0]]:null,note:s.off?`${s.off}. ${s.pts.length} quarters from Alpha Vantage.`:`${two} of")
q("const unit=(v,u)=>/^(usd|us\\$|\\$)$/i.test(u)?(v<0?'-$':'$')+big(Math.abs(v))","const unit=(v,u,full)=>/^(usd|us\\$|\\$)$/i.test(u)?(v<0?'-$':'$')+(full&&Math.abs(v)<1e5&&Math.abs(v)>=1?Math.abs(v).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2}):big(Math.abs(v)))")
q("o.num?o.num(p.y):unit(p.y,U)),a);","o.num?o.num(p.y):unit(p.y,U,1)),a);");q("el('td',o.num?o.num(p.y):unit(p.y,U))","el('td',o.num?o.num(p.y):unit(p.y,U,1))")
q("sv('text',{x:4,y:Y(o.ref)-6},o.refName)","sv('text',{x:PW-4,y:Y(o.ref)-6,'text-anchor':'end'},o.refName)")
q("title:a.name+' price'","title:'Price'")
# last move beside the name
q("h.append(el('h2',a.name),","{const d=a.px?.d,n=d?.length;if(n>1){const c=100*(d[n-1].c/d[n-2].c-1),e=el('span',`${c>=0?'Up':'Down'} ${Math.abs(c).toFixed(1)}% on the day to ${day(d[n-1].t)}`);e.style.color=c>=0?'var(--up)':'var(--down)';e.style.order=2;h.append(e)}}h.prepend(el('h2',a.name));h.append(")
q("act.append(btn('Refresh',()=>openAsset(a.sym)),","act.append(btn('Refresh',()=>openAsset(a.sym)),btn('Find more numbers',()=>openAsset(a.sym,1)),")
cut("if(!a.px)t.push(a.kind=='crypto'","if(t.length)o.push(","""const W=a.pxWhy;if(W=='limit')t.push('Alpha Vantage has reached its free limit of 25 requests a day, so some of this may be missing or older. It resets daily.');else if(W=='needs_reauth')t.push('Your market data connection needs signing in again in Claude.');else if(W=='server_not_connected'||W=='none')t.push('Exact prices come from Alpha Vantage and Crypto.com. This page cannot reach them here, so only web figures are shown. Check both are connected and allowed for this page, then press Refresh.');else if(!a.px)t.push('Neither Alpha Vantage nor Crypto.com has a price history for this.');if(a.newsErr)t.push('The news search failed this time.');""")
q("numbers and news from the web, checks each number twice, and draws only what has a source.","prices and filings from Alpha Vantage and Crypto.com, and dated news from the web. Nothing is drawn without a source.")
q("PLTR, NVDA, BTC or a company name. He collects reported prices","PLTR, NVDA, BTC or a company name. He gets prices") if "He collects reported prices" in p else None
# phone fit
q("#deep{order:5;padding:0 12px}#quick{order:6;padding:0 10px}#decide{order:7}","#deep{order:5;padding:0 8px;font-size:15px}#quick{order:6;padding:0 8px;font-size:15px}#f #decide{order:7;padding:0 15px;font-size:15px}#tone{position:absolute;top:58px;left:6px}nav{margin:0}")
q("['3M',92*D],","['3M',92*D,...(d.length&&d[d.length-1].x-d[0].x<80*D&&w.length>10?[w]:[])],")
q("% on the day to ${day(d[n-1].t)}`","% ${d[n-1].t==today()&&a.kind=='crypto'?'so far today':'on '+day(d[n-1].t)}`")
q("`${w.length>10?'Daily up to three months, weekly beyond. '","`${w.length>10?(d[d.length-1].x-d[0].x<80*D?'Daily for one month, weekly beyond. ':'Daily up to three months, weekly beyond. ')")
open('page8.html','w').write(p)
open(D+'index.html','w').write(p.replace("/*SIZE*/0",str(os.path.getsize('body.json'))))
