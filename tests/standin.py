"""Stand-ins for t13.py, t14.py and t15.py: a Claude that writes at a normal pace; an ElevenLabs that takes as long as the real one and runs the page's own
packing command here, on TEST tones or on a clip you give; and a microphone with the real one's rules: it opens only on a press, then stays open"""
import sys,threading,http.server,functools,os,json,subprocess,tempfile,base64
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='..'));threading.Thread(target=sv.serve_forever,daemon=True).start()
D=tempfile.mkdtemp();CLIP=sys.argv[1] if len(sys.argv)>1 else None;made={};bad=[]
TOOLS=['creative_generate_speech','creative_get_flow_run_status','creative_execute_sandbox','agents_get_signed_url']
def ok(n,c,x=''):
    print('ok  ' if c else 'FAIL',n,x);c or bad.append(n)
def clip(gid):
    if CLIP:return os.path.abspath(CLIP)
    f=f'{D}/{gid}.mp3'
    if not os.path.exists(f):subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'sine=frequency=110:duration={max(1,len(made[gid])/14):.2f}','-ac','1','-ar','44100','-b:a','128k',f],check=True)
    return f
def box(i):
    w=tempfile.mkdtemp(dir=D);os.mkdir(w+'/in');os.symlink(clip(i['inputs'][0]['generation_id']),w+'/in/a.mp3');r=subprocess.run(['bash','-c',i['command']],cwd=w,capture_output=True)
    o,e=r.stdout.decode(),r.stderr.decode();return{'status':'done','stdout':o[-8000:],'stderr':e[-8000:]}   # the real one drops the start of anything longer
