"""La ville en étages : rue, soutènements, pont, ascenseurs, horloges, ateliers, néons. Avant d'une pièce = -Y (donc +Z dans le jeu)."""
src=open(__file__.replace('ville.py','decor.py')).read(); exec(src[:src.index('W,H=2.5,3.')])
CUIV=(.72,.40,.24); ACIER=(.55,.6,.66); PIER2=(.62,.55,.52); PIER3=(.74,.66,.58); PF=(.40,.35,.40); FONTE=(.16,.18,.26); FONT2=(.24,.27,.38); ROUI=(.55,.27,.17); EMAIL=(.12,.42,.44); PRUNE=(.36,.16,.30)
NR=(1.7,.30,.36); NC=(.35,1.35,1.6); NJ=(1.7,1.1,.35); NV=(.5,1.6,.7); NM=(1.6,.45,1.35); NB=(1.5,1.45,1.3); pi=math.pi; X_=('X',pi/2); cs=math.cos; sn=math.sin
R=random.Random(9)
def rond(p,x,y,z,r,c,id=.5,ep=.1,n=16): return p.cone(x,y,z,r,r,ep,c,id,n,X_)
def cerceau(p,x,y,z,r,t,c,id=.5,n=20,a0=0,a1=2*pi,k=5): return p.tube([(x+cs(a0+(a1-a0)*i/n)*r,y,z+sn(a0+(a1-a0)*i/n)*r) for i in range(n+1)],t,c,id,k)
def engr(p,x,y,z,r,c,id=.62,n=10,ep=.12,ray=4,plein=False):
    for i in range(n):
        a=i*2*pi/n; p.boite(x+cs(a)*r,y,z+sn(a)*r,r*.3,ep,r*3.2/n,c,id,0,('Y',-a))
    if plein: rond(p,x,y,z,r,c,id,ep*.9,n*2)
    else:
        cerceau(p,x,y,z,r*.86,r*.13,c,id,n*2,k=4)
        for i in range(ray): a=i*pi/ray*2+.2; p.boite(x+cs(a)*r*.42,y,z+sn(a)*r*.42,r*.86,ep*.6,r*.13,c,id,0,('Y',-a))
    rond(p,x,y,z,r*.24,OR,.66,ep*1.5,10)
def arc(p,x,y,z,r,t,c,id,n=10,ep=None): # voussoirs
    for i in range(n):
        a=pi*(i+.5)/n; p.boite(x+cs(a)*r,y,z+sn(a)*r,t,ep or t,pi*r/n*1.04,c,id+(i%2)*.03,.015,('Y',-a))
# ---------- garde-corps de fonte : 2,5 m
p=P(); p.boite(0,0,.98,2.5,.13,.09,FONT2,.52,.02); p.boite(0,0,.1,2.5,.16,.14,PF,.3,0); p.boite(0,0,.78,2.5,.05,.04,FONT2,.56,0)
for x in(-1.25,): p.boite(x,0,.55,.16,.2,1.1,FONTE,.44,.02); p.boule(x,0,1.2,.12,OR,.66,8)
for i in range(4):
    x=-.9+i*.6; cerceau(p,x,0,.44,.24,.025,FONTE,.5,10,k=4); p.boite(x+.3,0,.44,.04,.05,.62,FONTE,.5,0)
p.ecrit('garde')
# ---------- soutènement 5 m x 7 m, deux modèles
def soubas(p,trou):
    y=0
    for r in range(7):
        n=4; dec=(r%2)*.6
        for i in range(-1,n+1):
            x0=-2.5+i*1.25+dec; x1=x0+1.25; a=max(-2.5,x0); b=min(2.5,x1)
            if b-a<.15: continue
            cx=(a+b)/2; cz=r+.5
            if trou(cx,cz,(b-a)/2): continue
            v=.88+R.random()*.2; c=tuple(q*v for q in (PIER2 if R.random()<.7 else PIER3)); p.boite(cx,R.random()*.05,cz,b-a-.03,.5,.97,c,.3+R.random()*.08,.03)
    p.boite(0,.26,3.5,5,.05,7,(.2,.17,.22),.2,0); p.boite(0,-.06,6.86,5,.72,.3,PIER3,.44,.03); p.boite(0,-.12,.22,5,.6,.44,PF,.24,.03)
