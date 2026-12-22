"""Pièces du décor, modélisées en Python/Blender. Couleur de sommet = teinte + numéro de pièce (alpha) ; alpha 0.10 = mur teinté par maison, 0.35 = couleur d'équipe, 1 = lumineux."""
import bpy, bmesh, math, sys, random
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(4)
PIERRE=(.86,.78,.63); CREME=(.93,.86,.72); BOIS=(.62,.43,.25); BOISC=(.8,.62,.4); ZINC=(.34,.42,.52); ZINC2=(.27,.34,.44); FER=(.10,.22,.19); FERC=(.16,.36,.30); NOIR=(.09,.08,.12); OR=(.85,.6,.2); VITRE=(1.,.72,.34); VERTV=(.13,.34,.36); ROUGE=(.72,.17,.12); BLANC=(.95,.92,.85); BRIQUE=(.66,.33,.24); LAITON=(.78,.55,.22); FEU1=(.24,.44,.27); FEU2=(.36,.55,.3); TOILE=(.88,.8,.62)
class P:
    """une pièce = un bmesh qu'on remplit"""
    def __init__(s): s.bm=bmesh.new(); s.col=s.bm.loops.layers.float_color.new('Color'); s.uv=s.bm.loops.layers.uv.new('UVMap'); s.m=(0,0)
    def fini(s,geo,c,id):
        fs=set()
        for v in geo:
            for f in v.link_faces: fs.add(f)
        for f in fs:
            for l in f.loops: l[s.col]=(*c,id); l[s.uv].uv=s.m
        return geo
    def boite(s,x,y,z,w,d,h,c,id=.5,b=.02,rot=None,seg=1):
        n0=len(s.bm.verts); g=bmesh.ops.create_cube(s.bm,size=1)['verts']; bmesh.ops.scale(s.bm,vec=(w,d,h),verts=g)
        if b and (max(w,d,h)<.62 or min(w,d,h)<.19): b=0
        if b: 
            e=list({e for v in g for e in v.link_edges}); r=bmesh.ops.bevel(s.bm,geom=e,offset=min(b,min(w,d,h)*.45),segments=seg,affect='EDGES',profile=.5); g=[v for v in s.bm.verts if v.index==-1 or v.index>=n0]; s.bm.verts.index_update(); g=list(s.bm.verts)[n0:]
        if rot: bmesh.ops.rotate(s.bm,cent=(0,0,0),matrix=Matrix.Rotation(rot[1],3,rot[0]),verts=g)
        bmesh.ops.translate(s.bm,vec=(x,y,z),verts=g); s.bm.verts.index_update(); return s.fini(g,c,id)
    def cone(s,x,y,z,r1,r2,h,c,id=.5,n=10,axe=None,cap=True):
        g=bmesh.ops.create_cone(s.bm,cap_ends=cap,segments=n,radius1=r1,radius2=max(r2,.001),depth=h)['verts']
        if axe: bmesh.ops.rotate(s.bm,cent=(0,0,0),matrix=Matrix.Rotation(axe[1],3,axe[0]),verts=g)
        bmesh.ops.translate(s.bm,vec=(x,y,z),verts=g); return s.fini(g,c,id)
    def boule(s,x,y,z,r,c,id=.5,n=10,e=(1,1,1),ico=None):
        g=(bmesh.ops.create_icosphere(s.bm,subdivisions=ico,radius=r) if ico else bmesh.ops.create_uvsphere(s.bm,u_segments=n,v_segments=max(5,n*2//3),radius=r))['verts']; bmesh.ops.scale(s.bm,vec=e,verts=g); bmesh.ops.translate(s.bm,vec=(x,y,z),verts=g); return s.fini(g,c,id)
    def tour(s,x,y,z,prof,c,id=.5,n=16,ang=2*math.pi):
        """solide de révolution : prof = [(r,z)]"""
        rs=[]
        for r,h in prof: rs.append([s.bm.verts.new((x+math.cos(a)*r,y+math.sin(a)*r,z+h)) for a in [i*ang/n for i in range(n)]])
        g=[v for r in rs for v in r]
        for a,b in zip(rs,rs[1:]):
            for i in range(n): s.bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
        return s.fini(g,c,id)
    def tube(s,pts,r,c,id=.5,n=6,r2=None):
        pts=[Vector(p) for p in pts]; rs=[]; m=len(pts)
        for i,p in enumerate(pts):
            t=(pts[min(i+1,m-1)]-pts[max(i-1,0)]).normalized(); a=t.cross(Vector((0,0,1)) if abs(t.z)<.9 else Vector((1,0,0))).normalized(); b=t.cross(a); q=r+(r2-r)*i/(m-1) if r2 is not None else r
            rs.append([s.bm.verts.new(p+(a*math.cos(k*2*math.pi/n)+b*math.sin(k*2*math.pi/n))*q) for k in range(n)])
        for A,B in zip(rs,rs[1:]):
            for i in range(n): s.bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
        s.bm.faces.new(rs[0][::-1]); s.bm.faces.new(rs[-1]); return s.fini([v for R in rs for v in R],c,id)
    def plaque(s,pts,ep,c,id=.5,dir=(0,1,0)):
        """polygone (x,z) épaissi le long de y"""
        y0=dir[1]; A=[s.bm.verts.new((p[0],-ep/2,p[1])) for p in pts]; B=[s.bm.verts.new((p[0],ep/2,p[1])) for p in pts]; n=len(pts)
        f=[s.bm.faces.new(A),s.bm.faces.new(B[::-1])]+[s.bm.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n])) for i in range(n)]; bmesh.ops.triangulate(s.bm,faces=f[:2]); return s.fini(A+B,c,id)
    def bouge(s,g,v): bmesh.ops.translate(s.bm,vec=v,verts=g)
    def ecrit(s,nom,lisse=35):
        bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces); me=bpy.data.meshes.new(nom); s.bm.to_mesh(me); me.color_attributes.active_color_index=0; me.color_attributes.render_color_index=0; o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o)
        for p in me.polygons: p.use_smooth=True
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(lisse)); o.select_set(False); return o
W,H=2.5,3.
def fond(p,ep=.22): # côté coulisses : toile et châssis de bois
    p.boite(0,ep/2+.01,H/2,W*.98,.03,H*.98,TOILE,.62,0)
    for x in(-W/2+.09,W/2-.09): p.boite(x,ep/2+.07,H/2,.12,.1,H*.97,BOIS,.66,.01)
    for z in(.1,H-.1): p.boite(0,ep/2+.07,z,W*.94,.1,.12,BOIS,.66,.01)
    p.boite(0,ep/2+.08,H/2,.09,.08,math.hypot(W,H)*.86,BOISC,.7,.01,('Y',math.atan2(W,H)))
