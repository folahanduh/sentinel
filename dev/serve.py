"""Local preview: python3 dev/serve.py, then open http://localhost:8130
Shows the real page with the exported database. Changes are kept in memory only.
Claude, voice and the market connectors exist only inside the claude.ai artifact, so those say they are unavailable here."""
import http.server, functools, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = {n: json.load(open(f'{R}/data/db/{n}.json', encoding='utf-8')) for n in ('calls','memory','assets','docs','mind','lab')}
SHIM = '<script>(()=>{const DB=' + json.dumps(DB).replace('</', '<\\/') + r''',cb={},snap=c=>({docs:Object.entries(DB[c]||{}).map(([id,v])=>({id,data:()=>v}))}),hit=c=>(cb[c]||[]).forEach(f=>f(snap(c)));
const db={collection:c=>({onSnapshot:f=>{(cb[c]=cb[c]||[]).push(f);setTimeout(()=>f(snap(c)),30)}}),doc:p=>{const[c,id]=p.split('/');DB[c]=DB[c]||{};return{get:async()=>({exists:!!DB[c][id],data:()=>DB[c][id]}),set:async v=>{DB[c][id]=v;hit(c)},update:async v=>{Object.assign(DB[c][id],v);hit(c)},delete:async()=>{delete DB[c][id];hit(c)}}}};
window.claude={use:async n=>n=='db'?db:null}})()</script>'''
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.split('?')[0] in ('/', '/index.html'):
            b = open(f'{R}/app/index.html', encoding='utf-8').read().replace('<head>', '<head>' + SHIM, 1).encode()
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
        else: super().do_GET()
if __name__ == '__main__':
    p = int(sys.argv[1]) if len(sys.argv) > 1 else 8130
    print(f'Sentinel preview: http://localhost:{p}')
    http.server.ThreadingHTTPServer(('127.0.0.1', p), functools.partial(H, directory=f'{R}/app')).serve_forever()
