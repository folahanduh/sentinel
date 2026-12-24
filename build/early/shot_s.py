from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
    for n,w,h in(('d',1440,900),('m',390,844)):
        c=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce');g=c.new_page();g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:print(m.type,m.text[:200]) if '3D' in m.text or 'THREE' in m.text else 0)
        g.route('**/three.min.js',lambda r:r.fulfill(path='package/build/three.min.js',content_type='text/javascript'));g.route('**/fonts.googleapis.com/**',lambda r:r.abort())
        g.goto('file://../app/index.html',wait_until='domcontentloaded');g.wait_for_timeout(1500);g.screenshot(path=n+'.png')
        print(n,g.evaluate('[document.documentElement.scrollWidth,document.documentElement.scrollHeight]'))
        if n=='d':
            g.locator('#stage').screenshot(path='a.png');g.click('#explode');g.click('#holo');g.wait_for_timeout(500);g.locator('#stage').screenshot(path='x.png');g.click('#explode');g.click('#holo')
            g.fill('#topic','memecoin wallets');g.click('#send');g.wait_for_timeout(6500);print(g.inner_text('#contract'));g.click('#ok');g.click('#asks button');g.wait_for_timeout(400);print(g.inner_text('#chat')[-90:]);g.click('#kill');g.wait_for_timeout(400);print(g.inner_text('#state'));g.locator('#stage').screenshot(path='k.png')
