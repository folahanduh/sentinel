"""Live talk: the /live/ page against a stand-in for ElevenLabs' live service, and the link to it on the private page.  python3 t15.py [width] [part 1, 2 or 3; all if left out]   (needs ffmpeg)"""
import re,time,wave,struct,math,hashlib,urllib.parse
import standin
from standin import *
W=int(sys.argv.pop(1)) if len(sys.argv)>1 and sys.argv[1].isdigit() else 1280;PART=int(sys.argv.pop(1)) if len(sys.argv)>1 and sys.argv[1] in '123' else 0;SIZE=(W,800 if W>600 else 844);old=[]
AGENT='agent_TESTonly';WSS=f'wss://api.elevenlabs.io/v1/convai/conversation?agent_id={AGENT}&conversation_signature=TESTpass';ROOT=f'http://127.0.0.1:{sv.server_address[1]}/'
wav=f'{D}/mic.wav'
with wave.open(wav,'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(48000);f.writeframes(b''.join(struct.pack('<h',int(9000*math.sin(2*math.pi*440*i/48000))) for i in range(48000*2)))
def pcm(secs,hz=180,rate=24000):return base64.b64encode(b''.join(struct.pack('<h',int(12000*math.sin(2*math.pi*hz*i/rate))) for i in range(int(secs*rate)))).decode()
def pack(u=WSS,at=None,a=()):return base64.urlsafe_b64encode(json.dumps({'u':u,'at':at or int(time.time()*1000),'a':list(a)}).encode()).decode().rstrip('=')
class Line:
    """the stand-in service: remembers what it is sent, says what the test tells it to"""
    def __init__(s,refuse=None):s.got=[];s.mic=b'';s.url='';s.ws=None;s.closed=None;s.opens=0;s.refuse=refuse;s.id=0
    def route(s,ws):
        s.ws=ws;s.url=ws.url;s.opens+=1;s.closed=None;ws.on_message(s.hear);ws.on_close(lambda c,r:setattr(s,'closed',(c,r)))
    def hear(s,m):
        j=json.loads(m)
        if 'user_audio_chunk' in j:s.mic+=base64.b64decode(j['user_audio_chunk']);return
        s.got.append(j)
        if j['type']=='conversation_initiation_client_data':
            if s.refuse:return s.ws.close(code=s.refuse[0],reason=s.refuse[1])
            s.send('conversation_initiation_metadata',conversation_id='TESTconv',agent_output_audio_format='pcm_24000',user_input_audio_format='pcm_16000');s.say('I am listening.',.4)
    def send(s,t,**k):s.ws.send(json.dumps({'type':t,{'conversation_initiation_metadata':'conversation_initiation_metadata_event','user_transcript':'user_transcription_event','agent_response':'agent_response_event','audio':'audio_event','interruption':'interruption_event','ping':'ping_event','agent_response_correction':'agent_response_correction_event','client_tool_call':'client_tool_call'}[t]:k}))
    def audio(s,secs,id=None):
        s.id+=1;s.send('audio',audio_base_64=pcm(secs),event_id=s.id if id is None else id)
    def say(s,t,secs):s.send('agent_response',agent_response=t);s.audio(secs)
    def user(s,t):s.send('user_transcript',user_transcript=t)
    def of(s,t):return[x for x in s.got if x['type']==t]
EARS=r'''(()=>{window.LOUD=[];const c=AudioNode.prototype.connect;AudioNode.prototype.connect=function(d,...r){if(d instanceof AudioDestinationNode&&this instanceof AudioWorkletNode){const a=this.context.createAnalyser();a.fftSize=2048;c.call(this,a);LOUD.push(a)}return c.call(this,d,...r)};
window.level=()=>{const a=LOUD.at(-1);if(!a)return 0;const x=new Float32Array(2048);a.getFloatTimeDomainData(x);return Math.max(...x.map(Math.abs))};window.TRACKS=[];const g=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);navigator.mediaDevices.getUserMedia=async o=>{window.ASKED=o;if(window.NOMIC)throw new DOMException('TEST',NOMIC);const s=await g(o);TRACKS.push(...s.getTracks());return s};
class SR{start(){this.on=1;window.WEBEAR=(window.WEBEAR||0)+1;this.onstart?.()}stop(){this.onend?.()}abort(){}};window.SpeechRecognition=window.webkitSpeechRecognition=SR})()'''
def live(b,line,frag=None):
    while old:old.pop().close()
    x=b.new_context(viewport={'width':SIZE[0],'height':SIZE[1]},reduced_motion='reduce',permissions=['microphone']);old.append(x);g=x.new_page();g.set_default_timeout(20000);g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)))
    g.route('**/three.min.js',lambda r:r.fulfill(path='three.min.js',content_type='text/javascript'));g.route('**/fonts.g*/**',lambda r:r.abort());g.add_init_script(EARS)
    html=open('../live/index.html',encoding='utf-8').read();h=hashlib.sha256(AGENT.encode()).hexdigest();g.route(re.compile(r'/live/(#.*)?$'),lambda r:r.fulfill(body=re.sub(r"[0-9a-f]{64}",h,html),content_type='text/html'))
    g.route_web_socket(re.compile('.*'),line.route);g.goto(ROOT+'live/'+('#'+frag if frag else ''));g.wait_for_function("window.ready&&document.querySelector('#body2 h2,#body2 .msg')");return g