def cadre(p,z0,h,w): # mur plein autour d'une ouverture centrée
    lat=(W-w)/2
    for s in(-1,1): p.boite(s*(w/2+lat/2),0,H/2,lat+.004,.22,H,CREME,.10,.012)
    if z0>.02: p.boite(0,0,z0/2,w+.02,.22,z0,CREME,.10,.0)
    p.boite(0,0,(z0+h+H)/2,w+.02,.22,H-z0-h,CREME,.10,0)
    p.boite(0,-.13,H-.12,W+.02,.14,.16,PIERRE,.2,.03); p.boite(0,-.12,.06,W+.02,.1,.12,PIERRE,.2,.02)
def fenetre(p,z0,h,w,volets=True,cv=VERTV):
    p.boite(0,.02,z0+h/2,w-.04,.04,h-.04,VITRE,1.,0)
    for s in(-1,1): p.boite(s*(w/2-.05),-.05,z0+h/2,.1,.14,h,BLANC,.42,.015)
    p.boite(0,-.05,z0+h-.05,w,.14,.1,BLANC,.42,.015); p.boite(0,-.04,z0+h/2,.07,.1,h,BLANC,.42,.01)
    for k in(.36,.7): p.boite(0,-.03,z0+h*k,w-.1,.06,.045,BLANC,.42,0)
    p.boite(0,-.17,z0-.03,w+.24,.2,.1,PIERRE,.22,.02); p.boite(0,-.16,z0+h+.09,w+.3,.16,.14,PIERRE,.22,.03); p.boite(0,-.2,z0+h+.13,.22,.14,.26,PIERRE,.24,.03)
    if volets:
        for s in(-1,1):
            x=s*(w/2+.27); p.boite(x,-.14,z0+h/2,.46,.05,h,cv,.46,.012)
            for k in range(3): p.boite(x,-.17,z0+h*(k*1.9+1.1)/6.2,.34,.03,h*.09,tuple(v*.72 for v in cv),.48,0,('X',.4))
p=P(); cadre(p,.85,1.55,1.05); fenetre(p,.85,1.55,1.05); fond(p); p.ecrit('mur_fen')
p=P(); cadre(p,.12,2.3,1.2); fenetre(p,.12,2.3,1.2,False)
p.boite(0,-.42,.05,2.2,.72,.12,PIERRE,.25,.03)
for s in(-1,1): p.boite(s*.8,-.3,-.16,.16,.42,.3,PIERRE,.26,.04)
p.tube([(-1.05,-.1,.95),(-1.05,-.72,.95),(1.05,-.72,.95),(1.05,-.1,.95)],.035,NOIR,.5)
for i in range(9):
    x=-1.+i*.25; p.tube([(x,-.72,.1),(x+(.05 if i%2 else -.05),-.76,.35),(x-(.05 if i%2 else -.05),-.72,.62),(x,-.72,.95)],.02,NOIR,.52,4)
for x in(-.5,.5): p.tube([(x+.2*math.cos(a),-.73,.5+.2*math.sin(a)) for a in[k*.7 for k in range(10)]],.02,OR,.54,4)
fond(p); p.ecrit('mur_balcon')
p=P(); cadre(p,0,2.35,1.15); p.boite(0,.0,1.12,1.02,.1,2.24,(.36,.13,.12),.4,.02)
for s in(-1,1):
    p.boite(s*.26,-.07,.62,.38,.05,.8,(.45,.17,.14),.41,.02); p.boite(s*.26,-.07,1.6,.36,.05,.86,VITRE,1.,0); p.boite(s*.62,-.13,1.2,.12,.16,2.4,PIERRE,.22,.03)
p.boule(.06,-.12,1.05,.05,OR,.6,8); p.boite(0,-.16,2.42,1.5,.24,.16,PIERRE,.22,.04); p.boite(0,-.35,.06,1.5,.6,.12,PIERRE,.24,.02); p.tube([(0,-.12,2.72),(0,-.4,2.78),(0,-.5,2.62)],.025,FER,.5); p.boule(0,-.5,2.5,.11,VITRE,1.,8); fond(p); p.ecrit('mur_porte')
p=P(); lat=.18
for s in(-1,1): p.boite(s*(W/2-.12),-.06,H/2,.24,.34,H,(.12,.27,.3),.44,.03); p.boite(s*(W/2-.12),-.24,.35,.2,.06,.55,OR,.6,.02)
p.boite(0,-.05,2.72,W,.36,.5,(.12,.27,.3),.44,.03); p.boite(0,-.24,2.72,1.7,.04,.28,OR,.6,.02); p.boite(0,0,.3,W-.4,.2,.6,(.1,.22,.25),.45,.02); p.boite(0,.04,1.5,W-.4,.04,1.9,VITRE,1.,0); p.boite(0,-.02,1.5,.06,.1,1.9,OR,.6,.01); p.boite(0,-.02,1.95,W-.4,.1,.06,OR,.6,.01)
for i in range(8):
    w8=(W-.2)/8; x=-W/2+.1+(i+.5)*w8; c=ROUGE if i%2 else BLANC; q=.35 if i%2 else .56; y0,z0,y1,z1=-.2,2.46,-1.25,1.98
    v=[p.bm.verts.new(t) for t in((x-w8/2,y0,z0),(x+w8/2,y0,z0),(x+w8/2,y1,z1),(x-w8/2,y1,z1),(x-w8/2,y0,z0-.05),(x+w8/2,y0,z0-.05),(x+w8/2,y1,z1-.05),(x-w8/2,y1,z1-.05),(x-w8/2,y1-.01,z1-.2),(x+w8/2,y1-.01,z1-.2),(x,y1-.01,z1-.3))]
    for f in((0,1,2,3),(4,7,6,5),(3,2,9,10,8)): p.bm.faces.new([v[k] for k in f])
    p.fini(v,c,q)
