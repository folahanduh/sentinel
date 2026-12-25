/* The connection between Sentinel's private page and the perpetuals exchanges. It is a connector (an MCP server) with one tool, get_candles.
   It reads public prices and nothing else: it holds no key, knows no account and has no way to place an order. */
const{TF,EXCHANGES,many,prices}=require('../perps.js');
const VERSIONS=['2025-11-25','2025-06-18','2025-03-26','2024-11-05'],MOST=1500;
const TOOL={name:'get_candles',title:'Perpetuals candles',description:`Candles and live prices of perpetual futures from ${EXCHANGES.join(' or ')}. Public prices, read only. candles holds [open time in ms, open, high, low, close, volume in coins] for each coin, oldest first; Bitunix gives finished candles only, and Hyperliquid's last one is still forming. now holds what each coin trades at right now. missing says why a coin has no candles.`,
 inputSchema:{type:'object',additionalProperties:false,required:['coins','timeframe'],properties:{coins:{type:'array',minItems:1,maxItems:15,items:{type:'string',pattern:'^[A-Z0-9]{2,12}$'},description:'Such as BTC, ETH'},timeframe:{type:'string',enum:Object.keys(TF)},count:{type:'integer',minimum:0,maximum:1000,description:`Candles for each coin, 100 if left out, 0 for the live prices alone. At most ${MOST} in one answer over all coins`},exchange:{type:'string',enum:EXCHANGES,description:`${EXCHANGES[0]} if left out`}}},
 annotations:{readOnlyHint:true,destructiveHint:false,idempotentHint:true,openWorldHint:true}};
/* the same question within five seconds gets the same answer, so a busy page never presses the exchange */
const kept=new Map();
function look(exchange,coins,tf,n){const k=[exchange,tf,n,...coins].join(),now=Date.now(),h=kept.get(k);if(h&&now-h.at<5000)return h.p;for(const[a,b]of kept)if(now-b.at>5000)kept.delete(a);const p=Promise.all([n?many(exchange,coins,tf,n):{candles:{},missing:{}},prices(exchange,coins).catch(()=>({}))]).then(([r,now])=>({...r,now}));kept.set(k,{at:now,p});p.catch(()=>kept.delete(k));return p}
async function call(a={}){const say=(x,bad)=>({content:[{type:'text',text:typeof x=='string'?x:JSON.stringify(x)}],...(bad?{isError:true}:{})}),coins=Array.isArray(a.coins)?[...new Set(a.coins)]:[],n=a.count??100,ex=a.exchange??EXCHANGES[0];
 if(!coins.length||coins.length>15||!coins.every(c=>typeof c=='string'&&/^[A-Z0-9]{2,12}$/.test(c)))return say('coins must be 1 to 15 names such as BTC.',1);
 if(!Object.hasOwn(TF,a.timeframe??''))return say(`timeframe must be one of ${Object.keys(TF).join(', ')}.`,1);if(!EXCHANGES.includes(ex))return say(`exchange must be one of ${EXCHANGES.join(', ')}.`,1);
 if(!Number.isInteger(n)||n<0||n>1000)return say('count must be a whole number from 0 to 1000.',1);if(n*coins.length>MOST)return say(`That is ${n*coins.length} candles. Ask for at most ${MOST} at once.`,1);
 const r=await look(ex,coins,a.timeframe,n);return Object.keys(n?r.candles:r.now).length?say({exchange:ex,timeframe:a.timeframe,at:Date.now(),...r}):say(`${ex} gave no prices${n?': '+Object.entries(r.missing).map(x=>x.join(' ')).join(', '):''}.`,1)}
async function answer(m){const ok=result=>({jsonrpc:'2.0',id:m.id,result}),no=(code,message)=>({jsonrpc:'2.0',id:m?.id??null,error:{code,message}});
 if(!m||m.jsonrpc!=='2.0'||typeof m.method!='string')return no(-32600,'Not a request');if(m.id===undefined)return null;
 if(m.method=='initialize')return ok({protocolVersion:VERSIONS.includes(m.params?.protocolVersion)?m.params.protocolVersion:VERSIONS[0],capabilities:{tools:{}},serverInfo:{name:'sentinel-prices',title:'Sentinel prices',version:'1.0.0'},instructions:'Read-only candles from perpetuals exchanges. It cannot place orders.'});
 if(m.method=='ping')return ok({});if(m.method=='tools/list')return ok({tools:[TOOL]});
 if(m.method=='tools/call')return m.params?.name==TOOL.name?ok(await call(m.params.arguments)):no(-32602,'Unknown tool');
 return no(-32601,'Unknown method')}
module.exports=async(req,res)=>{const send=(s,x)=>{res.statusCode=s;res.setHeader('Cache-Control','no-store');if(x===undefined)return res.end();res.setHeader('Content-Type','application/json');res.end(JSON.stringify(x))};
 if(req.method=='GET'&&!/event-stream/.test(req.headers.accept||''))return send(200,{name:'Sentinel prices',ok:true,exchanges:EXCHANGES,orders:false});
 if(req.method!='POST'){res.setHeader('Allow','POST');return send(405,{error:'Use POST'})}
 let b;try{b=req.body;if(b===undefined){let t='';for await(const c of req){t+=c;if(t.length>1e5)return send(413,{error:'Too long'})}b=JSON.parse(t)}else if(typeof b=='string'||Buffer.isBuffer(b))b=JSON.parse(String(b))}catch{return send(400,{jsonrpc:'2.0',id:null,error:{code:-32700,message:'Not JSON'}})}
 try{if(Array.isArray(b)){const a=(await Promise.all(b.slice(0,20).map(answer))).filter(Boolean);return a.length?send(200,a):send(202)}const a=await answer(b);return a?send(200,a):send(202)}catch(e){console.error(e);send(500,{jsonrpc:'2.0',id:b?.id??null,error:{code:-32603,message:'Something went wrong here'}})}};
