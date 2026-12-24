"""Cillian's voice inside Claude: a stand-in Claude that writes at a normal pace, and a stand-in ElevenLabs that takes as long as the real one
and runs the page's own packing command here, on TEST tones or on a clip you give.  python3 t13.py [clip.mp3]   (needs ffmpeg)"""
import sys,threading,http.server,functools,os,json,subprocess,tempfile,time
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='..'));threading.Thread(target=sv.serve_forever,daemon=True).start()
D=tempfile.mkdtemp();CLIP=sys.argv[1] if len(sys.argv)>1 else None;made={};bad=[]
TOOLS=['creative_generate_speech','creative_get_flow_run_status','creative_execute_sandbox']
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
const sample=async(p,o={})=>{const t=window.REPLY||'TEST reply one is short. It is spoken by the stand-in, and it goes on for a while so that there is more to say. Then it ends.';window.PROMPT=p[0].content;window.ASKED=now();const stop=()=>{if(o.signal?.aborted)throw{code:'aborted'}};
 for(let i=0;i<20;i++){await nap(window.THINK===undefined?100:THINK/20);stop()}window.WRITING=now();for(let n=0;n<t.length;n+=12){o.onText?.({text:t.slice(0,n+12)});await nap(window.PACE_||60);stop()}window.WRITTEN=now();return{text:t}};sample.limits=async()=>({webSearch:true});
const mcp={listTools:async s=>{if(MODE=='absent')throw{code:'server_not_connected'};return{servers:[{server:s,tools:%s.map(name=>({name}))}]}},
 callTool:async(s,t,i)=>{if(MODE=='refused')throw{code:'consent_required'};const k=LOG.push({t,i,s,at:now()});let m=MODE;if(m=='later')m=LOG.filter(x=>x.t=='creative_generate_speech').length>1?'busy':'good';
  if(t=='creative_generate_speech'){await nap(500);if(m=='broke')throw{code:'tool_error',message:'You have insufficient credits for this generation'};if(m=='flaky')throw{code:'upstream_error',message:'try later'};if(m=='busy')return{payload:{error:'Free generations are busy right now: this take did not start. Nothing was charged.'}}}
  if(t=='creative_execute_sandbox'){await nap(m=='slow'?20000:2300);if(m=='early'&&LOG.filter(x=>x.t==t).length==1)throw{code:'tool_error',message:'generation is not finished'}}
  const r=JSON.parse(await window.BACK(JSON.stringify({t,i})));if(m=='cut'&&r.stdout)r.stdout=r.stdout.slice(0,-40);return{payload:r}}};
