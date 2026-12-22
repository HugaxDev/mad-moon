"""La Lune : un visage de plâtre peint, avec grimaces (cibles de déformation) et yeux séparés -> web/assets/lune.glb"""
import numpy as np,json,struct,math
rng=np.random.default_rng(3); NC=104; RH=54; RM=8; RB=26
g=lambda x,y,sx,sy:np.exp(-(x/sx)**2-(y/sy)**2)
t_=np.linspace(-1,1,NC+1); lon=np.pi*(.42*t_+.58*t_**3)
CR=[(rng.uniform(-3,3),rng.uniform(-1.2,1.2),rng.uniform(.05,.17)) for _ in range(46)]; CR=[c for c in CR if not(abs(c[0])<.95 and -.85<c[1]<.75)]+[(.8,.62,.12),(-.95,.6,.08),(-.85,-.62,.09),(.95,-.45,.07),(-.12,.86,.08),(.3,.95,.05)]
def relief(x,y,col,colere=0.,sourire=0.):
    """x=longitude, y=latitude canonique (radians). Rend rayon et couleur"""
    f=np.cos(np.clip(x,-1.57,1.57))**.5*(abs(x)<1.5); r=np.ones_like(x)
    r+=.035*g(abs(x)-.42,y+.2,.24,.2)*(1+1.1*sourire)*f # joues
    r+=.25*g(x,y+.15,.095,.15)+.12*g(x,y-.06,.065,.24)+.09*g(abs(x)-.115,y+.215,.055,.05) # nez
    r-=.1*g(abs(x)-.34,y-.15,.2,.16) # orbites
    r+=.085*g(abs(x)-.32,y-.36+colere*.09*(1-abs(x)/.3).clip(-1,1)+.03,.27,.075)*(1+.5*colere)+.03*g(x,y-.33,.1,.12)*colere # arcades
    r+=.055*g(x,y+.86,.22,.12) # menton
    r+=.028*g(x,y+.4,.05,.05)*0+(-.02)*g(x,y+.38,.035,.06)
    m=ligne(x,sourire); w=(1-(x/(.6+.08*sourire))**2).clip(0,1)**.5; r+=.05*np.exp(-((y-m-.062)/.045)**2)*w*(1-.25*g(x,0,.05,1))+.056*np.exp(-((y-m+.07)/.05)**2)*w; r-=.05*g(abs(x)-(.6+.05*sourire),y-m,.05,.07) # lèvres, commissures
    r-=.03*g(abs(x)-.47-.05*sourire,y+.3,.035,.2)*(.4+sourire) # sillons
    c=np.stack([np.full_like(x,.96),np.full_like(x,.90),np.full_like(x,.70)],-1); rose=np.array([.93,.52,.42]); k=(.62*g(abs(x)-.5,y+.22,.16,.13)+.22*g(x,y+.2,.07,.07))[...,None]; c=c*(1-k)+rose*k; levre=np.array([.74,.2,.2]); h=np.where(y>m,.085*(1-.3*np.exp(-(x/.07)**2)),.115)*w; k=np.clip((h-abs(y-m))/.012+.5,0,1)[...,None]*(w>.02)[...,None]; c=c*(1-k)+levre*k; k=(np.clip(1-abs(abs(y-m)-h)/.02,0,1)*(w>.12)*.75)[...,None]; c=c*(1-k)+np.array([.4,.08,.12])*k; sy=y-(.41+.09*(1-(abs(x)-.34)**2/.09)-colere*.1*np.clip(1-abs(x)/.34,-1,1)+.0); k=(np.clip((.05*np.clip((abs(x)-.09)/.12,0,1)*np.clip((.66-abs(x))/.3,0,1)-abs(sy))/.012+.5,0,1)*((abs(x)>.1)&(abs(x)<.66)))[...,None]; c=c*(1-k)+np.array([.3,.2,.27])*k; k=(np.clip((.018-np.hypot((x-.3)*.86,y+.32))/.006+.5,0,1))[...,None]; c=c*(1-k)+np.array([.2,.1,.15])*k; k=(.85*np.clip(g(abs(x)-.34,y-.15,.27,.21)-.3,0,1))[...,None]; c=c*(1-k)+np.array([.56,.52,.66])*k
    for cx,cy,cr in CR:
        d=np.hypot((np.mod(x-cx+np.pi,2*np.pi)-np.pi)*np.cos(cy),y-cy)/cr; r+=np.where(d<1.35,-.03*(1-d**2).clip(-.4,1)*(cr/.12),0); c=np.where((d<.9)[...,None],c*np.array([.9,.87,.86]),c); c=np.where(((d>.9)&(d<1.12))[...,None],c*1.05,c)
    return r,c.clip(0,1)