for sx in(-1,1): p.tube([(sx*(W/2-.12),-.2,1.75),(sx*(W/2-.12),-1.22,1.95)],.02,NOIR,.5,4)
fond(p); p.ecrit('mur_vitrine')
p=P(); p.boite(0,0,H/2,W,.22,H,CREME,.10,.012); p.boite(0,-.13,H-.12,W+.02,.14,.16,PIERRE,.2,.03)
for _ in range(9): p.boite(random.uniform(-1,1),-.115,random.uniform(.3,2.5),.34,.03,.13,BRIQUE,.3,.01)
p.tube([(1.02,-.18,0),(1.02,-.18,3)],.05,ZINC2,.5); fond(p); p.ecrit('mur_plein')
def pan(p,lu=False):
    a=.42; h=2.1; n=6
    for i in range(n): x=-W/2+(i+.5)*W/n; g=p.boite(0,0,h/2,W/n-.012,.09,h,ZINC if i%2 else ZINC2,.72,.012); bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(-a,3,'X'),verts=g); p.bouge(g,(x,0,0))
    p.boite(0,-.06,.03,W,.24,.12,PIERRE,.22,.03); p.boite(0,h*math.sin(a)+.02,h*math.cos(a),W,.24,.13,ZINC2,.74,.03)
p=P(); pan(p); p.ecrit('toit_pan')
p=P(); pan(p); p.boite(0,.32,.88,1.04,1.1,1.36,CREME,.10,.0); p.boite(0,-.27,.95,.8,.06,1.02,BLANC,.42,0); p.boite(0,-.31,.95,.62,.03,.84,VITRE,1.,0); p.boite(0,-.33,.95,.05,.04,.84,BLANC,.42,0); p.boite(0,-.33,1.05,.62,.04,.05,BLANC,.42,0); p.boite(0,-.3,.36,1.2,.2,.12,PIERRE,.22,0)
g=p.plaque([(-.72,0),(-.6,.3),(-.3,.52),(0,.6),(.3,.52),(.6,.3),(.72,0)],1.35,ZINC,.74); p.bouge(g,(0,.33,1.54)); g=p.plaque([(-.5,.04),(-.4,.24),(0,.42),(.4,.24),(.5,.04)],.08,PIERRE,.24); p.bouge(g,(0,-.36,1.54)); p.ecrit('toit_lucarne')
p=P(); p.boite(0,1.5,.08,2.5,3.,.16,ZINC2,.74,.02)
for i in range(5): p.boite(-1.+i*.5,1.5,.18,.05,3.,.05,ZINC,.76,0)
p.boite(0,1.5,-.02,2.4,2.9,.05,BOIS,.66,0); p.ecrit('toit_dalle')
p=P(); p.boite(0,1.5,0,2.48,2.98,.12,BOISC,.7,.01)
for i in range(4): p.boite(0,.4+i*.75,-.12,2.48,.12,.14,BOIS,.66,.01)
p.ecrit('plancher')
p=P(); p.boite(0,0,.7,.95,.5,1.4,BRIQUE,.3,.03); p.boite(0,0,1.42,1.08,.62,.14,PIERRE,.22,.03)
for x in(-.28,0,.28): p.cone(x,0,1.68,.1,.085,.4,(.75,.36,.22),.32,10); p.cone(x,0,1.9,.12,.12,.04,(.6,.28,.18),.33,10)
p.ecrit('cheminee')
p=P()
for i in range(8): p.boite(0,0,.19+i*.375,.4 if i%2 else .35,.4 if i%2 else .35,.36,PIERRE,.2,0)
p.ecrit('coin')
p=P(); a=.42; h=2.1; q=h*math.sin(a); t=h*math.cos(a)
vs=[p.bm.verts.new(v) for v in((0,0,0),(q,0,0),(0,q,0),(q,q,t),(q*.6,q*.6,0))]
for f in((0,1,3),(0,3,2),(1,4,3),(2,3,4),(0,2,4,1)): p.bm.faces.new([vs[i] for i in f])
p.fini(vs,ZINC2,.74); p.ecrit('toit_coin',10)
# façades lointaines, très légères
for nom,al in(('loin_fen',1),('loin_noir',0)):
    p=P(); p.boite(0,.1,H/2,W,.2,H,CREME,.10,0); p.boite(0,-.03,1.62,1.05,.06,1.55,VITRE if al else (.12,.13,.2),1. if al else .5,0); p.boite(0,-.05,1.62,.07,.05,1.55,BLANC,.42,0)
    for s in(-1,1): p.boite(s*.77,-.04,1.62,.42,.06,1.55,VERTV,.46,0)
    p.boite(0,-.08,H-.1,W,.12,.16,PIERRE,.2,0); p.ecrit(nom)
p=P(); g=p.boite(0,.5,1.,W,.9,2.1,ZINC,.72,0); 
for v in g:
    if v.co.z>1.5: v.co.y+=.6 if v.co.y<.5 else 0