let pf,ff,sf;const dictation={start:async()=>{window.EARS=(window.EARS||0)+1;sf({state:'listening'})},stop:async()=>{sf({state:'idle',reason:'stopped'})},onPartial:h=>pf=h,onFinal:h=>ff=h,onState:h=>sf=h};window.HEAR=(t,part)=>(part?pf:ff)({text:t});
const db={doc:p=>({set:async v=>{VOICE[p]=JSON.parse(JSON.stringify(v))},get:async()=>({exists:p in VOICE,data:()=>VOICE[p]}),delete:async()=>{}}),collection:c=>{const all=()=>({docs:Object.entries(window.KEPT||{}).filter(([k])=>k.startsWith(c+'/')).map(([k,v])=>({id:k.split('/')[1],data:()=>v})),metadata:{fromCache:false}});return{get:async()=>all(),onSnapshot:f=>{setTimeout(()=>f(all()),50);return()=>{}},doc:i=>db.doc(c+'/'+i)}}};
window.claude={use:async n=>({sample,mcp,dictation,db})[n]||null};
class U{constructor(t){this.text=t}};window.SpeechSynthesisUtterance=U;const q=[];Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[{name:'Daniel',lang:'en-GB'}],speak:u=>{SAID.push({t:u.text,at:now()});u.onstart?.();setTimeout(()=>u.onend?.(),100)},cancel(){},speaking:false,pending:false}});
const st=AudioBufferSourceNode.prototype.start,sp=AudioBufferSourceNode.prototype.stop;AudioBufferSourceNode.prototype.start=function(w){const d=this.buffer.getChannelData(0);let p=0,nan=0;for(const v of d){p=Math.max(p,Math.abs(v));if(v!==v)nan++}this.rec={secs:this.buffer.duration,peak:p,nan,at:now()+Math.max(0,(w||0)-this.context.currentTime)*1000};PLAYED.push(this.rec);return st.call(this,w)};
AudioBufferSourceNode.prototype.stop=function(){this.rec.stopped=1;return sp.call(this)}})()'''
def back(j):
    q=json.loads(j);t,i=q['t'],q['i']
    if t==TOOLS[0]:
        g=f'TESTgen{len(made)}';made[g]=i['prompt'];return json.dumps({'flow_id':'TESTflow','session_ids':[g],'results':[{'success':True,'credit_costs':{g:1}}],'poll_after_seconds':1})
    if t==TOOLS[1]:return json.dumps({'all_completed':True,'has_failures':False,'generations':[{'id':i['session_ids'][0]}]})
    return json.dumps(box(i))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
    def page(mode,size=(1280,800),kept=None):
        g=b.new_context(viewport={'width':size[0],'height':size[1]},reduced_motion='reduce').new_page();g.set_default_timeout(40000);g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)));g.expose_function('BACK',back)
        g.add_init_script(FAKE%(mode,json.dumps(TOOLS)));kept and g.add_init_script('window.KEPT='+json.dumps(kept));g.route('**/three.min.js',lambda r:r.fulfill(path='three.min.js',content_type='text/javascript'));g.goto(f'http://127.0.0.1:{sv.server_address[1]}/app/index.html');g.wait_for_function('window.ready',timeout=50000);return g
    prompts=lambda g:g.evaluate("LOG.filter(x=>x.t=='creative_generate_speech').map(x=>x.i.prompt)");status=lambda g:g.inner_text('#status')
    def ask(g,q='TEST question'):g.fill('#topic',q);g.click('#quick')
    def quiet(g):g.wait_for_function("document.getElementById('micT').textContent=='Talk'||document.getElementById('mic').hidden");g.wait_for_function("!/Finding/.test(document.getElementById('status').textContent)")

    g=page('good');ok('one button, says Talk',g.is_visible('#mic') and not g.is_visible('#quick') and g.inner_text('#mic')=='Talk');g.fill('#topic','hello there');ok('turns into Ask when he is typed to',not g.is_visible('#mic') and g.is_visible('#quick') and g.inner_text('#quick')=='Ask');g.fill('#topic','')
    ok('and back again',g.is_visible('#mic') and not g.is_visible('#quick'));ok('the page is called Chat',g.inner_text('#n-talk')=='Chat')
    g.click('#voice');g.wait_for_function('PLAYED.length==1');g.wait_for_timeout(3500)
    g.evaluate("window.REPLY='TEST answer comes first. It closed at $734.44, up 0.3% on the day, and that is only a count of what happened. Revenue was $2.31B, a change of -4.5%. From $1,250 to $5.01, or $90.00 (-$3). S&P 500 on 2026-12-23. That is all there is to say about it today, and it is a test.'");g.evaluate('window.PACE_=250;PLAYED.length=0;LOG.length=0');ask(g)
    g.wait_for_function('PLAYED.some(x=>x.secs>1.5)');a=g.evaluate("({w:WRITING,done:window.WRITTEN>WRITING?WRITTEN:0,s:PLAYED[0].at})");ok('starts talking while he is still writing',not a['done'],a);ok('soon after his first words',a['s']-a['w']<7500,f"{(a['s']-a['w'])/1000:.1f}s after he began to write")
    g.wait_for_function('window.WRITTEN>WRITING');g.wait_for_function("VOICE['voice/times']?.rows.length==2",timeout=60000);P=prompts(g);said=' '.join(P)
    ok('money and percent written out','closed at 734 dollars and 44 cents, up 0.3 percent on the day' in said and 'Revenue was 2.31 billion dollars, a change of minus 4.5 percent.' in said and 'From 1250 dollars to 5 dollars and 1 cent, or 90 dollars (minus 3 dollars). S and P 500 on 2026-12-23.' in said,P)
    L=g.evaluate('PLAYED');gaps=[round(y['at']-x['at']-x['secs']*1000) for x,y in zip(L,L[1:])];ok('pieces follow on without a hole',len(L)>=3 and all(-650<=x<=250 for x in gaps),gaps);ok('clean sound',all(x['nan']==0 and .5<x['peak']<=.95 for x in L));ok('no other voice over him',g.evaluate('SAID.length')==0)
    c=g.evaluate("LOG.map(x=>[x.t,x.s,x.i.voice_id])");ok('his own ElevenLabs, as Cillian',all(x[1]=='Elevenlabs MCP' for x in c) and c[0][2]=='B5jEZPqk2OJ2vkPw3wBM');ok('no waiting to check',sum(x[0]==TOOLS[1] for x in c)==0)
    ok('times kept, no words kept',set(g.evaluate("Object.keys(VOICE['voice/times'].rows.at(-1))"))=={'at','words','sound'},g.evaluate("VOICE['voice/times'].rows.at(-1)"))
    g.wait_for_function("Object.keys(VOICE).filter(k=>k!='voice/times').length>=1");kept={k:v for k,v in g.evaluate('VOICE').items() if k.startswith('voice/')};n=len(prompts(g));g.click('#voice');g.click('#voice');g.wait_for_timeout(1500);ok('a repeat is free',len([x for x in prompts(g)[n:] if 'TEST' in x])==0 and g.evaluate('PLAYED.length')>len(L))
    g.click('#voice');ok('voice off stops him',g.evaluate('PLAYED.at(-1).stopped')==1);g.click('#voice');g.wait_for_timeout(300);g.click('#kill');ok('Shut down silences him',g.evaluate('PLAYED.at(-1).stopped')==1);g.wait_for_timeout(800);n=g.evaluate('LOG.length');g.click('#voice');g.click('#voice');g.wait_for_timeout(900);ok('shut down asks ElevenLabs for nothing',g.evaluate('LOG.length')==n);ok('no page errors',not g.errs,g.errs)

    hold=dict(kept);any_=next(v for k,v in kept.items() if k!='voice/times');hold['voice/one-moment']={**any_,'t':'One moment.'};g=page('good',(390,844),hold);g.wait_for_timeout(700)
    ok('fits a phone',g.evaluate("document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('#f button')].filter(e=>!e.hidden).every(e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth})"));g.screenshot(path='b-talk.png')
    g.click('#mic');ok('one press: he listens',g.inner_text('#mic')=='Stop' and 'Listening' in status(g));g.screenshot(path='b-listen.png');g.evaluate("HEAR('how is',1)");ok('hearing words does not change the button',g.is_visible('#mic') and not g.is_visible('#quick'))
    g.evaluate("window.THINK=4000;window.T0=performance.now();HEAR('how is it going')");g.wait_for_function('PLAYED.length==1');d=g.evaluate('PLAYED[0].at-T0');ok('answers at once',d<900,f'{d/1000:.1f}s after you stop speaking');ok('can be interrupted',g.inner_text('#mic')=='Interrupt');g.screenshot(path='b-speak.png')
    ok('still fits',g.evaluate("[...document.querySelectorAll('#f button')].filter(e=>!e.hidden).every(e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.height<60})"));k=g.evaluate('EARS');g.click('#mic');g.wait_for_function('k=>EARS>k',arg=k);ok('interrupting stops the answer and listens',g.evaluate('PLAYED[0].stopped')==1 and g.inner_text('#mic')=='Stop')
    g.evaluate("window.THINK=500;HEAR('and now')");k=g.evaluate('EARS');g.wait_for_function('k=>EARS>k',arg=k,timeout=60000);ok('listens again when he has finished',g.evaluate('SAID.length')==0 and g.inner_text('#mic')=='Stop');g.click('#mic');ok('Stop ends it',g.inner_text('#mic')=='Talk' and g.get_attribute('#mic','aria-pressed')=='false')
    g.evaluate("LOG.length=0;window.PACE_=5;window.REPLY='TEST. '+'This is one long sentence for the test, number after number. '.repeat(30)");ask(g);g.wait_for_function("LOG.some(x=>/rest is on the screen/.test(x.i.prompt))");t=' '.join(x for x in prompts(g) if x not in('Let me look.','Give me a moment.','I am looking at it now.'));ok('long answers are kept short',len(t)<=720 and t.endswith('The rest is on the screen.'),len(t));g.click('#voice');ok('no page errors, phone',not g.errs,g.errs)

    for mode,why_,most in(('refused','was not allowed',0),('absent','is not connected',0),('broke','no credits left',1),('busy','is busy',1),('flaky','did not arrive',2),('cut','did not arrive',2)):
        g=page(mode);g.evaluate("window.REPLY='TEST one is a sentence. TEST two is another.';window.THINK=200");g.click('#voice');g.wait_for_function('SAID.length>0');s=status(g)
        for i in range(2):n=g.evaluate('SAID.length');ask(g);g.wait_for_function('n=>SAID.length>n',arg=n)
        t=' '.join(x['t'] for x in g.evaluate('SAID'));m=g.evaluate("LOG.filter(x=>x.t=='creative_generate_speech').length");ok(mode+': other voice, says why',why_ in s and t.count('TEST two')==2 and t.count('TEST one')==2,s);ok(mode+': stops asking',m<=most*2,m);ok(mode+': no page errors',not g.errs,g.errs)
    full={'voice/k%d'%i:{**any_,'t':x} for i,x in enumerate(('I am listening.','One moment.','Let me look.','Give me a moment.','I am looking at it now.'))}
    g=page('later',kept=full);g.wait_for_timeout(700);g.evaluate("window.REPLY='TEST one is a sentence. TEST two is a rather longer sentence that has to be a piece of its own because of its size. TEST three.'");g.evaluate("window.THINK=200");g.fill('#topic','');g.click('#voice');g.wait_for_function('PLAYED.length==1');g.wait_for_timeout(2500);g.evaluate("PLAYED.length=0;LOG.length=0");ask(g);g.wait_for_function('SAID.length>0');t=' '.join(x['t'] for x in g.evaluate('SAID'));x=g.evaluate('({p:PLAYED.map(x=>x.at+x.secs*1000),s:SAID[0].at})')
    ok('busy half way: the other voice says only the rest','TEST three' in t and 'TEST one' not in t and len(x['p'])==2 and x['s']>x['p'][-1]-700,(t,x))
    g=page('early');g.click('#voice');g.wait_for_function('PLAYED.length==1');ok('not ready yet: checks, then fetches',[y['t'] for y in g.evaluate('LOG')]==[TOOLS[0],TOOLS[2],TOOLS[1],TOOLS[2]] and g.evaluate('SAID.length')==0)
    g=page('slow',kept=kept);g.wait_for_timeout(700);g.evaluate("window.THINK=200;window.REPLY='TEST one is a sentence. TEST two is another.'");g.click('#voice');g.wait_for_timeout(300);ask(g);g.wait_for_function('SAID.length>0');x=g.evaluate("SAID[0].at-LOG[0].at");ok('never waits long for a slow one',x<10500 and 'slow right now' in status(g),f'{x/1000:.1f}s, '+status(g));T=g.evaluate("VOICE['voice/times'].rows.at(-1)");ok('notes that it was slow',T['lost']=='slow' and T['gave']>8000,T);ok('no page errors, slow',not g.errs,g.errs)
    g=page('slow');g.evaluate("window.THINK=200;window.REPLY='TEST one is a sentence.'");g.click('#voice');g.wait_for_function('SAID.length>0');x=g.evaluate('SAID[0].at-LOG[0].at');ok('nor the very first time',x<13500,f'{x/1000:.1f}s')
    b.close()
print('PASS' if not bad else 'FAILED: '+', '.join(bad));sys.exit(bool(bad))