p=P(); soubas(p,lambda x,z,w: abs(x)<1.5+w*.4 and z<3.6); arc(p,0,-.12,2.1,1.72,.42,PIER3,.46,11,.62)
for s in(-1,1): p.boite(s*1.72,-.12,1.05,.42,.62,2.1,PIER3,.46,.03)
p.boite(0,.2,1.9,3.1,.05,3.7,(.13,.11,.17),.6,0); p.boite(0,.05,1.0,3.0,.08,.08,OR,.66,0) # échoppe : comptoir et vitrine éclairée
p.boite(0,-.12,.5,2.9,.34,1.,BOIS,.54,.02); p.boite(0,.14,1.95,2.9,.04,1.7,NJ,1,0); rond(p,0,.14,2.6,1.35,NJ,1,.04,18)
for x in(-.95,0,.95): p.boite(x,.1,2.1,.07,.07,2.9,FONTE,.5,0)
p.boite(0,.1,2.55,2.9,.07,.07,FONTE,.5,0)
for i in range(6): p.boite(-1.25+i*.5,-.62,2.75-.0,.5,1.1,.06,(ROUGE if i%2 else CREME),.7,0,('X',.5))
p.boite(0,-.3,4.35,2.6,.14,.66,NOIR,.58,.02); [p.boite(-1+i*.4,-.39,4.35,.22,.04,.34,(NR,NC,NM)[i%3],1,0) for i in range(6)]
p.ecrit('soutien1')
p=P(); soubas(p,lambda x,z,w:False)
for x,r,c in((-1.7,.2,CUIV),(-1.2,.14,ROUI),(1.75,.24,EMAIL)):
    p.cone(x,-.45,3.5,r,r,7,c,.6,8)
    for z in(1.2,3.6,5.8): p.cone(x,-.45,z,r*1.35,r*1.35,.14,LAITON,.68,8)
p.tube([(-1.2,-.45,2.4),(-.4,-.5,2.4),(-.2,-.5,2.6),(-.2,-.5,4.4),(.1,-.5,4.6),(1.75,-.45,4.6)],.1,CUIV,.62,6); cerceau(p,.35,-.62,4.6,.26,.04,ROUGE,.72,10,k=4); p.boite(.35,-.6,4.6,.5,.04,.05,ROUGE,.72,0)
rond(p,.3,-.36,2.2,.72,FONTE,.5,.2,18); rond(p,.3,-.44,2.2,.55,(.1,.09,.13),.42,.1,18) # grand ventilateur
for i in range(5): p.boite(.3+cs(i*1.257)*.26,-.5,2.2+sn(i*1.257)*.26,.42,.03,.2,ACIER,.58,0,('Y',-i*1.257))
rond(p,.3,-.54,2.2,.1,OR,.66,.08,8); p.boite(.3,-.42,5.6,1.5,.3,.12,FONTE,.5,.02); p.boite(.3,-.6,5.9,1.4,.05,.5,NOIR,.55,0); p.boite(.3,-.64,5.9,1.15,.03,.12,NC,1,0); p.boite(.3,-.64,6.05,.7,.03,.07,NM,1,0)
p.ecrit('soutien2')
# ---------- flanc du pont : poutre en treillis de 5 m, sous le tablier (z = 0 au tablier)
p=P(); p.boite(0,0,-.16,5,.5,.34,FONT2,.5,.03); p.boite(0,-.27,-.16,5,.06,.12,OR,.66,0); p.boite(0,0,-1.9,5,.3,.22,FONTE,.46,.02)
for i in range(4):
    x=-2.5+i*1.25; p.boite(x+.625,0,-1.03,.12,.14,2.1,FONTE,.54,0,('Y',.62*(1 if i%2 else -1)))
for x in(-2.5,0): p.boite(x,0,-1.0,.22,.34,1.9,FONTE,.48,.02); rond(p,x,-.2,-1.,.16,OR,.66,.08,8)
arc(p,0,0,-3.3,2.3,.16,FONTE,.5,12,.22)
p.boite(0,0,-2.2,.05,.05,.5,FONTE,.5,0); p.boule(0,0,-2.62,.2,NJ,1,8); p.cone(0,0,-2.42,.3,.08,.14,EMAIL,.6,8)
p.ecrit('travee')
p=P(); p.boite(0,0,-.2,2.5,.3,.42,FONT2,.5,.02); p.boite(0,-.17,-.2,2.5,.05,.1,OR,.66,0); [rond(p,-.9+i*.6,-.17,-.2,.05,OR,.66,.05,6) for i in range(4)]; p.ecrit('bord')
# ---------- pile du pont, 7,1 m
p=P(); p.boite(0,0,.45,2.1,2.1,.9,PIER3,.44,.06); p.boite(0,0,1.1,1.75,1.75,.5,PIER2,.36,.05)
for a in(-1,1):
    for b in(-1,1): p.boite(a*.62,b*.62,3.7,.3,.3,5.,FONTE,.5,.02); p.tube([(a*.62,b*.62,4.6),(a*1.0,b*.9,5.9),(a*1.9,b*1.2,7.05)],.13,FONT2,.54,5)
for z in(2.,3.3,4.6):
    for s in(-1,1): p.boite(0,s*.62,z,1.24,.12,.14,FONT2,.54,0); p.boite(s*.62,0,z,.12,1.24,.14,FONT2,.54,0); p.boite(0,s*.62,z+.65,.09,.09,1.7,FONTE,.5,0,('Y',.76)); p.boite(s*.62,0,z+.65,.09,.09,1.7,FONTE,.5,0,('X',.76))
