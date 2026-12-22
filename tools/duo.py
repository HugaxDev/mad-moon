"""Deux vrais navigateurs (un ordinateur, un téléphone) dans la même salle, sur le serveur local."""
import sys,time,json; sys.path.insert(0,'tools'); from capture import *
B='http://127.0.0.1:8799'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS+['--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']); E=[]
    ca=b.new_context(viewport={'width':1100,'height':600},device_scale_factor=1); cb=b.new_context(viewport={'width':390,'height':780},device_scale_factor=1,has_touch=True,is_mobile=True); A=ca.new_page(); T=cb.new_page()
    for n,g in (('mac',A),('tel',T)): g.on('console',lambda m,n=n: E.append(n+' '+m.text[:300]) if m.type=='error' else None); g.on('pageerror',lambda e,n=n: E.append(n+' PAGE '+str(e)[:600]))
    A.goto(B+'/'); A.wait_for_function('window.pret===1',timeout=120000); A.click('#amis'); A.wait_for_selector('.salon .lien',timeout=30000); code=A.url.split('/')[-1]; print('salle',code)
    T.goto(B+'/'+code); T.wait_for_function('window.pret===1',timeout=120000); T.wait_for_selector('.siege.moi',timeout=30000); time.sleep(1.5); A.screenshot(path='/tmp/duo_a0.jpg',type='jpeg'); T.screenshot(path='/tmp/duo_b0.jpg',type='jpeg'); print('assis',A.evaluate("document.querySelectorAll('.siege:not(.vide)').length"))
    A.evaluate("document.querySelector('#lancer').click()"); [g.wait_for_function('window.JEU',timeout=60000) for g in (A,T)]; time.sleep(5)
    st="()=>{const J=JEU,R=J.V.R;window._r=R.rendre.bind(R);R.rendre=()=>{};window._n=0;const i=J.image.bind(J);J.image=d=>{_n++;return i(d)}}"; [g.evaluate(st) for g in (A,T)]; time.sleep(2)
    pos="(i)=>{const a=JEU.V.T.par.get(i);return a?[+(a.pred?.x??a.x).toFixed(1),+(a.pred?.z??a.z).toFixed(1),a.pv]:null}"; ia=A.evaluate('JEU.moi'); ib=T.evaluate('JEU.moi'); print('heros',ia,ib,'meme camp',A.evaluate('JEU.V.T.camp')==T.evaluate('JEU.V.T.camp')); print('avant',A.evaluate(pos,ia),T.evaluate(pos,ia),'|',T.evaluate(pos,ib),A.evaluate(pos,ib))
    A.evaluate("document.querySelector('#toucher').dispatchEvent(new MouseEvent('mousedown',{bubbles:true}))"); 
    A.keyboard.down('KeyW'); cdp=cb.new_cdp_session(T); tp=lambda ty,pts: cdp.send('Input.dispatchTouchEvent',{'type':ty,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
    # téléphone tenu droit : l'image est tournée ; manche = bas gauche de l'image => haut gauche de l'écran
    tp('touchStart',[(110,110)]); tp('touchMove',[(190,110)]); time.sleep(3); tp('touchEnd',[]); A.keyboard.up('KeyW'); time.sleep(.6)
    print('après',A.evaluate(pos,ia),T.evaluate(pos,ia),'|',T.evaluate(pos,ib),A.evaluate(pos,ib)); print('images/s',[g.evaluate("new Promise(q=>{const a=_n;setTimeout(()=>q((_n-a)/2),2000)})") for g in (A,T)],'ping',A.evaluate('JEU.M.ping|0'),T.evaluate('JEU.M.ping|0'))
    # coupure réseau sur le téléphone
    T.evaluate("JEU.M.so.ws.close()"); time.sleep(4); print('après coupure',T.evaluate(pos,ib),A.evaluate(pos,ib),'heros',T.evaluate('JEU.moi'),'erreurs',E[:5])
    T.reload(); T.wait_for_function('window.JEU',timeout=90000); time.sleep(5); print('après rechargement : heros',T.evaluate('JEU.moi'),T.evaluate(pos,ib),A.evaluate(pos,ib))
    A.evaluate("JEU.V.R.rendre=_r"); time.sleep(3); A.screenshot(path='/tmp/duo_a1.jpg',type='jpeg',timeout=90000); T.screenshot(path='/tmp/duo_b1.jpg',type='jpeg',timeout=90000); print('erreurs',E[:12]); b.close()
