"""Voice test on the public page (no Claude): fake microphone and speaker, real stored data. python3 t12.py [desktop|phone]"""
import sys,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='..'));threading.Thread(target=sv.serve_forever,daemon=True).start()
FAKE=r'''(()=>{window.SAID=[];window.EARS=0;const q=[];let on=null;
class U{constructor(t){this.text=t}};window.SpeechSynthesisUtterance=U;
const next=()=>{if(on||!q.length)return;on=q.shift();SAID.push({t:on.text,p:on.pitch,r:on.rate,v:on.voice?.name});on.onstart?.();const u=on;setTimeout(()=>{if(on!==u)return;on=null;u.onend?.();next()},window.SLOW||150)};
Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[{name:'Google UK English Female',lang:'en-GB'},{name:'Google UK English Male',lang:'en-GB'},{name:'Google Deutsch',lang:'de-DE'}],speak:u=>{q.push(u);next()},cancel:()=>{q.length=0;on=null},get speaking(){return!!on},get pending(){return q.length>0}}});
window.webkitSpeechRecognition=window.SpeechRecognition=class{start(){if(window.BLOCK){setTimeout(()=>{this.onerror({error:'not-allowed'});this.onend()},20);return}window.EAR=this;EARS++;this.on=1;setTimeout(()=>this.onstart?.(),5)}stop(){if(this.on){this.on=0;setTimeout(()=>this.onend?.(),5)}}abort(){this.stop()}};
window.HEAR=(t,f=true)=>{const r=[{transcript:t}];r.isFinal=f;EAR.onresult({results:[r]})}})()'''
size={'desktop':(1440,900),'phone':(390,844)}[sys.argv[1] if len(sys.argv)>1 else 'desktop'];bad=[]
def ok(n,c,x=''):
    print('ok  ' if c else 'FAIL',n,x);c or bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required'])
    g=b.new_context(viewport={'width':size[0],'height':size[1]},reduced_motion='reduce').new_page();g.set_default_timeout(15000);errs=[];g.on('pageerror',lambda e:errs.append(str(e)))
    g.add_init_script(FAKE);g.route('**/three.min.js',lambda r:r.fulfill(path='three.min.js',content_type='text/javascript'))
    g.goto(f'http://127.0.0.1:{sv.server_address[1]}/index.html');g.wait_for_function('window.ready',timeout=50000)
    last=lambda:g.evaluate("[...document.querySelectorAll('.msg .said:not(.me)')].at(-1)?.textContent||''");n=lambda:g.evaluate('EARS')
    def say(t):
        k=n();g.evaluate('t=>HEAR(t)',t);g.wait_for_function('k=>EARS>k',arg=k,timeout=20000);return last()
    ok('one Talk button and a speaker',g.inner_text('#mic')=='Talk' and g.is_visible('#voice') and not g.is_visible('#quick'))
    g.click('#mic');g.wait_for_function('EARS==1');g.wait_for_timeout(100);ok('listening',g.get_attribute('#mic','aria-pressed')=='true' and 'Listening' in g.inner_text('#status'));g.screenshot(path='v-listen.png')
    g.evaluate("HEAR('how is pal',false)");ok('live words shown',g.input_value('#topic')=='how is pal')
    a=say('how is Palantir looking');ok('price from store','207.83' in a and '23 December 2026' in a,a);s=g.evaluate('SAID')
    ok('spoken deep and slow',s and all(x['p']==.3 and x['r']==.84 for x in s) and s[0]['v']=='Google UK English Male',s[0]);ok('says all of it',' '.join(x['t'] for x in s)==a);ok('listens again by himself',g.get_attribute('#mic','aria-pressed')=='true')
    ok('no talk of ElevenLabs here','ElevenLabs' not in g.inner_text('body') and g.inner_text('#n-talk')=='Chat');g.screenshot(path='v-answer.png');ok('says it is stored data','From his stored data' in g.inner_text('#body2'))
    for q,w in(('what about the S and P','S&P 500 fund last closed at $734.44'),('and bitcoin','Bitcoin last closed'),("what was Palantir's revenue",'2.31B'),('what have you been learning','I asked myself'),('any news on Palantir','The latest I have on Palantir'),('who are you','Bitcoin, Palantir and the S&P 500 fund'),('will it rain in Lagos tomorrow','I do not guess')):a=say(q);ok(q,w in a and '?.' not in a,a[:230])
    ok('says billion, not B',any('2.31 billion' in x['t'] for x in g.evaluate('SAID')))
    g.evaluate('window.SLOW=9000');k=n();g.evaluate("HEAR('how is bitcoin')");g.wait_for_function('speechSynthesis.speaking');g.wait_for_timeout(150);g.click('#mic');g.wait_for_function('k=>EARS>k',arg=k);ok('tap interrupts him and listens',not g.evaluate('speechSynthesis.speaking'));g.evaluate('window.SLOW=150')
    g.evaluate("HEAR('stop listening')");g.wait_for_timeout(300);k=n();ok('"stop listening" ends it',g.get_attribute('#mic','aria-pressed')=='false' and k==n())
    k=n();g.click('#mic');g.wait_for_function('k=>EARS>k&&EAR.on',arg=k)
    for i in range(3):
        k=n();g.wait_for_timeout(100);g.evaluate('EAR.stop()')
        if i<2:g.wait_for_function('k=>EARS>k',arg=k)
    g.wait_for_function("document.getElementById('mic').getAttribute('aria-pressed')=='false'");ok('gives up after silence',g.get_attribute('#mic','aria-pressed')=='false' and 'stopped listening' in g.inner_text('#status'))
    g.evaluate('window.BLOCK=1');g.click('#mic');g.wait_for_function("/blocked/.test(document.getElementById('status').textContent)");ok('blocked mic explained','microphone is blocked' in g.inner_text('#status'),g.inner_text('#status')+' | '+g.get_attribute('#mic','aria-pressed'));g.evaluate('window.BLOCK=0')
    g.click('#mic');g.wait_for_timeout(150);g.evaluate("window.SLOW=9000;HEAR('how is bitcoin')");g.wait_for_function('speechSynthesis.speaking');g.click('#kill');g.wait_for_timeout(400);k=n();g.wait_for_timeout(500);ok('Shut down silences him',not g.evaluate('speechSynthesis.speaking') and g.get_attribute('#mic','aria-pressed')=='false' and n()==k);g.click('#kill')
    ok('nothing off screen',g.evaluate("document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('#f button:not([hidden])')].every(e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth})"))
    ok('no page errors',not errs,errs);b.close()
print('PASS' if not bad else 'FAILED: '+', '.join(bad));sys.exit(bool(bad))