p.boite(0,0,6.2,1.7,1.7,.3,PIER3,.46,.04); p.boite(0,0,6.85,2.6,2.2,.5,FONT2,.52,.03)
for s in(-1,1): p.boite(0,s*.92,1.12,.9,.06,.3,OR,.66,.01)
p.ecrit('pile')
# ---------- ascenseur : cage de 1 m (répétée) et cabine
p=P()
for a in(-1,1):
    for b in(-1,1): p.boite(a*1.05,b*1.05,.5,.12,.12,1.,FONT2,.52,0)
    p.boite(a*1.05,0,.04,.07,2.1,.08,OR,.66,0); p.boite(a*1.05,0,.5,.04,.04,2.3,FONTE,.5,0,('X',1.12))
p.boite(0,1.05,.04,2.1,.07,.08,OR,.66,0); p.ecrit('cage')
p=P(); p.cone(0,0,.06,1.,1.,.12,PF,.4,14); cerceau_=[p.boite(cs(i*pi/4+.39)*.92,sn(i*pi/4+.39)*.92,1.2,.07,.07,2.3,OR,.66,0) for i in range(8)]; p.tour(0,0,2.3,[(1.05,0),(1.,.12),(.7,.4),(.2,.58),(.05,.8)],EMAIL,.6,12); p.boule(0,0,2.2,.16,NJ,1,8); p.boite(0,.8,.9,.5,.1,.6,LAITON,.62,.02); p.ecrit('cabine')
# ---------- marche d'escalier de 1 m de large (répétée)
p=P(); p.boite(0,0,-.09,1.,.36,.18,PIER3,.42,.02); p.boite(0,-.17,-.02,1.,.04,.05,OR,.62,0); p.ecrit('marche')
# ---------- la grande horloge : 10 x 10 x 34
p=P(); L=4.95
for z,h,l in((0,1.2,5.),(1.2,.5,4.9)): p.boite(0,0,z+h/2,l*2,l*2,h,PIER2 if z else PF,.34,.08)
for a in(-1,1):
    for b in(-1,1):
        p.boite(a*4.25,b*4.25,10.,1.3,1.3,17.,PIER3,.42,.08)
        for z in range(8): p.boite(a*4.25,b*4.25,2.6+z*2.1,1.44,1.44,.9,PIER2,.36,.05)
        p.tour(a*4.25,b*4.25,18.5,[(.95,0),(.8,.4),(.72,1.6),(.95,1.8),(.6,2.4),(.12,4.6)],ZINC,.5,8); p.boule(a*4.25,b*4.25,23.2,.22,OR,.66,8)
for k in range(4): # quatre faces
    g0=set(p.bm.verts); 
    p.boite(0,-3.9,9.5,7.4,.5,16.,PRUNE,.24,0)
    for x in(-2.5,2.5): p.boite(x,-4.25,10.,.36,.4,15.8,FONT2,.52,.03)
    for z in(3.,8.6,14.2,17.8): p.boite(0,-4.3,z,7.6,.5,.4,OR if z>17 else FONT2,.6,.04)
    engr(p,-1.05,-4.35,11.3,1.35,CUIV,.62,14,.24); engr(p,1.15,-4.5,12.7,.95,LAITON,.66,11,.22); engr(p,.9,-4.35,10.1,.72,ACIER,.58,9,.2); engr(p,-1.4,-4.5,13.4,.6,OR,.7,8,.2)
    arc(p,0,-4.3,4.4,2.1,.5,PIER3,.46,11,.7); p.boite(0,-4.1,5.4,3.6,.1,3.4,NJ,1,0)
    for x in(-1.2,-.4,.4,1.2): p.boite(x,-4.2,5.4,.12,.16,3.6,FONTE,.5,0)
    p.boite(0,-4.2,5.6,3.6,.16,.12,FONTE,.5,0)
    # le cadran
    p.boite(0,-4.1,23.2,8.6,.6,8.6,PIER3,.42,.1); rond(p,0,-4.55,23.2,4.05,OR,.66,.5,32); rond(p,0,-4.78,23.2,3.62,(1.25,1.2,1.02),1,.12,32); cerceau(p,0,-4.86,23.2,3.45,.05,NOIR,.5,32,k=4); cerceau(p,0,-4.86,23.2,2.2,.035,NOIR,.5,24,k=4); cerceau(p,0,-4.9,23.2,3.86,.12,(.5,.5,.5),.35,32,k=5)
    for i in range(12): a=pi/2-i*pi/6; p.boite(cs(a)*2.95,-4.88,23.2+sn(a)*2.95,.62 if i%3 else .9,.06,.12 if i%3 else .24,NOIR if i else ROUGE,.5,0,('Y',-a))
    p.boite(0,-3.6,28.1,8.9,1.,1.,PIER2,.36,.08); p.plaque([(-4.2,28.6),(4.2,28.6),(0,31.4)],.6,ZINC2,.5); 
    g=[v for v in p.bm.verts if v not in g0]; bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(k*pi/2,3,'Z'),verts=g)
