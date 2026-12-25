/* Candles and live prices straight from the exchanges that list perpetuals. Public prices only: no key, no account, and nothing in here can place an order.
   The connector (api/mcp.js) and the daily run (dev/desk-run.js) both read prices through this file, so they always see the same ones.
   A candle is [open time, open, high, low, close, volume in coins], oldest first */
const TF={'15m':9e5,'1h':36e5,'4h':144e5,'1d':864e5},MAX=1e5;
/* coins worth a tiny fraction of a cent are listed by the thousand. They are turned back into the price of one coin */
const THOUSANDS=new Set(['PEPE','SHIB','BONK','FLOKI']),per=c=>THOUSANDS.has(c)?1000:1,tidy=v=>+(+v).toPrecision(12);
async function ask(url,body){const r=await fetch(url,{signal:AbortSignal.timeout(12000),...(body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{})});if(!r.ok)throw Error(`the exchange answered ${r.status}`);return r.json()}
const bx=c=>(per(c)>1?'1000':'')+c+'USDT',hl=c=>(per(c)>1?'k':'')+c,bitunix=async path=>{const j=await ask('https://fapi.bitunix.com/api/v1/futures/market/'+path);if(j.code!==0)throw Error(j.code===20015||j.code===2?'not listed there':`the exchange said ${j.code}`);return j.data||[]},hyper=body=>ask('https://api.hyperliquid.xyz/info',body);
const EXCHANGES={
 /* finished candles only, 200 an answer, so longer stretches are read backwards in steps */
 Bitunix:{async candles(coin,tf,n,now){const k=per(coin),out=new Map();let end=now;
  while(out.size<n){const d=await bitunix(`kline?symbol=${bx(coin)}&interval=${tf}&limit=${Math.min(200,n-out.size)}&endTime=${end}`),had=out.size;for(const b of d)out.set(+b.time,[+b.time,tidy(b.open/k),tidy(b.high/k),tidy(b.low/k),tidy(b.close/k),tidy(b.baseVol*k)]);if(!d.length||out.size==had)break;end=Math.min(...d.map(b=>+b.time))}
  return[...out.values()]},
  async prices(coins){const d=new Map((await bitunix('tickers?symbols='+coins.map(bx).join())).map(x=>[x.symbol,x.lastPrice]));return coins.map(c=>[c,d.get(bx(c))/per(c)])}},
 /* its last candle is still forming */
 Hyperliquid:{async candles(coin,tf,n,now){const k=per(coin),d=await hyper({type:'candleSnapshot',req:{coin:hl(coin),interval:tf,startTime:now-n*TF[tf],endTime:now}});
  if(!Array.isArray(d))throw Error('not listed there');return d.map(b=>[b.t,tidy(b.o/k),tidy(b.h/k),tidy(b.l/k),tidy(b.c/k),tidy(b.v*k)])},
  async prices(coins){const d=await hyper({type:'allMids'});return coins.map(c=>[c,d[hl(c)]/per(c)])}}};
/* anything that is not a proper candle is dropped, never repaired. Bitunix opens every candle at the last one's close, so an open just outside the high and low is real */
const sound=b=>b.every(Number.isFinite)&&b[1]>0&&b[3]>0&&b[2]>=b[4]&&b[3]<=b[4]&&b[5]>=0;
async function candles(exchange,coin,tf,n=200,now=Date.now()){
 if(!Object.hasOwn(EXCHANGES,exchange))throw Error('unknown exchange');if(!/^[A-Z0-9]{2,12}$/.test(coin))throw Error('not a coin');if(!Object.hasOwn(TF,tf))throw Error('unknown time frame');
 n=Math.max(1,Math.min(MAX,Math.floor(n)||1));
 return(await EXCHANGES[exchange].candles(coin,tf,n,now)).filter(b=>b[0]%TF[tf]==0&&b[0]<=now&&sound(b)).sort((a,b)=>a[0]-b[0]).slice(-n)}
/* several coins, a few at a time. One coin failing does not lose the others */
async function many(exchange,coins,tf,n,now=Date.now()){const got={},missing={},L=[...new Set(coins)];
 const work=async()=>{for(let c;c=L.shift();){let why;for(let i=0;i<3;i++)try{if(i)await new Promise(r=>setTimeout(r,400*i));got[c]=await candles(exchange,c,tf,n,now);why='';break}catch(e){why=e.message;if(/listed|unknown|not a coin/.test(why))break}if(why)missing[c]=why;else if(!got[c].length){delete got[c];missing[c]='no candles came'}}};
 await Promise.all([1,2,3,4].map(work));return{candles:got,missing}}
/* what each coin trades at right now. A coin without a price is left out */
async function prices(exchange,coins){if(!Object.hasOwn(EXCHANGES,exchange))throw Error('unknown exchange');return Object.fromEntries((await EXCHANGES[exchange].prices(coins)).filter(x=>x[1]>0&&isFinite(x[1])).map(x=>[x[0],tidy(x[1])]))}
module.exports={TF,EXCHANGES:Object.keys(EXCHANGES),candles,many,prices};
