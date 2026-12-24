import threading,http.server,functools
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8125),functools.partial(Q,directory='../app'));threading.Thread(target=sv.serve_forever,daemon=True).start()
MOCK='''(()=>{const DB={calls:{},memory:{}},cb={};const snap=c=>({docs:Object.entries(DB[c]).map(([id,v])=>({id,data:()=>v}))});DB.memory.old1={t:'TEST memory: prop firm challenge fees were 5 percent of the account last year',at:'2026-11-02T10:00:00Z',u:'https://old.example/x',ut:'Old'};DB.memory.old2={t:'TEST memory about gardening tomatoes',at:'2026-10-02T10:00:00Z'};window.DB=DB;window.calls=[];let th=0;
const sample=async(p,o)=>{const t=typeof p=='string'?p:'chat';calls.push([typeof p=='string'?p:p[0].content,!!o.webSearch]);await new Promise((r,j)=>{const x=setTimeout(r,window.D||120);o.signal?.addEventListener('abort',()=>{clearTimeout(x);j({code:'aborted'})})});const J=(x,s)=>({text:'ok '+JSON.stringify(x),sources:s||[]});
 if(t=='chat')return{text:'Test reply.'};if(t.startsWith('Plan'))return J({threads:Array.from({length:8},(_,i)=>({n:'TEST search '+(i+1),s:'x'}))});
 if(t.startsWith('You are a researcher')){const n=++th;if(n==3)throw{code:'unknown'};return J({facts:Array.from({length:7},(_,i)=>({t:'TEST fact '+n+'.'+(i+1)+' with a <b>specific</b> figure and enough words to wrap across the panel nicely',v:i%2?(n*7+i)+'%':'',d:'Dec 2026',c:92-i*9,src:i<5?'https://site'+n+'.example/p'+i:'https://made-up.example/z'}))},Array.from({length:6},(_,i)=>({url:'https://www.site'+n+'.example/p'+i+'/',title:'TEST page '+n+'.'+i})))}
 if(t.startsWith('You give'))return J({answer:'TEST DATA. Probably not worth it this month; the evidence is thin and costs are certain.',claim:'TEST: the challenge fee is recovered by the end of March',p:31,by:'2026-12-24',used:['F1','F9','C1','R1','Z9'],flip:['a logged edge over 100 trades','lower fees'],ready:true,why:''});
 if(t.startsWith('Choose'))return J({items:[{t:'TEST learned fact',ref:'F1'},{t:'TEST unsourced must be dropped',ref:'F6'},{t:'TEST something they said',ref:''}]});
 const k=(t.match(/Your line is (\\w+)/)||[])[1];return J({sum:'TEST summary of the '+k+' line',points:[0,1,2,3].map(i=>({t:'TEST '+k+' point '+(i+1)+' resting on F1 and F2 with enough words to judge the wrapping',c:85-i*15}))})};
sample.limits=async()=>({webSearch:true});const db={collection:c=>({onSnapshot:f=>{cb[c]=f;setTimeout(()=>f(snap(c)),50)}}),doc:p=>{const[c,id]=p.split('/');return{set:async v=>{DB[c][id]=v;cb[c](snap(c))},update:async v=>{Object.assign(DB[c][id],v);cb[c](snap(c))},delete:async()=>{delete DB[c][id];cb[c](snap(c))}}}};
window.claude={use:async n=>n=='sample'?sample:n=='db'?db:null}})()'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
    for n,w,h in(('d',1440,900),('p',820,860),('m',390,844)):
        g=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce').new_page();g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:print(m.text[:600]) if m.type in('error','warning') and 'GPU stall' not in m.text and 'ERR_' not in m.text else 0)
        g.add_init_script(MOCK);g.route('**/three.min.js',lambda r:r.fulfill(path='three.min.js',content_type='text/javascript'));g.route('**/fonts.googleapis.com/**',lambda r:r.abort())
        g.goto('http://127.0.0.1:8125/index.html',wait_until='domcontentloaded');g.wait_for_function('window.ready',timeout=60000);g.wait_for_timeout(900);g.screenshot(path=n+'0.png')
        t=__import__('time')
        g.evaluate('window.D=5000');g.fill('#topic','second');g.click('#decide');g.wait_for_timeout(2500)
        g.evaluate("window.L=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>L.push(e.duration|0))).observe({type:'longtask'})")
        a=t.time();g.evaluate("document.getElementById('kill').click()");print('click',round(t.time()-a,2));a=t.time();g.wait_for_timeout(300);print(g.evaluate('[L,calls.length]'),g.inner_text('#kill'),g.inner_text('#body2')[:60],round(t.time()-a,2))
        g.screenshot(path='k.png');break
