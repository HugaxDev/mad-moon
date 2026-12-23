"""capture.py page sortie.png "js1" "js2"… : charge la page sur un faux téléphone et photographie après chaque js. TAILLE=844x390 DPR=2"""
import sys, http.server, threading, functools, os, time
from playwright.sync_api import sync_playwright
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
S.extensions_map={**S.extensions_map,'.js':'text/javascript','.glb':'model/gltf-binary','.woff2':'font/woff2'}
def serveur(rep='/home/claude/madmoon/web'):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=rep)); threading.Thread(target=s.serve_forever,daemon=True).start(); return s.server_address[1]
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--disable-background-networking','--disable-component-update','--no-first-run']
if __name__=='__main__':
    page_,sortie,*js=sys.argv[1:]; port=serveur(); w,h=map(int,os.environ.get('TAILLE','844x390').split('x')); d=float(os.environ.get('DPR','2')); mob=os.environ.get('MOBILE','1')=='1'
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=d,has_touch=mob,is_mobile=mob); g=c.new_page()
        g.on('console',lambda m: print('[console]',m.type,m.text[:1800]) if 'GPU stall' not in m.text and 'GL Driver' not in m.text else None); g.on('pageerror',lambda e: print('[erreur]',str(e)[:900]))
        g.goto(f'http://127.0.0.1:{port}/{page_}'); g.wait_for_function('window.pret===1',timeout=120000)
        for i,x in enumerate(js):
            t=time.time(); r=g.evaluate(x); print(i,r,round(time.time()-t,1),'s'); g.screenshot(path=sortie.replace('.png',f'_{i}.png'),timeout=120000) if os.environ.get('PNG') else g.screenshot(path=sortie.replace('.png',f'_{i}.jpg'),type='jpeg',quality=88,timeout=120000)
        b.close()
