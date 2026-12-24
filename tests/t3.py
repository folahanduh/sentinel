import threading,http.server,functools
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8125),functools.partial(Q,directory='../app'));threading.Thread(target=sv.serve_forever,daemon=True).start()
MOCK='''(()=>{let D={},cb;const snap=()=>({docs:Object.entries(D).map(([id,v])=>({id,data:()=>v}))});window.calls=[];
const sample=async(p,o)=>{const t=typeof p=='string'?p:'chat';calls.push([t.slice(0,2000),!!o.webSearch]);await new Promise((r,j)=>{const x=setTimeout(r,window.D||250);o.signal?.addEventListener('abort',()=>{clearTimeout(x);j({code:'aborted'})})});
 if(t=='chat')return{text:'Test reply.'};if(t.includes('line is VERDICT'))return{text:'Here: {"answer":"TEST DATA. Probably not worth it this month; the evidence is thin and costs are certain.","claim":"TEST: the challenge fee is recovered by the end of March","p":31,"by":"2026-12-24","used":["F1","C1","R1","Z9"],"flip":["a logged edge over 100 trades","lower fees"],"ready":true,"why":""}'};
 const k=(t.match(/Your line is (\\w+)/)||[])[1];const pts=[0,1,2].map(i=>({t:`TEST ${k} point ${i+1}: <b>a</b> specific statement that runs to about this many words so the wrapping can be judged`,c:85-i*22,src:i==0?'https://www.example.com/a/':i==1?'https://fake.example/x':''}));return{text:JSON.stringify({sum:'TEST summary of the '+k+' line',points:pts}),sources:o.webSearch?[{url:'https://example.com/a',title:'Example source title'}]:[]}};
sample.limits=async()=>({webSearch:true});const db={collection:()=>({onSnapshot:(f)=>{cb=f;setTimeout(()=>f(snap()),50)}}),doc:p=>{const id=p.split('/')[1];return{set:async v=>{D[id]=v;cb(snap())},update:async v=>{D[id]={...D[id],...v};cb(snap())}}}};
window.claude={use:async n=>n=='sample'?sample:n=='db'?db:null}})()'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
    for n,w,h in(('d',1440,900),('p',780,860),('m',390,844)):
        g=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce').new_page();g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:print(m.text[:500]) if m.type in('error','warning') and 'GPU stall' not in m.text and 'ERR_' not in m.text else 0)
        g.add_init_script(MOCK);g.route('**/three.min.js',lambda r:r.fulfill(path='three.min.js',content_type='text/javascript'));g.route('**/fonts.googleapis.com/**',lambda r:r.abort())
        g.goto('http://127.0.0.1:8125/index.html',wait_until='domcontentloaded');g.wait_for_function('window.ready',timeout=60000);g.wait_for_timeout(1200);g.screenshot(path=n+'0.png')
        g.fill('#topic','Should I pay for another prop firm challenge this month?');g.click('#decide');g.wait_for_function("document.getElementById('vd').hidden===false",timeout=60000);g.click('.pt >> nth=0');g.wait_for_timeout(1200);g.screenshot(path=n+'1.png')
        print(n,g.evaluate("[document.documentElement.scrollWidth,calls.length,calls.filter(c=>c[1]).length,document.querySelectorAll('.src:not(.no)').length,document.querySelectorAll('.src.no').length,document.querySelectorAll('#ln b b').length]"),g.inner_text('#vc')[-40:])
        g.click('#logit');g.wait_for_timeout(500);g.click('#close');g.locator('#calls .m button').first.scroll_into_view_if_needed();g.locator('#calls .m button').first.click();g.wait_for_timeout(500);print(g.inner_text('#rs').replace('\n',' '),'|',g.inner_text('#rn'))
        if n=='d':
            g.evaluate('window.D=4000');g.fill('#topic','second');g.click('#decide');g.wait_for_timeout(1500);g.click('#kill');g.wait_for_timeout(1500);print(g.inner_text('#state'),g.evaluate('calls.length'),g.inner_text('#chat')[-40:]);g.click('#close');g.wait_for_timeout(800);g.screenshot(path='k.png')