p.tour(0,0,28.6,[(4.3,0),(3.6,1.2),(2.4,2.2),(1.5,3.2),(1.35,4.4),(1.7,4.6),(1.2,5.4),(.2,8.4)],ZINC,.5,12); p.boule(0,0,37.2,.45,OR,.66,10)
for i in range(6): a=i*pi/3; p.boite(cs(a)*1.45,sn(a)*1.45,32.4,.16,.16,1.3,OR,.66,.01,('Z',a))
p.boule(0,0,32.3,.8,NJ,1,8); p.ecrit('horloge')
p=P(); p.plaque([(-.16,-.7),(.16,-.7),(.2,1.5),(.42,1.7),(0,2.5),(-.42,1.7),(-.2,1.5)],.12,(.12,.08,.16),.7); rond(p,0,-.05,0,.34,OR,.66,.18,14); p.ecrit('aig_h')
p=P(); p.plaque([(-.1,-.9),(.1,-.9),(.1,2.5),(.24,2.7),(0,3.4),(-.24,2.7),(-.1,2.5)],.1,(.75,.1,.12),.74); rond(p,0,-.05,0,.2,OR,.68,.2,12); p.ecrit('aig_m')
# ---------- les deux accès
p=P(); p.boite(0,0,.25,3.6,2.4,.5,PIER2,.36,.06)
for s in(-1,1): p.boite(s*1.5,0,2.3,.62,1.5,4.2,PIER3,.42,.06); p.boite(s*1.5,-.7,2.3,.3,.2,3.8,(.5,.5,.5),.35,.02); p.cone(s*1.5,0,4.7,.3,.02,.9,ZINC,.5,8)
rond(p,0,0,2.4,1.42,FONT2,.52,.7,22); engr(p,0,-.42,2.4,1.12,OR,.66,14,.22); rond(p,0,-.52,2.4,.5,NOIR,.5,.2,14); p.boule(0,-.6,2.4,.34,(.5,.5,.5),.35,10); [p.boule(cs(i*pi/4)*.78,-.5,2.4+sn(i*pi/4)*.78,.09,NJ,1,6) for i in range(8)]
arc(p,0,0,3.2,1.75,.34,PIER3,.46,9,1.1); p.boule(0,0,5.35,.3,OR,.66,8); p.ecrit('acces_porte')
p=P(); p.tour(0,0,0,[(1.5,0),(1.5,.4),(1.1,.6),(.85,1.4),(.7,2.4)],PIER3,.42,12); cerceau(p,0,0,3.9,1.5,.2,OR,.66,24,k=6); rond(p,0,0,3.9,1.34,(1.2,1.16,1.),1,.16,24); [p.boite(cs(pi/2-i*pi/6)*1.08,-.1,3.9+sn(pi/2-i*pi/6)*1.08,.3,.04,.07,NOIR,.5,0,('Y',-(pi/2-i*pi/6))) for i in range(12)]; p.boite(0,-.12,4.35,.08,.04,.95,NOIR,.5,0); p.boite(.25,-.12,3.95,.55,.04,.08,ROUGE,.7,0)
for s in(-1,1): p.tube([(s*.6,0,2.2),(s*1.4,0,2.6),(s*1.75,0,3.6)],.12,FONT2,.52,6); p.boule(s*1.75,0,3.75,.2,(.5,.5,.5),.35,8)
engr(p,0,.3,3.9,1.75,CUIV,.6,16,.2); p.cone(0,0,5.75,.34,.02,.8,ZINC,.5,8); p.ecrit('acces_cadran')
# ---------- ateliers : un portique, un emblème, un anneau de couleur
def portique(p):
    for i in range(3): a=i*2*pi/3+.52; p.boite(cs(a)*4.05,sn(a)*4.05,.3,.6,.6,.6,PIER3,.42,.04,('Z',a)); p.tube([(cs(a)*4.05,sn(a)*4.05,.5),(cs(a)*3.9,sn(a)*3.9,2.8),(cs(a)*2.6,sn(a)*2.6,4.4),(cs(a)*.7,sn(a)*.7,4.9)],.15,FONT2,.52,6); p.boule(cs(a)*3.92,sn(a)*3.92,2.8,.2,OR,.66,8); p.boule(cs(a)*4.05,sn(a)*4.05,.85,.17,(.5,.5,.5),.35,8)
    p.tour(0,0,4.6,[(.9,0),(1.,.2),(.7,.5),(.2,.7)],EMAIL,.58,12); g=[p.boite(cs(i*pi/12)*3.55,sn(i*pi/12)*3.55,.03,.16,.8,.06,(.5,.5,.5),.35,0,('Z',i*pi/12)) for i in range(24)]