b_=lambda g:g.locator('#mic:visible,#quick:visible').first.inner_text().split('\n')[0].strip();st=lambda g:g.inner_text('#status');said=lambda g:g.evaluate("[...document.querySelectorAll('.msg .said')].map(e=>(e.classList.contains('me')?'> ':'')+e.textContent)")
def till(g,js,ms=6000):
    try:g.wait_for_function(js,timeout=ms);return True
    except Exception:return False
quiet=lambda g,ms=6000:till(g,'level()<.01',ms);loud=lambda g,ms=4000:till(g,'level()>.05',ms)
def talkto(b,frag=None):
    l=Line();g=live(b,l,frag or pack());g.click('#mic');loud(g);till(g,"/^Listening/.test(document.getElementById('status').textContent)");return g,l
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-audio-capture='+wav,'--autoplay-policy=user-gesture-required'])
    if PART in(0,1):   # a conversation
        l=Line();g=live(b,l,pack());ok('opens on Chat and says what to do',b_(g)=='Talk' and 'Live talk' in g.inner_text('#body2') and g.inner_text('#body2').count('minute')>0,g.inner_text('#body2')[:90]);ok('the pass is gone from the address',g.url==ROOT+'live/',g.url);ok('nothing opens before a press',l.opens==0 and g.evaluate('TRACKS.length')==0)
        t=time.time();g.click('#mic');ok('one press and he is heard',loud(g),f'{time.time()-t:.2f}s');ok('the right line, asked the right way',l.url.startswith(WSS) and l.got[0]=={'type':'conversation_initiation_client_data'},l.got[:1]);ok('echo is taken out of the microphone',g.evaluate('ASKED.audio.echoCancellation&&ASKED.audio.noiseSuppression'))
        ok('then he listens',till(g,"/^Listening/.test(document.getElementById('status').textContent)") and b_(g)=='Stop',(st(g),b_(g)));ok('only what a call needs is on show',g.evaluate("['deep','clip','decide'].every(k=>document.getElementById(k).offsetWidth==0)"));ok('the clock runs',till(g,"/0:0[1-9]/.test(document.getElementById('mic').textContent)"),g.inner_text('#mic'));ok('his greeting is not clutter in the chat',said(g)==[] or not any('listening' in x for x in said(g)),said(g))
        g.wait_for_timeout(1200);n=len(l.mic)//2;x=struct.unpack(f'<{n}h',l.mic[:n*2])[-16000:];cr=sum(1 for i in range(1,len(x)) if x[i-1]<0<=x[i])/(len(x)/16000);pk=max(map(abs,x));ok('your voice goes up at 16,000 samples a second, clean',430<cr<450 and pk>1000,(round(cr),pk))
        for i in range(3):
            l.user(f'TEST question {i}?');l.say(f'TEST answer {i}.',.8);a=loud(g);c=(b_(g),st(g));d=till(g,"/^Listening/.test(document.getElementById('status').textContent)")
            if i==0:ok('while he speaks: Interrupt, and how to cut in',c[0]=='Interrupt' and 'Talk over him' in c[1],c)
        ok('three questions, one press, one line',said(g)==[y for i in range(3) for y in(f'> TEST question {i}?',f'TEST answer {i}.')] and l.opens==1 and a and d,said(g))
        l.user('How is Palantir doing?');l.send('client_tool_call',tool_name='look_up',tool_call_id='TESTcall',parameters={'question':'How is Palantir doing?'});till(g,"/Looking/.test(document.getElementById('status').textContent)",800);g.wait_for_timeout(500);r=l.of('client_tool_result')
        ok('look_up answers from his stored data',len(r)==1 and r[0]['tool_call_id']=='TESTcall' and '$207.83' in r[0]['result'] and not r[0]['is_error'],r);l.say('Palantir last closed at $207.83.',.4);g.wait_for_timeout(300);ok('a stored figure is marked as found','appears in the data' in g.inner_text('#body2 .msg:last-child'))
        l.user('And next year?');l.say('It will be $999.50.',.4);g.wait_for_timeout(300);ok('a figure he has no source for is marked','Not found' in g.inner_text('#body2 .msg:last-child'),g.inner_text('#body2 .msg:last-child'))
        l.send('client_tool_call',tool_name='buy_now',tool_call_id='TESTbad',parameters={});g.wait_for_timeout(200);ok('any other tool is turned down',l.of('client_tool_result')[-1]['is_error']);l.send('ping',event_id=77);g.wait_for_timeout(150);ok('ping is answered',{'type':'pong','event_id':77} in l.got)
        quiet(g);l.user('TEST tell me a lot');l.say('TEST long answer that goes on.',6);loud(g);g.wait_for_timeout(300);t=time.time();l.send('interruption',event_id=l.id+1);ok('talk over him and he stops',quiet(g,1500),f'{time.time()-t:.2f}s');l.audio(2,l.id-1);g.wait_for_timeout(400);ok('what was left of that answer is not played',g.evaluate('level()')<.01)
        l.id+=3;l.send('agent_response_correction',original_agent_response='TEST long answer that goes on.',corrected_agent_response='TEST long answer');g.wait_for_timeout(150);ok('the chat keeps only what he said',said(g)[-1]=='TEST long answer',said(g)[-1]);l.user('TEST next');l.say('TEST next answer.',.8);ok('and he goes on',loud(g))
        quiet(g);l.user('TEST again');l.say('TEST another long one.',6);loud(g);g.click('#mic');ok('Interrupt stops him, not the call',quiet(g,1500) and l.closed is None and b_(g)=='Stop',(l.closed,b_(g)));l.audio(2);g.wait_for_timeout(400);ok('and he stays quiet until you speak',g.evaluate('level()')<.01);l.user('TEST go on');l.say('TEST going on.',.8);ok('then answers',loud(g))
        quiet(g);l.user('TEST tail');l.say('TEST tail.',4);loud(g);g.wait_for_timeout(1200);l.audio(.7);l.user('TEST new question');g.wait_for_timeout(1300);ok('a new question ends the old answer, not the new one',quiet(g,1500))
        g.fill('#topic','TEST typed?');g.press('#topic','Enter');g.wait_for_timeout(200);ok('typing works in the same conversation',l.of('user_message')==[{'type':'user_message','text':'TEST typed?'}] and said(g)[-1]=='> TEST typed?' and g.input_value('#topic')=='',(l.of('user_message'),said(g)[-1]))
        if W<600 or 1:ok('nothing spills off the screen',g.evaluate('document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll("#f button")].every(e=>e.hidden||e.getBoundingClientRect().right<=innerWidth)'))
        quiet(g);g.click('#mic');g.wait_for_timeout(300);ok('Stop ends the call and lets go of the microphone',l.closed and l.closed[0]==1000 and g.evaluate("TRACKS.every(t=>t.readyState=='ended')") and b_(g)=='Talk' and ':' not in g.inner_text('#mic') and g.locator('#decide:visible').count()==1,(l.closed,b_(g)));g.click('#mic');ok('and Talk starts another',loud(g) and l.opens==2)
        g.keyboard.press('Escape');g.wait_for_timeout(300);ok('Escape ends it',l.closed and b_(g)=='Talk');g.click('#mic');loud(g);g.click('#kill');g.wait_for_timeout(300);ok('Shut down ends it',l.closed and g.evaluate("TRACKS.every(t=>t.readyState=='ended')") and 'Shut down' in st(g),st(g));n=l.opens;b_(g)=='Talk' and g.click('#mic');g.wait_for_timeout(400);ok('and he will not start while shut down',l.opens==n);ok('no errors',not g.errs,g.errs)
    if PART in(0,2):   # refusals and passes
        g,l=talkto(b);l.ws.close(code=1000,reason='');g.wait_for_timeout(300);ok('the service hangs up: he says so',b_(g)=='Talk' and 'Tap Talk' in st(g),st(g));ok('no page error there',not g.errs,g.errs)
        for code,why,want in((1008,'This request exceeds your quota limit.','minutes'),(3000,'Could not authorize: invalid signature','pass'),(1008,'Voice TEST is not available on the free plan','Voice TEST is not available')):
            l=Line((code,why));g=live(b,l,pack());g.click('#mic');till(g,f"/{want}/.test(document.getElementById('status').textContent)",4000);ok(f'refused ({want}): says why',want in st(g) and b_(g)=='Talk',st(g));g.click('#mic');g.wait_for_timeout(300);ok('and Talk goes on with the other voice',g.evaluate('window.WEBEAR')==1 and l.opens==1,(g.evaluate('window.WEBEAR'),l.opens))
        l=Line();g=live(b,l,pack());g.evaluate("window.NOMIC='NotAllowedError'");g.click('#mic');g.wait_for_timeout(500);ok('microphone refused: says so, and no line is opened',l.opens==0 and 'blocked' in st(g) and b_(g)=='Talk',st(g));g.evaluate("window.NOMIC=''");g.click('#mic');ok('once allowed, it works',loud(g))
        for n_,f in(('no pass',None),('an old pass',pack(at=int(time.time()*1000)-16*60000)),('a pass to somewhere else',pack(WSS.replace('api.elevenlabs.io','elevenlabs.io.example.com'))),('a pass to another agent',pack(WSS.replace(AGENT,'agent_other'))),('a plain web address',pack('javascript:alert(1)')),('rubbish','%%%zz')):
            l=Line();g=live(b,l,f);w=g.inner_text('#body2');g.click('#mic') if b_(g)=='Talk' else 0;g.wait_for_timeout(300);ok(n_+': no line, and the way back',l.opens==0 and 'private' in w and g.locator('#body2 a[href^="https://claude.ai/artifact/"]').count()==1 and not g.errs,(l.opens,w[:80],g.errs))
        bar=lambda t,c:[t,c,c+1,c-1,c,5];l=Line();g=live(b,l,pack(a=[['PLTR','Palantir','stock','2027-01-15T06:00:00.000Z',[bar('2027-01-14',200.5),bar('2027-01-15',210.5)]],['TESTX','TEST Co','stock','2027-01-15T06:00:00.000Z',[bar('2027-01-14',10),bar('2027-01-15',11)]],['<b>','x','stock','x',[['x','x']]]]));g.click('#mic');loud(g)
        for q in('Palantir','TEST Co'):l.send('client_tool_call',tool_name='look_up',tool_call_id=q,parameters={'question':'price of '+q})
        g.wait_for_timeout(400);r=[x['result'] for x in l.of('client_tool_result')];ok('newer prices come with the pass','$210.50 on 15 January 2027' in r[0] and '$11.00' in r[1],r);ok('no errors with them',not g.errs,g.errs);g.reload();g.wait_for_function('window.ready');g.click('#mic');ok('a reload keeps the pass',loud(g) and l.opens==2)
    while old:old.pop().close()
    if PART in(0,3):   # the private page, and the ordinary public one
        fig=standin.page(b,'good',SIZE,{**lines(),'voice/live':{'agent':AGENT}});fig.wait_for_timeout(900);ok('private: opens on Chat',fig.get_attribute('#n-talk','aria-pressed')=='true');ok('private: Chat offers it',till(fig,"document.querySelector('#lt button')") and fig.locator('#lt:visible').count()==1,fig.inner_text('#lt') if fig.locator('#lt').count() else '');n=fig.evaluate("LOG.filter(x=>/signed/.test(x.t)).length");ok('private: no pass until you ask',n==0)
        fig.click('#lt button');till(fig,"document.querySelector('#lt a')",5000);c=fig.evaluate("LOG.filter(x=>/signed/.test(x.t))");h=fig.get_attribute('#lt a','href');j=json.loads(base64.urlsafe_b64decode(h.split('#')[1]+'==='));ok('private: one pass, for his own agent',len(c)==1 and c[0]['i']=={'agent_id':AGENT},c);ok('private: a plain link that opens outside',h.startswith('https://folahanduh.github.io/sentinel/live/#') and fig.get_attribute('#lt a','target')=='_blank' and j['u'].startswith('wss://') and set(j)=={'u','at','a'},(h[:60],list(j)));ok('private: only prices travel with it',all(len(a)==5 and len(a[4])<=2 for a in j['a']) and len(h)<4000,len(h))
        fig.evaluate("document.querySelector('#lt a').addEventListener('click',e=>e.preventDefault())");fig.click('#mic');fig.wait_for_timeout(500);fig.click('#lt a');fig.wait_for_timeout(200);ok('private: opening it closes the microphone here',fig.inner_text('#mic').strip()=='Talk',fig.inner_text('#mic'));fig.click('#kill');fig.wait_for_timeout(200);ok('private: hidden while shut down',fig.locator('#lt:visible').count()==0);ok('private: no errors',not fig.errs,fig.errs)
        fig.context.close();fig=standin.page(b,'refused',SIZE,{'voice/live':{'agent':AGENT}});fig.wait_for_timeout(900);fig.get_attribute('#n-talk','aria-pressed')=='true' or fig.click('#n-talk');fig.click('#lt button');fig.wait_for_timeout(600);ok('private: a refusal is explained',fig.locator('#lt a').count()==0 and 'not allowed' in fig.inner_text('#lt'),fig.inner_text('#lt'));fig.context.close();fig=standin.page(b,'good',SIZE,lines());fig.wait_for_timeout(900);fig.get_attribute('#n-talk','aria-pressed')=='true' or fig.click('#n-talk');ok('private: without an agent it is not offered',fig.locator('#lt:visible').count()==0)
        g=b.new_context(viewport={'width':SIZE[0],'height':SIZE[1]},reduced_motion='reduce').new_page();g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)));g.route('**/three.min.js',lambda r:r.fulfill(path='three.min.js',content_type='text/javascript'));g.route('**/fonts.g*/**',lambda r:r.abort());g.goto(ROOT);g.wait_for_function('window.ready');g.wait_for_selector('.br');ok('the ordinary public page has no live talk','he asked:' in g.inner_text('#body2') and not g.is_visible('#n-desk') and g.locator('#lt:visible').count()==0 and not g.errs,g.errs)
done()
