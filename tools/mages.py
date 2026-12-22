"""Les dix mages et le golem, cousus dans l'atelier. python3 tools/mages.py -> web/assets/mages.glb"""
import sys,math,random,numpy as np; sys.path.insert(0,'/home/claude/madmoon/tools')
from couture import *
from math import sin,cos,pi
PEAU=hexa('#f2c39b'); PEAU2=hexa('#c98a5e'); PEAU3=hexa('#8a5638'); PEAUB=hexa('#f6ece2'); NOIR=hexa('#241a2b'); NOIR2=hexa('#3a2d44'); OR=hexa('#e0a53a'); LAIT=hexa('#c98b32'); BLANC=hexa('#f4ecdc'); T={'Head':1}; S3={'spine_03':1}; BA={'pelvis':1}
def Rx(a): return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def Ry(a): return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def Rz(a): return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
def bottes(p,c,sem,haut=.42,k=1.05,rev=None,r=.066,**kw):
    for s in(-1,1):
        p.pied(s,c,.50,k,sem,**kw); f=p.J['foot_l'][1]; g=p.J['calf_l'][1]; n=5; l='l' if s>0 else 'r'; x=p.J['foot_l'][0]*s
        an=[((x,f+.06+(haut-.06)*i/n*1.0,p.J['foot_l'][2]+.012+.03*i/n),r+.012*i/n,r+.014*i/n) for i in range(n+1)]; p.loft(an,(1,0,0),(0,0,1),c,.50,{f'calf_{l}':1},12)
        if rev: q=an[-1][0]; p.loft([((q[0],q[1]-.05,q[2]),r+.022,r+.024),((q[0],q[1]+.03,q[2]),r+.034,r+.036),((q[0],q[1]+.03,q[2]),r+.012,r+.014)],(1,0,0),(0,0,1),rev,.53,{f'calf_{l}':1},12)
def anneau(p,o,r,e,c,id,W,U=(1,0,0),V=(0,0,1),n=18,rv=None): # tore
    U=np.array(U,float); V=np.array(V,float); A=np.cross(U,V); pts=[np.array(o)+U*cos(a)*r+V*sin(a)*(rv or r) for a in [i*2*pi/n for i in range(n+1)]]; p.tube(pts,e,c,id,W,7,bout=False)
def ceinture(p,y,rx,rz,h,c,id,W=None,z=0,boucle=None):
    p.loft([((0,y-h/2,z),rx,rz),((0,y+h/2,z),rx*.985,rz*.985)],(1,0,0),(0,0,1),c,id,W or p.bw(y),18)
    if boucle: p.boite((0,y,z+rz+.008),(.07,h*1.15,.02),boucle,id+.03,W or p.bw(y))
def lunettes(p,y,c,v,k=1.): 
    o=p.H; 
    for s in(-1,1): q=o+np.array([s*.062,y,.125*k+.005]); p.boule(q,(.047,.04,.022),c,.63,T,12,6); p.boule(q+np.array([0,.0,.013]),(.034,.029,.017),v,1. if v[0]>.98 else .66,T,10,6)
    p.loft([((0,o[1]+y-.013,o[2]),.156,.162),((0,o[1]+y+.013,o[2]),.156,.162)],(1,0,0),(0,0,1),NOIR,.58,T,18)
def Y(p,f): return p.J['pelvis'][1]+(p.J['neck_01'][1]-p.J['pelvis'][1])*f
P=[]
# ------------------------------------------------------------------ BLAISE
p=Perso('blaise',jambe=1.04,epaule=1.02); R1=hexa('#d8392b'); R2=hexa('#8f1f26'); CH=hexa('#ff6a1c'); CH2=hexa('#ffd34a')
p.torse([(-.12,.135,.1,.0),(0,.142,.108,.0),(.12,.12,.095,.005),(.3,.112,.088,.012),(.5,.138,.102,.01),(.7,.158,.112,.0),(.86,.15,.1,-.01),(.97,.075,.07,-.012)],PEAU2,.30,18)
for i,h in enumerate((.36,.44,.52,.6)): y=Y(p,h); p.loft([((0,y-.028,.008),.118+.018*i*.8,.096+.008*i),((0,y+.03,.008+.004*(i%2)),.126+.018*i*.8,.1+.008*i)],(1,0,0),(0,0,1),NOIR if i%2 else NOIR2,.55+.01*i,p.bw(y),18)
for s in(-1,1): p.jambe(s,lambda t:.094-.036*t if t<.5 else .076-.012*(t-.5)*2,NOIR2,.47); p.tube([(s*(.012+.182),.9,0),(s*.192,.55,0),(s*.17,.3,-.01)],.009,OR,.62,[{'thigh_l' if s>0 else 'thigh_r':1},{'calf_l' if s>0 else 'calf_r':.6,'thigh_l' if s>0 else 'thigh_r':.4},{'calf_l' if s>0 else 'calf_r':1}],5)
bottes(p,NOIR,R1,.34,1.08,NOIR2); ceinture(p,Y(p,.06),.15,.118,.075,NOIR,.57,boucle=OR)
# veste ouverte : deux pans + dos
def veste(p,c1,c2,id,haut=.95,bas=.02,rx=.172,rz=.128,ouv=.55,n=16,rev=None):
    G=[];W=[]
    for i in range(n+1):
        a=pi/2+ouv+(2*pi-2*ouv)*i/n; col=[];w=[]
        for j in range(8): h=bas+(haut-bas)*j/7; y=Y(p,h); k=1-.42*max(0,(h-.78)/.2)**1.6-(.14*sin(pi*min(1,max(0,(h-.0)/.55)))); zz=.0 if h<.5 else -.006; col.append((cos(a)*rx*k,y,sin(a)*rz*k+zz)); w.append(p.bw(y))
        G.append(col); W.append(w)
    p.etoffe(G,W,c1,c2,id,.02)
    if rev:
        for s,k in((1,0),(-1,n)): 
            Q=[np.array(G[k][j])+np.array([s*.006,0,.014]) for j in range(8)]; Q2=[np.array(G[k][j])+np.array([s*(.05*sin(pi*min(1,max(0,j-1.5)/5.5))+.004),0,.016-.012*(j>5)]) for j in range(8)]; p.etoffe([Q,Q2],[W[k],W[k]],rev,rev,id+.04,.014)
    return G,W
veste(p,R1,R2,.40,rev=R2)
for s in(-1,1):
    p.bras(s,lambda t:.066-.012*t if t<.5 else .058+.012*(t-.5),R1,.40,0,.72); p.bras(s,lambda t:.047-.01*(t-.7)*3,NOIR2,.56,.68,1); p.main(s,PEAU2,.31,1.12); l='l' if s>0 else 'r'; q=p.J['lowerarm_'+l]+(p.J['hand_'+l]-p.J['lowerarm_'+l])*.42; p.loft([((q[0]-s*.03,q[1],q[2]),.07,.068),((q[0]+s*.03,q[1],q[2]),.074,.072)],(0,0,1),(0,1,0),OR,.62,{f'lowerarm_{l}':1},12)
    c=p.chaine('basque_'+l,'pelvis',[(s*.13,Y(p,.03),-.075),(s*.16,.72,-.13),(s*.17,.5,-.17),(s*.16,.3,-.19)],.2); c2=p.chaine('milieu_'+l,'pelvis',[(s*.02,Y(p,.03),-.125),(s*.03,.72,-.16),(s*.05,.5,-.2),(s*.075,.24,-.22)],.2)
    p.basque([f'basque_{l}',f'milieu_{l}'],None,R1,CH,.40,None,CH2)
E=p.chaine('echarpe','spine_03',[(0,1.44,-.09),(.03,1.3,-.2),(.05,1.13,-.25),(.04,.95,-.28)],.12); p.loft([((0,1.40,.0),.115,.1),((0,1.44,.005),.13,.115),((0,1.485,.004),.112,.105),((0,1.5,0),.08,.08)],(1,0,0),(0,0,1),NOIR,.56,{'spine_03':.5,'neck_01':.5},16)
C=p.ch[-1]['pts']; p.etoffe([[np.array(q)+np.array([dx,0,0]) for q in C] for dx in(-.06,.06)],[[{'echarpe_0':1},{'echarpe_1':1},{'echarpe_2':1},{'echarpe_2':1}]]*2,NOIR,NOIR2,.56,.02)
p.tete(PEAU2,menton=.98); p.visage(hexa('#ff8a1c'),NOIR,hexa('#b8431a'),peau=PEAU2,sourire=.018,fache=.6)
random.seed(3); o=p.H
p.boule(o+np.array([0,.045,-.022]),(.162,.158,.165),CH,.44,T,16,9,f=lambda q,d:q*(1 if d[1]>-.25 or d[2]<-.1 else .9)*(1 if not(d[2]>.35 and d[1]<.45) else .84))
for i in range(26):
    a=i*2.399; r=.135*math.sqrt((i+.5)/26); x,z=cos(a)*r,sin(a)*r-.02; h=.30-.55*r+random.uniform(-.03,.06); b=o+np.array([x,.1+.05*(1-r/.14),z]); av=np.array([x*1.5+random.uniform(-.03,.03),0,z*1.1-.06]); p.meche([b,b+np.array([av[0]*.5,h*.38,av[2]*.3]),b+np.array([av[0]*.95+.02*sin(i),h*.72,av[2]*.8]),b+np.array([av[0]*.8-.02*sin(i),h,av[2]*1.1])],.05,CH,.44+.012*(i%3),c2=CH2,n=6)
for s in(-1,1): p.meche([o+np.array([s*.12,.09,.09]),o+np.array([s*.155,.04,.1]),o+np.array([s*.15,-.03,.1])],.026,CH,.45,c2=CH2)
lunettes(p,.1,OR,(1.,.75,.25)); P.append(p)
# ------------------------------------------------------------------ ONDINE
p=Perso('ondine',jambe=1.02,epaule=.93); E1=hexa('#0f5b6b'); E2=hexa('#17818c'); E3=hexa('#0b3f50'); EC=hexa('#7ce0d3'); CV=hexa('#1fa7a0'); CV2=hexa('#8ff0dc')
p.torse([(-.12,.14,.105,-.002),(0,.15,.114,-.004),(.14,.118,.092,.002),(.3,.098,.08,.01),(.46,.112,.092,.014),(.62,.138,.118,.016),(.74,.138,.108,.004),(.88,.125,.09,-.01),(.97,.066,.062,-.012)],E1,.46,18)
p.loft([((0,Y(p,.22),.006),.108,.09),((0,Y(p,.34),.01),.102,.086),((0,Y(p,.5),.014),.122,.102),((0,Y(p,.58),.016),.137,.116)],(1,0,0),(0,0,1),E3,.49,[p.bw(Y(p,h)) for h in(.22,.34,.5,.58)],18)
for h in(.24,.33,.42,.51): p.boule((0,Y(p,h),.1+.012*(h>.4)),.012,OR,.62,p.bw(Y(p,h)),8,5)
for s in(-1,1): p.tube([(s*.09,Y(p,.6),.115),(s*.075,Y(p,.4),.1),(s*.09,Y(p,.18),.095)],.007,OR,.62,[p.bw(Y(p,h)) for h in(.6,.4,.18)],5)
for s in(-1,1):
    l='l' if s>0 else 'r'; p.jambe(s,lambda t:.092-.034*t if t<.5 else .075-.022*(t-.5)*2,E1,.46); p.pied(s,E3,.5,1.,OR); f=p.J['foot_l']; g=p.plaque([(-.045,0),(-.1,.17),(-.05,.2),(-.025,.17),(0,.215),(.025,.17),(.05,.2),(.1,.17),(.045,0)],.018,E2,.48,{f'ball_{l}':1},Rx(pi/2),(s*f[0],.03,.13)); 
    for y in(.3,.5): p.loft([((s*f[0],y,-.012),.072-.0*y,.072),((s*f[0],y+.035,-.012),.074,.074)],(1,0,0),(0,0,1),OR,.62,{f'calf_{l}':1},14)
    p.bras(s,lambda t:.052-.01*t if t<.5 else .044,E1,.46,0,.62); p.bras(s,lambda t:.058+.012*(t-.6)*2,E3,.5,.6,.99); p.main(s,E3,.5,1.12); q=p.J['lowerarm_'+l]+(p.J['hand_'+l]-p.J['lowerarm_'+l])*.9; p.loft([((q[0]-s*.02,q[1],q[2]),.066,.064),((q[0]+s*.02,q[1],q[2]),.066,.064)],(0,0,1),(0,1,0),OR,.62,{f'lowerarm_{l}':1},12); p.boule(p.J['upperarm_'+l]+np.array([s*.012,.018,0]),(.085,.07,.085),OR,.62,{f'upperarm_{l}':.6,f'clavicle_{l}':.4},14,8,f=lambda q,d:q if d[1]>-.25 else q*np.array([1,.2,1]))