p.boite(0,-.02,.05,W,.2,.14,PIERRE,.22,0); p.boite(0,.2,.9,.8,.5,1.,CREME,.10,0); p.boite(0,-.07,.9,.5,.04,.7,VITRE,1.,0); p.ecrit('loin_toit')
# arcade
p=P(); 
for s in(-1,1): p.boite(s*1.45,0,1.4,.6,.8,2.8,PIERRE,.2,.05); p.boite(s*1.45,0,2.86,.8,1.,.18,CREME,.22,.04); p.boite(s*1.45,0,.12,.78,.98,.24,CREME,.22,.04)
n=9
for i in range(n): a=math.pi*(i+.5)/n; g=p.boite(0,0,0,.42,.8,.5,PIERRE if i%2 else CREME,.2+.02*(i%2),.03,('Y',math.pi/2-a)); p.bouge(g,(math.cos(a)*1.32,0,2.9+math.sin(a)*1.32))
p.boite(0,0,4.62,3.5,.95,.34,CREME,.22,.05); p.boite(0,0,4.9,3.7,1.15,.18,PIERRE,.2,.04)
for s in(-1,1): p.boite(s*1.2,0,3.95,1.1,.74,1.05,PIERRE,.18,.0)
p.boite(0,-.45,4.42,.4,.2,.6,CREME,.24,.05); p.ecrit('arche')
# réverbère à gaz
def lampad(p,k=1):
    p.tour(0,0,0,[(.3,0),(.32,.12),(.2,.2),(.24,.42),(.12,.6),(.085,1.2),(.1,1.25),(.07,1.35),(.06,3.0),(.12,3.08),(.05,3.2)],FER,.5,10); p.tube([(-.42,0,2.75),(0,0,2.82),(.42,0,2.75)],.035,FERC,.52)
    for s in(-1,1): p.boule(s*.44,0,2.75,.06,OR,.6,8)
    p.tour(0,0,3.2,[(.14,0),(.27,.52),(.29,.55)],VITRE,1.,6)
    for i in range(6): a=i*math.pi/3; p.tube([(.145*math.cos(a),.145*math.sin(a),3.2),(.285*math.cos(a),.285*math.sin(a),3.76)],.018,FER,.5,4)
    p.tour(0,0,3.74,[(.34,0),(.3,.08),(.12,.26),(.05,.3),(.06,.38),(0,.46)],FERC,.54,6)
p=P(); lampad(p); p.ecrit('lampadaire')
p=P(); lampad(p); p.cone(0,-.36,.75,.2,.2,1.1,LAITON,.62,10); p.boule(0,-.36,1.32,.2,LAITON,.62,10); p.tube([(0,-.36,1.5),(0,-.3,1.8),(0,-.06,1.95)],.04,LAITON,.64); p.cone(0,-.58,1.0,.09,.09,.06,ROUGE,.5,10,('X',math.pi/2)); p.ecrit('gaz')
# citerne
p=P()
for i in range(4): a=math.pi/4+i*math.pi/2; p.tube([(.85*math.cos(a),.85*math.sin(a),0),(.6*math.cos(a),.6*math.sin(a),2.2)],.08,FER,.5)
for z in(.7,1.5): 
    for i in range(4): a=math.pi/4+i*math.pi/2; b=a+math.pi/2; k=.85-.25*z/2.2; p.tube([(k*math.cos(a),k*math.sin(a),z),(k*math.cos(b),k*math.sin(b),z)],.035,FERC,.52,4)
p.cone(0,0,2.25,.95,.95,.12,BOIS,.66,14)
for i in range(14): a=i*2*math.pi/14; g=p.boite(0,0,0,.4,.09,1.6,BOISC if i%2 else BOIS,.68+.02*(i%2),.02); bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(a+math.pi/2,3,'Z'),verts=g); p.bouge(g,(.86*math.cos(a),.86*math.sin(a),3.1))
for z in(2.6,3.55): p.cone(0,0,z,.93,.93,.09,NOIR,.5,18,None,False)
p.cone(0,0,4.2,1.05,.05,.62,ZINC,.74,14); p.boule(0,0,4.55,.09,OR,.6,8); p.tube([(0,-.9,2.5),(0,-1.1,2.45),(0,-1.12,2.2)],.06,LAITON,.62); p.ecrit('citerne')
# colonne Morris
p=P(); p.tour(0,0,0,[(.72,0),(.74,.2),(.66,.28),(.64,.3)],FER,.5,18); p.tour(0,0,.3,[(.62,0),(.62,2.5)],TOILE,.62,18); p.tour(0,0,2.8,[(.66,0),(.84,.08),(.86,.2),(.7,.28),(.66,.42),(.7,.5),(.5,.78),(.28,.98),(.14,1.06),(.1,1.2),(.13,1.26),(.0,1.5)],FERC,.54,18)
for i in range(6): a=i*math.pi/3; p.tube([(.7*math.cos(a),.7*math.sin(a),3.08),(.92*math.cos(a),.92*math.sin(a),2.86)],.03,OR,.6,4)
C=[ROUGE,(.95,.7,.2),(.14,.4,.5),(.9,.45,.2),(.3,.2,.45),(.2,.5,.35)]
for i,(a,z,w,h) in enumerate([(0,1.7,.8,1.7),(1.35,1.9,.7,1.2),(2.6,1.6,.85,1.8),(4.0,1.75,.8,1.5),(5.2,1.5,.7,1.9)]):
    for k in range(5): b=a+(k-2)*w/5/.64; g=p.boite(0,0,0,.02,w/5*1.05,h,C[i],.3+i*.03,0); bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(b,3,'Z'),verts=g); p.bouge(g,(.625*math.cos(b),.625*math.sin(b),z))
    g=p.boule(0,0,0,.2,C[(i+2)%6],.34+i*.03,10,(.15,1,1)); bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(a,3,'Z'),verts=g); p.bouge(g,(.635*math.cos(a),.635*math.sin(a),z+.15))
