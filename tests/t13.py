"""Cillian's voice inside Claude: a stand-in connector that runs the page's own packing command here, on a TEST tone or a clip you give.
python3 t13.py [clip.mp3]   (needs ffmpeg)"""
import sys,threading,http.server,functools,os,json,subprocess,tempfile,time
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='..'));threading.Thread(target=sv.serve_forever,daemon=True).start()
D=tempfile.mkdtemp();CLIP=sys.argv[1] if len(sys.argv)>1 else D+'/tone.mp3'
if len(sys.argv)<2:subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','sine=frequency=110:duration=24','-ac','1','-ar','44100','-b:a','128k',CLIP],check=True)
SECS=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',CLIP],capture_output=True,text=True).stdout)
TOOLS=['creative_generate_speech','creative_get_flow_run_status','creative_execute_sandbox'];log=[];bad=[]
def ok(n,c,x=''):
    print('ok  ' if c else 'FAIL',n,x);c or bad.append(n)
def box(cmd):
    w=tempfile.mkdtemp(dir=D);os.mkdir(w+'/in');os.symlink(os.path.abspath(CLIP),w+'/in/a.mp3');r=subprocess.run(['bash','-c',cmd],cwd=w,capture_output=True)
    o,e=r.stdout.decode(),r.stderr.decode();return{'status':'done','exit_code':r.returncode,'stdout':o[-8000:],'stderr':e[-8000:]}   # the real one drops the start of anything longer
