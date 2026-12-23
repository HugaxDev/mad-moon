"""sorts.py perso… : une planche par perso : chaque sort, à plusieurs instants. Sortie /tmp/sorts/<perso>.jpg"""
import sys,os,time,io
sys.path.insert(0,os.path.dirname(__file__))
from capture import serveur,ARGS
from partie import AIDE
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
W,H=640,400
PREP='''()=>{ fige(); const E=S.heros.filter(h=>h.eq===1), A=S.heros.filter(h=>h.eq===0&&h!==H); window.POSE=(x0=-6,z0=-13,y0=7)=>{ mets(H,x0,z0,y0); [[1,-13],[2.5,-10.8],[2.5,-15.2],[9,-13],[10,-9]].forEach((p,i)=>mets(E[i],p[0],p[1],7)); [[-8.5,-10.5],[-9,-15.5],[-12,-9],[-12,-17]].forEach((p,i)=>mets(A[i],p[0],p[1],7)); for(const h of S.heros){ h.pv=h.pvm; h.et={}; h.bou=[]; h.esq=2; h.cmd={mx:0,mz:0,att:0,cap:null}; h.cap=h.eq?Math.PI:0; } H.niv=11; H.n={A:4,B:4,U:2,P:2}; H.cds={A:0,B:0,U:0,V:0,O:0}; V.cy=Math.PI/2; V.cp=.32; J.manuel=1e9; };
 window.jette=(k,x=1,z=-13,y=7)=>S.lance(H,k,x,z,y); POSE(); va(12); }'''
# par perso : [sort, avant, instants, js entre deux]
T=[.08,.25,.5,.9,1.5]
SUITE={'drovak':{'A':[(1.1,"H.cds.A=0;jette('A',12,-13)")]},'morhune':{'B':[(1.2,"H.cds.B=0;jette('B')")]},'kazuro':{'A':[(.8,"jette('A')")]},'lux':{'A':[(.45,"jette('A')")]},'kairen':{'A':[(.6,"H.cds.A=0;jette('A',4,-6)")]}}
if __name__=='__main__':
    os.makedirs('/tmp/sorts',exist_ok=True); port=serveur()
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS)
        for mage in sys.argv[1:]:
            c=b.new_context(viewport={'width':1280,'height':800},device_scale_factor=.5,locale='fr-FR'); g=c.new_page(); vus={}
            def con(m,mage=mage):
                t=m.text[:700]
                if any(k in t for k in ('GPU stall','GL Driver','404')): return
                vus[t]=vus.get(t,0)+1
                if vus[t]<2: print(mage,'[console]',m.type,t)
            g.on('console',con); g.on('pageerror',lambda e,mage=mage: print(mage,'[erreur]',str(e)[:500],(e.stack or '')[:600]))
            g.add_init_script(f"localStorage.setItem('mm',JSON.stringify({{mage:'{mage}',niv:1,q:2,nom:'Hugo',musique:0,sons:0,voix:false,auto:false,autoNiv:false}}));localStorage.setItem('mm-visite','1');localStorage.setItem('mm-roles','tank,carry,pont,grimpeur,fouilleur')")
            g.goto(f'http://127.0.0.1:{port}/index.html'); g.wait_for_function('window.pret===1',timeout=180000); g.click('#solo'); g.click('#go'); g.wait_for_function('window.JEU&&document.querySelector("#rideau").classList.contains("ouvert")',timeout=240000); g.evaluate(AIDE); g.evaluate(PREP)
            g.add_style_tag(content='#hud{display:none!important}')
            P=Image.new('RGB',(W*5,H*4)); d=ImageDraw.Draw(P)
            for li,k in enumerate(['att','A','B','U']):
                if os.environ.get('QUE') and k not in os.environ['QUE'].split(','): continue
                g.evaluate("()=>{POSE();va(14)}")
                if k=='U' and mage in('kobaru','lux','veyl'): g.evaluate('()=>{mets(H,-3,-13,7);va(8)}')
                if k=='att': g.evaluate("()=>{mets(H,H.D.por<4?1-H.D.por-.6:-6,-13,7);va(8);H.cmd.att=1;H.cmd.cap=0;H.cmd.cible=S.heros.find(h=>h.eq===1).id; window._c=J.M.cmd; J.M.cmd=()=>{};}")
                else: g.evaluate(f"()=>{{J.M.cmd=()=>{{}};H.cmd.att=0;window.RES=jette('{k}')}}")
                t=0; suite=list(SUITE.get(mage,{}).get(k,[]))
                for i,u in enumerate(T):
                    while suite and suite[0][0]<=u:
                        a,js=suite.pop(0); n=max(1,round((a-t)*30)); g.evaluate(f'()=>{{va({n})}}'); t=a; g.evaluate(f'()=>{{{js}}}')
                    n=max(1,round((u-t)*30)); g.evaluate(f'()=>va({n})'); t=u
                    im=Image.open(io.BytesIO(g.screenshot(type='jpeg',quality=90,timeout=120000))).resize((W,H)); P.paste(im,(i*W,li*H)); d.text((i*W+6,li*H+4),f'{mage} {k} {u}s',fill=(255,255,120))
                g.evaluate("()=>{H.cmd.att=0;va(150)}")
            P.save(f'/tmp/sorts/{mage}.jpg',quality=85); print(mage,'ok',flush=True); c.close()
        b.close()
