"""Plusieurs parties d'affilée dans la même page (bouton Rejouer), mages différents : erreurs et fuites."""
import sys,time,os; sys.path.insert(0,'tools'); from capture import *
with sync_playwright() as p:
    port=serveur(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS+['--enable-precise-memory-info']); c=b.new_context(viewport={'width':844,'height':390},device_scale_factor=1,has_touch=True,is_mobile=True); g=c.new_page(); E=[]
    g.on('console',lambda m: E.append(m.text[:300]) if m.type=='error' else None); g.on('pageerror',lambda e: E.append('PAGE '+str(e)[:600]))
    g.goto(f'http://127.0.0.1:{port}/index.html'); g.wait_for_function('window.pret===1',timeout=120000); g.evaluate("window._E={}"); t0=time.time(); k=0
    for mage in os.environ.get('MAGES','volta,arlequin,vertige,pierrot,nivose,aurore').split(','):
        g.evaluate("m=>{MM.mage=m}",mage); 
        if k==0: g.evaluate("document.querySelector('#solo').click()"); time.sleep(1); g.evaluate("document.querySelector('#go').click()")
        else: g.evaluate("window.JEU=null;[...document.querySelectorAll('button')].find(b=>/Rejouer/.test(b.textContent)).click()")
        k+=1; g.wait_for_function('window.JEU&&!JEU.mort&&!JEU.rendu',timeout=120000); time.sleep(5)
        g.evaluate("()=>{const J=JEU,R=J.V.R;J.arret=1;window._r=window._r||R.rendre.bind(R);R.rendre=()=>{};const h=J.M.S.heros[0];J.M.cmd=()=>{};h.bot=2;}")
        while 1:
            r=g.evaluate("""()=>{const J=JEU;const t=performance.now();while(performance.now()-t<4000&&!J.rendu){try{J.image(.05)}catch(e){const k=e.stack.split('\\n').slice(0,4).join(' | ').replace(/http:..127.0.0.1:[0-9]+.js./g,'');_E[k]=(_E[k]||0)+1}}return {t:J.M.S.t|0,m:J.M.S.heros.map(h=>h.mage+(h.mag2?'+'+h.mag2:'')).join(','),rendu:J.rendu||0,mem:performance.memory.usedJSHeapSize/1e6|0,sc:J.V.scene.children.length,fx:J.V.R.fx.children.length,dom:document.querySelectorAll('*').length,geo:J.V.R.r.info.memory.geometries,tex:J.V.R.r.info.memory.textures}}""")
            if r['rendu']: break
        print(mage,r,flush=True); time.sleep(1)
        if time.time()-t0>float(os.environ.get('LIMITE','480')): break
    print('EXC',g.evaluate('JSON.stringify(window._E,null,1)'),'erreurs',E[:10]); b.close()