def ecrit(p,n): portique(p); p.ecrit('at_'+n)
p=P(); p.tube([(0,0,4.6),(0,0,4.1)],.05,FONTE,.5,5); p.boite(0,0,3.35,.95,.42,.26,ACIER,.6,.03); p.boite(0,0,3.05,.4,.3,.36,FONTE,.5,.02); p.boite(0,0,2.82,.75,.4,.16,FONTE,.5,.02); p.cone(.68,0,3.38,.14,.02,.5,ACIER,.6,8,('Y',pi/2)); p.boite(-.1,-.05,3.9,.09,.09,.95,BOIS,.66,0,('Y',.7)); p.boite(-.46,-.05,4.15,.5,.26,.26,FONT2,.5,.02,('Y',.7)); p.boule(0,0,3.6,.12,(1.8,.7,.2),1,6); ecrit(p,'forge')
p=P(); p.tube([(0,0,4.6),(0,0,4.2)],.05,FONTE,.5,5); p.plaque([(-.6,4.15),(.6,4.15),(.62,3.5),(.38,2.95),(0,2.6),(-.38,2.95),(-.62,3.5)],.2,ACIER,.6); p.plaque([(-.44,4.),(.44,4.),(.46,3.52),(.27,3.05),(0,2.8),(-.27,3.05),(-.46,3.52)],.3,(.16,.28,.5),.5); engr(p,0,-.18,3.5,.26,OR,.66,8,.1); ecrit(p,'blindage')
p=P(); p.tube([(0,0,4.6),(0,0,4.3)],.05,FONTE,.5,5); p.tour(0,0,2.75,[(.05,0),(.42,.08),(.55,.4),(.42,.75),(.16,.95),(.14,1.35),(.2,1.42)],(.8,.35,.45),1,12); p.tour(0,0,4.16,[(.2,0),(.2,.14),(.02,.16)],LAITON,.66,10); p.tube([(.15,0,4.),(.6,0,4.1),(.85,0,3.8),(.85,0,3.2)],.06,CUIV,.62,6); ecrit(p,'distillerie')
p=P(); p.tube([(0,0,4.6),(0,0,4.2)],.05,FONTE,.5,5); rond(p,0,0,3.4,.72,OR,.66,.26,22); rond(p,0,-.13,3.4,.6,(1.2,1.16,1.),1,.06,22); rond(p,0,.13,3.4,.6,(1.2,1.16,1.),1,.06,22); [p.boite(.0+dx,y,3.4+dz,w,.04,h,NOIR,.5,0) for y in(-.18,.18) for dx,dz,w,h in((0,.2,.06,.42),(.14,0,.3,.06))]; [p.cone(s*.42,0,4.2,.2,.2,.2,LAITON,.62,10) for s in(-1,1)]; ecrit(p,'horlogerie')
# ---------- lanternes des toits
p=P(); p.tour(0,0,0,[(.55,0),(.55,.18),(.3,.3),(.12,.5)],PIER3,.42,8); p.tube([(0,0,.4),(0,0,2.7),(.1,0,3.),(.5,0,3.15),(.8,0,3.05)],.07,FONT2,.52,6); p.tube([(0,0,2.),(.35,0,2.5),(.6,0,3.1)],.035,OR,.66,5); p.boite(.8,0,2.95,.04,.04,.2,FONTE,.5,0); p.ecrit('lant_pied')
p=P(); p.tour(0,0,-.55,[(.12,0),(.4,.1),(.5,.45),(.4,.8),(.14,.9)],(1.,1.,1.),1,10); p.tour(0,0,-.62,[(.05,0),(.2,.02),(.2,.1),(.05,.12)],OR,.66,8); p.tour(0,0,.34,[(.2,0),(.22,.08),(.05,.2)],OR,.66,8); [p.boite(cs(i*pi/2)*.47,sn(i*pi/2)*.47,-.1,.03,.03,.8,OR,.66,0) for i in range(4)]; p.boite(0,0,-.85,.05,.05,.4,ROUGE,.7,0); p.ecrit('lant_feu')
# ---------- bornes
p=P(); p.tour(0,0,0,[(.34,0),(.34,.1),(.24,.16),(.24,.78),(.3,.84),(.3,.92),(.2,1.08),(.06,1.16)],(.1,.42,.68),.58,10); [p.cone(s*.3,0,.6,.12,.12,.2,OR,.66,8,('Y',pi/2)) for s in(-1,1)]; p.cone(0,-.3,.55,.15,.15,.18,OR,.66,8,X_); p.boule(0,0,1.18,.08,OR,.66,6); p.ecrit('b_eau')
p=P(); [p.tube([(cs(a)*.42,sn(a)*.42,0),(cs(a)*.2,sn(a)*.2,.5),(cs(a)*.4,sn(a)*.4,.85)],.045,FONTE,.5,5) for a in(.5,2.6,4.7)]; p.tour(0,0,.6,[(.1,0),(.42,.12),(.52,.4),(.47,.4),(.36,.2)],CUIV,.6,12); [p.boule(cs(i*1.3)*.2,sn(i*1.3)*.2,.95+.05*(i%2),.17,(1.9,.7,.18),1,5) for i in range(5)]; p.ecrit('b_feu')
p=P(); [ (p.tour(x,y,0,[(.2,0),(.2,.9),(.12,1.1),(.05,1.16)],(.62,.86,.98),.6,9),p.cone(x,y,1.22,.06,.06,.12,OR,.66,6)) for x,y in((-.2,0),(.2,.06),(0,-.26))]; p.boite(0,-.05,.6,.86,.66,.07,FONTE,.5,.01); p.plaque([(-.12,.35),(.12,.35),(0,.6)],.02,BLANC,.7); [p.cone(cs(i)*.42,sn(i)*.4,.06,.09,.0,.24,(.9,1.,1.1),.85,5) for i in range(7)]; p.ecrit('b_froid')
# ---------- rempart 2,5 m x 4 m
p=P(); p.boite(0,0,.3,2.5,1.4,.6,PF,.26,.05)
for r in range(3): [p.boite(-.94+i*.63+(r%2)*.2-.1,0,1.05+r*.9,.6,1.16,.86,tuple(q*(.9+R.random()*.18) for q in PIER2),.32+R.random()*.06,.03) for i in range(4)]
p.boite(0,0,3.4,2.5,1.4,.24,PIER3,.44,.03); [p.boite(x,0,3.78,.7,1.2,.56,PIER3,.42,.04) for x in(-.75,.75)]
for s in(-1,1): p.boite(0,s*.66,2.2,.9,.05,1.9,(.5,.5,.5),.35,0); rond(p,0,s*.7,2.5,.28,OR,.66,.04,14); p.boite(0,s*.7,3.2,1.1,.09,.09,OR,.66,0)
p.ecrit('rempart')
# ---------- clocher : campanile ouvert posé sur le toit
p=P()
for a in(-1,1):
    for b in(-1,1): p.boite(a*2.,b*2.,1.8,.42,.42,3.6,PIER3,.42,.04)
