"""tournee.py perso… : une partie entière par perso, en pilote automatique, dans le vrai affichage ; ne rend compte que des erreurs et des mesures."""
import sys,os,time
sys.path.insert(0,os.path.dirname(__file__))
from capture import serveur,ARGS
from partie import AIDE
from playwright.sync_api import sync_playwright
if __name__=='__main__':
    port=serveur()
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS+['--js-flags=--expose-gc'])
        for mage in sys.argv[1:]:
            c=b.new_context(viewport={'width':640,'height':360},device_scale_factor=1,locale='fr-FR'); g=c.new_page(); vus={}
            def con(m,mage=mage):
                t=m.text[:900]
                if any(k in t for k in ('GPU stall','GL Driver','404')): return
                k=t[:300]; vus[k]=vus.get(k,0)+1
                if vus[k]<2: print(mage,'[console]',m.type,t,flush=True)
            g.on('console',con); g.on('pageerror',lambda e,mage=mage: print(mage,'[erreur]',str(e)[:500],flush=True))
            g.add_init_script(f"localStorage.setItem('mm',JSON.stringify({{mage:'{mage}',niv:2,q:0,nom:'Hugo',musique:0,sons:0,voix:false,auto:false}}));localStorage.setItem('mm-visite','1');localStorage.setItem('mm-roles','tank,carry,pont,grimpeur,fouilleur')")
            g.goto(f'http://127.0.0.1:{port}/index.html'); g.wait_for_function('window.pret===1',timeout=180000); g.click('#solo'); g.click('#go'); g.wait_for_function('window.JEU&&document.querySelector("#rideau").classList.contains("ouvert")',timeout=240000); g.evaluate(AIDE)
            g.evaluate('H.bot=1;H.cmd.pos=null;J.M.cmd=()=>{}'); L=[]
            for i in range(60):
                r=g.evaluate("()=>{ va(300); va(600); const T=J.V.T, a=J.a; if(i_===undefined) var i_; return {t:S.t|0,fini:S.fini,u:T.par.size,pire:0,geo:J.V.R.r.info.memory.geometries,tex:J.V.R.r.info.memory.textures,ev:J.V.evs?.length||0,obj:J.V.R.scene.children.length} }".replace("if(i_===undefined) var i_; ",""))
                L.append(r)
                if r['fini']: break
            g.evaluate('va(280)'); time.sleep(1.2)
            print(mage,'fin',L[-1]['t'],'s | début',{k:L[1][k] for k in ('u','geo','tex','obj')},'| fin',{k:L[-1][k] for k in ('u','geo','tex','obj')},'| journal',g.evaluate("document.querySelector('.une h2')?.textContent"),'| erreurs',sum(vus.values()),flush=True); c.close()
        b.close()