p.loft([((0,1.40,-.004),.17,.145),((0,1.425,-.004),.185,.158),((0,1.455,-.002),.17,.15),((0,1.475,0),.148,.14),((0,1.5,0),.15,.142),((0,1.505,0),.12,.115)],(1,0,0),(0,0,1),OR,.62,S3,22)
for i in range(8): a=i*pi/4+pi/8; p.boule((cos(a)*.168,1.438,sin(a)*.146),.016,LAIT,.65,S3,8,5)
for s in(-1,1): p.tube([(s*.05,1.2,-.16),(s*.05,1.42,-.16)],.045,LAIT,.65,S3,10); p.boule((s*.05,1.43,-.16),.045,OR,.62,S3,10,6); p.tube([(s*.05,1.46,-.16),(s*.09,1.5,-.12),(s*.13,1.46,-.04)],.013,NOIR,.55,S3,6)
for i,a in enumerate((-1.9,-1.15,-.45,.25,.95,1.7)): # jupe-nageoire
    x,z=sin(a)*.145,-cos(a)*.112; p.chaine(f'jupe_{i}','pelvis',[(x,Y(p,.05),z),(x*1.45,.78,z*1.5),(x*1.75,.6,z*1.85),(x*1.9,.42+.08*(i%2),z*2.05)],.22)
p.basque([f'jupe_{i}' for i in range(6)],None,E2,EC,.48,None,EC); ceinture(p,Y(p,.05),.156,.12,.05,OR,.62)
p.tete(PEAU3,menton=.9,larg=.97); p.visage(hexa('#22c5b5'),NOIR,hexa('#0c4a4f'),peau=PEAU3,oeil=1.08,sourire=.012,bouche=hexa('#8c2f3a')); o=p.H; random.seed(5)
p.boule(o+np.array([0,.035,-.024]),(.17,.168,.172),CV,.44,T,18,10,f=lambda q,d:q*(.8 if d[2]>.3 and d[1]<.42 else 1))
for i in range(15): a=pi*(.02+.96*i/14)+pi; b=o+np.array([cos(a)*.15,.02,sin(a)*.14-.02]); e=np.array([cos(a)*.21,-.2-.03*(i%2),sin(a)*.2-.03]); p.meche([b+np.array([0,.09,0]),b+np.array([cos(a)*.03,-.02,sin(a)*.02]),o+e*np.array([1.02,.62,1]),o+e+np.array([-.03*cos(a),-.01,-.03*sin(a)])],.05,CV,.44+.012*(i%3),{'Head':.75,'neck_01':.25} if i%5==2 else T,CV2)
for x0,x1 in((.02,-.12),(.04,-.07),(.05,.1),(.06,.14),(.03,-.155)): p.meche([o+np.array([x0,.19,.04]),o+np.array([(x0+x1)*.55,.15,.14]),o+np.array([x1*.98,.075,.142]),o+np.array([x1*1.06,.01,.1])],.036,CV,.45,c2=CV2)
P.append(p)
# ------------------------------------------------------------------ NIVÔSE
p=Perso('nivose',jambe=1.1,epaule=1.0); G1=hexa('#a9d6ee'); G2=hexa('#5f9fd0'); G3=hexa('#e9f6fb'); G4=hexa('#3b5f94'); AR=hexa('#cfd8e6')
p.torse([(-.12,.13,.1,0),(0,.138,.105,0),(.15,.12,.094,.004),(.32,.114,.09,.01),(.55,.142,.108,.008),(.75,.156,.112,-.002),(.88,.138,.095,-.012),(.97,.07,.066,-.012)],G1,.44,18)
for s in(-1,1):
    l='l' if s>0 else 'r'; p.jambe(s,lambda t:.086-.03*t if t<.5 else .071-.02*(t-.5)*2,BLANC,.42); 
    for i in range(4): y=Y(p,.3+.14*i); p.tube([(s*.02,y,.1+.012*sin(i)),(s*.085,y+.012,.092)],.009,AR,.66,p.bw(y),5); p.boule((s*.09,y+.012,.094),.015,AR,.67,p.bw(y),8,5)
    p.bras(s,lambda t:.062-.012*t if t<.5 else .054+.022*(t-.5)*2,G1,.44,0,.93); p.bras(s,lambda t:.08,G3,.52,.8,.93); p.main(s,NOIR2,.55,1.08); q=p.J['upperarm_'+l]
    p.loft([((q[0]-s*.05,q[1]+.05,q[2]),.075,.03),((q[0]+s*.05,q[1]+.05,q[2]),.085,.03)],(0,0,1),(0,1,0),AR,.66,{f'clavicle_{l}':.6,f'upperarm_{l}':.4},12)
    for i in range(6): b=q+np.array([s*(.0+.02*(i%3)),.07,-.07+.028*i]); p.tube([b,b+np.array([s*(.03+.02*(i%2)),.07+.045*((i*7)%3),-.03+.012*i])],[.022,.001],G3,.68,{f'clavicle_{l}':.6,f'upperarm_{l}':.4},5)
bottes(p,AR,G4,.40,1.02,G3)
for s in(-1,1): f=p.J['foot_l']; l='l' if s>0 else 'r'; p.plaque([(-.13,0),(.27,0),(.32,.035),(.3,.035),(.26,.012),(-.12,.012)],.014,G3,.7,{f'foot_{l}':1},Ry(-pi/2)@np.eye(3),(s*f[0],-.012,0))
for i,(a,L) in enumerate(((-2.45,.3),(-1.7,.24),(-.9,.2),(-.28,.18),(.28,.18),(.9,.2),(1.7,.24),(2.45,.3))): x,z=sin(a)*.15,-cos(a)*.115; p.chaine(f'pan_{i}','pelvis',[(x,Y(p,.1),z),(x*1.25,.8,z*1.28),(x*1.5,.55,z*1.55),(x*1.65,L,z*1.8)],.24)
p.basque([f'pan_{i}' for i in range(8)],None,G1,G4,.44,None,G3); ceinture(p,Y(p,.1),.152,.118,.06,G4,.57,boucle=AR)
for i in range(16): a=i*2*pi/16; q=np.array([cos(a)*.135,1.425+.012*sin(a*3)-.03*sin(a),sin(a)*.11-.012]); p.boule(q,(.052,.045,.05),G3,.42+.012*(i%2),{'spine_03':.8,'neck_01':.2},9,6)
p.tete(PEAUB,menton=.86,larg=.94,h=1.03); p.visage(hexa('#59c2f2'),hexa('#3f6a9c'),hexa('#b7dcee'),peau=PEAUB,oeil=.88,fache=.5,sourire=-.004,bouche=hexa('#b8707c')); o=p.H; HA=hexa('#eef8fd'); HB=hexa('#9fd0ea')
p.boule(o+np.array([0,.042,-.022]),(.158,.16,.166),HA,.46,T,18,10,f=lambda q,d:q*(.8 if d[2]>.3 and d[1]<.5 else 1))
for x0,x1,y1 in((.03,.13,-.02),(.02,.15,-.1),(-.01,-.12,.02),(0,-.15,-.06),(.04,.09,.06),(-.02,-.07,.07)): p.meche([o+np.array([x0,.19,.02]),o+np.array([(x0+x1)*.55,.16,.13]),o+np.array([x1,.075,.13]),o+np.array([x1*1.08,y1,.09])],.034,HA,.46,c2=HB)
c=p.chaine('queue','Head',[(0,o[1]+.08,-.17),(0,o[1]-.05,-.27),(0,o[1]-.25,-.31),(0,o[1]-.48,-.32),(0,o[1]-.72,-.3)],.16); C=p.ch[-1]['pts']; p.boule((0,o[1]+.085,-.165),(.045,.045,.035),AR,.66,T,10,6)
for k in range(5): d=np.array([(k-2)*.022,0,.012*(k%2)]); p.tube([np.array(C[0])+d*.5]+[np.array(q)+d*(1.2-.2*i) for i,q in enumerate(C[1:])],[.03,.05,.045,.035,.004],HA if k%2 else HB,.46+.01*(k%2),[T,{'queue_1':1},{'queue_2':1},{'queue_3':1},{'queue_3':1}],7)
P.append(p)
# ------------------------------------------------------------------ PIERROT
p=Perso('pierrot',jambe=.96,torse=1.08,epaule=1.28,bras=1.06,taille=1.1); B1=hexa('#f3ecdf'); B2=hexa('#d9cfc4'); PI=hexa('#c99b5b'); PI2=hexa('#a4753f'); PI3=hexa('#e4c184')
p.torse([(-.16,.2,.165,0),(-.05,.235,.19,.004),(.12,.25,.205,.012),(.35,.245,.2,.014),(.6,.24,.185,.005),(.78,.235,.17,-.006),(.9,.19,.135,-.012),(.98,.09,.085,-.012)],B1,.42,20)
for i in range(3): y=Y(p,.16+.26*i); p.boule((0,y,.215-.012*i),.042,NOIR,.55,p.bw(y),12,8)
for s in(-1,1):
    l='l' if s>0 else 'r'; p.jambe(s,lambda t:.125+.02*sin(t*pi)-.0*t,B1,.43,0,.9); p.loft([((s*p.J['foot_l'][0],.17,-.02),.125,.125),((s*p.J['foot_l'][0],.2,-.02),.14,.14),((s*p.J['foot_l'][0],.235,-.018),.12,.12)],(1,0,0),(0,0,1),B2,.46,{f'calf_{l}':1},16); p.pied(s,NOIR,.5,1.25,NOIR2)
    p.bras(s,lambda t:.095+.035*min(1,t*2.2),B1,.42,0,.56); q0,q1=p.J['lowerarm_'+l],p.J['hand_'+l]; W={f'lowerarm_{l}':1}; H={f'hand_{l}':1}; random.seed(8 if s>0 else 9)
    p.loft([((q0[0]+s*.0,q0[1],q0[2]),.13,.125),((q0[0]+s*.03,q0[1],q0[2]),.155,.15),((q0[0]+s*.055,q0[1],q0[2]),.12,.115)],(0,0,1),(0,1,0),B2,.46,{f'lowerarm_{l}':.7,f'upperarm_{l}':.3},14)
    roc=lambda q,d,k=.14:q*(1+k*(math.floor(3.1*sin(d[0]*5+d[1]*3))+math.floor(2.7*cos(d[2]*4+d[1]*4)))/6)
    p.boule(q0+(q1-q0)*.42,(.15,.105,.11),PI,.38,W,9,6,f=roc); p.boule(q0+(q1-q0)*.9,(.115,.12,.13),PI2,.40,{f'lowerarm_{l}':.6,f'hand_{l}':.4},9,6,f=roc); p.boule(q1+np.array([s*.11,-.005,0]),(.125,.115,.135),PI,.38,H,9,6,f=roc)
    for i in range(4): z=.085-.057*i; p.boule(q1+np.array([s*.2,-.02,z]),(.055,.052,.033),PI3 if i%2 else PI,.36+.01*i,H,7,5,f=roc); p.boule(q1+np.array([s*.215,-.075,z]),(.036,.045,.03),PI2,.40,H,7,5,f=roc)
    p.boule(q1+np.array([s*.09,-.05,.135]),(.06,.045,.04),PI3,.36,H,7,5,f=roc)
    for a,b in(((.3,.5),(.55,.62)),((.62,.35),(.8,.7))): A=q0+(q1-q0)*a[0]; p.tube([A+np.array([0,.105*a[1]*1.6,.06]),q0+(q1-q0)*b[0]+np.array([0,.105*b[1]*1.4,.075])],.009,(1.,.72,.2),1.,W,4)