p.tour(0,0,3.6,[(3.2,0),(3.1,.3),(2.2,1.1),(1.1,1.8),(.7,2.8),(.1,4.6)],ZINC,.5,8); p.boule(0,0,8.4,.26,OR,.66,8); p.boite(0,0,3.45,4.4,.3,.3,BOIS,.6,.03); p.ecrit('campanile')
p=P(); p.tour(0,0,-1.6,[(.95,0),(.92,.14),(.68,.5),(.55,1.1),(.42,1.4),(.1,1.52)],(.95,.62,.2),.64,16); p.boule(0,0,-1.6,.17,FONTE,.5,8); p.boite(0,0,-.03,.12,.12,.2,FONTE,.5,0); p.ecrit('cloche')
# ---------- néons et enseignes, accrochés à un mur (le mur est en y = 0, on dépasse vers -Y)
def lettre(p,x,y,z,c,k,s=.3):
    F=[[(-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)],[(-1,-1,-1,1),(-1,1,1,0),(1,0,-1,-1)],[(-1,1,1,1),(0,1,0,-1)],[(-1,-1,0,1),(0,1,1,-1),(-.5,0,.5,0)],[(-1,1,0,0),(1,1,0,0),(0,0,0,-1)],[(-1,1,-1,-1),(-1,1,1,1),(-1,0,.6,0),(-1,-1,1,-1)],[(-1,-1,1,1),(-1,1,1,-1)],[(-1,1,1,1),(1,1,-1,-1),(-1,-1,1,-1)]][k%8]
    for a,b,d,e in F: l=math.hypot((d-a),(e-b))*s; p.boite(x+(a+d)/2*s,y,z+(b+e)/2*s,l+.06,.06,.075,c,1,0,('Y',-math.atan2(e-b,d-a)))
def enseigne(n,cad,c1,c2,mots,h=4.):
    p=P(); p.boite(0,-.85,h/2,.26,1.2,h,cad,.56,.03); p.boite(0,-.85,h/2,.3,1.28,.0+h+.1,OR,.66,.02) if 0 else None
    for s in(-1,1):
        for i in range(mots): g0=set(p.bm.verts); lettre(p,0,0,0,c1,i*3+n,.3); g=[v for v in p.bm.verts if v not in g0]; bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(s*pi/2,3,'Z'),verts=g); p.bouge(g,(s*.17,-.85,h-.75-i*(h-1.)/max(1,mots-1)*.9))
        for z in(.08,h-.08): p.boite(s*.15,-.85,z,.06,1.16,.06,c2,1,0)
        for y in(-1.42,-.28): p.boite(s*.15,y,h/2,.06,.06,h-.1,c2,1,0)
    for z in(.5,h-.5): p.boite(0,-.14,z,.1,.3,.1,FONTE,.5,0)
    p.ecrit(f'neon{n}')