def ligne(x,s=0.): u=np.minimum(abs(x),.62+.06*s); f=np.clip((2.2-abs(x))/1.5,0,1); f=f*f*(3-2*f); return -.5+((.32+.75*s)*u**2-.06*s)*f
def visage(ouvre=0.,sourire=0.,colere=0.):
    x=lon[None,:].repeat(RH+RM+RB+1,0); Y=np.zeros_like(x); K=np.zeros_like(x); m=ligne(lon,sourire); lar=.6+.08*sourire; o=ouvre*(1-(lon/lar)**2).clip(0,1)**.6; dedans=np.zeros_like(x)
    hau=m+o*.22; bas=m-o*.66
    for i in range(RH+1): t=i/RH; t=.47*t/.2 if t<.2 else .47+.53*(t-.2)/.8; Y[i]=np.pi/2+(hau-np.pi/2)*t; K[i]=np.pi/2+(m-np.pi/2)*t
    for i in range(1,RM): t=i/RM; Y[RH+i]=hau+(bas-hau)*t; K[RH+i]=m; dedans[RH+i]=math.sin(math.pi*t)
    for i in range(RB+1): t=i/RB; Y[RH+RM+i]=bas+(-np.pi/2-bas)*t; K[RH+RM+i]=m+(-np.pi/2-m)*t
    r,c=relief(x,K,None,colere,sourire); mem=dedans>0; prof=o[None,:]*dedans; lev=(1-(lon/lar)**2).clip(0,1)**.5; r=np.where(mem,r-.05*lev[None,:]-.62*prof**.7*(o[None,:]>.001),r); c=np.where((mem&(lev[None,:]>0))[...,None],np.array([.22,.03,.06]),c)
    P=np.stack([np.sin(x)*np.cos(Y),np.sin(Y),np.cos(x)*np.cos(Y)],-1)*r[...,None]; return P,c
B,C=visage(0,.12,0); cibles=[visage(1.,.0,.35)[0],visage(.0,1.,0)[0],visage(0,-.75,1.)[0],visage(.42,.35,0)[0]]
nl,nc=B.shape[:2]; F=[]
for i in range(nl-1):
    for j in range(nc-1): a=i*nc+j; F+=[(a,a+nc,a+1),(a+1,a+nc,a+nc+1)]
F=np.array(F)
def nor(P):
    V=P.reshape(-1,3); T=V[F]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    N=N.reshape(nl,nc,3); N[:,0]+=N[:,-1]; N[:,-1]=N[:,0]; hj=abs(lon)>=.6; q=N[RH:RH+RM+1].sum(0); N[RH:RH+RM+1]=np.where(hj[None,:,None],q[None],N[RH:RH+RM+1]); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9; return N.reshape(-1,3)
# yeux, paupières, dents
def sph(o,r,a0,a1,cf,n=22,m=14,plat=1.):
    V=[];C=[];T=[]
    for i in range(m+1):
        for j in range(n+1): b=a0+(a1-a0)*i/m; a=2*np.pi*j/n; d=np.array([math.sin(b)*math.cos(a),math.sin(b)*math.sin(a),math.cos(b)]); V.append(d*r*np.array([1,1,plat])+o); C.append(cf(b,a))
    for i in range(m):
        for j in range(n): a=i*(n+1)+j; T+=[(a,a+n+1,a+1),(a+1,a+n+1,a+n+2)]
    return np.array(V),np.array(C),np.array(T)
