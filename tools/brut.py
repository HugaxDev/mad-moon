"""brut.py nom… : modèle brut /home/claude/persos/<nom>.glb vu de face, de côté et de dos, avec une grille en fractions de la hauteur → /tmp/brut_<nom>.jpg"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from capture import serveur,ARGS
from playwright.sync_api import sync_playwright
P='''<!doctype html><style>body{margin:0}</style><canvas id=c width=1500 height=900></canvas><script type="importmap">{"imports":{"three":"/v/three.module.min.js"}}</script><script type=module>
import * as T from '/v/three.module.min.js'; import { GLTFLoader } from '/v/loaders/GLTFLoader.js'; const r=new T.WebGLRenderer({canvas:c,antialias:true,preserveDrawingBuffer:true}); r.setClearColor(0xdcdcdc); r.autoClear=false; const s=new T.Scene(); s.add(new T.HemisphereLight(0xffffff,0x8888a0,2.2)); const d=new T.DirectionalLight(0xffffff,1.6); d.position.set(1,2,3); s.add(d); let o=null;
window.voir=async(n,g,tour=0)=>{ if(o) s.remove(o); o=(await new GLTFLoader().loadAsync('/p/'+n+'.glb')).scene; o.rotation.y=tour*Math.PI/180; s.add(o); o.updateMatrixWorld(true); const b=new T.Box3().setFromObject(o), z=b.getSize(new T.Vector3()), m=b.getCenter(new T.Vector3()), H=z.y; let t=0; o.traverse(q=>{ if(q.isMesh){ t+=q.geometry.index?q.geometry.index.count/3:0; q.material.metalness=0; q.material.roughness=1; } }); const G=[]; if(g){ const M=(k,e)=>new T.LineBasicMaterial({color:e,transparent:true,opacity:k,depthTest:false}); for(let i=-10;i<=20;i++){ const y=b.min.y+i*H/20; if(i>=0) G.push([[-1,y],[1,y],i%2?0x888888:0xff0000]); } for(let i=-12;i<=12;i++) G.push([[i*H/20,b.min.y,1],[i*H/20,b.max.y,1],i?(i%2?0x888888:0x0000ff):0x00aa00]); for(const l of G){ const q=new T.Line(new T.BufferGeometry().setFromPoints(l.slice(0,2).map(p=>new T.Vector3(m.x+p[0],p[1],b.max.z+.01))),M(.45,l[2])); q.renderOrder=9; s.add(q); l.q=q; } }
 r.setScissorTest(false); r.clear(); [[0,0],[Math.PI/2,1],[Math.PI,2]].forEach(([a,i])=>{ const w=500,h=900,k=H*.53,cam=new T.OrthographicCamera(-k*w/h,k*w/h,k,-k,.01,20); cam.position.set(m.x+Math.sin(a)*4,m.y,m.z+Math.cos(a)*4); cam.lookAt(m.x,m.y,m.z); G.forEach(l=>l.q.visible=i===0); r.setViewport(i*w,0,w,h); r.setScissor(i*w,0,w,h); r.setScissorTest(true); r.render(s,cam); }); G.forEach(l=>s.remove(l.q)); return [n,t,z.toArray().map(v=>+v.toFixed(2))].join(' '); }; window.plat=()=>{ o.traverse(q=>{ if(q.isMesh) q.material=new T.MeshBasicMaterial({map:q.material.map}); }); r.setClearColor(0xff00ff); r.outputColorSpace=T.SRGBColorSpace; r.setScissorTest(false); r.clear(); const b=new T.Box3().setFromObject(o),z=b.getSize(new T.Vector3()),m=b.getCenter(new T.Vector3()),k=z.y*.53,cam=new T.OrthographicCamera(-k*5/3,k*5/3,k,-k,.01,20); cam.position.set(m.x,m.y,m.z+4); cam.lookAt(m); r.setViewport(0,0,1500,900); r.render(s,cam); r.setClearColor(0xdcdcdc); };
window.pret=1;
</script>'''
if __name__=='__main__':
    import functools,http.server,threading
    class S(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*a): pass
        def translate_path(self,p): p=p.split('?')[0]; return '/home/claude/madmoon/web/vendor/'+p[3:] if p.startswith('/v/') else '/home/claude/persos/'+p[3:]
        def do_GET(self):
            if self.path=='/': self.send_response(200); self.send_header('Content-Type','text/html'); self.end_headers(); self.wfile.write(P.encode()); return
            super().do_GET()
    S.extensions_map={**S.extensions_map,'.js':'text/javascript','.glb':'model/gltf-binary'}; v=http.server.ThreadingHTTPServer(('127.0.0.1',0),S); threading.Thread(target=v.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); g=b.new_page(viewport={'width':1500,'height':900}); g.on('console',lambda m: print(m.text[:300]) if 'GPU stall' not in m.text and 'GL Driver' not in m.text else None); g.goto(f'http://127.0.0.1:{v.server_address[1]}/'); g.wait_for_function('window.pret===1')
        for n in sys.argv[1:]:
            n,_,t=n.partition(':'); print(g.evaluate(f"voir('{n}',{1 if os.environ.get('GRILLE','1')=='1' else 0},{t or 0})")); g.screenshot(path=f'/tmp/brut_{n}.jpg',type='jpeg',quality=90); g.evaluate('plat()'); g.screenshot(path=f'/tmp/plat_{n}.png')
        b.close()