enseigne(1,(.2,.07,.12),NJ,NR,4,4.4); enseigne(2,(.06,.12,.2),NC,NM,3,3.4); enseigne(3,(.1,.16,.1),NV,NJ,5,5.4)
p=P(); p.boite(0,-.12,.0,3.4,.2,1.,NOIR,.56,.03); [lettre(p,-1.2+i*.6,-.26,0,NM if i%2 else NC,i*5+2,.24) for i in range(5)]; cerceau(p,0,-.24,0,.0,.0,NR,1) if 0 else None; [p.boule(-1.65+i*.33,-.25,s*.46,.05,NJ,1,4) for i in range(11) for s in(-1,1)]; p.ecrit('neon4')
p=P(); cerceau(p,0,-.3,0,1.,.07,NJ,1,20,.6,2*pi-.6,4); cerceau(p,.42,-.3,0,.75,.05,NJ,1,16,1.1,2*pi-1.1,4); p.boule(.55,-.3,.35,.07,NC,1,5); p.boule(.8,-.3,-.2,.05,NC,1,5); p.boite(-.2,-.12,0,.1,.3,.1,FONTE,.5,0); p.ecrit('neon5') # croissant
# ---------- fils de linge et de lanternes : 10 m tendus entre deux murs
p=P(); L_=[(-5+i,0,-.9*(1-((i-5)/5)**2)) for i in range(11)]; p.tube(L_,.02,NOIR,.5,3)
for i in range(1,10): x,_,z=L_[i]; p.tour(x,0,z-.42,[(.05,0),(.18,.06),(.2,.2),(.16,.34),(.05,.38)],(NR,NJ,NR,NC)[i%4],1,6)
p.ecrit('guirlande')
p=P(); p.tube([(-5+i,0,-.6*(1-((i-5)/5)**2)) for i in range(11)],.02,NOIR,.5,3)
for i,c in enumerate(((.85,.3,.25),CREME,(.25,.5,.6),(.9,.75,.35),BLANC,(.4,.3,.5))): x=-3.6+i*1.4; z=-.6*(1-(x/5)**2); w=.42+.2*(i%2); p.plaque([(x-w,z),(x+w,z),(x+w*.9,z-1.-.3*(i%3)),(x-w*.9,z-1.-.3*(i%3))],.03,c,.6+.02*i)
p.ecrit('linge')
p=P(); p.boite(0,-.35,.35,.95,.6,.7,(.72,.74,.76),.6,.03); rond(p,-.12,-.68,.36,.27,NOIR,.5,.04,12); [p.boite(-.12+cs(i*1.05)*.13,-.71,.36+sn(i*1.05)*.13,.24,.02,.06,ACIER,.58,0,('Y',-i*1.05)) for i in range(6)]; p.boite(0,-.2,-.05,1.,.5,.08,FONTE,.5,0); p.ecrit('clim')
# ---------- cabine de téléphérique
p=P(); p.boite(0,0,0,1.9,3.2,1.5,(.75,.18,.14),.58,.14); p.boite(0,0,.35,1.96,2.9,.75,NJ,1,.02); [p.boite(s*.98,y,.35,.05,.1,.8,OR,.66,0) for s in(-1,1) for y in(-1.45,-.5,.5,1.45)]; p.boite(0,0,.85,2.1,3.4,.2,CREME,.6,.06); p.boite(0,0,-.35,2.,3.3,.14,CREME,.6,.03); p.tube([(0,0,.9),(0,0,2.4)],.09,FONTE,.5,6); p.boite(0,0,2.5,.3,1.4,.3,FONT2,.52,.03); [p.cone(0,y,2.66,.2,.2,.12,OR,.66,10,('Y',pi/2)) for y in(-.5,.5)]; p.ecrit('nacelle')
# ---------- la base : le kiosque du marchand et le croissant de la fontaine
p=P(); p.tour(0,0,0,[(2.6,0),(2.6,.3),(2.3,.4),(2.3,.7),(1.9,.7),(1.8,.5)],PIER3,.42,20); p.tour(0,0,.52,[(1.85,0),(.01,.02)],(.4,.8,1.),1,20); p.tour(0,0,.4,[(.4,0),(.3,.5),(.5,.8),(.2,1.1),(.2,1.9)],PIER2,.36,10)
cerceau(p,.15,0,3.2,1.05,.0,OR,.66) if 0 else None; pts=[]; n=18
for i in range(n+1): a=.75+(2*pi-1.5)*i/n; pts.append((cs(a)*1.25,3.3+sn(a)*1.25))
for i in range(n+1): a=2*pi-1.02-(2*pi-2.04)*i/n; pts.append((.42+cs(a)*.95,3.3+sn(a)*.95))
p.plaque(pts,.34,(1.3,1.1,.6),1); p.ecrit('fontaine')
p=P(); p.boite(0,0,.5,3.6,1.3,1.,BOIS,.54,.05); p.boite(0,-.1,1.04,3.8,1.6,.1,OR,.66,.02); [p.boite(s*1.75,y,1.8,.14,.14,1.8,BOISC,.6,.02) for s in(-1,1) for y in(-.6,.6)]; p.boite(0,.62,1.9,3.4,.06,1.5,PRUNE,.3,0)
for i in range(8): p.boite(-1.75+i*.5,-.1,2.95-.0,.5,2.2,.09,(.5,.5,.5) if i%2 else CREME,.35 if i%2 else .62,0,('X',.22))
[p.boite(-1.4+i*.55,.4,1.35+.0*(i%2),.34,.34,.5,(CUIV,EMAIL,ROUGE,LAITON,ACIER,(.5,.3,.6))[i],.62,.03) for i in range(6)]; [p.boule(-1.2+i*.8,-.5,1.24,.14,(NC,NM,NJ,NV)[i],1,6) for i in range(4)]; engr(p,0,-1.,3.35,.42,OR,.66,9,.12); p.boule(-1.6,-1.05,2.5,.15,NJ,1,6); p.boule(1.6,-1.05,2.5,.15,NJ,1,6); p.ecrit('kiosque')
# ---------- petits objets de jeu
p=P(); p.boite(0,0,0,.62,.16,.8,(.36,.1,.4),.5,.03); p.boite(.03,0,0,.56,.2,.72,CREME,.7,.01); p.boite(-.29,0,0,.06,.2,.82,OR,.66,.01); p.boule(0,-.12,.02,.13,NM,1,8); cerceau(p,0,-.1,.02,.22,.02,OR,.66,14,k=4); p.ecrit('livre')
p=P(); engr(p,0,0,0,.62,OR,.66,12,.22); engr(p,0,.02,0,.34,CUIV,.6,9,.3); p.ecrit('rouage_o')
p=P(); cerceau(p,0,0,.3,.17,.045,OR,.66,12,k=5); p.boite(0,0,-.08,.07,.07,.5,OR,.66,0); p.boite(.1,0,-.25,.18,.06,.07,OR,.66,0); p.boite(.08,0,-.12,.13,.06,.06,OR,.66,0); p.ecrit('cle')
def caillou(n,c,id,g):
    q=random.Random(g); p=P(); v=p.boule(0,0,.3,.42,c,id,ico=2)
    for w in v: w.co=Vector((w.co.x*(1+q.uniform(-.24,.2)),w.co.y*(1+q.uniform(-.24,.2)),.3+(w.co.z-.3)*(.72+q.uniform(-.16,.2))))
    p.ecrit(n,20)