p.ecrit('morris')
# banc, arbre, barrière, caisse
p=P()
for s in(-.7,.7): p.tube([(s,-.3,0),(s,-.22,.42),(s,.2,.44),(s,.32,.95)],.04,FER,.5); p.tube([(s,.2,.44),(s,.3,0)],.04,FER,.5)
for i in range(4): p.boite(0,-.2+i*.13,.46,1.7,.1,.05,(.2,.45,.33),.44,.01)
for i in range(3): p.boite(0,.24+i*.045,.6+i*.15,1.7,.04,.11,(.2,.45,.33),.44,.01)
p.ecrit('banc')
p=P(); p.tube([(0,0,0),(.05,.02,1.),(-.04,.05,2.),(.06,0,2.8)],.2,(.4,.3,.24),.4,8,.1); p.tube([(0,0,2.1),(.5,.1,2.8),(.8,.15,3.2)],.09,(.4,.3,.24),.4,6,.04); p.tube([(0,0,2.2),(-.45,-.15,2.9)],.08,(.4,.3,.24),.4,6,.04)
for i,(x,y,z,r) in enumerate([(0,0,3.7,1.15),(.85,.2,3.5,.8),(-.8,-.2,3.4,.85),(.1,.8,3.4,.8),(.2,-.75,3.5,.78),(0,.1,4.5,.8)]):
    g=p.boule(x,y,z,r,FEU1 if i%2 else FEU2,.8+.02*i,ico=2,n=0)
    for v in g: v.co+=Vector((random.gauss(0,.05),random.gauss(0,.05),random.gauss(0,.05)))*r
p.tour(0,0,0,[(.8,0),(.82,.08),(.6,.1),(.3,.1)],FER,.5,14); p.ecrit('arbre',60)
p=P()
for s in(-1.2,1.2): p.tour(s,0,0,[(.09,0),(.07,.1),(.05,.2),(.05,.95),(.09,1.),(.0,1.12)],FER,.5,8)
p.tube([(-1.2,0,.9),(1.2,0,.9)],.03,FER,.5,5); p.tube([(-1.2,0,.25),(1.2,0,.25)],.03,FER,.5,5)
for i in range(4): x=-.9+i*.6; p.tube([(x+.24*math.cos(a),0,.57+.26*math.sin(a)) for a in[k*.55 for k in range(12)]],.02,FERC,.52,4)
p.ecrit('barriere')
p=P(); p.boite(0,0,.4,.8,.8,.8,BOISC,.7,.02)
for s in(-1,1):
    for t in(-1,1): p.boite(s*.36,t*.41,.4,.1,.05,.8,BOIS,.66,.01); p.boite(s*.41,t*.36,.4,.05,.1,.8,BOIS,.66,.01)
for t in(-1,1): p.boite(0,t*.41,.4,.08,.05,.9,BOIS,.66,.01,('Y',.78))
p.ecrit('caisse')
# métro
p=P()
for s in(-1,1):
    p.tube([(s*1.4,0,0),(s*1.38,0,1.2),(s*1.5,0,2.2),(s*1.3,-.1,3.0),(s*.95,-.25,3.4),(s*.7,-.35,3.3)],.11,FERC,.52,8,.05); p.boule(s*.62,-.38,3.18,.17,(1.,.5,.12),1.,10,(1,1,1.3)); p.tube([(s*1.5,0,2.2),(s*1.75,0,2.5),(s*1.7,0,2.8)],.05,FERC,.52,6,.02)
    for i in range(5): y=.35+i*.62; p.tour(s*1.4,y,0,[(.07,0),(.05,.1),(.05,1.),(.08,1.08),(0,1.2)],FERC,.52,8)
    p.boite(s*1.4,1.6,.5,.08,3.,.8,FER,.5,.02); p.tube([(s*1.4,0,1.05),(s*1.4,3.2,1.05)],.05,FERC,.52,6)
p.boite(0,-.05,2.55,2.2,.12,.52,FER,.5,.06); p.boite(0,-.12,2.55,1.9,.04,.34,(.93,.78,.35),.6,.03); p.boite(0,3.2,.5,2.8,.1,1.,FER,.5,.02)
for i in range(6): p.boite(0,.4+i*.45,-.02-i*.02,2.6,.45,.06,PIERRE if i%2 else CREME,.2+.02*(i%2),.01)
p.ecrit('metro')
# sbires : uv.x = membre, uv.y = hauteur du pivot
def sbire(nom,gros=False,arme='lance'):
    p=P(); k=1.
    def m(i,h): p.m=(i,h)
    m(1,.42); p.boite(-.13,0,.22,.15,.17,.42,NOIR,.5,.04); p.boite(-.13,-.05,.05,.17,.28,.11,NOIR,.52,.04)
    m(2,.42); p.boite(.13,0,.22,.15,.17,.42,NOIR,.5,.04); p.boite(.13,-.05,.05,.17,.28,.11,NOIR,.52,.04)
    m(0,0); p.tour(0,0,.36,[(.0,0),(.25,.0),(.29,.12),(.25,.34),(.17,.46),(.0,.48)],(1,1,1),.35,12); p.cone(0,0,.42,.285,.285,.06,LAITON,.62,12)
    for z in(.55,.66): p.boule(0,-.25,z,.035,LAITON,.62,6)
    p.tube([(0,.25,.6),(0,.4,.6)],.03,LAITON,.62,6)
    for s in(-1,1): p.boule(0,.42,.6+s*.07,.07,LAITON,.64,8,(.3,1,1))
    m(5,0); p.boule(0,0,1.03,.23,(.97,.93,.78),.7,14); p.boule(0,-.2,1.0,.05,(.95,.85,.65),.72,8)
    for s in(-1,1): p.boule(s*.085,-.2,1.07,.035,NOIR,.5,6)
    p.tube([(-.08,-.205,.92),(0,-.215,.895),(.08,-.205,.92)],.014,NOIR,.5,4)
    if arme=='lance': p.tour(0,0,1.18,[(.25,0),(.27,.03),(.19,.06),(.17,.26),(.18,.28),(0,.3)],(1,1,1),.36,12); p.boule(0,-.12,1.5,.06,OR,.6,8); p.cone(0,0,1.56,.05,.0,.2,(1,1,1),.35,8)
    elif arme=='arc': p.tour(0,0,1.15,[(.34,0),(.35,.03),(.2,.06),(.14,.2),(0,.24)],(1,1,1),.36,12); p.tube([(.12,.05,1.28),(.25,.15,1.5),(.2,.2,1.62)],.03,BLANC,.42,5,.01)
    m(3,.76); p.tube([(-.24,0,.74),(-.33,-.03,.55),(-.3,-.12,.42)],.055,(1,1,1),.35,7); p.boule(-.3,-.13,.4,.065,BLANC,.42,8)
    m(4,.76); p.tube([(.24,0,.74),(.33,-.03,.55),(.3,-.12,.42)],.055,(1,1,1),.35,7); p.boule(.3,-.13,.4,.065,BLANC,.42,8)
    if arme=='lance': p.tube([(.3,-.13,-.1),(.3,-.13,1.25)],.022,BOIS,.66,5); p.cone(.3,-.13,1.36,.07,.0,.26,(.8,.85,.9),.76,6)
    elif arme=='arc': p.tube([(.3,-.3,.75),(.3,-.4,.55),(.3,-.42,.4),(.3,-.4,.25),(.3,-.3,.05)],.024,BOIS,.66,5); p.boite(.3,-.28,.4,.05,.4,.06,BOIS,.66,.01)
    if gros:
        m(0,0); g=p.cone(0,-.55,.62,.24,.2,.95,LAITON,.62,14,('X',math.pi/2)); p.cone(0,-1.02,.62,.26,.26,.1,OR,.6,14,('X',math.pi/2)); p.cone(0,-1.075,.62,.15,.15,.02,NOIR,.5,12,('X',math.pi/2))
        for s in(-1,1): p.cone(s*.36,-.3,.34,.34,.34,.09,BOIS,.66,14,('Y',math.pi/2)); p.cone(s*.36,-.3,.34,.36,.36,.05,NOIR,.5,14,('Y',math.pi/2),False); p.cone(s*.42,-.3,.34,.07,.07,.06,OR,.6,8,('Y',math.pi/2))
        p.tour(0,0,1.16,[(.25,0),(.3,.05),(.32,.22),(.2,.26),(0,.27)],(1,1,1),.36,12)
    p.ecrit(nom)
