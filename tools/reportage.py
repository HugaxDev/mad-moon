"""Des photos prises en pleine partie de robots, aux moments chargés : python3 tools/reportage.py mage sortie nombre"""
import sys,time,os; sys.path.insert(0,'tools'); from capture import *
mage,out,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
with sync_playwright() as p:
    port=serveur(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); g=b.new_context(viewport={'width':844,'height':390},device_scale_factor=1.6,has_touch=True,is_mobile=True).new_page(); g.on('pageerror',lambda e:print(str(e)[:300]))
    g.goto(f'http://127.0.0.1:{port}/index.html'); g.wait_for_function('window.pret===1',timeout=90000); g.evaluate("m=>{MM.mage=m;MM.q=2;MM.auto=false;try{localStorage.setItem('mm-lecons',1)}catch{}}",mage); g.evaluate("document.querySelector('#solo').click()"); time.sleep(1); g.evaluate("document.querySelector('#go').click()"); g.wait_for_function('window.JEU',timeout=90000); time.sleep(5)
    g.evaluate("""()=>{const J=JEU,R=J.V.R;J.arret=1;R.echelle=1;J.V.retaille();window._r=R.rendre.bind(R);R.rendre=()=>{};const h=J.M.S.heros[0];J.M.cmd=()=>{};h.bot=2;window._h=h;const e=J.V.so.joue.bind(J.V.so);window._ev=0;J.V.so.joue=(x,...a)=>{if(x.e==='sort'||x.e==='combo'||x.e==='ruine'||x.e==='fx')_ev+=x.e==='combo'||x.e==='ruine'?3:1;return e(x,...a)};window._dern=60}""")
    for i in range(n):
        r=g.evaluate("""()=>{const J=JEU,S=J.M.S,h=_h;let t0=performance.now();while(performance.now()-t0<25000&&!J.finT){_ev*=.93;J.image(.04);const a=J.a;let cap=null,m=1e9;for(const c of S.heros){if(c.eq!==h.eq&&!c.mort){const d=Math.hypot(c.x-h.x,c.z-h.z);if(d<m){m=d;cap=Math.atan2(c.x-h.x,c.z-h.z)}}}if(cap!==null&&m<16){let e=cap-J.V.cy;e=Math.atan2(Math.sin(e),Math.cos(e));J.V.cy+=e*.12}const pr=S.heros.filter(c=>!c.mort&&Math.hypot(c.x-h.x,c.z-h.z)<13).length;if(S.t>_dern&&pr>=3&&m<11&&_ev>7&&!h.mort){_dern=S.t+25;for(let k=0;k<9;k++)J.image(.04);J.V.R.rendre=_r;J.image(.016);J.V.R.rendre=()=>{};return [S.t|0,pr,_ev.toFixed(1)]}}return 'fin '+S.t}"""); print(i,r,flush=True)
        if isinstance(r,str): break
        g.screenshot(path=f'{out}_{i}.jpg',type='jpeg',quality=88)
    b.close()