caillou('gravat1',(.66,.58,.5),.4,3); caillou('gravat2',(.58,.42,.36),.36,8); caillou('glacon',(.8,1.1,1.3),.8,5)
p=P(); p.tour(0,0,0,[(.16,0),(.18,.05),(.05,.1)],FONTE,.5,8); p.tour(0,0,.1,[(.1,0),(.17,.1),(.17,.3),(.1,.4)],(1.7,1.2,.5),1,8); p.tour(0,0,.5,[(.17,0),(.12,.1),(.02,.18)],OR,.66,8); cerceau(p,0,0,.72,.09,.015,OR,.66,8,k=3); p.ecrit('balise_o')
p=P(); p.boite(0,0,1.4,.2,.2,2.8,BOIS,.55,.02); [p.boite(s*1.45,b*1.45,1.4,.16,.16,2.8,BOIS,.55,.02) for s in(-1,1) for b in(-1,1)]; [p.boite(0,s*1.45,1.4,.1,.1,3.9,BOISC,.6,0,('Y',.8*s)) for s in(-1,1)]; [p.boite(s*1.45,0,1.4,.1,.1,3.9,BOISC,.6,0,('X',.8*s)) for s in(-1,1)]; [p.boite(-1.3+i*.52,0,2.74,.48,3.1,.12,BOISC,.62+.02*(i%3),.01) for i in range(6)]; [p.boite(0,s*1.45,.08,3.1,.14,.16,(.94,.5,.14),.6,.01) for s in(-1,1)]; [p.boite(s*1.45,0,.08,.14,3.1,.16,(.94,.5,.14),.6,.01) for s in(-1,1)]; p.ecrit('echaf')
p=P(); [p.boite(-.42+i*.21,0,-.06,.19,1.02,.1,BOISC,.6+.03*(i%3),.01) for i in range(0,5)]; [p.boite(0,s*1.05,-.1,1.,.1,.2,(.94,.5,.14),.6,.01) for s in(-1,1)]; [p.boite(-.5,s*1.05,.4,.06,.06,.9,FONTE,.5,0) for s in(-1,1)]; [p.boite(0,s*1.05,.82,1.,.04,.04,OR,.66,0) for s in(-1,1)]; p.ecrit('passerelle')
p=P(); p.boite(0,0,.6,1.6,.5,1.2,PIER3,.42,.05); p.boite(0,0,1.16,1.7,.62,.12,(.94,.5,.14),.6,.02); p.ecrit('muret')
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath='/home/claude/madmoon/web/assets/ville.glb',export_format='GLB',export_yup=True,export_apply=True,export_vertex_color='NAME',export_vertex_color_name='Color',export_active_vertex_color_when_no_material=True,export_materials='NONE',export_animations=False)
T=0
for o in bpy.data.objects: n=sum(len(p.vertices)-2 for p in o.data.polygons); T+=n; print(o.name,n,end=' | ')
print('\ntotal',T)