sbire('sbire_m'); sbire('sbire_d',arme='arc'); sbire('sbire_g',True,'')
# nuage de carton : silhouette sur châssis
def nuage(nom,bl,c):
    p=P(); pts=[]; import itertools
    for (x,z,r,a0,a1) in bl:
        for i in range(9): a=math.radians(a0+(a1-a0)*i/8); pts.append((x+r*math.cos(a),z+r*math.sin(a)))
    p.plaque(pts,.25,c,.3); g=p.plaque([(x*.86+.15,z*.8+.18) for x,z in pts],.1,tuple(min(1,v*1.18) for v in c),.33); p.bouge(g,(0,-.16,0)); p.ecrit(nom,20)
nuage('nuage1',[(-3.2,.6,.75,250,80),(-1.6,1.3,1.2,170,40),(.5,1.7,1.5,150,20),(2.4,1.,1.1,110,-60)],(.86,.72,.74)); nuage('nuage2',[(-2,.5,.6,250,90),(-.7,1.,.95,170,40),(1.1,.7,.8,120,-60)],(.8,.62,.7))
# tourelle provisoire et cœur
p=P(); p.tour(0,0,0,[(1.45,0),(1.5,.3),(1.25,.45),(1.2,.9),(1.35,1.),(1.1,1.2),(.78,1.5),(.7,3.4),(.95,3.7),(1.1,3.85),(1.12,4.05),(.8,4.1)],PIERRE,.2,14)
for i in range(4): 
    a=math.pi/4+i*math.pi/2; c,s=math.cos(a),math.sin(a); p.tube([(1.1*c,1.1*s,1.),(1.2*c,1.2*s,1.8),(.95*c,.95*s,2.8),(1.15*c,1.15*s,3.8),(.9*c,.9*s,4.9),(.35*c,.35*s,5.9),(0,0,6.15)],.1,FERC,.52,7,.05); p.boule(1.2*c,1.2*s,1.8,.13,OR,.6,8)
p.tour(0,0,1.45,[(.9,0),(.92,.35),(.86,.4)],(1,1,1),.35,14); p.boule(0,0,6.25,.16,OR,.6,10); p.ecrit('tour')
p=P(); p.tour(0,0,0,[(2.7,0),(2.75,.25),(2.3,.4),(2.25,.8),(2.5,.9),(1.9,1.05)],PIERRE,.2,20); p.tour(0,0,.45,[(2.33,0),(2.3,.25)],(1,1,1),.35,20)
for i in range(8):
    a=i*math.pi/4; c,s=math.cos(a),math.sin(a); p.tube([(1.9*c,1.9*s,1.),(2.3*c,2.3*s,2.2),(2.1*c,2.1*s,3.6),(1.3*c,1.3*s,4.9),(.5*c,.5*s,5.5),(.35*c,.35*s,6.1)],.1,LAITON,.62,7,.05); p.boule(2.32*c,2.32*s,2.2,.14,OR,.6,8)
p.tour(0,0,3.3,[(2.16,0),(2.22,.06),(2.16,.12)],LAITON,.62,24); p.tour(0,0,6.05,[(.45,0),(.5,.15),(.2,.4),(.24,.6),(0,1.1)],OR,.6,12); p.ecrit('coeur_cage')
p=P(); g=p.boule(0,0,0,1.,(1,1,1),1.,ico=2,n=0)
for v in g:
    x,y,z=v.co; k=1.+.34*max(0,z)*(abs(x)*1.1-.25); v.co=Vector((x*1.05*(1+.25*z),y*.8,z*1.2*k-(.35 if abs(x)<.25 and z>.4 else 0)))
p.ecrit('coeur',12)

# --- créatures (uv.x = membre 1..4 pattes, 5 tête ; uv.y = pivot). Avant = -Y
ENC=(.10,.07,.16); ENC2=(.17,.11,.27)
def corps(p,pts,c,id,n=12):
    """tube organique : pts = [(x,y,z,rx,rz)]"""
    rs=[]
    for (x,y,z,rx,rz) in pts: rs.append([p.bm.verts.new((x+math.cos(a)*rx,y,z+math.sin(a)*rz)) for a in [k*2*math.pi/n for k in range(n)]])
    for A,B in zip(rs,rs[1:]):
        for k in range(n): p.bm.faces.new((A[k],A[(k+1)%n],B[(k+1)%n],B[k]))
    p.bm.faces.new(rs[0]); p.bm.faces.new(rs[-1][::-1]); g=[v for r in rs for v in r]; return p.fini(g,c,id)