FAKE=r'''(()=>{window.SAID=[];window.PLAYED=[];window.MODE=window.MODE||'%s';let reg=null;
const sample=async p=>({text:window.REPLY||'TEST reply. It is spoken by the stand-in.'});sample.limits=async()=>({webSearch:true});
const mcp={listTools:async s=>{if(MODE=='absent')throw{code:'server_not_connected'};return{servers:[{server:s,tools:%s.map(name=>({name}))}]}},
 callTool:async(s,t,i)=>{if(MODE=='refused')throw{code:'consent_required'};const r=JSON.parse(await window.BACK(JSON.stringify({s,t,i,m:MODE})));if(r.throw)throw r.throw;return{payload:r}}};
window.claude={use:async n=>({sample,mcp})[n]||null};
class U{constructor(t){this.text=t}};window.SpeechSynthesisUtterance=U;Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[{name:'Daniel',lang:'en-GB'}],speak:u=>{SAID.push(u.text);u.onstart?.();setTimeout(()=>u.onend?.(),100)},cancel(){},speaking:false,pending:false}});
const st=AudioBufferSourceNode.prototype.start,sp=AudioBufferSourceNode.prototype.stop;AudioBufferSourceNode.prototype.start=function(){const d=this.buffer.getChannelData(0);let p=0,e=0,nan=0;for(const v of d){p=Math.max(p,Math.abs(v));e+=v*v;if(v!==v)nan++}PLAYED.push({secs:this.buffer.duration,peak:p,rms:Math.sqrt(e/d.length),nan,at:performance.now()});window.LAST=this;return st.call(this)};
AudioBufferSourceNode.prototype.stop=function(){PLAYED.at(-1).stopped=1;return sp.call(this)};
window.WAV=()=>{const d=LAST.buffer.getChannelData(0),i=new Int16Array(d.length);for(let k=0;k<d.length;k++)i[k]=d[k]*32767;let s='';const b=new Uint8Array(i.buffer);for(let k=0;k<b.length;k+=8192)s+=String.fromCharCode(...b.subarray(k,k+8192));return btoa(s)}})()'''
def back(j):
    q=json.loads(j);t,i,m=q['t'],q['i'],q['m'];log.append((t,i,q['s']))
    if t==TOOLS[0]:
        time.sleep(.3)
        if m=='broke':return json.dumps({'throw':{'code':'tool_error','message':'You have insufficient credits for this generation'}})
        if m=='busy':return json.dumps({'error':'Free generations are busy right now: this take did not start. Nothing was charged.'})
        if m=='flaky':return json.dumps({'throw':{'code':'upstream_error','message':'try later'}})
        return json.dumps({'flow_id':'TESTflow','session_ids':['TESTrun'],'poll_after_seconds':1})
    if t==TOOLS[1]:return json.dumps({'all_completed':m!='slow','has_failures':False,'generations':[{'id':'TESTgen','duration_secs':SECS}]})
    r=box(i['command'])
    if m=='cut':r['stdout']=r['stdout'][:-40]
    return json.dumps(r)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
    def page(mode):
        log.clear();g=b.new_context(viewport={'width':1280,'height':800},reduced_motion='reduce').new_page();g.set_default_timeout(30000);g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)));g.expose_function('BACK',back)
        g.add_init_script(FAKE%(mode,json.dumps(TOOLS)));g.route('**/three.min.js',lambda r:r.fulfill(path='three.min.js',content_type='text/javascript'));g.goto(f'http://127.0.0.1:{sv.server_address[1]}/app/index.html');g.wait_for_function('window.ready',timeout=50000);return g
    count=lambda t:sum(x[0]==t for x in log);status=lambda g:g.inner_text('#status')
    g=page('good');g.click('#voice');g.wait_for_function("/Finding his voice/.test(document.getElementById('status').textContent)");t0=time.time();g.wait_for_function('PLAYED.length==1');a=g.evaluate('PLAYED[0]')
    ok('he speaks as Cillian',log[0][1]['voice_id']=='B5jEZPqk2OJ2vkPw3wBM' and log[0][1]['generations_count']==1 and log[0][2]=='Elevenlabs MCP',log[0][1]);ok('whole clip, slower',abs(a['secs']-SECS/.9-.6)<.25,(round(a['secs'],2),round(SECS/.9+.6,2)));ok('clean sound',a['nan']==0 and .6<a['peak']<=.95 and a['rms']>.03,a)
    ok('no other voice over him',g.evaluate('SAID.length')==0);ok('fetched in parts',count(TOOLS[2])>1 and all(x[1].get('flow_id')=='TESTflow' for x in log[1:]),count(TOOLS[2]));print('     ready after',round(time.time()-t0,1),'s with the stand-in')
    ok('status line clears',status(g)!='Finding his voice.',status(g))
    if len(sys.argv)>2:open(sys.argv[2],'wb').write(__import__('base64').b64decode(g.evaluate('WAV()')))
    g.click('#voice');ok('voice off stops him',g.evaluate('PLAYED[0].stopped')==1);g.click('#voice');g.wait_for_function('PLAYED.length==2');ok('a repeat is free',count(TOOLS[0])==1)
    ask=lambda r,n:(g.evaluate('r=>window.REPLY=r',r),g.fill('#topic','TEST question'),g.click('#quick'),g.wait_for_function('n=>PLAYED.length==n',arg=n),[x for x in log if x[0]==TOOLS[0]][-1][1])[-1]
    said=ask('TEST. It closed at $734.44, up 0.3% on the day. Revenue was $2.31B, a change of -4.5%. From $1,250 to $5.01, or $90.00 (-$3). S&P 500 on 2026-12-23.',3)['prompt']
    ok('money and percent written out',said=='TEST. It closed at 734 dollars and 44 cents, up 0.3 percent on the day. Revenue was 2.31 billion dollars, a change of minus 4.5 percent. From 1250 dollars to 5 dollars and 1 cent, or 90 dollars (minus 3 dollars). S and P 500 on 2026-12-23.',said)
    t=ask('TEST. '+'This is one long sentence for the test, number after number. '*30,4)
    ok('long answers are kept short',len(t['prompt'])<=700 and t['prompt'].endswith('The rest is on the screen.') and t['flow_id']=='TESTflow',len(t['prompt']))
    g.click('#kill');ok('Shut down silences him',g.evaluate('PLAYED[3].stopped')==1);n=len(log);g.click('#voice');g.click('#voice');g.wait_for_timeout(600);ok('shut down asks ElevenLabs for nothing',len(log)==n);ok('no page errors',not g.errs,g.errs)
    for mode,why,sticks in(('refused','was not allowed',1),('absent','is not connected',1),('broke','no credits left',1),('busy','is busy',2),('flaky','did not arrive',0),('cut','did not arrive',0)):
        g=page(mode);g.click('#voice');g.wait_for_function('SAID.length>0');s=status(g);made=count(TOOLS[0]);g.click('#voice');g.click('#voice');g.wait_for_function('SAID.length>1');m2=count(TOOLS[0]);g.click('#voice');g.click('#voice');g.wait_for_function('SAID.length>2');m3=count(TOOLS[0])
        ok(mode+': other voice, and says why',why in s and g.evaluate('PLAYED.length')==0,s);ok(mode+': stops asking',{0:(1,2,2),1:(made,made,made),2:(1,2,3)}[sticks]==(made,m2,m3),(made,m2,m3));ok(mode+': no page errors',not g.errs,g.errs)
    g=page('slow');g.click('#voice');g.wait_for_function("/Finding/.test(document.getElementById('status').textContent)");g.wait_for_timeout(1900);g.click('#voice');n=count(TOOLS[1]);g.wait_for_timeout(2500);ok('turning him off while he waits ends it',count(TOOLS[1])<=n+1 and count(TOOLS[2])==0 and g.evaluate('SAID.length+PLAYED.length')==0 and 'Finding' not in status(g),(n,count(TOOLS[1])))
    b.close()
print('PASS' if not bad else 'FAILED: '+', '.join(bad));sys.exit(bool(bad))
