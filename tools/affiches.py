"""affiches.py [a][p][c] [noms] : affiches (a), visages (p) et tenues (c) détourés des persos, dans le vrai rendu du jeu. Même image sur fond noir puis blanc : la différence donne la transparence."""
import sys,subprocess,os,json,cv2,numpy as np
from PIL import Image
# animation, instant, cap, hauteur du cadre
P=dict(drovak=("'Sword_Idle',.3",.4),morhune=("'Idle_FoldArms_Loop',.5",.4),tharnak=("'Sword_Idle',.3",.45),vesperine=("'Pistol_Idle_Loop',.3",.5),kazuro=("'Sword_Idle',.3",.5),saiko=("'Celebration',1.2",.4),elendrae=("'Spell_Simple_Idle_Loop',.3",.45),lux=("'Celebration',1.1",.4),kairen=("'Spell_Simple_Enter',.5",.4),kobaru=("'Idle_Loop',.3",.5),zerio=("'Celebration',.9",.4),nimae=("'Sword_Idle',.3",.42),oriax=("'Spell_Simple_Idle_Loop',.3",.35),veyl=("'Sword_Idle',.3",.5),orsk=("'Yes',.8",.42))
T=json.load(open('tools/tetes.json')) if os.path.exists('tools/tetes.json') else {} # nom : [hauteur montrée, décalage]
quoi=sys.argv[1]; K=sys.argv[2].split(',') if len(sys.argv)>2 else list(P)
def tire(js,taille,dpr):
    J=[]
    for j in js: J+=[f"(R.fondC=0,{j},1)","(R.fondC=0xffffff,R.rendre(0,0),1)"]
    r=subprocess.run(['python3','tools/capture.py','_p.html','/tmp/af.png',*J],env=dict(os.environ,TAILLE=taille,DPR=str(dpr),MOBILE='0',PNG='1'),capture_output=True,text=True,timeout=280); o=[]
    if 'erreur' in r.stdout or r.returncode: print(r.stdout[-900:],r.stderr[-900:])
    for i in range(len(js)):
        n,b=[cv2.imread(f'/tmp/af_{2*i+k}.png').astype(np.float32) for k in(0,1)]; d=(b-n).mean(2); a=1-np.clip(d/np.percentile(d,97),0,1); a=np.clip((a-.04)/.9,0,1); nb,l,st,_=cv2.connectedComponentsWithStats((a>.06).astype('u1')); a*=np.isin(l,1+np.nonzero(st[1:,4]>260)[0]); c=np.where(a[...,None]>.02,n/np.maximum(a[...,None],.12),0)/255; c=np.clip(c,0,1)**.86*1.04; g=c.mean(2,keepdims=True); c=(g+(c-g)*1.12)*255; o.append(np.dstack([c[...,::-1].clip(0,255),a*255]).astype(np.uint8))
    return o
def range_(im,f,h,q):
    ys,xs=np.where(im[...,3]>40); m=im[max(0,ys.min()-6):ys.max()+6,max(0,xs.min()-6):xs.max()+6]; I=Image.fromarray(m); I=I.resize((int(I.width*h/I.height),h),Image.LANCZOS); I.save(f,quality=q,method=6); print(f,I.size,os.path.getsize(f)//1024,'Ko',flush=True)
cadre="{fov:26,d:5.9,y:.7,h:1.05"
if 'a' in quoi:
    for g in [K[i:i+5] for i in range(0,len(K),5)]:
        for k,im in zip(g,tire([f"pose('{k}',{P.get(k,P['lux'])[0]},{P.get(k,P['lux'])[1]},{cadre}}})" for k in g],'760x860',1.5)): range_(im,f'web/assets/affiches/{k}.webp',1000,88)
if 'p' in quoi:
    for k,im in zip(K,tire([f"tete('{k}',{T.get(k,[.62,.1])[0]},{T.get(k,[.62,.1])[1]})" for k in K],'360x360',1)): Image.fromarray(im).resize((176,176),Image.LANCZOS).save(f'web/assets/portraits/{k}.webp',quality=86,method=6)
if 'c' in quoi:
    for i in range(0,len(K),2):
        g=[(k,c) for k in K[i:i+2] for c in(1,2,3)]
        for (k,c),im in zip(g,tire([f"pose('{k}',{P[k][0]},{P[k][1]},{cadre},cos:{c}}})" for k,c in g],'560x640',1.4)): range_(im,f'web/assets/affiches/{k}_{c}.webp',800,80)