p=P(); corps(p,[(0,-.62,.86,.1,.12),(0,-.5,.84,.2,.25),(0,-.2,.8,.23,.3),(0,.15,.78,.18,.22),(0,.45,.8,.17,.2),(0,.66,.84,.08,.09)],ENC,.5)
for k in range(9): y=-.55+k*.13; p.cone(0,y+.05,1.08-abs(k-2)*.022,.07,.0,.26,ENC2,.52,4,('X',-.7))
p.tube([(0,.62,.86),(0,.95,.98),(0,1.25,.86),(0,1.5,.95)],.12,ENC2,.52,7,.01)
for m,(x,y) in enumerate([(-.13,-.42),(.13,-.42),(-.12,.46),(.12,.46)]):
    p.m=(m+1,.74); p.tube([(x,y,.78),(x*1.15,y+(.06 if y>0 else -.03),.42),(x*1.1,y-(.02 if y<0 else .1),.1),(x*1.1,y-.12,.03)],.085,ENC,.5,6,.035)
p.m=(5,0); corps(p,[(0,-.55,1.0,.1,.12),(0,-.72,1.1,.15,.16),(0,-.88,1.08,.12,.12),(0,-1.12,1.0,.055,.05)],ENC,.5,10); corps(p,[(0,-.8,.99,.09,.04),(0,-1.08,.92,.04,.025)],ENC2,.52,8)
g=corps(p,[(0,-.9,1.12,.1,.08),(0,-1.0,1.09,.085,.06),(0,-1.15,1.02,.045,.035)],(.97,.95,.88),.7,10)
for sx in(-1,1): p.cone(sx*.09,-.68,1.3,.06,.0,.24,ENC,.5,4); p.boule(sx*.085,-.9,1.15,.03,(1.,.1,.05),1.,6,(1.5,.7,.6))
for k in range(4): p.cone((-1 if k%2 else 1)*.035,-1.04-.05*(k//2),.96,.012,.0,.06,(1,1,.95),.72,4,('X',math.pi))
p.ecrit('loup',50)
p=P(); BL=(.28,.62,.78); corps(p,[(0,-1.05,.0,.03,.03),(0,-.85,.02,.16,.13),(0,-.45,.03,.27,.25),(0,.0,.02,.26,.26),(0,.5,.02,.14,.15),(0,.9,.03,.05,.07)],BL,.5,12)
corps(p,[(0,-.8,-.07,.12,.05),(0,-.4,-.1,.2,.14),(0,.2,-.09,.17,.13),(0,.6,-.04,.07,.07)],(.92,.97,.95),.54,10); g=p.plaque([(0,0),(.2,.5),(.42,.0)],.05,BL,.5); bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(math.pi/2,3,'Z'),verts=g); p.bouge(g,(0,-.2,.22))
g=p.plaque([(0,-.42),(.05,0),(0,.5),(.34,.62),(.16,0),(.28,-.5)],.05,BL,.5); bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(math.pi/2,3,'Z'),verts=g); p.bouge(g,(0,.85,.03))
for s_ in(-1,1): p.tube([(s_*.2,-.3,-.04),(s_*.62,.05,-.18)],.1,BL,.5,5,.02); p.boule(s_*.15,-.76,.08,.03,(.05,.05,.1),.6,6)
for k in range(8): a=-1.1+k*.32; p.cone(.13*math.sin(a),-.86-.05*math.cos(a),-.05,.02,.0,.06,(1,1,1),.72,4,('X',math.pi))
p.ecrit('requin',50)
p=P(); T1=(.16,.42,.52); T2=(.93,.88,.74)
corps(p,[(0,-3.1,.1,.35,.3),(0,-2.7,.15,1.0,.85),(0,-1.8,.2,1.4,1.25),(0,-.6,.2,1.45,1.35),(0,.8,.15,1.1,1.05),(0,2.2,.1,.6,.55),(0,3.3,.2,.25,.25)],T1,.5,20)
corps(p,[(0,-3.0,-.28,.55,.25),(0,-2.4,-.42,1.02,.5),(0,-1.2,-.45,1.2,.8),(0,.2,-.4,.95,.75),(0,1.4,-.2,.5,.45)],T2,.62,18)
for k in range(7): p.tube([((k-3)*.3,-2.95+abs(k-3)*.08,-.38),((k-3)*.34,-1.2,-1.1+abs(k-3)*.1),((k-3)*.26,.3,-1.0+abs(k-3)*.1)],.05,(.75,.68,.52),.6,5,.02)
for y,r in((-1.5,1.44),(-.1,1.42),(1.2,.98)): p.tour(0,0,0,[(r,0),(r+.07,.05),(r+.07,.16),(r,.2)],LAITON,.66,24); g=list(p.bm.verts)[-96:]; bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(math.pi/2,3,'X'),verts=g); bmesh.ops.scale(p.bm,vec=(1,1,.93),verts=g); p.bouge(g,(0,y,.18))
for s_ in(-1,1):
    for y in(-1.0,-.5,.0,.5): k=1.4-.12*max(0,y+.3); p.cone(s_*k,y,.55,.17,.17,.1,LAITON,.66,12,('Y',math.pi/2)); p.cone(s_*(k+.05),y,.55,.12,.12,.06,VITRE,1.,12,('Y',math.pi/2))
    p.boule(s_*1.12,-2.25,.35,.17,(.98,.95,.85),.7,10); p.boule(s_*1.24,-2.3,.36,.09,NOIR,.5,8)
    g=p.plaque([(0,0),(.7,.35),(2.1,.25),(2.7,-.15),(1.5,-.45),(.5,-.5)],.16,T1,.5); bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(-math.pi/2,3,'X')@Matrix.Rotation(.0,3,'Z'),verts=g); 
    if s_<0: bmesh.ops.scale(p.bm,vec=(-1,1,1),verts=g)
    p.bouge(g,(s_*1.1,-1.0,-.35))
