import threading,http.server,functools,time
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8126),functools.partial(Q,directory='../app'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
    g=b.new_page(viewport={'width':780,'height':700});g.on('pageerror',lambda e:print('LIVE ERR',e));g.on('console',lambda m:print(m.type,m.text[:300]) if '3D' in m.text or 'THREE' in m.text else 0)
    g.add_init_script("window.N=0;window.requestAnimationFrame=f=>setTimeout(()=>{N++;f(performance.now())},700)")
    g.route('**/three.min.js',lambda r:r.fulfill(path='three.min.js',content_type='text/javascript'));g.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    g.goto('http://127.0.0.1:8126/index.html',wait_until='domcontentloaded')
    for i in range(40):
        time.sleep(1)
        if g.evaluate('!!window.ready'):break
    print('ready after',i+1);time.sleep(14);g.evaluate("window._r=requestAnimationFrame");print('frames',g.evaluate('N'),g.evaluate("document.getElementById('hint').textContent"))
    g.evaluate("document.getElementById('n-rec').click()");time.sleep(12);print(g.inner_text('#kill'),g.evaluate('N'))
    g.evaluate("window.requestAnimationFrame=()=>0");time.sleep(2);g.screenshot(path='live.png',timeout=60000)
