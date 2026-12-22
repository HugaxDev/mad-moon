"""Textures dessinées par le calcul : papier et grain, pavés en éventail, pavés droits. Sortie : web/assets/*.png"""
import numpy as np, cv2
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as DT
rng=np.random.default_rng(7); O='/home/claude/madmoon/web/assets/'
def norm(a,lo=2,hi=98): p,q=np.percentile(a,[lo,hi]); return np.clip((a-p)/(q-p),0,1)
def flou(n,s): return G(rng.standard_normal((n,n)),s,mode='wrap')
n=256
papier=norm(flou(n,.7)*.5+flou(n,2)*2+sum(np.roll(G(rng.standard_normal((n,n)),(a,b),mode='wrap'),3)*4 for a,b in((.5,6),(5,.6))))
b=rng.random((n,n)); 
for _ in range(6): b=np.argsort(np.argsort((b-G(b,1.4,mode='wrap')).ravel())).reshape(n,n)/(n*n) # bruit bleu approché
nuage=norm(sum(flou(n,s)*s*k for s,k in((4,.5),(9,1),(20,1.6))))
fin=norm(sum(flou(n,s)*s*k for s,k in((1.5,.6),(3,1),(6,1.2))))
cv2.imwrite(O+'bruit.png',(np.dstack([nuage,b,papier,fin])*255).astype(np.uint8)) # BGRA -> R=papier G=grain B=nuage A=fin
def range_(img,t): return img
# pavés : R = ton de chaque pavé, G = joint (encre), B = relief doux
def sortie(nom,ids,N):
    lab,inv=np.unique(ids,return_inverse=True); inv=inv.reshape(ids.shape); ton=rng.random(len(lab))[inv]
    T=np.tile(inv,(3,3)); bord=(T!=np.roll(T,1,0))|(T!=np.roll(T,1,1)); d=DT(~bord)[N:2*N,N:2*N]
    j=1-np.clip((d-1.5)/2.2,0,1); rel=np.clip(d/9,0,1); u=norm(flou(N,2.5)); cr=norm(flou(N,1.2))
    j=np.clip(j*(.75+.5*u),0,1); ton=np.clip(ton*.75+.25*u+(cr-.5)*.18,0,1)
    cv2.imwrite(O+nom,(np.dstack([rel,j,ton])*255).astype(np.uint8))
N=1024; y,x=np.mgrid[0:N,0:N].astype(float)
# éventail parisien : arcs empilés en écailles, 4x4 écailles par tuile (2 m l'écaille)
S=N/4; best=np.full((N,N),-1.); ids=np.zeros((N,N))
for r in range(9,-3,-1):
    cy=r*S/2; 
    for c in range(-1,6):
        cx=(c+(.5 if r%2 else 0))*S; X=x-cx; Y=y-cy; R=np.hypot(X,Y); m=(R<S*.5)
        ring=np.floor(R/(S*.5/6)); a=np.arctan2(X,Y); nb=np.maximum(3,np.round((ring+.5)*3.1)); s=np.floor((a/np.pi+1)*nb)
        k=((r%8)*7+(c%4))*1000+ring*50+s; ids=np.where(m,k,ids)
warp=lambda I,a:I
sortie('eventail.png',ids,N)
# pavés droits en quinconce, 1 tuile = 4 m
h=N/16; l=N/10; row=np.floor(y/h); off=(row%2)*.5; jit=np.interp(row,np.arange(17),rng.random(17)*.2); col=np.floor((x/l+off+jit))%10
sortie('paves.png',row*100+col,N)
# grandes dalles, 1 tuile = 8 m
h=N/8; row=np.floor(y/h); w=N/5; col=np.floor((x/w+(row%2)*.5))%5
sortie('dalles.png',row*100+col,N)
import os; print({f:os.path.getsize(O+f)//1024 for f in os.listdir(O)})
