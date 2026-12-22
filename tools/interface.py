"""interface.py sortie mobile|bureau "js"… : lance une vraie partie solo dans la page et photographie l'interface après chaque js"""
import sys,time; sys.path.insert(0,'/home/claude/madmoon/tools'); from capture import *
out,mode,*js=sys.argv[1:]; mob=mode=='mobile'
with sync_playwright() as p:
    port=serveur(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); w,h=map(int,os.environ.get('TAILLE','844x390' if mob else '1280x720').split('x')); c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=float(os.environ.get('DPR','1.5' if mob else '1')),has_touch=mob,is_mobile=mob,locale='fr-FR'); g=c.new_page()
    g.on('console',lambda m: print('[console]',m.type,m.text[:900]) if m.type in('error','warning') and 'GPU' not in m.text and 'GL ' not in m.text and '404' not in m.text else None); g.on('pageerror',lambda e: print('[erreur]',str(e)[:900]))
    g.add_init_script(f"try{{localStorage.setItem('mm-reg',JSON.stringify({{auto:false}}));localStorage.setItem('mm',JSON.stringify({{mage:'{os.environ.get('MAGE','blaise')}',niv:1,q:0,nom:'Hugo'}}));localStorage.setItem('mm-lecons','1')}}catch(e){{}}"); g.goto(os.environ.get('BASE') or f'http://127.0.0.1:{port}/index.html'); g.wait_for_function('window.pret===1',timeout=120000)
    def photo(i): g.screenshot(path=out.replace('.jpg',f'_{i}.jpg'),type='jpeg',quality=88,timeout=120000)
    n=0
    if os.environ.get('MENU'): 
        for x in js: print(g.evaluate(x)); time.sleep(.6); photo(n); n+=1
        b.close(); sys.exit()
    g.evaluate("document.querySelector('#solo').click()"); time.sleep(.5); g.evaluate("document.querySelector('#go').click()"); g.wait_for_function('window.JEU',timeout=120000); time.sleep(5)
    g.evaluate("""()=>{const J=JEU;J.arret=1;window.P=J.M.S;window.H=P.heros[0];const r=J.V.R.rendre.bind(J.V.R);window.av=(s,bot)=>{J.M.pause=0;J.C.actif=true;if(J.hud.inv)J.hud.inv.hidden=true;J.V.R.rendre=()=>{};for(let i=0;i<s*20;i++)J.image(.05);J.V.R.rendre=r;J.image(.016)}}""")
    for x in js:
        try: print(n,g.evaluate(x))
        except Exception as e: print('ECHEC',str(e)[:500])
        time.sleep(.25); photo(n); n+=1
    b.close()
