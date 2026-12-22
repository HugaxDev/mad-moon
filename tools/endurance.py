"""Une partie entière dans le vrai jeu, images sautées : erreurs, durée, mémoire, écran de fin."""
import sys,time,os; sys.path.insert(0,'tools'); from capture import *
with sync_playwright() as p:
    port=serveur(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS+['--js-flags=--expose-gc','--enable-precise-memory-info','--autoplay-policy=no-user-gesture-required']); c=b.new_context(viewport={'width':844,'height':390},device_scale_factor=1,has_touch=True,is_mobile=True); g=c.new_page(); E=[]
    g.on('console',lambda m: E.append(m.text[:400]) if m.type=='error' else None); g.on('pageerror',lambda e: E.append('PAGE '+str(e)[:600]))
    g.goto(f'http://127.0.0.1:{port}/index.html'); g.wait_for_function('window.pret===1',timeout=120000)
    g.evaluate("document.querySelector('#solo').click()"); time.sleep(1); g.evaluate("document.querySelector('#go').click()"); g.wait_for_function('window.JEU&&document.querySelector(".hud,#jeu,canvas")',timeout=120000); time.sleep(6)
    g.evaluate("""()=>{const J=JEU,R=J.V.R;J.arret=1;window._r=R.rendre.bind(R);R.rendre=()=>{};const P=J.M.S;window._P=P;const h=P.heros[0];J.M.cmd=()=>{};h.bot=1;}""")
    print('clefs',g.evaluate("Object.keys(JEU.M).join(' ')")); t0=time.time(); T=int(os.environ.get('MAX','1300')); fini=0; shots=[int(x) for x in os.environ.get('PHOTOS','120,420,700').split(',')]
    while time.time()-t0<float(os.environ.get('LIMITE','500')):
        r=g.evaluate("""()=>{const J=JEU;const t=performance.now();let n=0;const h=_P.heros[0];window._E=window._E||{};while(performance.now()-t<4000&&!J.rendu){try{J.image(.05)}catch(e){const k=e.stack.split('\\n').slice(0,4).join(' | ').replace(/http:..127.0.0.1:[0-9]+.js./g,'');_E[k]=(_E[k]||0)+1}n++}return {n,t:_P?.t,fin:!!J.finT,rendu:J.rendu||0,mem:performance.memory.usedJSHeapSize/1e6|0,sc:J.V.scene.children.length,fx:J.V.R.fx.children.length,dom:document.querySelectorAll('*').length,k:h?.st?.k,geo:J.V.R.r.info.memory.geometries,tex:J.V.R.r.info.memory.textures}}"""); print(r,flush=True)
        if shots and r['t'] and r['t']>shots[0]: g.evaluate("JEU.V.R.rendre=_r;JEU.image(.016)"); g.screenshot(path=f'/tmp/end_{shots[0]}.jpg',type='jpeg',quality=85); g.evaluate("JEU.V.R.rendre=()=>{}"); shots.pop(0)
        if r['rendu']: fini=1; break
    g.evaluate("JEU&&(JEU.V.R.rendre=_r)"); time.sleep(2); g.screenshot(path='/tmp/end_fin.jpg',type='jpeg',quality=88); print('EXC',g.evaluate('JSON.stringify(window._E,null,1)')); print('fini',fini,'erreurs',len(E)); [print(' -',e) for e in E[:12]]; b.close()
