"""Affiches et portraits détourés : même image sur fond noir puis blanc, la différence donne la transparence."""
import sys,subprocess,os,cv2,numpy as np
from PIL import Image
P={'blaise':("'MonsterTransformation',1.0",.42),'ondine':("'Spell_Simple_Idle_Loop',.3",.5),'nivose':("'Idle_FoldArms_Loop',.5",.45),'pierrot':("'Idle_FoldArms_Loop',.5",.3),'volta':("'Celebration',1.2",.45),'mistral':("'NinjaJump_Idle_Loop',.3",.35),'arlequin':("'Celebration',.9",.4),'kage':("'Sword_Regular_B',.3",.6),'aurore':("'Spell_Simple_Enter',.5",.4),'vertige':("'Yes',.8",.45),'gustave':("'Idle_FoldArms_Loop',.5",.42),'melodie':("'Celebration',1.1",.4)}
if len(sys.argv)>2: P={k:P[k] for k in sys.argv[2].split(',')}
def tire(js,taille,dpr,f):
    J=[]
    for j in js: J+=[f"(R.fondC=0,{j})",f"(R.fondC=0xffffff,R.rendre(0,0))"]
    r=subprocess.run(['python3','tools/capture.py','_p.html','/tmp/af.png',*J],env=dict(os.environ,TAILLE=taille,DPR=str(dpr),BRUT='1'),capture_output=True,text=True,timeout=175); o=[]
    for i in range(len(js)):
        n,b=[cv2.imread(f'/tmp/af_{2*i+k}.jpg').astype(np.float32) for k in(0,1)]; d=(b-n).mean(2); a=1-np.clip(d/np.percentile(d,97),0,1); a=np.clip((a-.05)/.88,0,1); c=np.where(a[...,None]>.02,n/np.maximum(a[...,None],.12),0); o.append(np.dstack([c[...,::-1].clip(0,255),a*255]).astype(np.uint8))
    return o
import sys
if 'a' in sys.argv[1]:
    K=list(P)
    for g in [q for q in (K[:5],K[5:]) if q]:
        for k,im in zip(g,tire([f"pose('{k}',{P[k][0]},{P[k][1]},{{fov:26,d:5.6,y:.7,h:1.05}})" for k in g],'640x820',1.5,'a')):
            ys,xs=np.where(im[...,3]>40); m=im[max(0,ys.min()-6):ys.max()+6,max(0,xs.min()-6):xs.max()+6]; I=Image.fromarray(m); h=1000; I=I.resize((int(I.width*h/I.height),h),Image.LANCZOS); I.save(f'web/assets/affiches/{k}.webp',quality=88,method=6); print(k,I.size,os.path.getsize(f'web/assets/affiches/{k}.webp')//1024,'Ko')
if 'p' in sys.argv[1]:
    K=list(P); js=[f"(()=>{{const a=pose('{k}','Idle_Loop',.3,.32,{{fov:12,d:4.6,y:1.62,h:1.55}});const o=a.os('Head',0,.1,0);const z={{gustave:1.3,melodie:1.35,vertige:1.35,arlequin:1.15,blaise:1.2,volta:1.2,aurore:1.12}}['{k}']||1;const h={{gustave:.03,melodie:.12,vertige:.13,blaise:.09,volta:.08,arlequin:.05}}['{k}']||0;R.cam.position.set(o[0]+.1,o[1]+h+.05,o[2]+3.4*z);R.cam.lookAt(o[0],o[1]+h-.02,o[2]);R.cam.fov=11.5;R.cam.updateProjectionMatrix();R.rendre(0,0)}})()" for k in K]
    for k,im in zip(K,tire(js,'360x360',1,'p')): I=Image.fromarray(im).resize((176,176),Image.LANCZOS); I.save(f'web/assets/portraits/{k}.webp',quality=86,method=6)

if 'c' in sys.argv[1]: # les trois costumes de chaque mage
    K=list(P)
    for i in range(0,len(K),2):
        g=[(k,c) for k in K[i:i+2] for c in(1,2,3)]
        for (k,c),im in zip(g,tire([f"pose('{k}',{P[k][0]},{P[k][1]},{{fov:26,d:5.6,y:.7,h:1.05,cos:{c}}})" for k,c in g],'480x620',1.4,'c')):
            ys,xs=np.where(im[...,3]>40); m=im[max(0,ys.min()-6):ys.max()+6,max(0,xs.min()-6):xs.max()+6]; I=Image.fromarray(m); h=800; I=I.resize((int(I.width*h/I.height),h),Image.LANCZOS); I.save(f'web/assets/affiches/{k}_{c}.webp',quality=80,method=6)
        print(g[0][0],g[-1][0],flush=True)
