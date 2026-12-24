import sys,threading,http.server,functools
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),functools.partial(Q,directory='../app'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
    for n,w,h in(('d',1440,900),('p',780,860),('m',390,844)):
        g=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce').new_page();g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:print(m.text[:700]) if m.type in('error','warning') and 'GPU stall' not in m.text and 'ERR_' not in m.text else 0)
        g.route('**/three.min.js',lambda r:r.fulfill(path='three.min.js',content_type='text/javascript'));g.route('**/fonts.googleapis.com/**',lambda r:r.abort())
        g.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');g.wait_for_function('window.ready',timeout=60000);g.wait_for_timeout(1500);g.screenshot(path=n+'.png')
        print(n,g.evaluate("[document.documentElement.scrollWidth,document.documentElement.scrollHeight,...['L','Q','chat','log'].map(i=>{const e=document.getElementById(i);return i+':'+e.clientHeight+'/'+e.scrollHeight})]"))
        if n=='d':
            g.click('#sys button');g.wait_for_timeout(1500);g.screenshot(path='z.png');g.click('#sys button');g.click('#holo');g.wait_for_timeout(800);g.screenshot(path='h.png');g.click('#holo');g.fill('#topic','memecoin wallets');g.click('#send');g.wait_for_timeout(9000);g.screenshot(path='c.png');g.click('#ok');g.click('#explode');g.wait_for_timeout(2500);g.screenshot(path='x.png');g.click('#kill');g.wait_for_timeout(2500);print(g.inner_text('#state'))

    g=b.new_page(viewport={'width':780,'height':700});g.on('pageerror',lambda e:print('LIVE ERR',e));g.route('**/three.min.js',lambda r:r.fulfill(path='three.min.js',content_type='text/javascript'));g.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    g.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');g.wait_for_function('window.ready',timeout=60000);g.wait_for_timeout(9000);g.evaluate("document.getElementById('kill').click()");g.wait_for_timeout(9000);g.screenshot(path='live.png',timeout=60000);print('live ok',g.inner_text('#state'))