g=p.plaque([(0,-.2),(1.5,.55),(1.9,1.1),(.9,.75),(0,.45),(-.9,.75),(-1.9,1.1),(-1.5,.55)],.14,T1,.5); bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(-math.pi/2,3,'X'),verts=g); p.bouge(g,(0,3.2,.2)); p.cone(0,-1.1,1.6,.22,.3,.25,LAITON,.66,12); p.ecrit('baleine',50)
# Tarasque : lion, carapace, six pattes, char de parade
p=P(); V1=(.2,.45,.3); V2=(.32,.6,.36); MA=(.75,.28,.12); MA2=(.92,.5,.16); PEAU=(.86,.62,.34)
p.boule(0,.35,1.35,1.55,V1,.5,20,(1.,1.25,.78)); 
for i in range(4):
    for k in range(-2,3):
        a=k*.42; y=-.75+i*.75; R=1.5*math.sqrt(max(.1,1-((y-.35)/1.95)**2)); x=R*math.sin(a); z=1.35+.78*R*math.cos(a); g=p.cone(0,0,.2,.2,.0,.62,(.95,.88,.68),.7,7); bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(a,3,'Y')@Matrix.Rotation(-(y-.35)*.35,3,'X'),verts=g); p.bouge(g,(x,y,z)); g=p.cone(0,0,0,.27,.24,.1,LAITON,.66,10); bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(a,3,'Y')@Matrix.Rotation(-(y-.35)*.35,3,'X'),verts=g); p.bouge(g,(x*.98,y,z-.02))
p.boule(0,.35,1.02,1.62,V2,.54,20,(1.,1.24,.3)); p.tour(0,0,0,[(1.6,0),(1.68,.07),(1.6,.14)],LAITON,.66,26); g=list(p.bm.verts)[-78:]; bmesh.ops.scale(p.bm,vec=(1,1.24,1),verts=g); p.bouge(g,(0,.35,1.12))
for m,(x,y) in enumerate([(-1.05,-.75),(1.05,-.75),(1.2,.45),(-1.2,.45)]):
    p.m=(m+1,.95); p.tube([(x,y,1.0),(x*1.15,y,.55),(x*1.12,y-.05,.14)],.27,PEAU,.42,9,.22); p.boule(x*1.12,y-.2,.13,.3,PEAU,.42,10,(1,1.2,.5))
    for k in(-1,0,1): p.cone(x*1.12+k*.14,y-.55,.09,.06,.0,.2,(.98,.95,.85),.7,6,('X',math.pi/2))
for s_,m in((-1,2),(1,1)): p.m=(m,.95); x=s_*1.0; p.tube([(x,1.55,1.0),(x*1.15,1.6,.55),(x*1.12,1.55,.14)],.27,PEAU,.42,9,.22); p.boule(x*1.12,1.4,.13,.3,PEAU,.42,10,(1,1.2,.5))
p.m=(0,0); p.tube([(0,2.0,1.2),(0,2.8,1.0),(.3,3.5,1.3),(.1,4.1,1.9),(-.3,4.2,2.4)],.42,V1,.5,9,.1); p.boule(-.32,4.2,2.55,.22,MA2,.44,8); p.cone(-.35,4.2,2.85,.1,.0,.5,(.98,.95,.85),.7,6)
for i in range(6): y=2.3+i*.33; p.cone(.05*i,y,1.35+max(0,i-2)*.18,.1,.0,.32,MA,.4,5)
p.m=(5,0)
for r,c,n,L_,id in((.98,MA,16,.7,.40),(.72,MA2,13,.55,.44)):
    for i in range(n): a=i*2*math.pi/n+(.2 if r<.9 else 0); g=p.cone(0,0,L_/2,.24,.02,L_,c if i%2 else tuple(min(1,v*1.18) for v in c),id+.01*(i%2),5); bmesh.ops.rotate(p.bm,cent=(0,0,0),matrix=Matrix.Rotation(a,3,'Y')@Matrix.Rotation(.45,3,'X'),verts=g); p.bouge(g,(math.sin(a)*r*.62,-1.35 if r>.9 else -1.6,1.75+math.cos(a)*r*.62))
p.boule(0,-1.75,1.75,.68,PEAU,.42,16,(1,.95,.95)); p.boule(0,-2.3,1.55,.42,(.95,.78,.5),.48,12,(1.1,.9,.7)); p.boule(0,-2.68,1.72,.16,NOIR,.5,8,(1.3,.8,.8)); corps(p,[(0,-1.7,1.22,.42,.12),(0,-2.2,1.12,.4,.13),(0,-2.55,1.12,.22,.09)],PEAU,.42,12); corps(p,[(0,-1.8,1.32,.36,.06),(0,-2.5,1.24,.3,.05)],(.45,.05,.06),.3,10)
for s_ in(-1,1):
    p.boule(s_*.28,-2.27,2.0,.17,(1.,.85,.2),1.,10); p.boule(s_*.29,-2.42,2.0,.07,NOIR,.5,6); p.boite(s_*.29,-2.33,2.2,.4,.2,.1,MA,.4,0,('Y',s_*.35)); p.boule(s_*.62,-1.5,2.25,.2,PEAU,.42,8,(1,.5,1)); p.cone(s_*.24,-2.52,1.34,.055,.0,.3,(.98,.95,.85),.7,6,('X',math.pi)); p.cone(s_*.2,-2.5,1.28,.05,.0,.22,(.98,.95,.85),.7,6)
for k in range(6): p.cone(-.2+k*.08,-2.6,1.36,.03,.0,.12,(.98,.95,.85),.7,5,('X',math.pi))
p.ecrit('tarasque',45)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath='/home/claude/madmoon/web/assets/decor.glb',export_format='GLB',export_yup=True,export_apply=True,export_vertex_color='NAME',export_vertex_color_name='Color',export_active_vertex_color_when_no_material=True,export_materials='NONE',export_animations=False)
T=0
for o in bpy.data.objects: n=sum(len(p.vertices)-2 for p in o.data.polygons); T+=n; print(o.name,n,end=' | ')
print('\ntotal',T)
