"""partie.py perso sortie.png js… : lance une vraie partie solo, boucle arrêtée, et photographie après chaque js.
Dans la page : va(n) avance de n images sans les dessiner sauf la dernière ; J = JEU, S = la partie, H = mon héros."""
import sys,os,time
sys.path.insert(0,os.path.dirname(__file__))
from capture import serveur,ARGS
from playwright.sync_api import sync_playwright
AIDE='''()=>{ const J=window.J=JEU; J.arret=1; window.S=J.M.S; window.H=J.M.h; window.V=J.V; J.M.pause=0; document.querySelector('.invite')?.setAttribute('hidden',''); const R=V.R, vrai=R.rendre.bind(R); let dess=1; R.rendre=(...a)=>{ if(dess) vrai(...a); };
 window.va=(n,dt=1/30)=>{ for(let i=0;i<n;i++){ dess=i===n-1; J.M.pause=0; try{ J.image(dt); }catch(e){ console.error(String(e.stack||e).slice(0,700)); } } dess=1; const q=R.r.info.render; return 't='+S.t.toFixed(1)+' '+q.triangles+' tri '+q.calls+' appels'; };
 window.mets=(h,x,z,y)=>{ h.x=x;h.z=z;h.y=y??S.E.sol(x,z,50); h.mort=0; h.trajet=null; if(h===H) J.pred.ok=false; };
 window.fige=()=>{ for(const h of S.heros) if(h.bot!==null){ h.botv=h.bot; h.bot=null; h.cmd={mx:0,mz:0,att:0,cap:null}; } }; }'''
if __name__=='__main__':
    mage,sortie,*js=sys.argv[1:]; port=serveur(); w,h=map(int,os.environ.get('TAILLE','1280x800').split('x')); d=float(os.environ.get('DPR','1')); mob=os.environ.get('MOBILE','0')=='1'; Q=os.environ.get('Q','2')
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS+['--autoplay-policy=no-user-gesture-required']); c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=d,has_touch=mob,is_mobile=mob,locale='fr-FR'); g=c.new_page(); vus={}
        def con(m):
            t=m.text[:900]
            if any(k in t for k in ('GPU stall','GL Driver','404')): return
            vus[t]=vus.get(t,0)+1
            if vus[t]<3: print('[console]',m.type,t)
        g.on('console',con); g.on('pageerror',lambda e: print('[erreur]',str(e)[:900],(e.stack or '')[:900])); g.on('response',lambda r: print('[404]',r.url) if r.status==404 else None)
        g.add_init_script(os.environ.get("AVANT","")+";"+f"localStorage.setItem('mm',JSON.stringify({{mage:'{mage}',niv:1,q:{Q},nom:'Hugo',musique:0,sons:0,voix:false,auto:false}}));"+("localStorage.setItem('mm-visite','1');localStorage.setItem('mm-roles','tank,carry,pont,grimpeur,fouilleur')" if os.environ.get('LECON')!='1' else ''))
        g.goto(f'http://127.0.0.1:{port}/index.html'); g.wait_for_function('window.pret===1',timeout=180000)
        if os.environ.get('ACCUEIL'): g.screenshot(path=sortie.replace('.png','_accueil.jpg'),type='jpeg',quality=88)
        g.click('#solo'); g.wait_for_selector('#go')
        if os.environ.get('ACCUEIL'): time.sleep(.6); g.screenshot(path=sortie.replace('.png','_choix.jpg'),type='jpeg',quality=88)
        g.click('#go')
        if os.environ.get('ACCUEIL'): time.sleep(1.4); g.screenshot(path=sortie.replace('.png','_rideau.jpg'),type='jpeg',quality=88)
        g.wait_for_function('window.JEU&&document.querySelector("#rideau").classList.contains("ouvert")',timeout=240000); g.evaluate(AIDE)
        for i,x in enumerate(js):
            t=time.time(); r=g.evaluate(x); print(i,r,round(time.time()-t,1),'s'); g.screenshot(path=sortie.replace('.png',f'_{i}.jpg'),type='jpeg',quality=88,timeout=120000)
        b.close()
