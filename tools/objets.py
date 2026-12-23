"""objets.py [noms] : les images des objets, toutes dans le même sens et sur le même fond. Part des dessins de /home/claude/ico0 (ou /home/claude/obj/neuf/<nom>.png s'il existe), détoure, tourne, recadre, éclaire, écrit dans /home/claude/ico.
Règle : ce qui est long pointe en haut à droite, ce qui a un avant regarde à droite, la lumière vient d'en haut à gauche."""
import sys,os,re,numpy as np,cv2,onnxruntime as ort
from PIL import Image
S='/home/claude/ico0/'; N='/home/claude/obj/neuf/'; D='/home/claude/ico/'
# T : symétrie autour de la diagonale (la pointe passe d'en bas à gauche à en haut à droite, la lumière ne bouge pas) ; M : miroir ; R : tourné d'un quart
SENS=dict(canif='T',foret='T',minuit='T',poincon='T',percefer='T',sabre='T',seringue='T',griffe='T',lunette='T',lentille='T',saikoU='T',loupe='M',semelle='M',b_ressort='M',b_alchimie='M',b_ferrees='M',b_feutre='M',b_velours='M',pompe='M',lampe='M',sifflet='M',paratonnerre='',etendard='',faux='',arc='',gatling='')
src=open('/home/claude/madmoon/web/js/r3/objets.js').read(); OB={}
for m in re.finditer(r"(\w+): (C|A|F)\('((?:[^'\\]|\\.)*)', (?:'(\w+)')?",src): OB[m[1]]=(m[2],m[4])
FOND={'C':((74,112,160),(16,26,52)),'A':((58,138,140),(12,34,46)),'carry':((206,70,58),(52,12,26)),'tank':((112,138,176),(24,32,54)),'mage':((142,84,214),(34,16,66)),'assassin':((86,70,176),(18,14,50)),'support':((64,170,120),(12,46,42)),'autre':((206,150,70),(56,34,22)),'or':((232,176,72),(74,40,16)),'braise':((226,112,48),(62,18,14)),'acier':((84,140,214),(16,30,66)),'sang':((206,64,96),(54,12,34)),'heure':((60,186,206),(10,42,62)),'rouille':((178,120,84),(40,26,30))}
# les images tirées d'une autre : même dessin, autre fond
TIRE=dict(at_forge=('brasero','braise'),at_blindage=('cuirasse','acier'),at_distillerie=('distillateur','sang'),at_horlogerie=('chrono','heure'),piece=('rouage','or'),huile=('lampe','or'),automate=('colosse','rouille'))
o_=ort.SessionOptions(); o_.enable_cpu_mem_arena=False; o_.intra_op_num_threads=2; s=ort.InferenceSession('/home/claude/obj/isnet-general-use.onnx',o_,providers=['CPUExecutionProvider'])
def detoure(im):
    a=np.asarray(im.convert('RGB').resize((1024,1024),Image.LANCZOS),np.float32)/255; a=(a-.5).astype(np.float32).transpose(2,0,1)[None]; o=s.run(None,{s.get_inputs()[0].name:a})[0][0,0]; o=(o-o.min())/(o.max()-o.min()+1e-6); return cv2.resize(o,im.size,interpolation=cv2.INTER_AREA)
def fond(k,W):
    c,b=[np.array(v,np.float32) for v in FOND[k]]; y,x=np.mgrid[0:W,0:W].astype(np.float32)/W; r=np.hypot(x-.5,y-.5); g=np.clip(1-r*1.5,0,1)[...,None]**1.3; lu=np.clip(1-np.hypot(x*.9,y*.9)*1.15,0,1)[...,None]**2; ra=(np.sin(np.arctan2(y+.12,x+.12)*26)>.35)[...,None]*np.clip(1-np.hypot(x,y),0,1)[...,None]*.10; f=b+(c-b)*(g*.95)+np.array([255,226,170],np.float32)*(lu*.30+ra); return np.clip(f,0,255)
