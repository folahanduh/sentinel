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
    for n,w,h in(('m',390,844),):
        g=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce').new_page();g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:print(m.text[:600]) if m.type in('error','warning') and 'GPU stall' not in m.text and 'ERR_' not in m.text else 0)
        g.add_init_script(MOCK);g.route('**/three.min.js',lambda r:r.fulfill(path='three.min.js',content_type='text/javascript'));g.route('**/fonts.googleapis.com/**',lambda r:r.abort())
        g.goto('http://127.0.0.1:8125/index.html',wait_until='domcontentloaded');g.wait_for_function('window.ready',timeout=60000);g.wait_for_timeout(900);g.screenshot(path=n+'0.png')
        g.evaluate('window.D=%d'%(700 if n=='d' else 120));g.fill('#topic','Should I pay for another prop firm challenge this month?');g.click('#decide')
        if n=='d':
            g.wait_for_function("(document.querySelector('.cnt b')||{}).textContent>20",timeout=60000);g.screenshot(path='run.png')
        g.wait_for_selector('.vd',timeout=90000);g.wait_for_function("!document.getElementById('decide').disabled",timeout=60000);g.wait_for_timeout(500);g.screenshot(path='mm.png');g.click('text=Show me',timeout=4000);g.wait_for_timeout(700);g.screenshot(path=n+'1.png')
        print(n,g.evaluate("[document.documentElement.scrollWidth,calls.length,calls.filter(c=>c[1]).length,Object.values(DB.memory).map(m=>m.t.slice(5,22))]"),g.inner_text('.cnt').replace('\n',' '))
        c0=g.evaluate('calls.length');g.click('text=Dig deeper');g.wait_for_timeout(1500);print('dig',g.evaluate('calls.length')-c0,g.inner_text('#guide').replace('\n',' ')[:90],'|',g.inner_text('.stale').replace('\n',' '))
        g.click('text=Weigh it again');g.wait_for_timeout(1500);print('stale left',g.locator('.stale').count())
        g.click('#n-data');g.wait_for_timeout(600);g.screenshot(path=n+'2.png');g.fill('#find','site5');print('filter',g.evaluate("[...document.querySelectorAll('.f')].filter(x=>x.offsetParent).length"))
        g.click('#n-mem');g.wait_for_timeout(400);g.screenshot(path=n+'3.png');k=g.locator('.m1').count();g.locator('.m1 button').first.click();g.wait_for_timeout(300);print('forget',k,g.locator('.m1').count())
        g.fill('#topic','what about prop firm fees');g.click('#quick');g.wait_for_timeout(900);print('recalled in chat','You remember' in g.evaluate('calls[calls.length-1][0]'),g.inner_text('#body2')[-12:])
        if n=='d':
            g.evaluate('window.D=5000');g.fill('#topic','second');g.click('#decide');g.wait_for_timeout(2500);T=__import__('time').time();g.click('#kill');print('shut down took',round(__import__('time').time()-T,1));g.wait_for_timeout(900);print(g.inner_text('#kill'),'|',g.inner_text('#body2')[:80].replace('\n',' '))