def iris(b,a):
    if b<.2: return (.03,.02,.06,.55)
    if b<.5: k=.75+.25*math.sin(a*14); return (.95*k,.62*k,.12*k,.6)
    if b<.56: return (.1,.05,.1,.55)
    return (.98,.95,.88,.7)
oV,oC,oT=sph(np.zeros(3),1,0,np.pi*.62,iris,28,22)
def pau(b,a): return (.86,.76,.6,.42) if b<np.pi*.44 else (.45,.3,.38,.45)
pV,pC,pT=sph(np.zeros(3),1.07,0,np.pi*.5,pau,24,10); pV=pV[:,[0,2,1]]*np.array([1,1,1]); pT=pT[:,::-1] # calotte vers +y
dV=[];dC=[];dT=[]
def dent(x,y,h,w): 
    b=len(dV); pts=[(-w,0,.0),(w,0,.0),(w*.8,-h,.0),(-w*.8,-h,.0),(-w,0,.06),(w,0,.06),(w*.8,-h,.05),(-w*.8,-h,.05)]
    for p in pts: dV.append((x+p[0],y+p[1],p[2])); dC.append((.97,.93,.8,.72))
    for f in((4,7,6,5),(0,1,2,3),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)): dT.extend([(b+f[0],b+f[1],b+f[2]),(b+f[0],b+f[2],b+f[3])])
for i in range(9): x=(i-4)*.105; dent(x,-.03*(x/.4)**2,.13 if i not in(3,4,5) else .16,.048)
bl=b'';vues=[];acc=[]
def pose(a,t,comp,tg=34962,**k):
    global bl; bl+=b'\0'*((4-len(bl)%4)%4); vues.append({'buffer':0,'byteOffset':len(bl),'byteLength':a.nbytes,**({'target':tg} if tg else {})}); bl+=a.tobytes(); acc.append({'bufferView':len(vues)-1,'componentType':comp,'count':len(a),'type':t,**k}); return len(acc)-1
def v3(V): V=V.astype('<f4'); return pose(V,'VEC3',5126,min=V.min(0).tolist(),max=V.max(0).tolist())
def n0(V,T): p=V[T]; n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); N=np.zeros_like(V); [np.add.at(N,T[:,k],n) for k in range(3)]; return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9)
mesh=[]; NB=nor(B); col=np.concatenate([C.reshape(-1,3),np.full((nl*nc,1),.62)],1)
mesh.append({'name':'lune','primitives':[{'attributes':{'POSITION':v3(B.reshape(-1,3)),'NORMAL':v3(NB),'COLOR_0':pose((col*255).round().astype('u1'),'VEC4',5121,normalized=True)},'indices':pose(F.astype('<u2').ravel(),'SCALAR',5123,34963),'targets':[{'POSITION':v3((c-B).reshape(-1,3)),'NORMAL':v3(nor(c)-NB)} for c in cibles]}],'weights':[0]*4})
for nom,V,C_,T_ in(('oeil',oV,oC,oT),('paupiere',pV,pC,pT),('dents',np.array(dV),np.array(dC),np.array(dT))): mesh.append({'name':nom,'primitives':[{'attributes':{'POSITION':v3(V),'NORMAL':v3(n0(V.astype(float),T_)),'COLOR_0':pose((C_*255).round().astype('u1'),'VEC4',5121,normalized=True)},'indices':pose(T_.astype('<u2').ravel(),'SCALAR',5123,34963)}]})
j={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[0,1,2,3]}],'nodes':[{'name':m['name'],'mesh':i} for i,m in enumerate(mesh)],'meshes':mesh,'accessors':acc,'bufferViews':vues,'buffers':[{'byteLength':len(bl)}]}
jb=json.dumps(j,separators=(',',':')).encode(); jb+=b' '*((4-len(jb)%4)%4); bl+=b'\0'*((4-len(bl)%4)%4); open('/home/claude/madmoon/web/assets/lune.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(jb)+len(bl))+struct.pack('<II',len(jb),0x4E4F534A)+jb+struct.pack('<II',len(bl),0x004E4942)+bl); print(len(F),(len(jb)+len(bl))//1024,'Ko')
