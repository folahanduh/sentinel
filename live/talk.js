/* One live conversation with Sentinel's agent at ElevenLabs, over one connection. It sends the microphone up, plays what comes back through sound.js,
   and tells the page what was said. It opens only with a pass made in the private page, which is good for 15 minutes */
const HERE=new URL('.',document.currentScript.src),FORM='conversation_initiation_client_data';
/* the pass travels after the # so no server sees it. It is taken out of the address at once and kept only by this tab */
async function readPass(agentHash){let p=null;try{const h=location.hash.slice(1);p=h?JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(h.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0)))):history.state?.pass}catch{}
 history.replaceState({pass:p},'',location.pathname);if(!p)return null;
 /* a link can be made by anyone, so it may lead only to his own agent, and nowhere but ElevenLabs */
 try{const u=new URL(p.u),h=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(u.searchParams.get('agent_id')||'')),hex=[...new Uint8Array(h)].map(x=>x.toString(16).padStart(2,'0')).join('');if(u.protocol!='wss:'||!/^api(\.[a-z.]+)?\.elevenlabs\.io$/.test(u.hostname)||!u.pathname.startsWith('/v1/convai/')||hex!=agentHash)return null;return{...p,u:u.href,old:()=>!(Date.now()-p.at<9e5)}}catch{return null}}
/* the last two prices of each thing he tracks come with the pass, because this site only holds a snapshot */
function freshen(DB,rows){const day=/^\d{4}-\d\d-\d\d$/;for(const r of Array.isArray(rows)?rows.slice(0,40):[]){const[sym,name,kind,at,bars]=r||[],B=(Array.isArray(bars)?bars:[]).filter(b=>day.test(b?.[0])&&b.slice(1).every(Number.isFinite)).map(([t,o,h,l,c,v])=>({t,o,h,l,c,v}));if(!/^[A-Z0-9.\-]{1,12}$/.test(sym)||!B.length||!(Date.parse(at)>0))continue;
 const id=sym.replace(/[^A-Za-z0-9]/g,'_'),a=DB.assets[id]?JSON.parse(DB.assets[id].j):{sym,name:String(name).slice(0,60),kind:kind=='crypto'?'crypto':'stock',at,series:[],news:[],px:{src:'your private Sentinel',d:[],w:[]}},D=a.px.d;if(D.length&&D.at(-1).t>B.at(-1).t)continue;
 a.px={...a.px,d:[...D.filter(x=>x.t<B[0].t),...B],at};a.at=at;DB.assets[id]={sym,at,j:JSON.stringify(a)}}}
function openLine(url,on){let ws,mic,A,B,mouth,ear,lock,ready=false,over=false,muted=false,past=-1,run=0,runAt=0,seen=0,began=0,rate=24000;
 const send=o=>ws?.readyState==1&&ws.send(JSON.stringify(o)),cut=keep=>mouth?.port.postMessage({cut:1,keep});
 const end=(why,extra)=>{if(over)return;over=true;clearTimeout(slow);try{if(ws?.readyState<2)ws.close(1000,'User ended conversation')}catch{}mic?.getTracks().forEach(t=>t.stop());for(const c of[A,B])c?.close().catch(()=>{});lock?.release().catch(()=>{});if(why)on.end(why,extra||'',began?(performance.now()-began)/1000:0)};
 let slow=0;const EV={
  conversation_initiation_metadata:e=>{clearTimeout(slow);rate=+/pcm_(\d+)/.exec(e.agent_output_audio_format)?.[1]||24000;mouth=new AudioWorkletNode(A,'mouth',{numberOfInputs:0,outputChannelCount:[1],processorOptions:{rate}});mouth.port.onmessage=({data})=>over||on.speaking(data);mouth.connect(A.destination);ready=true;began=performance.now();on.ready()},
  audio:e=>{if(muted||e.event_id<past||!mouth||!e.audio_base_64)return;const s=atob(e.audio_base_64),b=new Uint8Array(s.length&~1);for(let i=0;i<b.length;i++)b[i]=s.charCodeAt(i);const t=performance.now();if(t-seen>500){run=0;runAt=t}seen=t;run+=b.length/2;mouth.port.postMessage(b.buffer,[b.buffer])},
  interruption:e=>{past=e.event_id;cut()},
  /* he speaks a little slower than ElevenLabs thinks, so the end of an old answer may still be playing when you have already asked the next thing. Sound that has only just come belongs to the new answer */
  user_transcript:e=>{muted=false;cut(performance.now()-runAt<1000?run:0);on.user(e.user_transcript)},
  agent_response:e=>on.him(e.agent_response),agent_response_correction:e=>on.fix(e.corrected_agent_response),
  ping:e=>send({type:'pong',event_id:e.event_id}),
  client_tool_call:async c=>{let result,is_error=false;try{result=String(await on.tool(c.tool_name,c.parameters||{}))}catch{result='That is not something he can do here.';is_error=true}send({type:'client_tool_result',tool_call_id:c.tool_call_id,result,is_error})}};
 const NAMES={user_transcript:'user_transcription_event'};
 (async()=>{try{
  /* both are opened inside the press, or a phone would keep them silent */
  try{A=new AudioContext({sampleRate:24000})}catch{A=new AudioContext}B=new AudioContext;if(navigator.audioSession)try{navigator.audioSession.type='play-and-record'}catch{}for(const c of[A,B]){c.resume().catch(()=>{});c.onstatechange=()=>{if(!over&&c.state!='running'&&c.state!='closed')c.resume().catch(()=>{})}}
  const mods=Promise.all([A,B].map(c=>c.audioWorklet.addModule(new URL('sound.js',HERE))));mods.catch(()=>{});
  if(!navigator.mediaDevices?.getUserMedia)throw{name:'NotFoundError'};mic=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true,channelCount:{ideal:1}}});if(over)return mic.getTracks().forEach(t=>t.stop());mic.getAudioTracks()[0].onended=()=>end('mic');await mods;if(over)return;
  ear=new AudioWorkletNode(B,'ear',{numberOfOutputs:0});B.createMediaStreamSource(mic).connect(ear);ear.port.onmessage=({data})=>{if(!ready||over)return;send({user_audio_chunk:btoa(String.fromCharCode(...new Uint8Array(data)))})};
  /* the line is opened last, because from here on it uses his minutes */
  ws=new WebSocket(url+'&source=js_sdk&version=1.45.0',['convai']);slow=setTimeout(()=>end('slow'),12000);ws.onopen=()=>send({type:FORM});ws.onclose=e=>end(ready?'closed':'refused',e.reason);
  ws.onmessage=({data})=>{if(over)return;let m;try{m=JSON.parse(data)}catch{return}EV[m.type]?.(m[NAMES[m.type]||m.type+(m.type=='client_tool_call'?'':'_event')]||{})};
  lock=await navigator.wakeLock?.request('screen').catch(()=>null)
 }catch(e){end(/NotAllowed|Security/.test(e?.name)?'blocked':/NotFound|NotReadable|Overconstrained/.test(e?.name)?'nomic':'failed',e?.message)}})();
 return{end:()=>end(),cut:()=>{muted=true;cut()},type:t=>{muted=false;cut();send({type:'user_message',text:t})}}}
