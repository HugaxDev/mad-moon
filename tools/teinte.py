"""teinte.py nom… : TRELLIS assombrit les couleurs ; on les recale sur le dessin d'origine (/home/claude/persos/ref/<nom>.jpg) à partir de la vue de face à plat (/tmp/plat_<nom>.png, faite par brut.py). Écrit /home/claude/persos/<nom>_teinte.npy"""
import sys,cv2,numpy as np
D='/home/claude/persos/'
def base(x): r,g,b=x[...,0],x[...,1],x[...,2]; return np.stack([r,g,b,r*r,g*g,b*b,r*g,g*b,r*b,np.ones_like(r)],-1)
def cadre(m): y,x=np.where(m); return x.min(),x.max()+1,y.min(),y.max()+1
def applique(t,M): return np.clip(base(t)@M,0,1)
def fait(n):
    p=cv2.imread(f'/tmp/plat_{n}.png')[...,::-1].astype(float)/255; mp=~((p[...,0]>.95)&(p[...,1]<.05)&(p[...,2]>.95)); r=cv2.imread(D+f'ref/{n}.jpg')[...,::-1].astype(float)/255; g=cv2.GaussianBlur(r,(0,0),3); H,W=r.shape[:2]
    bord=np.concatenate([g[:,:12].reshape(-1,3),g[:,-12:].reshape(-1,3)]); yy=np.concatenate([np.repeat(np.arange(H),12)]*2); fond=np.stack([np.polyval(np.polyfit(yy,bord[:,c],2),np.arange(H)) for c in range(3)],1)[:,None]; d=np.abs(g-fond).max(2); mr=(d>.05).astype(np.uint8); mr[-1:]=0; mr=cv2.morphologyEx(mr,cv2.MORPH_CLOSE,np.ones((25,25),'u1')); nb,l,st,_=cv2.connectedComponentsWithStats(mr); mr=l==1+np.argmax(st[1:,4]); sat=(r.max(2)-r.min(2)); 
    x0,x1,y0,y1=cadre(mp); X0,X1,Y0,Y1=cadre(mr); h=420; w=int(h*(x1-x0)/(y1-y0)); a=cv2.resize(p[y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_AREA); ma=cv2.resize(mp[y0:y1,x0:x1].astype('u1'),(w,h))>0; b=cv2.resize(r[Y0:Y1,X0:X1],(w,h),interpolation=cv2.INTER_AREA); mb=cv2.resize(mr[Y0:Y1,X0:X1].astype('u1'),(w,h))>0
    a8=cv2.medianBlur((a*255).astype('u1'),7)/255.; b8=cv2.medianBlur((b*255).astype('u1'),7)/255.; gr=lambda q: np.abs(cv2.Laplacian(cv2.GaussianBlur(q,(0,0),2).astype('f4'),cv2.CV_32F)).max(2); k=np.ones((9,9),'u1'); ok=(cv2.erode((ma&mb).astype('u1'),k)>0)&(gr(a8)<.012)&(gr(b8)<.012); A,B=a8[ok],b8[ok]; w_=np.ones(len(A)); I=np.zeros((10,3)); I[0,0]=I[1,1]=I[2,2]=1; F=base(A)
    # une mesure par couleur (médiane), avec le blanc, le gris et le noir gardés neutres
    q=(A*9).astype(int); q=q[:,0]*100+q[:,1]*10+q[:,2]; X=[];Y=[];P=[]
    for u in np.unique(q):
        k=q==u
        if k.sum()>=25: x,y=np.median(A[k],0),np.median(B[k],0); e=np.abs(x-y).max(); X.append(x); Y.append(y); P.append(min(1,(k.sum()/300)**.5)*(1 if e<.33 else .15))
    for g_ in (0,.02,.5,.8,.95,1): X.append([g_]*3); Y.append([g_]*3); P.append(1.2 if g_ not in(.5,.8) else .5)
    X,Y,P=np.array(X),np.array(Y),np.array(P); F=base(A); I=np.zeros((10,3)); I[0,0]=I[1,1]=I[2,2]=1; R=np.diag([.05]*3+[.35]*6+[.3]); G_=base(X); M=np.linalg.solve((G_*P[:,None]).T@G_+R,(G_*P[:,None]).T@Y+R@I)
    np.save(D+n+'_teinte.npy',M); print(n,ok.sum(),'points, écart avant',round(float(np.median(np.abs(A-B).max(1))),3),'après',round(float(np.median(np.abs(F@M-B).max(1))),3)); v=np.where(ma[...,None],a,.85); cv2.imwrite(f'/tmp/teinte_{n}.jpg',(np.concatenate([b,v,np.where(ma[...,None],applique(a,M),.85)],1)[...,::-1]*255).astype('u1'))
if __name__=='__main__':
    for n in sys.argv[1:]: fait(n)