for k,(r,y,n) in enumerate(((.27,1.545,26),(.22,1.585,22))): # fraise plissée
    V=[];F=[]; dy=p.J['neck_01'][1]-1.488
    for i in range(n*2): a=i*pi/n; w=.028 if i%2 else -.028; V+=[(cos(a)*.085,y+dy-.03,sin(a)*.085-.01),(cos(a)*r,y+dy-.05+w,sin(a)*r*.92-.01),(cos(a)*r,y+dy-.05+w-.02,sin(a)*r*.92-.01),(cos(a)*.085,y+dy-.07,sin(a)*.085-.01)]
    m=n*2
    for i in range(m): j=(i+1)%m; F+=[(i*4,i*4+1,j*4+1,j*4),(i*4+1,i*4+2,j*4+2,j*4+1),(i*4+2,i*4+3,j*4+3,j*4+2)]
    p.ajoute(V,p.sens(V,F,None),B1 if k else B2,.44+.02*k,{'neck_01':.5,'spine_03':.5},True)
p.tete(hexa('#faf6ee'),larg=1.08,menton=1.12); p.visage(NOIR2,NOIR,None,peau=hexa('#faf6ee'),oeil=1.05,sourire=-.016,bouche=hexa('#b0202c'),larg=1.05); o=p.H
for s in(-1,1): p.tube([o+np.array([s*.03,.105,.142]),o+np.array([s*.06,.095,.14]),o+np.array([s*.095,.07,.122])],[.004,.009,.003],NOIR,.55,T,5)
p.boule(o+np.array([-.068,-.045,.132]),(.012,.022,.008),NOIR,.55,T,8,6,f=lambda q,d:q*np.array([1-.6*max(0,d[1]),1,1]))
p.boule(o+np.array([0,.055,-.02]),(.166,.152,.168),NOIR,.55,T,18,10,f=lambda q,d:q*(.82 if d[2]>.2 and d[1]<.5 else 1)); P.append(p)
# ------------------------------------------------------------------ VOLTA
p=Perso('volta',jambe=1.0,epaule=.92); V1=hexa('#5b2f97'); V2=hexa('#34195c'); J1=hexa('#ffd92e'); J2=hexa('#ff9d1e'); CU=hexa('#d9803f')
p.torse([(-.12,.136,.104,-.002),(0,.146,.112,-.004),(.14,.116,.09,.002),(.28,.097,.08,.01),(.4,.1,.084,.012)],PEAU,.30,18); p.torse([(.36,.103,.087,.013),(.5,.118,.1,.016),(.64,.136,.116,.016),(.76,.134,.104,.002),(.9,.112,.082,-.01),(.96,.07,.064,-.012)],NOIR,.55,18)
veste(p,V1,V2,.47,haut=.95,bas=.36,rx=.166,rz=.132,ouv=.62,rev=J1)
for s in(-1,1):
    l='l' if s>0 else 'r'; p.jambe(s,lambda t:.09-.034*t if t<.5 else .073-.022*(t-.5)*2,[NOIR if (i//1)%2 else V1 for i in range(15)],.52,m=15); p.bras(s,lambda t:.066-.01*t,V1,.47,0,.66)
    q0,q1=p.J['lowerarm_'+l],p.J['hand_'+l]; p.bras(s,lambda t:.068+.03*(1-t),NOIR2,.57,.62,.98); p.main(s,NOIR2,.57,1.35); c=q0+(q1-q0)*.3; anneau(p,c,.083,.014,J1,.63,{f'lowerarm_{l}':1},(0,0,1),(0,1,0))
    q=p.J['upperarm_'+l]+np.array([s*.03,.03,0])
    for i in range(3): anneau(p,q+np.array([s*.032*i,0,0]),.078-.004*i,.013,CU,.64,{f'upperarm_{l}':1},(0,0,1),(0,1,0),16)
bottes(p,NOIR,J1,.32,1.18,V1,r=.078)
for s in(-1,1):
    for y in(.24,.31): anneau(p,(s*p.J['foot_l'][0],y,-.012),.094,.012,CU,.64,{f'calf_{"l" if s>0 else "r"}':1})
ceinture(p,Y(p,.03),.152,.118,.06,NOIR,.57,boucle=J1); p.boite((0,1.24,-.17),(.25,.3,.1),LAIT,.65,S3); p.boite((0,1.24,-.222),(.17,.2,.02),NOIR2,.57,S3)
for x in(-.045,.045): p.boule((x,1.27,-.236),.026,(1.,.9,.35),1.,S3,8,6)
for s in(-1,1):
    b=np.array([s*.085,1.39,-.17]); d=np.array([s*.12,.42,-.05]); p.tube([b,b+d],[.024,.014],NOIR,.55,S3,8)
    for i in range(6): anneau(p,b+d*(.12+.13*i),.05-.004*i,.0125,CU,.64,S3,nrm(np.cross(d,[0,0,1])),nrm(np.cross(d,np.cross(d,[0,0,1]))),12)
    p.boule(b+d*1.03,.05,OR,.62,S3,12,8)
p.tete(PEAU,menton=.92); p.visage(hexa('#8a4bff'),NOIR,hexa('#b07a10'),peau=PEAU,oeil=1.12,sourire=.022,fache=.2); o=p.H; random.seed(11)
p.boule(o+np.array([0,.03,-.022]),(.156,.156,.163),J2,.43,T,16,9,f=lambda q,d:q*(.82 if d[2]>.25 and d[1]<.45 else 1))
for i in range(24):
    a=i*2.399; r=.13*math.sqrt((i+.5)/24); x,z=cos(a)*r+.03,sin(a)*r-.02; b=o+np.array([x,.1+.04*(1-r/.13),z]); h=.2+random.uniform(0,.09); dx=.1+x*1.6; p.meche([b,b+np.array([dx*.35,h*.5,z*.5]),b+np.array([dx*.5,h*.62,z*.9-.02]),b+np.array([dx*1.15,h*1.02,z*1.3-.03])],.045,J1,.43+.014*(i%3),c2=(1,.97,.6))
for x1,y1 in((.09,.04),(.13,.0),(.045,.06),(.155,-.05)): p.meche([o+np.array([.05,.17,.06]),o+np.array([x1*.8+.02,.14,.15]),o+np.array([x1,y1,.142])],.035,J1,.44,c2=(1,.95,.55))
p.meche([o+np.array([-.12,.04,.08]),o+np.array([-.152,-.02,.07]),o+np.array([-.14,-.09,.07])],.02,J2,.43); lunettes(p,.128,CU,(1.,.9,.4)); P.append(p)
# ------------------------------------------------------------------ MISTRAL
p=Perso('mistral',jambe=1.06,epaule=.95); M1=hexa('#5f8f6d'); M2=hexa('#36604b'); M3=hexa('#efe3c4'); M4=hexa('#7a4a2a'); M5=hexa('#a9693a'); BO=hexa('#c89a5c')
p.torse([(-.12,.138,.106,-.002),(0,.147,.113,-.004),(.14,.122,.096,.002),(.3,.112,.09,.01),(.5,.13,.108,.015),(.64,.146,.122,.014),(.78,.145,.11,0),(.9,.12,.088,-.01),(.97,.068,.064,-.012)],M1,.46,18)
for s in(-1,1): p.tube([(s*.05,Y(p,.18),.1),(s*.04,Y(p,.5),.118),(s*.055,Y(p,.8),.1)],.011,M3,.42,[p.bw(Y(p,h)) for h in(.18,.5,.8)],5)
for h in(.25,.42,.59): y=Y(p,h); p.boite((0,y,.112+.014*(h>.4)),(.09,.022,.02),M4,.58,p.bw(y)); p.boule((.036,y,.126+.014*(h>.4)),.012,OR,.62,p.bw(y),8,5)
for s in(-1,1):
    l='l' if s>0 else 'r'; p.jambe(s,lambda t:(.1+.02*sin(min(1,t*2)*pi))-.03*t if t<.5 else .074,M5,.36); p.bras(s,lambda t:.068-.012*t,M1,.46,0,.86); p.bras(s,lambda t:.07,M3,.42,.8,.92); p.main(s,M4,.58,1.1)
bottes(p,M4,NOIR,.42,1.04,M3); ceinture(p,Y(p,.05),.154,.12,.05,M4,.58,boucle=OR)
for i in range(14): a=i*2*pi/14; p.boule((cos(a)*.125,1.43-.03*sin(a),sin(a)*.1-.012),(.046,.042,.045),M3,.42+.012*(i%2),{'spine_03':.8,'neck_01':.2},8,6)
for s in(-1,1): # ailes repliées : longerons et toile
    b=np.array([s*.06,1.38,-.13]); tip=[np.array([s*.2,1.78,-.22]),np.array([s*.42,1.42,-.27]),np.array([s*.47,1.05,-.27]),np.array([s*.4,.72,-.25]),np.array([s*.25,.55,-.22])]; bas=np.array([s*.08,.92,-.17])
    for q in tip: p.tube([b,(b+q)/2+np.array([0,.02,-.015]),q],[.016,.012,.007],BO,.66,S3,6)
    for a,c in zip(tip,tip[1:]): m=(a+c)/2*.93+b*.07; p.ajoute([b,a,m,c,(b+a)/2,(b+c)/2],[(0,4,2,5),(4,1,2),(5,2,3),(5,2,4,0),(2,1,4),(3,2,5)],M3,.41,S3,True)
    p.ajoute([b,tip[-1],bas],[(0,1,2),(2,1,0)],M3,.41,S3,True); p.boule(b,.04,OR,.62,S3,10,7)
    p.tube([(s*.075,1.4,-.1),(s*.1,1.42,.03),(s*.09,1.25,.115),(s*.12,1.1,.03),(s*.09,1.1,-.1)],.013,M4,.58,S3,5)
p.loft([((0,1.425,.0),.105,.095),((0,1.46,.005),.125,.112),((0,1.5,.004),.108,.102),((0,1.515,0),.075,.075)],(1,0,0),(0,0,1),M3,.40,{'spine_03':.4,'neck_01':.6},16)
p.chaine('echarpe','spine_03',[(.06,1.47,-.1),(.12,1.4,-.26),(.16,1.28,-.44),(.18,1.12,-.6),(.18,.95,-.74)],.07,.55); C=p.ch[-1]['pts']; p.etoffe([[np.array(q)+np.array([0,dy,dy*.3]) for q in C] for dy in(-.055,.0,.055)],[[{'echarpe_0':1},{'echarpe_1':1},{'echarpe_2':1},{'echarpe_3':1},{'echarpe_3':1}]]*3,M3,M1,.40,.018,M1)
p.tete(PEAU,menton=.9,larg=.97); p.visage(hexa('#4f9a5a'),NOIR,hexa('#6b3a1e'),peau=PEAU,oeil=1.08,sourire=.014); o=p.H; HB=hexa('#7b4322'); HB2=hexa('#b36a35')
p.boule(o+np.array([0,.03,-.02]),(.158,.158,.166),HB,.44,T,16,9,f=lambda q,d:q*(.82 if d[2]>.25 and d[1]<.45 else 1))
p.boule(o+np.array([0,.055,-.022]),(.17,.155,.176),M4,.58,T,18,10,f=lambda q,d:q*(.72 if d[2]>.1 and d[1]<.52 else 1)*(.9 if d[1]<-.35 else 1))
for s in(-1,1): p.boule(o+np.array([s*.158,-.03,-.01]),(.022,.06,.045),M4,.58,T,10,7)
for x0,x1,y1 in((.02,-.09,.04),(.03,-.125,-.02),(.04,.1,.03),(.05,.135,-.03)): p.meche([o+np.array([x0,.135,.12]),o+np.array([(x0+x1)*.6,.11,.15]),o+np.array([x1,y1,.137])],.028,HB,.44,c2=HB2)
lunettes(p,.135,OR,(.62,.88,.82)); c=p.chaine('tresse','Head',[(0,o[1]-.06,-.165),(.02,o[1]-.2,-.21),(.03,o[1]-.36,-.23),(.03,o[1]-.52,-.23)],.16); C=p.ch[-1]['pts']
for i in range(9): t=i/8*2.98; k=int(t); q=np.array(C[k])+(np.array(C[k+1])-np.array(C[k]))*(t-k); p.boule(q+np.array([.014*(1 if i%2 else -1),0,0]),(.042-.002*i,.036,.038-.002*i),HB if i%2 else HB2,.44+.012*(i%2),{f'tresse_{min(2,k)}':1},8,6)
p.boule(np.array(C[-1])+np.array([0,.0,0]),(.03,.02,.03),M1,.46,{'tresse_2':1},8,5); P.append(p)
# ------------------------------------------------------------------ ARLEQUIN
p=Perso('arlequin',jambe=1.1,epaule=.95,bras=1.04); A1=hexa('#ee2f86'); A2=hexa('#19b3b0'); A3=hexa('#2a1838'); A4=hexa('#ffd9ea'); L6=[A1,A3,A2,A1,A2,A3]
p.torse([(-.12,.128,.1,0),(-.03,.135,.104,0),(.06,.128,.1,.002),(.15,.115,.092,.005),(.24,.106,.086,.008),(.33,.108,.087,.01),(.42,.118,.092,.01),(.51,.13,.098,.008),(.6,.141,.103,.004),(.69,.146,.104,0),(.78,.144,.1,-.004),(.87,.128,.09,-.01),(.97,.066,.062,-.012)],L6,.34,18,motif='losange')
for s in(-1,1):
    l='l' if s>0 else 'r'; p.jambe(s,lambda t:.088-.032*t if t<.5 else .072-.024*(t-.5)*2,L6 if s>0 else L6[3:]+L6[:3],.34,n=12,m=17,motif='losange'); p.bras(s,lambda t:.056-.012*t,L6 if s<0 else L6[3:]+L6[:3],.34,0,.92,n=10,m=13,motif='losange'); p.main(s,BLANC,.42,1.1); W={f'lowerarm_{l}':1}; q0,q1=p.J['lowerarm_'+l],p.J['hand_'+l]
    p.pied(s,A3,.5,1.05,A1,pointe=1.); f=p.J['foot_l']; p.tube([(s*f[0],.075,.22),(s*f[0],.11,.29),(s*f[0],.17,.3),(s*f[0],.19,.26)],[.035,.026,.018,.01],A3,.5,{f'ball_{l}':1},8); p.boule((s*f[0],.195,.25),.022,OR,.62,{f'ball_{l}':1},8,6)
    p.tube([q0+(q1-q0)*(.35+.55*i/16)+np.array([0,cos(i*1.35)*.055,sin(i*1.35)*.055]) for i in range(17)],.0135,hexa('#ff9ccb'),.72,W,6)
V=[];F=[]; m=20
for i in range(m): a=i*2*pi/m; r=.2 if i%2 else .125; V+=[(cos(a)*.07,1.5,sin(a)*.07-.01),(cos(a)*r,1.455-(.05 if i%2 else 0),sin(a)*r*.92-.01),(cos(a)*.07,1.455,sin(a)*.07-.01)]
for i in range(m): j=(i+1)%m; F+=[(i*3,i*3+1,j*3+1,j*3),(i*3+1,i*3+2,j*3+2,j*3+1)]
p.ajoute(V,p.sens(V,F,None),np.array([A2 if (k//2)%2 else A1 for k in range(len(F))]),.38,{'spine_03':.6,'neck_01':.4},True)
for i in range(1,m,2): a=i*2*pi/m; p.boule((cos(a)*.205,1.39,sin(a)*.19-.01),.017,OR,.62,S3,8,5)
ceinture(p,Y(p,.05),.142,.11,.045,A3,.57,boucle=OR)
for i,s in enumerate((-1,1)): l='l' if s>0 else 'r'; p.chaine('pan_'+l,'pelvis',[(s*.07,Y(p,.03),-.115),(s*.12,.76,-.17),(s*.17,.54,-.21),(s*.2,.36,-.22)],.2); C=p.ch[-1]['pts']; w=[{f'pan_{l}_0':1},{f'pan_{l}_1':1},{f'pan_{l}_2':1},{f'pan_{l}_2':1}]; p.etoffe([[np.array(q)+np.array([dx*(1+.35*j) if j<3 else dx*.1,0,0]) for j,q in enumerate(C)] for dx in(-.075,.0,.075)],[w]*3,A1,A2,.36,.016)
p.tete(PEAUB,menton=.84,larg=.95); p.visage(hexa('#ffd23a'),NOIR,A1,peau=PEAUB,oeil=.95,sourire=.03,fache=.7,bouche=hexa('#c01a55')); o=p.H
p.loft([((0,o[1]-.028,o[2]),.1375,.152),((0,o[1]-.012,o[2]),.149,.158),((0,o[1]+.05,o[2]-.002),.156,.163),((0,o[1]+.062,o[2]-.004),.15,.157)],(1,0,0),(0,0,1),A3,.56,T,20,(False,False))
for s in(-1,1): p.boule(o+np.array([s*.056,.012,.150]),(.036,.03,.012),BLANC,.33,T,12,6); p.boule(o+np.array([s*.054,.01,.160]),(.015,.021,.007),(1.,.8,.2),1.,T,9,6); p.boule(o+np.array([s*.054,.01,.1665]),(.005,.017,.004),NOIR,.39,T,7,5); p.meche([o+np.array([s*.1,.045,.14]),o+np.array([s*.15,.09,.12]),o+np.array([s*.19,.15,.08])],.02,A3,.56)
p.boule(o+np.array([0,.045,-.028]),(.156,.156,.162),A1,.44,T,16,9,f=lambda q,d:q*(.84 if d[2]>.2 and d[1]<.55 else 1))
for i in range(11): x=(i-5)*.028; p.meche([o+np.array([x*.8,.13,.115-abs(x)*.3]),o+np.array([x*1.1,.2-abs(x)*.25,.02]),o+np.array([x*1.2,.13-abs(x)*.2,-.15]),o+np.array([x*1.1,.02+.03*(i%2),-.25])],.04,A1,.44+.012*(i%2),c2=hexa('#ff86bd'))
B=[(-.3,.0),(-.27,.12),(-.12,.21),(0,.27),(.12,.21),(.27,.12),(.3,.0),(.14,.045),(0,.06),(-.14,.045)]
for z,c in((.035,A3),(-.035,A2)): p.plaque(B,.03,c,.56 if z>0 else .48,T,Rx(-.18 if z>0 else .22),o+np.array([0,.125,.045 if z>0 else -.075]))
p.boule(o+np.array([0,.17,-.02]),(.12,.1,.09),A3,.56,T,12,7); p.boule(o+np.array([0,.27,.045]),(.034,.034,.02),OR,.62,T,10,6)
for s in(-1,1): p.boule(o+np.array([s*.3,.12,-.0]),.026,OR,.62,T,8,6)
P.append(p)
# ------------------------------------------------------------------ KAGE
p=Perso('kage',jambe=1.02,epaule=1.0); K1=hexa('#2b2550'); K2=hexa('#171330'); K3=hexa('#d42a2f'); K4=hexa('#463c7a'); AC=hexa('#aab4cc')
p.torse([(-.12,.142,.112,0),(0,.15,.118,0),(.15,.132,.104,.004),(.35,.13,.102,.01),(.58,.15,.114,.006),(.78,.156,.112,-.004),(.9,.13,.095,-.012),(.97,.08,.074,-.012)],K1,.47,18)
for s in(-1,1): p.tube([(s*.09,1.46,.05),(s*.045,Y(p,.72),.115),(-s*.02,Y(p,.48),.122),(-s*.06,Y(p,.2),.112)],[.022,.024,.022,.018],K4 if s>0 else hexa('#e9e2d2'),.49 if s>0 else .42,[S3,S3,p.bw(Y(p,.48)),p.bw(Y(p,.2))],6,plat=.45)
for k,y in enumerate((Y(p,.05),Y(p,.1),Y(p,.15))): anneau(p,(0,y,0),.156,.021,K3,.36+.01*k,p.bw(y),rv=.123)
p.boule((.09,Y(p,.1),.125),(.045,.045,.03),K3,.38,BA,10,6)
for i,x in enumerate((.07,.115)): p.chaine(f'corde_{i}','pelvis',[(x,Y(p,.08),.135),(x+.01,.78,.155),(x+.015,.62,.16),(x+.015,.48,.155)],.18); C=p.ch[-1]['pts']; p.tube(C,.017,K3,.36,[{f'corde_{i}_0':1},{f'corde_{i}_1':1},{f'corde_{i}_2':1},{f'corde_{i}_2':1}],6); p.boule(C[-1],(.025,.045,.025),K3,.38,{f'corde_{i}_2':1},8,6)
for s in(-1,1):
    l='l' if s>0 else 'r'; p.jambe(s,lambda t:.112+.05*sin(min(1,t/.62)*pi*.85)-.02*t if t<.62 else .092-.09*(t-.62),K2,.53,0,.82); p.jambe(s,lambda t:.066-.01*(t-.7),hexa('#d8cfbe'),.42,.72,1.0,m=8); p.pied(s,K1,.5,1.02,K3)
    for i in range(5): p.tube([(s*p.J['foot_l'][0]+cos(a)*.066,.16+.05*i+.02*sin(a),-.01+sin(a)*.068) for a in[k*pi/5 for k in range(11)]],.006,K2,.55,{f'calf_{l}':1},4,bout=False)
    p.bras(s,lambda t:.082+.012*sin(t*4),K1,.47,0,.52); p.bras(s,lambda t:.046-.006*t,hexa('#d8cfbe'),.42,.48,.97); p.main(s,K2,.55,1.08); q0,q1=p.J['lowerarm_'+l],p.J['hand_'+l]
    for i in range(6): c=q0+(q1-q0)*(.15+.14*i); anneau(p,c+np.array([0,0,0]),.046,.006,K2,.55,{f'lowerarm_{l}':1},(0,0,1),nrm([.25*s,1,0]),10)
    p.loft([((q0[0]+s*.2,q0[1]+.036,q0[2]),.05,.018),((q0[0]+s*.07,q0[1]+.044,q0[2]),.058,.02)],(0,0,1),(0,1,0),AC,.68,{f'lowerarm_{l}':1},8)
for a in range(4): # grand shuriken dans le dos
    M=Rz(a*pi/2+.4); p.plaque([(0,.05),(.075,.1),(.05,.3),(.0,.42),(-.02,.2)],.026,AC,.68+.008*(a%2),S3,M,(0,1.22,-.185)); p.plaque([(0,.05),(-.02,.2),(.0,.42),(-.06,.16)],.026,hexa('#7d87a6'),.71,S3,M,(0,1.22,-.185))
anneau(p,(0,1.22,-.185),.06,.018,NOIR,.55,S3,(1,0,0),(0,1,0)); p.tube([(.14,1.45,-.03),(.02,1.3,.128),(-.13,1.1,.06),(-.1,1.08,-.09)],.018,NOIR,.57,S3,6)
o=p.H; p.tete(PEAU,oreille=False); p.boule(o+np.array([0,.02,-.02]),(.18,.19,.188),K2,.53,T,20,12,f=lambda q,d:q*(.80 if d[2]>.42 and abs(d[0])<.72 and d[1]<.62 else 1)*(1+.12*max(0,d[1])*max(0,-d[2]))); p.loft([((0,1.42,-.0),.15,.13),((0,1.47,0),.158,.145),((0,1.52,.0),.12,.115)],(1,0,0),(0,0,1),K2,.55,{'spine_03':.5,'neck_01':.5},16)
MQ=hexa('#fbf6ec') # masque de renard
p.boule(o+np.array([0,.012,.06]),(.137,.135,.112),MQ,.70,T,18,12,f=lambda q,d:q*np.array([1-.42*max(0,-d[1])**1.2,1,1])+np.array([0,-.028*max(0,d[2])**4,.075*max(0,d[2])**7])); p.boule(o+np.array([0,-.028,.238]),(.018,.014,.012),NOIR,.55,T,8,6)
for s in(-1,1):
    p.tube([o+np.array([s*.025,.012,.176]),o+np.array([s*.062,.03,.16]),o+np.array([s*.098,.055,.122])],[.004,.014,.004],NOIR,.55,T,6,plat=.7); p.tube([o+np.array([s*.04,.02,.176]),o+np.array([s*.066,.031,.168]),o+np.array([s*.088,.045,.145])],[.003,.0065,.002],(1.,.3,.15),1.,T,5)
    p.tube([o+np.array([s*.035,.075,.158]),o+np.array([s*.07,.095,.135]),o+np.array([s*.1,.12,.09])],[.004,.012,.003],K3,.38,T,5,plat=.5); 
    for k in range(3): p.tube([o+np.array([s*(.05+.012*k),-.03-.02*k,.168-.016*k]),o+np.array([s*(.1+.006*k),-.025-.022*k,.118-.014*k])],[.006,.002],K3,.38,T,4)
    p.ajoute([o+np.array(v)*np.array([s,1,1]) for v in((.045,.12,.075),(.135,.1,.045),(.115,.265,.02),(.085,.12,-.0))],[(0,1,2),(1,3,2),(3,0,2),(2,1,0),(2,3,1),(2,0,3)],MQ,.70,T,True); p.ajoute([o+np.array(v)*np.array([s,1,1]) for v in((.066,.128,.079),(.118,.115,.062),(.111,.225,.04))],[(0,1,2),(2,1,0)],K3,.38,T,True)
p.tube([o+np.array([0,.06,.172]),o+np.array([0,.1,.15]),o+np.array([0,.14,.1])],[.004,.013,.003],K3,.38,T,5,plat=.5)
for i,s in enumerate((-1,1)): p.chaine(f'echarpe_{i}','spine_03',[(s*.05,1.48,-.12),(s*.1,1.4,-.3),(s*.15,1.26,-.47),(s*.18,1.08,-.61),(s*.2,.88,-.72)],.08,.6); C=p.ch[-1]['pts']; w=[{f'echarpe_{i}_0':1},{f'echarpe_{i}_1':1},{f'echarpe_{i}_2':1},{f'echarpe_{i}_3':1},{f'echarpe_{i}_3':1}]; p.etoffe([[np.array(q)+np.array([0,dy*(1-.18*j),0]) for j,q in enumerate(C)] for dy in(-.07,.0,.07)],[w]*3,K3,hexa('#8c1620'),.36,.016)
P.append(p)
# ------------------------------------------------------------------ AURORE
p=Perso('aurore',jambe=1.08,epaule=.9); I1=hexa('#fbf1dc'); I2=hexa('#f3b7a8'); I3=hexa('#e98b86'); HO=hexa('#ffc84a'); HO2=hexa('#fff0a8')
p.torse([(-.12,.136,.104,-.002),(0,.146,.112,-.004),(.14,.112,.088,.002),(.3,.093,.078,.01),(.46,.108,.09,.014),(.6,.135,.115,.017),(.7,.134,.108,.008)],I1,.42,18); p.torse([(.66,.134,.105,.006),(.78,.13,.095,0),(.9,.105,.076,-.01),(.97,.062,.058,-.012)],PEAU,.30,18)
p.loft([((0,Y(p,.14),.003),.12,.094),((0,Y(p,.3),.01),.099,.084),((0,Y(p,.42),.013),.106,.09)],(1,0,0),(0,0,1),OR,.62,[p.bw(Y(p,h)) for h in(.14,.3,.42)],18)
for s in(-1,1):
    l='l' if s>0 else 'r'; p.tube([(s*.02,Y(p,.42),.107),(s*.075,Y(p,.55),.125),(s*.115,Y(p,.7),.09),(s*.15,1.44,-.0)],[.008,.012,.011,.008],OR,.63,[p.bw(Y(p,h)) for h in(.42,.55,.7,.85)],6); p.jambe(s,lambda t:.09-.034*t if t<.5 else .073-.024*(t-.5)*2,PEAU,.30); p.pied(s,OR,.62,.94,LAIT); p.bras(s,lambda t:.046-.012*t,PEAU,.30); p.main(s,PEAU,.31,1.)
    for t in(.28,.9): a=p.J['upperarm_'+l]; b=p.J['hand_'+l]; c=a+(b-a)*t; p.loft([((c[0]-s*.018,c[1],c[2]),.05-.008*t,.05-.008*t),((c[0]+s*.018,c[1],c[2]),.052-.01*t,.052-.01*t)],(0,0,1),(0,1,0),OR,.62,{f'upperarm_{l}' if t<.5 else f'lowerarm_{l}':1},12)
    h=p.J['hand_'+l]; p.chaine('voile_'+l,'hand_'+l,[(h[0]-s*.02,h[1]-.03,h[2]-.02),(h[0]-s*.1,h[1]-.24,h[2]-.1),(h[0]-s*.2,h[1]-.46,h[2]-.17),(h[0]-s*.32,h[1]-.66,h[2]-.2)],.08,.55); C=[np.array(q) for q in p.ch[-1]['pts']]; w=[{f'voile_{l}_0':1},{f'voile_{l}_1':1},{f'voile_{l}_2':1},{f'voile_{l}_2':1}]; e=p.J['lowerarm_'+l]; u=p.J['upperarm_'+l]
    G=[C,[np.array([e[0],e[1]-.045,e[2]]),e+(C[1]-e)*.75+np.array([0,-.06,0]),e+(C[2]-e)*.7+np.array([0,-.08,-.02]),e+(C[3]-e)*.75],[np.array([u[0],u[1]-.04,u[2]-.02]),u+np.array([s*.02,-.18,-.08]),u+np.array([s*.04,-.36,-.12]),u+np.array([s*.05,-.52,-.13])]]; W=[w,[{f'lowerarm_{l}':1},{f'voile_{l}_1':.55,'spine_03':.45},{f'voile_{l}_2':.55,'spine_02':.45},{f'voile_{l}_2':.55,'spine_01':.45}],[{f'upperarm_{l}':1},{'spine_03':1},{'spine_02':1},{'spine_01':1}]]; p.etoffe(G,W,I1,I2,.41,.012,HO)
for i,a in enumerate((-2.55,-1.8,-1.05,-.35,.35,1.05,1.8)): x,z=sin(a)*.144,-cos(a)*.112; p.chaine(f'robe_{i}','pelvis',[(x,Y(p,.1),z),(x*1.35,.8,z*1.4),(x*1.75,.48,z*1.85),(x*2.1,.12,z*2.3)],.26)
p.basque([f'robe_{i}' for i in range(7)],None,I1,I3,.42,None,HO); ceinture(p,Y(p,.09),.15,.116,.045,OR,.62)
p.tete(PEAU,menton=.88,larg=.96); p.visage(hexa('#e8a020'),hexa('#7a4a1a'),hexa('#c78a2e'),peau=PEAU,oeil=1.12,sourire=.012,bouche=hexa('#d0545c')); o=p.H; random.seed(6)
p.boule(o+np.array([0,.035,-.024]),(.165,.166,.17),HO,.44,T,18,10,f=lambda q,d:q*(.82 if d[2]>.28 and d[1]<.42 else 1))
for sx in(-1,1): 
    for x1,y1 in((.1,.05),(.14,-.02),(.162,-.12)): p.meche([o+np.array([sx*.01,.2,.02]),o+np.array([sx*x1*.6,.17,.125]),o+np.array([sx*x1,.08,.125]),o+np.array([sx*(x1+.012),y1,.09])],.04,HO,.45,c2=HO2)
for i in range(5): a=-1.1+.55*i; b=np.array([sin(a)*.13,-.02,-cos(a)*.13-.02]); p.chaine(f'cheveux_{i}','Head',[o+b,o+b*np.array([1.35,1,1.25])+np.array([0,-.2,0]),o+b*np.array([1.7,1,1.35])+np.array([.03*sin(i),-.4,0]),o+b*np.array([1.8,1,1.4])+np.array([0,-.6,0])],.17); C=[np.array(q) for q in p.ch[-1]['pts']]
for i in range(5):
    C=[np.array(q) for q in p.ch[-5+i]['pts']]; w=[{f'cheveux_{i}_0':1},{f'cheveux_{i}_1':1},{f'cheveux_{i}_1':.4,f'cheveux_{i}_2':.6},{f'cheveux_{i}_2':1}]
    for k in range(3): d=np.array([(k-1)*.035,0,.012*(k%2)]); C2=[C[0]+d,(C[1]+d*1.5+np.array([.02*sin(i+k),0,.02])),C[2]+d*1.6+np.array([-.025*sin(i+k),0,-.015]),C[3]+d+np.array([.03*sin(k*2+i),.05*k,0])]; p.tube(C2,[.05,.055,.045,.003],[HO,HO,lerp(HO,HO2,.5),HO2],.44+.012*(k%2),w,7,plat=.7)
hc=o+np.array([0,.09,-.19]); anneau(p,hc,.27,.017,OR,.62,T,(1,0,0),(0,1,0),30); anneau(p,hc,.215,.008,OR,.62,T,(1,0,0),(0,1,0),26)
for i in range(16): a=i*pi/8; d=np.array([cos(a),sin(a),0]); p.tube([hc+d*.27,hc+d*(.36 if i%2 else .42)],[.02,.002],OR if i%2 else HO,.63,T,5); p.boule(hc+d*.243,.016,(1.,.95,.7),1.,T,8,5)
for i in range(3): p.boule(o+np.array([(i-1)*.05,.155+.012*(i==1),.13-.012*abs(i-1)]),(.016,.022,.01),(1.,.93,.6) if i==1 else OR,1. if i==1 else .62,T,8,6)
P.append(p)
# ------------------------------------------------------------------ VERTIGE
p=Perso('vertige',jambe=1.14,epaule=1.0,bras=1.05,taille=1.03); X1=hexa('#2a2036'); X2=hexa('#17111f'); X3=hexa('#7a2fd0'); X4=hexa('#b46bff'); X5=hexa('#8b8398')
p.torse([(-.12,.126,.098,0),(0,.134,.102,0),(.15,.118,.093,.004),(.32,.112,.089,.01),(.56,.14,.106,.006),(.76,.15,.108,-.004),(.89,.13,.092,-.012),(.97,.07,.066,-.012)],X1,.48,18)
p.loft([((0,Y(p,.12),.012),.1,.092),((0,Y(p,.34),.02),.092,.086),((0,Y(p,.58),.018),.09,.1),((0,Y(p,.78),.008),.06,.105)],(1,0,0),(0,0,1),X3,.54,[p.bw(Y(p,h)) for h in(.12,.34,.58,.78)],14)
for h in(.2,.33,.46): p.boule((0,Y(p,h),.112),.013,OR,.62,p.bw(Y(p,h)),8,5)
p.boite((0,Y(p,.86),.105),(.05,.1,.02),BLANC,.42,S3); p.boule((0,Y(p,.9),.11),(.05,.026,.02),X4,.56,S3,10,6)
for s in(-1,1): 
    l='l' if s>0 else 'r'; p.jambe(s,lambda t:.086-.026*t if t<.5 else .073-.008*(t-.5)*2,[X5 if i%2 else hexa('#5a5268') for i in range(22)],.51,n=12,m=22); p.pied(s,X2,.5,1.06,X3); p.bras(s,lambda t:.058-.012*t,X1,.48,0,.95); p.bras(s,lambda t:.05,BLANC,.42,.93,1.0,m=4); p.main(s,BLANC,.43,1.1)
    p.tube([(s*.03,Y(p,.2),.105),(s*.075,Y(p,.5),.112),(s*.1,Y(p,.75),.085),(s*.07,1.45,.045)],[.01,.026,.024,.016],X2,.55,[p.bw(Y(p,h)) for h in(.2,.5,.75,.9)],6,plat=.4)
G=[];W=[]
for i in range(11): a=pi/2+.75+(2*pi-1.5)*i/10; r=.1; G.append([(cos(a)*r*1.15,1.44,sin(a)*r-.012),(cos(a)*r*1.35,1.53,sin(a)*r*1.3-.02),(cos(a)*r*1.75,1.63,sin(a)*r*1.75-.03)]); W.append([S3,{'spine_03':.6,'neck_01':.4},{'spine_03':.6,'neck_01':.4}])
p.etoffe(G,W,X2,X3,.55,.016,None)
for i,x in enumerate((-.2,-.12,-.04,.04,.12,.2)): z=-.075-.055*(1-abs(x)/.2); p.chaine(f'cape_{i}','spine_03',[(x,1.45,z),(x*1.35,1.1,z-.09),(x*1.65,.72,z-.17),(x*1.9,.32+.06*(i%2),z-.25)],.13,.9)
p.basque([f'cape_{i}' for i in range(6)],None,X1,X3,.48,None,X4)
for s in(-1,1): p.boule((s*.13,1.45,.05),.026,OR,.62,S3,10,6)
p.tube([(-.13,1.45,.055),(-.05,1.415,.1),(.05,1.415,.1),(.13,1.45,.055)],.007,OR,.63,S3,5); p.tete(PEAUB,menton=.86,larg=.94,h=1.05); p.visage(hexa('#a04bff'),NOIR,X2,peau=PEAUB,oeil=.92,fache=.65,sourire=.012,bouche=hexa('#7a2a3a')); o=p.H
p.boule(o+np.array([0,.03,-.026]),(.153,.155,.16),X2,.55,T,16,9,f=lambda q,d:q*(.82 if d[2]>.2 and d[1]<.5 else 1))
for s in(-1,1): p.tube([o+np.array([s*.006,-.058,.153]),o+np.array([s*.05,-.066,.146]),o+np.array([s*.095,-.05,.12]),o+np.array([s*.12,-.015,.118]),o+np.array([s*.105,.0,.128])],[.007,.011,.007,.004,.002],X2,.56,T,6); p.meche([o+np.array([s*.12,.05,.08]),o+np.array([s*.15,-.03,.06]),o+np.array([s*.14,-.1,.05])],.026,X2,.55)
p.meche([o+np.array([0,-.115,.13]),o+np.array([0,-.15,.135]),o+np.array([0,-.185,.125])],.018,X2,.56); anneau(p,o+np.array([.056,.012,.156]),.043,.006,OR,.62,T,(1,0,0),(0,1,0),18); p.boule(o+np.array([.056,.012,.155]),(.038,.038,.006),(.8,.45,1.),1.,T,12,6); p.tube([o+np.array([.1,.0,.15]),o+np.array([.13,-.08,.12]),o+np.array([.12,-.17,.09])],.003,OR,.63,T,4)
t0=o+np.array([0,.12,-.02]); Rt=Rz(-.1)@Rx(-.06); hp=[(-.005,.235,.24),(.0,.25,.255),(.022,.245,.25),(.028,.152,.158),(.05,.148,.154),(.16,.15,.156),(.36,.172,.178),(.375,.165,.17),(.37,.0,.0)]; p.loft([(t0+Rt@np.array([0,y,0]),a,b) for y,a,b in hp],Rt@np.array([1,0,0]),Rt@np.array([0,0,1]),X2,.55,T,24); p.loft([(t0+Rt@np.array([0,y,0]),a,b) for y,a,b in((.045,.153,.159),(.095,.154,.16))],Rt@np.array([1,0,0]),Rt@np.array([0,0,1]),X3,.54,T,24); p.boite(t0+Rt@np.array([.155,.07,.03]),(.02,.06,.05),OR,.62,T,Rt); P.append(p)
# ------------------------------------------------------------------ GUSTAVE : l'ingénieur de la tour, bras de fer et bouilloire
p=Perso('gustave',jambe=.94,torse=1.1,epaule=1.42,bras=1.1,tete=.98,taille=1.16); F1=hexa('#6b6570'); F2=hexa('#8f8890'); F3=hexa('#48434f'); RO=hexa('#a5532d'); CB=hexa('#d9803f'); TA=hexa('#7a4a2c'); TA2=hexa('#58331f'); VF=hexa('#2f5a4c'); VF2=hexa('#24443b'); FE=(1.,.62,.2); BB=hexa('#c2662c'); BB2=hexa('#e89a4e'); random.seed(21)
p.torse([(-.16,.19,.155,0),(-.04,.215,.175,.004),(.14,.225,.185,.012),(.35,.235,.185,.014),(.58,.25,.185,.008),(.76,.25,.175,-.004),(.9,.19,.135,-.012),(.98,.09,.085,-.012)],VF,.42,20)
# tablier de cuir riveté
G=[];W=[]
for i in range(9):
    a=pi/2+(i-4)*.2; col=[];w=[]
    for j in range(8): h=-.62+1.34*j/7; y=Y(p,h); k=1.06+.1*max(0,-h); col.append((cos(a)*.232*k,y,sin(a)*.2*k+.012)); w.append(p.bw(y) if h>-.05 else {'pelvis':.6,'thigh_l' if cos(a)>0 else 'thigh_r':.4})
    G.append(col); W.append(w)
p.etoffe(G,W,TA,TA2,.55,.018,OR)
for s in(-1,1): p.tube([(s*.16,Y(p,.7),.16),(s*.15,Y(p,.92),.1),(s*.1,Y(p,.99),-.03),(s*.12,Y(p,.8),-.17)],.02,TA2,.57,[p.bw(Y(p,h)) for h in(.7,.92,.99,.8)],6,plat=.6)
ceinture(p,Y(p,.02),.236,.196,.095,NOIR,.58,boucle=OR)
for x in(-.15,-.08,.09,.16): p.boite((x,Y(p,-.03),.17),(.045,.1,.05),TA2,.57,BA); p.tube([(x,Y(p,-.0),.19),(x,Y(p,.07),.195)],.008,F2,.66,BA,5)
# plastron en treillis de la tour
A0=[(-.17,Y(p,.45),.19),(.17,Y(p,.45),.19),(.13,Y(p,.82),.165),(-.13,Y(p,.82),.165)]
for a,b in((0,1),(1,2),(2,3),(3,0),(0,2),(1,3)): p.tube([A0[a],(np.array(A0[a])+np.array(A0[b]))/2+np.array([0,0,.03]),A0[b]],.017,RO if a+b in(2,4) else F2,.64,[p.bw(A0[a][1]),p.bw(Y(p,.63)),p.bw(A0[b][1])],4)
for q in A0: p.boule(np.array(q)+np.array([0,0,.014]),.026,CB,.62,p.bw(q[1]),8,5)
p.boule((0,Y(p,.635),.235),(.056,.056,.03),FE,1.,S3,12,7); anneau(p,(0,Y(p,.635),.235),.062,.014,CB,.62,S3,(1,0,0),(0,1,0),18)
# bouilloire dorsale, manomètre et deux cheminées
p.loft([((0,Y(p,.18),-.23),.09,.07),((0,Y(p,.22),-.25),.15,.115),((0,Y(p,.72),-.25),.155,.12),((0,Y(p,.8),-.24),.1,.08)],(1,0,0),(0,0,1),F3,.6,S3,18)
for h in(.28,.47,.66): p.loft([((0,Y(p,h)-.018,-.25),.16,.125),((0,Y(p,h)+.018,-.25),.16,.125)],(1,0,0),(0,0,1),CB,.63,S3,18)
p.boule((0,Y(p,.47),-.375),(.05,.05,.02),BLANC,.4,S3,12,6); anneau(p,(0,Y(p,.47),-.375),.052,.01,CB,.62,S3,(1,0,0),(0,1,0),16)
for s in(-1,1): b=np.array([s*.09,Y(p,.72),-.27]); p.tube([b,b+np.array([s*.03,.2,-.03]),b+np.array([s*.05,.42,-.05])],[.045,.042,.05],F1,.64,S3,12); anneau(p,b+np.array([s*.05,.42,-.05]),.056,.015,CB,.62,S3,(1,0,0),(0,0,1),14); p.boule(b+np.array([s*.05,.425,-.05]),(.04,.012,.04),FE,1.,S3,10,4)
for s in(-1,1):
    l='l' if s>0 else 'r'; q0,q1,u=p.J['lowerarm_'+l],p.J['hand_'+l],p.J['upperarm_'+l]; U={f'upperarm_{l}':1}; W1={f'lowerarm_{l}':1}; H={f'hand_{l}':1}
    p.jambe(s,lambda t:.125-.035*t,NOIR2,.47); p.pied(s,TA2,.55,1.28,NOIR); p.loft([((s*p.J['foot_l'][0],.14,-.01),.105,.108),((s*p.J['foot_l'][0],.32,-.02),.115,.115),((s*p.J['foot_l'][0],.35,-.02),.125,.122),((s*p.J['foot_l'][0],.375,-.02),.1,.1)],(1,0,0),(0,0,1),TA2,.56,{f'calf_{l}':1},14); anneau(p,(s*p.J['foot_l'][0],.24,-.015),.114,.012,CB,.62,{f'calf_{l}':1})
    # épaulière : trois plaques rivetées
    for i in range(3): c=u+np.array([s*(.0+.055*i),.055-.028*i,0]); p.loft([((c[0]-s*(.075 if i==0 else .04),c[1]-.02*(i==0),c[2]),.1 if i==0 else .15-.012*i,.11 if i==0 else .155-.012*i),((c[0]-s*.02*(i==0),c[1],c[2]),.15-.012*i,.155-.012*i),((c[0]+s*.03,c[1],c[2]),.158-.014*i,.163-.014*i),((c[0]+s*.045,c[1],c[2]),.13-.014*i,.135-.014*i)],(0,0,1),(0,1,0),(F2,F1,RO)[i],.62+.012*i,{f'clavicle_{l}':.25,f'upperarm_{l}':.75} if i==0 else U,14)
    for k in range(5): a=-.9+k*.45; p.boule(u+np.array([s*.03,.055+.155*cos(a),.16*sin(a)]),.016,CB,.66,U,7,4)
    if s<0: # grand gantelet de fer : le poing-fusée
        p.bras(s,lambda t:.1,VF,.42,0,.55); p.loft([((q0[0]-s*.05,q0[1],q0[2]),.1,.1),((q0[0]+s*.0,q0[1],q0[2]),.16,.155),((q0[0]+s*.2,q0[1],q0[2]),.175,.17),((q1[0]+s*.0,q1[1],q1[2]),.185,.18)],(0,0,1),(0,1,0),F1,.62,W1,16)
        for t in(.12,.5,.88): c=q0+(q1-q0)*t; anneau(p,c,.172+.012*t,.02,CB if t!=.5 else RO,.64,W1,(0,0,1),(0,1,0),18)
        for k in range(4): a=k*pi/2+.78; c=q0+np.array([0,sin(a)*.13,cos(a)*.13]); p.tube([c+np.array([-s*.1,0,0]),c+np.array([s*.12,0,0])],[.045,.036],F3,.6,W1,9); p.boule(c+np.array([-s*.1,0,0]),(.012,.036,.036),FE,1.,W1,9,5)
        p.boule(q1+np.array([s*.13,-.005,.0]),(.15,.15,.175),F2,.62,H,14,9,f=lambda q,d:q*np.array([1,1,1])*(1/max(.74,max(abs(d))))*.86)
        for i in range(4): z=.115-.077*i; p.boite(q1+np.array([s*.25,.015,z]),(.11,.15,.066),F1 if i%2 else F2,.64+.01*(i%2),H); p.boule(q1+np.array([s*.31,.05,z]),.024,CB,.66,H,7,5); p.boite(q1+np.array([s*.235,-.105,z]),(.12,.07,.064),F3,.6,H)
        p.boite(q1+np.array([s*.1,-.07,.19]),(.17,.075,.08),F2,.63,H)
    else:
        p.bras(s,lambda t:.1-.012*t,VF,.42,0,.6); p.loft([((q0[0]+s*.0,q0[1],q0[2]),.1,.096),((q0[0]+s*.05,q0[1],q0[2]),.118,.112),((q0[0]+s*.08,q0[1],q0[2]),.09,.088)],(0,0,1),(0,1,0),VF2,.45,W1,14); p.bras(s,lambda t:.082-.014*(t-.6),PEAU,.30,.6,1); p.main(s,TA2,.55,1.5); c=q0+(q1-q0)*.82; p.loft([((c[0]-s*.06,c[1],c[2]),.09,.088),((c[0]+s*.05,c[1],c[2]),.098,.094)],(0,0,1),(0,1,0),TA,.55,W1,12)
        g=q1+np.array([s*.08,-.02,.03]); p.tube([g+np.array([0,.02,-.2]),g+np.array([0,.02,.3])],.02,F3,.6,H,8); p.boite(g+np.array([0,.02,.34]),(.075,.12,.07),F2,.64,H); p.boite(g+np.array([0,.085,.4]),(.06,.03,.12),F2,.64,H); p.boite(g+np.array([0,-.045,.4]),(.06,.03,.12),F2,.64,H)
p.tete(PEAU,larg=1.12,menton=1.1); p.visage(hexa('#4a8a7a'),NOIR,BB,peau=PEAU,oeil=.86,sourire=.006,fache=.45,larg=1.06); o=p.H
p.boule(o+np.array([0,.05,-.022]),(.166,.15,.17),BB,.44,T,16,9,f=lambda q,d:q*(.82 if d[2]>.2 and d[1]<.5 else 1))
for i in range(13): a=-1.25+2.5*i/12; b=o+np.array([sin(a)*.128,-.075+.035*abs(sin(a)),cos(a)*.125]); L=.25-.09*abs(sin(a))**2; p.meche([b,b+np.array([sin(a)*.045,-.09,.05*cos(a)+.012]),b+np.array([sin(a)*.03,-L*.78,.055*cos(a)]),b+np.array([sin(a)*-.01,-L-.03*(i%2),.03*cos(a)])],.055,BB,.44+.014*(i%3),{'Head':.85,'spine_03':.15},BB2)
for s in(-1,1): p.meche([o+np.array([s*.006,-.045,.155]),o+np.array([s*.06,-.05,.17]),o+np.array([s*.125,-.03,.15]),o+np.array([s*.17,.03,.12])],.036,BB2,.47,c2=BB)
t0=o+np.array([0,.115,-.018]); p.loft([(t0+np.array([0,y,0]),a,b) for y,a,b in((-.006,.205,.225),(.012,.215,.235),(.03,.175,.18),(.1,.168,.172),(.16,.13,.134),(.19,.06,.06),(.193,0,0))],(1,0,0),(0,0,1),F2,.62,T,20); p.loft([(t0+np.array([0,y,0]),a,b) for y,a,b in((.03,.18,.186),(.056,.18,.186))],(1,0,0),(0,0,1),RO,.6,T,20)
for i in range(8): a=i*pi/4+.39; p.boule(t0+np.array([cos(a)*.18,.043,sin(a)*.186]),.013,CB,.66,T,7,4)
p.tube([t0+np.array([0,.06,.176]),t0+np.array([0,.15,.13]),t0+np.array([0,.196,0]),t0+np.array([0,.15,-.13])],.018,CB,.64,T,6); lunettes(p,.098,CB,(1.,.7,.3)); P.append(p)
# ------------------------------------------------------------------ MÉLODIE : la cheffe de fanfare
p=Perso('melodie',jambe=1.02,epaule=.9,taille=.97); D1=hexa('#2f58c8'); D2=hexa('#1e3582'); D3=hexa('#f6f1e4'); D4=hexa('#e63e5c'); DO=hexa('#ffc845'); HR=hexa('#f07a9c'); HR2=hexa('#ffc2cf'); random.seed(31)
p.torse([(-.12,.136,.104,-.002),(0,.146,.112,-.004),(.14,.12,.094,.002),(.3,.104,.085,.01),(.46,.12,.1,.015),(.63,.142,.122,.016),(.76,.14,.108,.002),(.9,.116,.086,-.01),(.97,.067,.062,-.012)],D1,.46,18)
for h in(.2,.33,.46,.59,.72): # brandebourgs
    y=Y(p,h); w=.075+.035*max(0,h-.3)/.4; zc=.1+.03*min(1,max(0,h-.2)/.4)*(1 if h<.7 else .6)
    p.tube([(-w,y+.014,zc-.026),(-w*.5,y-.004,zc+.002),(0,y,zc+.012),(w*.5,y-.004,zc+.002),(w,y+.014,zc-.026)],.0085,DO,.63,p.bw(y),5)
    for s in(-1,0,1): p.boule((s*w,y+(.014 if s else 0),zc-.02 if s else zc+.016),.0145,DO,.64,p.bw(y),8,5)
for s in(-1,1):
    l='l' if s>0 else 'r'; q0,q1,u=p.J['lowerarm_'+l],p.J['hand_'+l],p.J['upperarm_'+l]; p.jambe(s,lambda t:.088-.034*t if t<.5 else .071-.02*(t-.5)*2,D3,.42); p.tube([(s*(.012+.165),.86,0),(s*.17,.6,0)],.009,DO,.62,{f'thigh_{l}':1},5)
    p.bras(s,lambda t:.055-.008*t,D1,.46,0,.86); p.loft([((q1[0]-s*.1,q1[1],q1[2]),.058,.056),((q1[0]-s*.045,q1[1],q1[2]),.074,.07),((q1[0]-s*.03,q1[1],q1[2]),.05,.05)],(0,0,1),(0,1,0),D4,.52,{f'lowerarm_{l}':1},12); anneau(p,(q1[0]-s*.1,q1[1],q1[2]),.06,.009,DO,.62,{f'lowerarm_{l}':1},(0,0,1),(0,1,0)); p.main(s,D3,.4,1.1)
    p.boule(u+np.array([s*.012,.022,0]),(.088,.058,.096),DO,.63,{f'clavicle_{l}':.3,f'upperarm_{l}':.7},14,7)
    for i in range(7): b=u+np.array([s*(.012+.08*cos(-1.2+.4*i)),.012,.09*sin(-1.2+.4*i)]); p.tube([b,b+np.array([s*.05,-.055,0])],[.011,.008],DO,.62,{f'upperarm_{l}':1},5)
bottes(p,NOIR,DO,.46,1.0,D3)
for s in(-1,1): f=p.J['foot_l']; l='l' if s>0 else 'r'; p.meche([(s*f[0],.45,.085),(s*f[0],.39,.1),(s*f[0],.33,.09)],.018,D4,.5,{f'calf_{l}':1})
n=8
for i in range(n): a=(i+.5)*2*pi/n; x,z=sin(a)*.145,-cos(a)*.112; p.chaine(f'jupe_{i}','pelvis',[(x*1.04,Y(p,.06),z*1.06),(x*1.9,.87,z*2.05),(x*2.45,.75,z*2.75)],.42)
p.basque([f'jupe_{i}' for i in range(n)]+['jupe_0'],None,D4,hexa('#ff7d92'),.48,None,DO); ceinture(p,Y(p,.05),.152,.118,.055,D3,.42,boucle=DO)
# grande caisse sur la hanche arrière et cymbales dans le dos
p.loft([((0,1.19,-.15),.0,.0),((0,1.19,-.15),.15,.15),((0,1.19,-.30),.15,.15),((0,1.19,-.30),0,0)],(1,0,0),(0,1,0),D2,.5,S3,20)
for z in(-.155,-.297): anneau(p,(0,1.19,z),.152,.016,DO,.63,S3,(1,0,0),(0,1,0),22)
p.boule((0,1.19,-.302),(.138,.138,.012),D3,.4,S3,18,5); p.boule((0,1.19,-.31),(.05,.05,.008),D4,.52,S3,5,4)
for i in range(8): a=i*pi/4; b=a+pi/8; p.tube([(cos(a)*.155,1.19+sin(a)*.155,-.16),(cos(b)*.158,1.19+sin(b)*.158,-.225),(cos(a+pi/4)*.155,1.19+sin(a+pi/4)*.155,-.295)],.007,D3,.42,S3,4)
for s in(-1,1): c=np.array([s*.2,1.42,-.2]); Rt=Rz(s*-.5)@Rx(.12); p.loft([(c+Rt@np.array([0,0,z]),r,r) for z,r in((-.03,0),(-.034,.045),(-.012,.06),(.004,.19),(-.004,.192),(-.02,.06),(-.028,0))],Rt@np.array([1,0,0]),Rt@np.array([0,1,0]),DO,.63,S3,24)
p.loft([((0,1.43,-.004),.075,.07),((0,1.49,.0),.066,.064),((0,1.505,0),.078,.075)],(1,0,0),(0,0,1),D4,.52,{'spine_03':.5,'neck_01':.5},14)
p.tete(PEAU,menton=.88,larg=.96); p.visage(hexa('#3a78ff'),NOIR,hexa('#c04a6c'),peau=PEAU,oeil=1.14,sourire=.024,bouche=hexa('#b83a54')); o=p.H
p.boule(o+np.array([0,.032,-.024]),(.162,.162,.17),HR,.44,T,18,10,f=lambda q,d:q*(.8 if d[2]>.28 and d[1]<.45 else 1))
for x0,x1,y1 in((.03,.13,-.0),(.05,.1,.05),(-.02,-.11,.03),(0,-.145,-.05),(.0,-.05,.07),(.06,.155,-.06)): p.meche([o+np.array([x0,.17,.05]),o+np.array([(x0+x1)*.55,.15,.14]),o+np.array([x1,.075,.142]),o+np.array([x1*1.06,y1,.1])],.034,HR,.44,c2=HR2)
for s in(-1,1): # couettes à anglaises
    c=p.chaine('couette_'+('l' if s>0 else 'r'),'Head',[(s*.15,o[1]+.03,-.07),(s*.25,o[1]-.06,-.11),(s*.27,o[1]-.24,-.11),(s*.25,o[1]-.42,-.1)],.2); C=c if isinstance(c,list) and len(c)==4 else p.ch[-1]['pts']; N_=p.ch[-1]['nom']; p.boule((s*.155,o[1]+.035,-.07),(.045,.045,.045),D4,.52,T,8,6)
    for k in range(3): V=[]; R_=[]; Wk=[];
    m=16; pts=[]; Wk=[]; Rr=[]
    for i in range(m+1):
        u=i/m*3; j=min(2,int(u)); f=u-j; b=np.array(C[j])*(1-f)+np.array(C[j+1])*f; a=i*1.05; rr=.03*(1-i/m*.5); pts.append(b+np.array([cos(a)*rr,0,sin(a)*rr])); Rr.append(max(.004,.052*(1-i/m)**.55)); Wk.append({'Head':1} if u<.35 else {f'{N_}_{min(2,int(round(u-.35)))}':1})
    p.tube(pts,Rr,HR,.44,Wk,8)
t0=o+np.array([0,.125,-.02]); Rt=Rx(-.1)@Rz(.06); p.loft([(t0+Rt@np.array([0,y,0]),a,b) for y,a,b in((-.01,.158,.166),(.0,.162,.17),(.08,.156,.164),(.18,.172,.18),(.195,.178,.186),(.206,.164,.172),(.2,0,0))],Rt@np.array([1,0,0]),Rt@np.array([0,0,1]),D2,.5,T,22)
for y,r in((.01,.166),(.178,.18)): p.loft([(t0+Rt@np.array([0,y-.014,0]),r,r*1.045),(t0+Rt@np.array([0,y+.014,0]),r+.002,r*1.045+.002)],Rt@np.array([1,0,0]),Rt@np.array([0,0,1]),DO,.63,T,22)
p.loft([(t0+Rt@np.array([0,-.002,.12]),.15,.012),(t0+Rt@np.array([0,-.022,.2]),.128,.012),(t0+Rt@np.array([0,-.042,.25]),.07,.008)],Rt@np.array([1,0,0]),Rt@np.array([0,1,0]),NOIR,.55,T,14); p.boule(t0+Rt@np.array([0,.1,.168]),(.042,.05,.014),DO,.64,T,8,6); p.boule(t0+Rt@np.array([0,.1,.182]),(.018,.022,.01),D4,.52,T,7,5)
for i in range(5): b=t0+Rt@np.array([0,.185,.12]); p.meche([b,b+np.array([(i-2)*.012,.12,.012]),b+np.array([(i-2)*.03,.23,-.015-.01*i]),b+np.array([(i-2)*.05,.27-.03*abs(i-2),-.07])],.042,D3 if i%2 else D4,.42,T,D3)
g=p.J['hand_r']+np.array([-.08,-.02,.03]); p.tube([g+np.array([0,.02,-.18]),g+np.array([0,.02,.38])],[.012,.009],D3,.42,{'hand_r':1},7); p.boule(g+np.array([0,.02,-.2]),.034,DO,.64,{'hand_r':1},10,7); p.boule(g+np.array([0,.02,.39]),.02,DO,.64,{'hand_r':1},8,5); P.append(p)
# ------------------------------------------------------------------ GOLEM : blocs rigides, un par os
p=Perso('golem',jambe=.92,torse=1.12,epaule=1.5,bras=1.12,taille=1.25); random.seed(2); N1=hexa('#c9b492'); N2=hexa('#a08a6b'); N3=hexa('#ddccad'); BR=(1.,.62,.18); MO=hexa('#6f8f4a')
def bloc(o,d,c,W,id,g=0):
    s0=random.uniform(0,9); p.boule(o,np.array(d)*.62,c,id,W,8,5,f=lambda q,e:q*np.array([1,1,1])*(1+.2*(max(abs(e))-.75))*(1+.1*math.floor(2.2*sin(e[0]*4+e[1]*5+s0)))*(1/max(.62,max(abs(e))))*.86)
bloc((0,1.02,0),(.34,.2,.28),N2,BA,.36); bloc((0,1.24,.0),(.42,.24,.34),N1,{'spine_02':1},.34); bloc((0,1.5,.0),(.62,.34,.44),N3,S3,.32); bloc((-.2,1.66,-.05),(.3,.2,.3),N2,S3,.36); bloc((.22,1.68,-.04),(.28,.18,.3),N1,S3,.34)
p.boule((0,1.5,.22),(.07,.07,.05),BR,1.,S3,8,6)
for a in range(5): b=a*1.257; p.tube([(cos(b)*.07,1.5+sin(b)*.07,.235),(cos(b+.2)*.15,1.5+sin(b+.2)*.12,.225),(cos(b)*.22,1.5+sin(b)*.16,.19)],[.012,.008,.002],BR,1.,S3,4)
o=p.H+np.array([0,.02,.06]); bloc(o,(.32,.32,.32),N3,T,.30); bloc(o+np.array([0,.12,.03]),(.35,.12,.32),N2,T,.36); bloc(o+np.array([0,-.11,.07]),(.26,.1,.22),N1,T,.34); p.boule(o+np.array([0,.0,.155]),(.026,.05,.03),N3,.31,T,7,5)
for s in(-1,1):
    l='l' if s>0 else 'r'; p.boule(o+np.array([s*.066,.028,.142]),(.03,.022,.02),BR,1.,T,8,5); a,b,h=p.J['upperarm_'+l],p.J['lowerarm_'+l],p.J['hand_'+l]; bloc(a+np.array([s*.05,.02,0]),(.3,.3,.32),N2,{f'upperarm_{l}':1},.36); bloc((a+b)/2+np.array([s*.05,0,0]),(.26,.2,.2),N1,{f'upperarm_{l}':1},.34); bloc(b+(h-b)*.45,(.36,.28,.3),N3,{f'lowerarm_{l}':1},.32); bloc(b+(h-b)*.85,(.22,.32,.34),N2,{f'lowerarm_{l}':1},.36); bloc(h+np.array([s*.14,0,0]),(.32,.32,.36),N1,{f'hand_{l}':1},.34); 
    for i in range(3): bloc(h+np.array([s*.3,-.03,.1-.1*i]),(.13,.16,.1),N3 if i%2 else N2,{f'hand_{l}':1},.32+.03*(i%2))
    p.tube([b+(h-b)*.2+np.array([0,.1,.09]),b+(h-b)*.5+np.array([0,.06,.155]),b+(h-b)*.75+np.array([0,.11,.12])],[.004,.012,.003],BR,1.,{f'lowerarm_{l}':1},4)
    t,c,f=p.J['thigh_'+l],p.J['calf_'+l],p.J['foot_'+l]; bloc((t+c)/2+np.array([s*.05,.02,0]),(.24,.34,.26),N1,{f'thigh_{l}':1},.34); bloc((c+f)/2+np.array([s*.06,0,0]),(.28,.32,.3),N2,{f'calf_{l}':1},.36); bloc(f+np.array([s*.06,-.03,.06]),(.32,.16,.42),N3,{f'foot_{l}':1},.32)
for q in((-.24,1.77,.0),(.2,1.78,-.08),(0,1.72,.05)): p.boule(q,(.12,.03,.1),MO,.48,S3,9,5)
P.append(p)
ecrit(P,'/home/claude/madmoon/web/assets/mages.glb')