FAKE=r'''(()=>{window.SAID=[];window.PLAYED=[];window.LOG=[];window.VOICE={};window.MODE='%s';const nap=ms=>new Promise(r=>setTimeout(r,ms)),now=()=>performance.now();
const sample=async(p,o={})=>{const t=window.REPLY||'TEST reply one is short. It is spoken by the stand-in, and it goes on for a while so that there is more to say. Then it ends.';window.PROMPT=p[0].content;window.LASTQ=p.at(-1).content;window.OPTS=o;window.ASKED=now();const stop=()=>{if(o.signal?.aborted)throw{code:'aborted'}};
 for(let i=0;i<20;i++){await nap(window.THINK===undefined?100:THINK/20);stop()}window.WRITING=now();for(let n=0;n<t.length;n+=12){o.onText?.({text:t.slice(0,n+12)});await nap(window.PACE_||60);stop()}window.WRITTEN=now();return{text:t}};sample.limits=async()=>({webSearch:true,...(window.TOOLS_?{tools:true}:{})});
const mcp={listTools:async s=>{if(MODE=='absent'||MODE=='novoice')throw{code:'server_not_connected'};return{servers:[{server:s,tools:[...%s,...(window.FEED&&s=='Sentinel prices'?['get_candles']:[])].map(name=>({name}))}]}},
 callTool:async(s,t,i)=>{if(MODE=='refused'){window.NO=(window.NO||0)+1;throw{code:'consent_required'}};const k=LOG.push({t,i,s,at:now()});if(t=='get_candles'){await nap(60);return{payload:await window.FEED(i)}}let m=MODE;if(m=='later')m=LOG.filter(x=>x.t=='creative_generate_speech').length>1?'busy':'good';
  if(t=='creative_generate_speech'){await nap(500);if(m=='broke')throw{code:'tool_error',message:'You have insufficient credits for this generation'};if(m=='flaky')throw{code:'upstream_error',message:'try later'};const n=LOG.filter(x=>x.t==t).length;if(m=='busy'||m=='once'&&n==1||m=='blip'&&/TEST two/.test(i.prompt))throw{code:'tool_error',message:'Free generations are busy right now: this take did not start. Nothing was charged.'}}
  if(t=='creative_execute_sandbox'){await nap(m=='slow'?20000:2300);if(m=='early'&&LOG.filter(x=>x.t==t).length==1)throw{code:'tool_error',message:'generation is not finished'}}
  const r=JSON.parse(await window.BACK(JSON.stringify({t,i})));if(m=='cut'&&r.stdout)r.stdout=r.stdout.slice(0,-40);return{payload:r}}};
let pf,ff,sf,open=0,press=0;window.EARS=0;window.MISSED=[];for(const e of['click','keydown'])addEventListener(e,()=>{press=1;setTimeout(()=>press=0,0)},true);const shut=reason=>{open=0;sf({state:'idle',reason})};window.CLOSE=shut;
const dictation={active:()=>!!open,start:async()=>{if(open)return;if(!press)throw{code:'no_gesture'};open=1;EARS++;sf({state:'starting'});await nap(30);if(open)sf({state:'listening'})},stop:async()=>{if(!open)return;sf({state:'finishing'});shut('stopped')},onPartial:h=>pf=h,onFinal:h=>ff=h,onState:h=>sf=h};
window.HEAR=(t,part)=>{if(!open)return MISSED.push(t);if(part)return pf({text:t});pf({text:''});ff({text:' '+t})};
const db={doc:p=>({set:async v=>{VOICE[p]=JSON.parse(JSON.stringify(v))},update:async v=>{VOICE[p]={...VOICE[p],...v}},get:async()=>{const v=VOICE[p]||(window.KEPT||{})[p];return{exists:!!v,data:()=>v}},delete:async()=>{}}),collection:c=>{const all=()=>({docs:Object.entries(window.KEPT||{}).filter(([k])=>k.startsWith(c+'/')).map(([k,v])=>({id:k.split('/')[1],data:()=>v})),metadata:{fromCache:false}});return{get:async()=>all(),onSnapshot:f=>{setTimeout(()=>f(all()),50);return()=>{}},doc:i=>db.doc(c+'/'+i)}}};
const tts={speak:async t=>{if(open)throw{code:'busy'};TTS.push(t);await nap(200);return{playedMs:200}},stop:async()=>{},onState(){}};window.TTS=[];window.claude={use:async n=>({sample,mcp,dictation,db,tts:MODE=='novoice'?tts:null})[n]||null};
class U{constructor(t){this.text=t}};window.SpeechSynthesisUtterance=U;const q=[];Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>MODE=='novoice'?[]:[{name:'Daniel',lang:'en-GB'}],speak:u=>{if(MODE=='novoice')return;SAID.push({t:u.text,at:now()});u.onstart?.();setTimeout(()=>u.onend?.(),100)},cancel(){},speaking:false,pending:false}});
const st=AudioBufferSourceNode.prototype.start,sp=AudioBufferSourceNode.prototype.stop;AudioBufferSourceNode.prototype.start=function(w){const d=this.buffer.getChannelData(0);let p=0,nan=0;for(const v of d){p=Math.max(p,Math.abs(v));if(v!==v)nan++}this.rec={secs:this.buffer.duration,peak:p,nan,at:now()+Math.max(0,(w||0)-this.context.currentTime)*1000};PLAYED.push(this.rec);return st.call(this,w)};
AudioBufferSourceNode.prototype.stop=function(){this.rec.stopped=1;return sp.call(this)}})()'''
def back(j):
    q=json.loads(j);t,i=q['t'],q['i']
    if t==TOOLS[0]:
        g=f'TESTgen{len(made)}';made[g]=i['prompt'];return json.dumps({'flow_id':'TESTflow','session_ids':[g],'results':[{'success':True,'credit_costs':{g:1}}],'poll_after_seconds':1})
    if t==TOOLS[1]:return json.dumps({'all_completed':True,'has_failures':False,'generations':[{'id':i['session_ids'][0]}]})
    if t==TOOLS[3]:return json.dumps({'signed_url':f"wss://api.elevenlabs.io/v1/convai/conversation?agent_id={i['agent_id']}&conversation_signature=TESTpass"})
    return json.dumps(box(i))
LAST=[]
def page(b,mode,size=(1280,800),kept=None,extra=None):
    while LAST:LAST.pop().close()   # each page draws the hologram, so leaving old ones open slows the next
    g=b.new_context(viewport={'width':size[0],'height':size[1]},reduced_motion='reduce').new_page();LAST.append(g.context);g.set_default_timeout(40000);g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)));g.expose_function('BACK',back)
    g.add_init_script(FAKE%(mode,json.dumps(TOOLS)));kept and g.add_init_script('window.KEPT='+json.dumps(kept));extra and g.add_init_script(extra);g.route('**/three.min.js',lambda r:r.fulfill(path='three.min.js',content_type='text/javascript'));g.goto(f'http://127.0.0.1:{sv.server_address[1]}/app/index.html');g.wait_for_function('window.ready',timeout=50000);return g
def browser(p):return p.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
def tone(secs):
    f=f'{D}/tone{secs}.mp3';subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'sine=frequency=110:duration={secs}','-ac','1','-ar','24000','-b:a','24k',f],check=True);return base64.b64encode(open(f,'rb').read()).decode()
def lines():return{'voice/k%d'%i:{'t':t,'v':'B5jEZPqk2OJ2vkPw3wBM','mp3':tone(.3 if i==0 else .5)} for i,t in enumerate(('I am listening.','One moment.','Let me look.','Give me a moment.','I am looking at it now.'))}
def done():print('PASS' if not bad else 'FAILED: '+', '.join(bad));sys.exit(bool(bad))
