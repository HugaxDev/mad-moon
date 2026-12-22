"""Atelier : corps, habits et accessoires modelés sur le squelette Quaternius (T de repos, y en haut, face vers +z), peau pesée à la main, chaînes souples."""
import json,struct,math,numpy as np
REP=json.load(open('/home/claude/madmoon/src/anim/repos.json')); OS=REP['os']; R0=REP['repos']
def qm(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def hexa(h): return tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def nrm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-9)
class Perso:
    def __init__(s,nom,jambe=1,torse=1,epaule=1,bras=1,tete=1,taille=1):
        s.nom=nom; s.tri=[]; s.ch=[]; s.taille=taille; s.t={}
        for b in OS:
            t=np.array(R0[b]['t'],float); k={'calf_l':jambe,'calf_r':jambe,'foot_l':jambe,'foot_r':jambe,'spine_02':torse,'spine_03':torse,'neck_01':torse,'lowerarm_l':bras,'lowerarm_r':bras,'hand_l':bras,'hand_r':bras}.get(b,1)
            if b.startswith('upperarm'): t=t*np.array([epaule,epaule,1])
            if b=='pelvis': t=np.array([0,.05,t[2]-.829*(1-jambe)])
            s.t[b]=t*k
        s.M={}; s.J={}
        for b in OS:
            n=R0[b]; M=qm(n['r']); p=n['p']
            if p in s.M: s.J[b]=s.J[p]+s.M[p]@s.t[b]; s.M[b]=s.M[p]@M
            else: Rr=qm(R0['root']['r']); s.J[b]=Rr@s.t[b]; s.M[b]=Rr@M
        s.os=list(OS); s.H=s.J['Head']+np.array([0,.135,.018])
    def os_(s,n): return s.os.index(n)
    # chaîne souple : points du repos, os d'ancrage, réglages (raideur, poids)
    def chaine(s,nom,ancre,pts,raide=.25,g=1.,colle=None):
        n=len(pts)-1; ids=[]
        for i in range(n): s.os.append(f'{nom}_{i}'); s.J[f'{nom}_{i}']=np.array(pts[i],float); ids.append(f'{nom}_{i}')
        s.ch.append({'nom':nom,'ancre':ancre,'pts':[list(map(float,p)) for p in pts],'raide':raide,'g':g}); return ids
    # ajoute une surface : V sommets, F faces (3 ou 4), couleur (globale, par sommet ou par face), poids (dict ou liste de dicts)
    def ajoute(s,V,F,c,id,W,plat=False,crease=62):
        V=np.asarray(V,float); T=[];fc=[]
        for k,f in enumerate(F):
            for a in range(1,len(f)-1): T.append((f[0],f[a],f[a+1])); fc.append(k)
        T=np.array(T); P=V[T]; fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(fn,axis=1); ok=ar>1e-10; T,fn,ar=T[ok],fn[ok],ar[ok]; fc=np.array(fc)[ok]; fu=fn/ar[:,None]
        key=np.unique(np.round(V,4),axis=0,return_inverse=True)[1].ravel(); N=np.zeros((len(T),3,3))
        if plat: N[:]=fu[:,None]
        else:
            inc={}
            for i,t in enumerate(T):
                for v in t: inc.setdefault(key[v],[]).append(i)
            cs=math.cos(math.radians(crease))
            for i,t in enumerate(T):
                for j,v in enumerate(t):
                    l=inc[key[v]]; m=fu[l]@fu[i]>cs; N[i,j]=nrm((fn[l]*m[:,None]).sum(0))
        w1=isinstance(W,dict); c=np.asarray(c,float) if not callable(c) else c
        def poids(d):
            it=sorted(d.items(),key=lambda q:-q[1])[:4]; z=sum(q[1] for q in it) or 1; a=[s.os.index(q[0]) for q in it]+[0]*(4-len(it)); b=[q[1]/z for q in it]+[0]*(4-len(it)); return a,b
        pw=[poids(W)]*len(V) if w1 else [poids(d) for d in W]; ida=np.broadcast_to(np.asarray(id,float),(len(F),)) if np.ndim(id) else None
        for i,t in enumerate(T):
            for j,v in enumerate(t):
                col=c if c.ndim==1 else (c[v] if len(c)==len(V) else c[fc[i]]); a,b=pw[v]; s.tri.append((*V[v],*N[i,j],*col[:3],ida[fc[i]] if ida is not None else id,*a,*b))
    # loft : anneaux (centre, rayon u, rayon v), axes u et v
    def loft(s,an,U,Vv,c,id,W,n=14,ferme=(True,True),motif=None,exp=1.,ouvert=None):
        V=[];Wv=[];C=[]; U=np.asarray(U,float); Vv=np.asarray(Vv,float); m=len(an); uv=lambda k:(U,Vv) if U.ndim==1 else (U[k],Vv[k])
        for k,(o,ru,rv) in enumerate(an):
            u,v=uv(k)
            for i in range(n):
                a=2*math.pi*(i+(.5*(k%2) if motif=='losange' else 0))/n; ca,sa=math.cos(a),math.sin(a); q=(abs(ca)**exp)*(1 if ca>=0 else -1); r=(abs(sa)**exp)*(1 if sa>=0 else -1); V.append(np.asarray(o,float)+u*q*ru+v*r*rv); Wv.append(W if isinstance(W,dict) else W[k])
        F=[];fcol=[]; cl=isinstance(c,list)
        for k in range(m-1):
            for i in range(n):
                a,b=k*n+i,k*n+(i+1)%n; d,e=a+n,b+n
                if motif=='losange':
                    if k%2==0: F+=[(a,b,d),(b,e,d)]; fcol+=[(i+(k//2)*1)%3 if False else ((i*2+k)%6),((i*2+1+k+1)%6)]
                    else: F+=[(a,b,e),(a,e,d)]; fcol+=[((i*2+1+k)%6),((i*2+k+1)%6)]
                else: F.append((a,b,e,d))
        if ferme[0]: F.append(tuple(range(n))[::-1]); fcol.append(0)
        if ferme[1]: F.append(tuple((m-1)*n+i for i in range(n))); fcol.append(0)
        # sens des faces : vers l'extérieur
        F=s.sens(V,F,an)
        if motif=='losange': col=np.array([c[x%len(c)] for x in fcol])
        elif cl: col=np.array([c[k] for k in range(m) for _ in range(n)])
        else: col=np.asarray(c)
        s.ajoute(V,F,col,id,Wv)
    def sens(s,V,F,an):
        V=np.asarray(V); c=V.mean(0); vol=0
        for f in F:
            for a in range(1,len(f)-1): vol+=np.dot(V[f[0]]-c,np.cross(V[f[a]]-c,V[f[a+1]]-c))
        return F if vol>0 else [tuple(f[::-1]) for f in F]
    # tube le long d'une courbe
    def tube(s,pts,r,c,id,W,n=7,r2=None,plat=1.,bout=True):
        P=[np.asarray(p,float) for p in pts]; m=len(P); U=[];Vv=[];pu=None; an=[]
        for i,p in enumerate(P):
            t=nrm(P[min(i+1,m-1)]-P[max(i-1,0)]); 
            if pu is None: pu=nrm(np.cross(t,[0,1,0] if abs(t[1])<.92 else [1,0,0]))
            u=nrm(pu-t*np.dot(pu,t)); pu=u; U.append(u); Vv.append(np.cross(t,u)); q=(r[i] if isinstance(r,(list,tuple)) else r+((r2 if r2 is not None else r)-r)*i/(m-1)); an.append((p,q,q*plat))
        s.loft(an,np.array(U),np.array(Vv),c,id,W,n,(bout,bout))
    def boule(s,o,r,c,id,W,n=14,m=9,f=None):
        r=np.broadcast_to(np.asarray(r,float),(3,)); V=[];F=[]
        for j in range(m+1):
            for i in range(n): a=2*math.pi*i/n; b=math.pi*j/m; d=np.array([math.sin(b)*math.cos(a),math.cos(b),math.sin(b)*math.sin(a)]); q=d*r; q=f(q,d) if f else q; V.append(np.asarray(o,float)+q)
        for j in range(m):
            for i in range(n): a,b=j*n+i,j*n+(i+1)%n; F.append((a,b,b+n,a+n))
        s.ajoute(V,s.sens(V,F,None),c,id,W)
    def boite(s,o,d,c,id,W,rot=None,biseau=.0):
        x,y,z=np.asarray(d,float)/2; V=np.array([(a*x,b*y,e*z) for a in(-1,1) for b in(-1,1) for e in(-1,1)]); F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        if rot is not None: V=V@np.asarray(rot).T
        s.ajoute(V+np.asarray(o,float),s.sens(V,F,None),c,id,W,True)
    def plaque(s,pts,ep,c,id,W,M=None,o=(0,0,0)): # polygone (x,y) épaissi en z
        n=len(pts); P=np.array([(x,y,ep/2) for x,y in pts]+[(x,y,-ep/2) for x,y in pts]); ce=np.array([[*np.mean(pts,0),ep/2],[*np.mean(pts,0),-ep/2]]); V=np.concatenate([P,ce]); F=[]
        for i in range(n): j=(i+1)%n; F+=[(i,j,2*n),(n+j,n+i,2*n+1),(i,n+i,n+j,j)]
        if M is not None: V=V@np.asarray(M).T
        s.ajoute(V+np.asarray(o,float),s.sens(V,F,None),c,id,W,True)
    # étoffe : grille de points (colonnes x lignes) épaisse d'un cheveu, deux faces de couleurs différentes
    def etoffe(s,G,Wg,c1,c2,id,ep=.012,bord=None):
        G=np.asarray(G,float); nc,nl=G.shape[:2]; N=np.zeros_like(G)
        for i in range(nc):
            for j in range(nl): a=G[min(i+1,nc-1),j]-G[max(i-1,0),j]; b=G[i,min(j+1,nl-1)]-G[i,max(j-1,0)]; N[i,j]=nrm(np.cross(a,b))
        for sg,c in((1,c1),(-1,c2)):
            V=(G+N*ep*sg*.5).reshape(-1,3); F=[];ci=[]
            for i in range(nc-1):
                for j in range(nl-1): f=(i*nl+j,(i+1)*nl+j,(i+1)*nl+j+1,i*nl+j+1); F.append(f if sg>0 else f[::-1]); ci.append(bord if bord is not None and j==nl-2 else c)
            s.ajoute(V,F,np.array(ci),id+(.0 if sg>0 else .015),[Wg[i][j] for i in range(nc) for j in range(nl)])
    # ---- corps
    def bw(s,y): # poids du torse selon la hauteur
        J=s.J; n=['pelvis','spine_01','spine_02','spine_03','neck_01','Head']; h=[J['pelvis'][1]+.02,(J['spine_01'][1]+J['spine_02'][1])/2,(J['spine_02'][1]+J['spine_03'][1])/2,(J['spine_03'][1]+J['neck_01'][1])/2+.02,J['neck_01'][1]+.05,J['Head'][1]+.05]
        if y<=h[0]: return {'pelvis':1}
        for a in range(5):
            if y<=h[a+1]: t=(y-h[a])/(h[a+1]-h[a]); return {n[a]:1-t,n[a+1]:t}
        return {'Head':1}
    def torse(s,prof,c,id,n=16,**k): # prof : (hauteur relative au bassin 0 .. cou 1, rx, rz, z)
        y0,y1=s.J['pelvis'][1],s.J['neck_01'][1]; an=[((0,y0+(y1-y0)*h,z),rx,rz) for h,rx,rz,z in prof]; s.loft(an,(1,0,0),(0,0,1),c,id,[s.bw(a[0][1]) for a in an],n,**k)
    def bras(s,cote,r,c,id,t0=0,t1=1,n=10,m=9,**k): # r(t) avec t : 0 épaule, .5 coude, 1 poignet
        l='l' if cote>0 else 'r'; A,B,D=s.J['upperarm_'+l],s.J['lowerarm_'+l],s.J['hand_'+l]; an=[];W=[]
        for i in range(m):
            t=t0+(t1-t0)*i/(m-1); p=A+(B-A)*t*2 if t<.5 else B+(D-B)*(t-.5)*2; q=r(t)*(min(1,((t+.012)/.13)**.5) if t0==0 else 1); an.append((p,q,q*.95)); 
            e=np.clip((t-.42)/.16,0,1); e=e*e*(3-2*e); g=np.clip((.1-t)/.16,0,1); w={f'upperarm_{l}':(1-e)*(1-g),f'lowerarm_{l}':e,f'clavicle_{l}':g*(1-e)}; 
            if t>.94: w={f'lowerarm_{l}':.5,f'hand_{l}':.5}
            W.append(w)
        s.loft(an,(0,0,1),(0,1,0),c,id,W,n,**k)
    def main(s,cote,c,id,k=1.,doigts=True):
        l='l' if cote>0 else 'r'; o=s.J['hand_'+l]; W={f'hand_{l}':1}; x=lambda a,b,d:o+np.array([cote*a,b,d])*k
        s.boule(x(.055,-.002,.004),np.array([.062,.03,.05])*k,c,id,W,10,7); s.tube([x(.03,-.005,.045),x(.06,-.015,.075),x(.095,-.02,.08)],[.019*k,.017*k,.012*k],c,id,W,6)
        if doigts:
            for i in range(4): z=.036-.024*i; L=[.075,.085,.08,.062][i]; s.tube([x(.095,.0,z),x(.095+L*.55,-.012,z),x(.095+L,-.035,z)],[.016*k,.014*k,.010*k],c,id+.004*(i%2),W,6)
        else: s.boule(x(.12,-.012,.0),np.array([.045,.026,.046])*k,c,id,W,9,6)
    def jambe(s,cote,r,c,id,t0=0,t1=1,n=12,m=11,**k):
        l='l' if cote>0 else 'r'; A,B,D=s.J['thigh_'+l],s.J['calf_'+l],s.J['foot_'+l]; A=A+np.array([cote*.012,.03,0]); an=[];W=[]
        for i in range(m):
            t=t0+(t1-t0)*i/(m-1); p=A+(B-A)*t*2 if t<.5 else B+(D-B)*(t-.5)*2; q=r(t)*(min(1,((t+.05)/.16)**.6) if t0==0 else 1); q=(q,q); an.append((p,q[0],q[1])); e=np.clip((t-.42)/.16,0,1); e=e*e*(3-2*e); g=np.clip((.09-t)/.12,0,.6); w={f'thigh_{l}':(1-e)*(1-g),f'calf_{l}':e,'pelvis':g*(1-e)}
            if t>.95: w={f'calf_{l}':.6,f'foot_{l}':.4}
            W.append(w)
        s.loft(an,(1,0,0),(0,0,1),c,id,W,n,**k)
    def pied(s,cote,c,id,k=1.,semelle=(.08,.06,.08),pointe=0.,h=.12):
        l='l' if cote>0 else 'r'; f=s.J['foot_'+l]; x=f[0]; W1={f'foot_{l}':1}; W2={f'ball_{l}':.8,f'foot_{l}':.2}
        an=[((x,.075,-.10*k),.03*k,.045*k),((x,.075,-.075*k),.055*k,.066*k),((x,.08,-.02),.062*k,.075*k),((x,.066,.06*k),.06*k,.055*k),((x,.056,.13*k),.062*k,.046*k),((x,.05+pointe*.03,.19*k),.05*k,.038*k),((x,.045+pointe*.1,.23*k+pointe*.03),.02*k,.02*k)]
        s.loft(an,(1,0,0),(0,1,0),c,id,[W1,W1,W1,W1,W2,W2,W2],10); s.loft([((x,.012,-.1*k),.035*k,.013),((x,.012,-.06*k),.06*k,.013),((x,.012,.05*k),.058*k,.013),((x,.012,.14*k),.066*k,.013),((x,.012,.22*k),.03*k,.013)],(1,0,0),(0,1,0),semelle,id+.02,[W1,W1,W1,W2,W2],10); s.loft([((x,f[1]-.03,f[2]+.005),.062*k,.066*k),((x,f[1]+h,f[2]+.012),.066*k,.07*k)],(1,0,0),(0,0,1),c,id,[W1,{f'calf_{l}':1}],10)
    # ---- tête
    def tete(s,peau,id=.30,larg=1.,menton=1.,h=1.,oreille=True):
        o=s.H; W={'Head':1}; k=h; prof=[(-.158,.018,.02,.062),(-.15,.052*menton,.05,.05),(-.125,.085*menton,.082,.036),(-.09,.112*menton+.004,.112,.022),(-.045,.134,.138,.008),(.005,.146,.152,0),(.05,.15,.158,-.004),(.095,.143,.152,-.01),(.135,.118,.126,-.014),(.165,.075,.08,-.016),(.182,.02,.02,-.016)]
        s.loft([((0,o[1]+y*k,o[2]+z),rx*larg,rz) for y,rx,rz,z in prof],(1,0,0),(0,0,1),peau,id,W,20); s.loft([((0,s.J['neck_01'][1]-.03,-.008),.062,.062),((0,o[1]-.1,.0),.056,.06)],(1,0,0),(0,0,1),peau,id,[s.bw(s.J['neck_01'][1]),W],12)
        if oreille:
            for sg in(-1,1): s.boule(o+np.array([sg*.15*larg,-.01,-.015]),(.016,.036,.024),peau,id+.01,W,8,6)
    def visage(s,iris,cil,sourcil,nez=(.022,.03,.03),peau=(1,.8,.65),bouche=(.55,.18,.18),sourire=.01,oeil=1.,fache=0.,larg=1.,moust=None):
        o=s.H; W={'Head':1}; f=lambda x,y,z:o+np.array([x*larg,y,z])
        for sg in(-1,1):
            s.boule(f(sg*.056,.012,.128),(.034*oeil,.036*oeil,.02),(.98,.97,.94),.33,W,12,8); s.boule(f(sg*.053,.010,.1415),(.0185*oeil,.024*oeil,.011),iris,.36,W,10,7); s.boule(f(sg*.053,.010,.1495),(.0095*oeil,.0125*oeil,.006),(.05,.03,.08),.39,W,8,5); s.boule(f(sg*.047,.021,.153),(.005,.006,.003),(1,1,1),1.,W,6,4)
            s.tube([f(sg*.022,.024+.03*oeil*.55-fache*.012,.143),f(sg*.055,.026+.034*oeil*.75,.146),f(sg*.092,.016+.02*oeil,.125),f(sg*.103,.02,.112)],[.0045,.0075,.0065,.002],cil,.41,W,5)
            if sourcil is not None: s.tube([f(sg*.02,.072-fache*.022,.147),f(sg*.058,.082,.142),f(sg*.1,.072+fache*.01,.112)],[.011,.0105,.003],sourcil,.43,W,6)
        s.loft([(f(0,.03,.145),.008,.008),(f(0,-.005,.158),nez[0]*.62,nez[2]*.6),(f(0,-.03,.163),nez[0],nez[2]*.8),(f(0,-.046,.148),nez[0]*.75,.01)],(1,0,0),(0,0,1),lerp(peau,(.9,.4,.35),.18),.31,W,9)
        s.tube([f(-.04,-.078+sourire*1.3,.131),f(-.02,-.084+sourire*.2,.142),f(0,-.086,.146),f(.02,-.084+sourire*.2,.142),f(.042,-.078+sourire*1.9,.13)],[.002,.0055,.006,.0055,.002],bouche,.45,W,5)
    def meche(s,pts,r,c,id,W={'Head':1},c2=None,n=6,plat=.6): # mèche de cheveux effilée
        m=len(pts); rs=[r*(.7+.3*math.sin(math.pi*min(1,i/(m-1)*1.3)))*(1-(i/(m-1))**2.2)+.001 for i in range(m)]; s.tube(pts,rs,[lerp(c,c2,(i/(m-1))**1.3) for i in range(m)] if c2 else c,id,W,n,plat=plat)
    def basque(s,chs,pts,c1,c2,id,W0,bord=None,lignes=2): # étoffe pendue à plusieurs chaînes ; pts = ligne du haut
        G=[];Wg=[]
        for i,ch in enumerate(chs):
            C=next(q for q in s.ch if q['nom']==ch); P=[np.array(p) for p in C['pts']]; col=[];w=[]
            for j in range(len(P)-1):
                for e in range(lignes): t=e/lignes; col.append(P[j]+(P[j+1]-P[j])*t); w.append({f'{ch}_{j}':1.} if j or e else dict(W0) if W0 else {f'{ch}_0':1.})
            col.append(P[-1]); w.append({f'{ch}_{len(P)-2}':1.}); G.append(col); Wg.append(w)
        # colonnes intermédiaires
        G2=[];W2=[]
        for i in range(len(G)-1):
            for e in range(3): t=e/3; G2.append([a+(b-a)*t for a,b in zip(G[i],G[i+1])]); W2.append([{**{k:v*(1-t) for k,v in a.items()},**{k:v*t+(a.get(k,0)*(1-t)) for k,v in b.items()}} for a,b in zip(Wg[i],Wg[i+1])])
        G2.append(G[-1]); W2.append(Wg[-1]); s.etoffe(G2,W2,c1,c2,id,.014,bord)
def ecrit(persos,chemin):
    bl=b''; vues=[];acc=[];mesh=[];noeuds=[]
    def pose(a,t,comp,cible=34962,**k):
        nonlocal bl
        bl+=b'\0'*((4-len(bl)%4)%4); vues.append({'buffer':0,'byteOffset':len(bl),'byteLength':a.nbytes,'target':cible}); bl+=a.tobytes(); acc.append({'bufferView':len(vues)-1,'componentType':comp,'count':len(a),'type':t,**k}); return len(acc)-1
    for p in persos:
        T=np.array(p.tri,dtype=np.float64); T[:,:3]=np.round(T[:,:3],4); T[:,3:6]=np.round(T[:,3:6],2); T[:,6:10]=np.round(T[:,6:10],3); T[:,14:]=np.round(T[:,14:],2); U,inv=np.unique(T,axis=0,return_inverse=True); P=U[:,:3].astype('<f4'); N=np.clip(np.round(U[:,3:6]*127),-127,127).astype('i1'); N=np.concatenate([N,np.zeros((len(N),1),'i1')],1); C=np.clip(np.round(U[:,6:10]*255),0,255).astype('u1'); J=U[:,10:14].astype('u1'); W=U[:,14:]; W=W/W.sum(1,keepdims=True); W=np.round(W*255).astype(int); W[:,0]+=255-W.sum(1); W=W.astype('u1')
        a={'POSITION':pose(P,'VEC3',5126,min=P.min(0).tolist(),max=P.max(0).tolist()),'COLOR_0':pose(C,'VEC4',5121,normalized=True),'JOINTS_0':pose(J,'VEC4',5121),'WEIGHTS_0':pose(W,'VEC4',5121,normalized=True)}
        vues.append({'buffer':0,'byteOffset':len(bl)+(4-len(bl)%4)%4,'byteLength':N.nbytes,'byteStride':4,'target':34962}); bl+=b'\0'*((4-len(bl)%4)%4)+N.tobytes(); acc.append({'bufferView':len(vues)-1,'componentType':5120,'count':len(N),'type':'VEC3','normalized':True}); a['NORMAL']=len(acc)-1
        i=pose(inv.ravel().astype('<u2' if len(U)<65536 else '<u4'),'SCALAR',5123 if len(U)<65536 else 5125,34963); mesh.append({'name':p.nom,'primitives':[{'attributes':a,'indices':i}]}); noeuds.append({'name':p.nom,'mesh':len(mesh)-1,'extras':{'os':p.os,'t':{b:[round(float(v),4) for v in p.t[b]] for b in OS},'J':{b:[round(float(v),4) for v in p.J[b]] for b in p.os},'M':{b:[round(float(v),4) for v in p.M[b].ravel()] for b in OS},'ch':p.ch,'taille':p.taille}})
        print(p.nom,len(T)//3,'tri',len(U),'som',len(p.os),'os')
    j={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':list(range(len(noeuds)))}],'nodes':noeuds,'meshes':mesh,'accessors':acc,'bufferViews':vues,'buffers':[{'byteLength':len(bl)}],'extras':{'rot':{b:R0[b]['r'] for b in OS+['root']},'par':{b:R0[b]['p'] for b in OS}}}
    jb=json.dumps(j,separators=(',',':')).encode(); jb+=b' '*((4-len(jb)%4)%4); bl+=b'\0'*((4-len(bl)%4)%4); open(chemin,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(jb)+8+len(bl))+struct.pack('<II',len(jb),0x4E4F534A)+jb+struct.pack('<II',len(bl),0x004E4942)+bl); print(chemin,(28+len(jb)+len(bl))//1024,'Ko')
