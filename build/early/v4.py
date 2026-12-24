import sys
from playwright.sync_api import sync_playwright
from PIL import Image
qs=sys.argv[1:]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
    ims=[]
    for i,q in enumerate(qs):
        g=b.new_page(viewport={'width':760,'height':900});g.on('console',lambda m:print(m.type,m.text[:900]) if m.type!='warning' else 0);g.on('pageerror',lambda e:print('PE',e))
        g.goto('file://view4.html?'+q);g.wait_for_function('window.ok',timeout=60000);g.screenshot(path=f'v{i}.png');ims.append(Image.open(f'v{i}.png').convert('RGB'));g.close()
o=Image.new('RGB',(760*len(ims),900))
for i,m in enumerate(ims):o.paste(m,(760*i,0))
o.save('v.png')