def compose(rgba,k,W=256,rem=.88):
    a=rgba[...,3]; ys,xs=np.where(a>.25); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; q=rgba[y0:y1,x0:x1]; e=W*rem/max(q.shape[:2]); q=cv2.resize(q,(max(1,round(q.shape[1]*e)),max(1,round(q.shape[0]*e))),interpolation=cv2.INTER_AREA if e<1 else cv2.INTER_CUBIC); h,w=q.shape[:2]; P=np.zeros((W,W,4),np.float32); oy,ox=(W-h)//2,(W-w)//2; P[oy:oy+h,ox:ox+w]=q; P=np.clip(P,[0,0,0,0],[255,255,255,1]); A=P[...,3:]
    F=fond(k,W); c=np.array(FOND[k][0],np.float32); ha=cv2.GaussianBlur(A,(0,0),W*.05)[...,None]; F=F+(np.minimum(255,c*1.5)-F)*ha*.62; om=cv2.GaussianBlur(np.roll(A,(int(W*.03),int(W*.025)),(0,1)),(0,0),W*.018)[...,None]; F=F*(1-om*.62); tr=cv2.dilate(A,np.ones((5,5)))[...,None]; tr=cv2.GaussianBlur(tr,(0,0),.8)[...,None]; F=F*(1-tr)+np.array([22,14,34],np.float32)*tr
    lum=P[...,:3]; bord=np.clip(A-cv2.erode(A,np.ones((5,5)))[...,None],0,1); y,x=np.mgrid[0:W,0:W]/W; dr=np.clip((x+y)-.95,0,1)[...,None]; lum=lum+bord*dr*np.minimum(255,c*1.35)*.7; return np.clip(F*(1-A)+lum*A,0,255).astype('u1')
if __name__=='__main__':
    L=sys.argv[1:] or list(OB)+['potion','balise']+list(TIRE)+[os.path.basename(f)[:-4] for f in (os.listdir(N) if os.path.isdir(N) else []) if f[:-4] not in OB]; os.makedirs('/home/claude/obj/det',exist_ok=True)
    for k in L:
        n=N+k+'.png'; neuf=os.path.exists(n); k0,k=k,TIRE[k][0] if k in TIRE and not neuf else k; f=n if neuf else S+k+'.webp'
        if not os.path.exists(f): print('manque',k); continue
        im=Image.open(f)
        if neuf and im.mode=='RGBA': r=np.asarray(im,np.float32).copy(); r[...,3]/=255
        else:
            c='/home/claude/obj/det/'+k+'.npy'
            if os.path.exists(c): m=np.load(c)
            else: m=detoure(im); np.save(c,m.astype(np.float32))
            r=np.dstack([np.asarray(im.convert('RGB'),np.float32),m])
            r[...,3]=np.clip((r[...,3]-.1)/.45,0,1); nb,et,st,_=cv2.connectedComponentsWithStats((r[...,3]>.3).astype('u1')); gros=st[1:,4].max(); r[...,3]*=np.isin(et,[0]+[i for i in range(1,nb) if st[i,4]>(.004 if k=='percefer' or k=='aimant' else .02)*gros])
        t='' if neuf else SENS.get(k,'')
        if t=='T': r=r.transpose(1,0,2).copy()
        if t=='M': r=r[:,::-1].copy()
        if k=='saikoU': Image.fromarray(np.asarray(im.convert('RGB')).transpose(1,0,2)).save(D+k+'.webp',quality=94); continue
        ty,cl=OB.get(k,('X','autre')) if k0 not in TIRE else ('X','autre'); c_=TIRE[k0][1] if k0 in TIRE and not neuf else cl if ty=='F' else ty if ty in 'CA' else {'potion':'carry','balise':'autre'}.get(k,'autre'); Image.fromarray(compose(r,c_)).save(D+k0+'.webp',quality=94)
    print(len(L),'objets')
