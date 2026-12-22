"""couds.py <nom> : modèle brut (TRELLIS.2) → personnage du jeu : échelle, squelette posé d'après des repères, poids, allègement, texture cuite.
Entrée /home/claude/persos/<nom>.glb et /home/claude/persos/reperes.json ; sortie /home/claude/persos/<nom>.npz et <nom>.webp
Repères (vue de face, en fraction de la hauteur, x vers la gauche du personnage) : cou, tete (base du crâne), epaule, coude, poignet, main, hanche, genou, cheville : [x, y]"""
import bpy,sys,json,math,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from couture import Perso,OS,R0,qm
D='/home/claude/persos/'
def nrm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-9)
def tourne(a,b): # rotation minimale de a vers b
    a,b=nrm(a),nrm(b); v=np.cross(a,b); c=a@b
    if c<-.9999: return -np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def vers_y(P): return np.stack([P[:,0],P[:,2],-P[:,1]],1) # Blender (z en haut) → jeu (y en haut, face vers +z)
def vers_z(P): P=np.asarray(P,float); return np.stack([P[:,0],-P[:,2],P[:,1]],1)
def lis(ob):
    m=ob.data; n=len(m.vertices); V=np.empty(n*3); m.vertices.foreach_get('co',V); return V.reshape(-1,3)
def charge(nom,cfg):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=D+nom+'.glb'); L=[o for o in bpy.context.scene.objects if o.type=='MESH']
    for o in bpy.context.scene.objects: o.select_set(o in L)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    h=bpy.context.view_layer.objects.active; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); h.name='haut'
    for o in list(bpy.context.scene.objects):
        if o is not h: bpy.data.objects.remove(o)
    V=lis(h); a=math.radians(cfg.get('tour',0)); R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); V=V@R.T; lo,hi=np.percentile(V,.02,0),np.percentile(V,99.98,0); H=1.78; k=H/(hi[2]-lo[2]); V-=[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]; V*=k; h.data.vertices.foreach_set('co',V.ravel()); h.data.update(); return h,V
def squelette(nom,cfg,V): # V en repère du jeu
    H=1.78; r={k:np.array(v,float)*H for k,v in cfg.items() if isinstance(v,list) and len(v)==2}; p=Perso(nom,taille=cfg.get('taille',1.))
    def z(x,y,ray=.05,defaut=0.): # milieu de la matière à cet endroit
        m=(np.abs(V[:,0]-x)<ray)&(np.abs(V[:,1]-y)<ray)
        if m.sum()<8: return defaut
        q=V[m,2]; return float((np.percentile(q,6)+np.percentile(q,94))/2)
    J={}; hy=r['hanche'][1]; cy=r['cou'][1]; zb=z(0,hy,.07); zt=z(0,cy-.1*H,.05,zb); zb=cfg.get('zb',zb); zt=cfg.get('zt',zt); J['pelvis']=np.array([0,hy,zb-.02]); L=cy-hy
    for b,f in(('spine_01',.235),('spine_02',.45),('spine_03',.697)): J[b]=np.array([0,hy+L*f,zb+(zt-zb)*f])
    J['neck_01']=np.array([0,cy,zt-.005]); J['Head']=np.array([0,r['tete'][1],zt+.01])
    for s,c in((1,'l'),(-1,'r')):
        g=lambda k: r.get(k+'_'+c,r[k])*np.array([1,1]); ep,co,po,ge,ch=(g(k) for k in('epaule','coude','poignet','genou','cheville')); ha=g('hanche')
        J['clavicle_'+c]=np.array([s*.02,ep[1]+.015,zt+.03]); zz=lambda q,d=.04:z(s*q[0],q[1],d,zt); J['upperarm_'+c]=np.array([s*ep[0],ep[1],zz(ep)]); J['lowerarm_'+c]=np.array([s*co[0],co[1],zz(co)]); J['hand_'+c]=np.array([s*po[0],po[1],zz(po,.03)])
        J['thigh_'+c]=np.array([s*ha[0],hy+.015,z(s*ha[0],hy-.06,.05,zb)]); J['calf_'+c]=np.array([s*ge[0],ge[1],z(s*ge[0],ge[1],.05,zb)]); zc=z(s*ch[0],ch[1],.04,zb); J['foot_'+c]=np.array([s*ch[0],ch[1],zc-.005]); m=(np.abs(V[:,0]-s*ch[0])<.09)&(V[:,1]<.05); av=np.percentile(V[m,2],97) if m.sum()>8 else zc+.18; J['ball_'+c]=np.array([s*ch[0]*1.03,.018,zc+(av-zc)*.62])
    M={}; ref=Perso('ref')
    fils={'upperarm':'lowerarm','lowerarm':'hand','thigh':'calf','calf':'foot'}
    for b in OS:
        q=b[:-2]; c=b[-2:]; M[b]=ref.M[b]
        if q in fils: M[b]=tourne(ref.J[fils[q]+c]-ref.J[b],J[fils[q]+c]-J[b])@ref.M[b]
        if q=='hand': a='lowerarm'+c; M[b]=tourne(ref.J[b]-ref.J[a],J[b]-J[a])@ref.M[b]
    p.J=J; p.M=M
    for b in OS:
        q=R0[b]['p']
        if q in J: p.t[b]=M[q].T@(J[b]-J[q])
        else: p.t[b]=qm(R0['root']['r']).T@J[b]
    p.H=J['Head']; return p
def poids(h,p,cfg): # chaleur calculée sur un double en cubes, puis reportée
    bpy.ops.object.select_all(action='DESELECT'); d=h.copy(); d.data=h.data.copy(); bpy.context.collection.objects.link(d); d.name='double'; d.data.materials.clear(); bpy.context.view_layer.objects.active=d; d.select_set(True)
    m=d.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=cfg.get('voxel',.012); m.use_smooth_shade=True; bpy.ops.object.modifier_apply(modifier='r')
    m=d.modifiers.new('a','DECIMATE'); m.ratio=min(1,26000/max(1,len(d.data.polygons)*2)); bpy.ops.object.modifier_apply(modifier='a')
    import bmesh; bm=bmesh.new(); bm.from_mesh(d.data); vu=set(); L=[] # le plus gros morceau seulement : le reste suivra par voisinage
    for v0 in bm.verts:
        if v0 in vu: continue
        pile=[v0]; vu.add(v0); c=[v0]
        while pile:
            for e in pile.pop().link_edges:
                for q in e.verts:
                    if q not in vu: vu.add(q); pile.append(q); c.append(q)
        L.append(c)
    L.sort(key=len); print('   morceaux du double',[len(c) for c in L[::-1][:6]]); reste=vers_y(np.array([v.co[:] for c in L[:-1] if len(c)>30 for v in c]).reshape(-1,3)); bmesh.ops.delete(bm,geom=[v for c in L[:-1] for v in c],context='VERTS'); bmesh.ops.dissolve_degenerate(bm,dist=1e-5,edges=bm.edges); E=10.
    for v in bm.verts: v.co*=E
    bm.to_mesh(d.data); bm.free(); ar=bpy.data.armatures.new('os'); ao=bpy.data.objects.new('os',ar); bpy.context.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT'); J=p.J
    fin={'pelvis':J['spine_01'],'spine_01':J['spine_02'],'spine_02':J['spine_03'],'spine_03':J['neck_01'],'neck_01':J['Head'],'Head':J['Head']+np.array([0,.2,0])}
    for c in 'lr':
        fin.update({'clavicle_'+c:J['upperarm_'+c],'upperarm_'+c:J['lowerarm_'+c],'lowerarm_'+c:J['hand_'+c],'hand_'+c:J['hand_'+c]+nrm(J['hand_'+c]-J['lowerarm_'+c])*.13,'thigh_'+c:J['calf_'+c],'calf_'+c:J['foot_'+c],'foot_'+c:J['ball_'+c],'ball_'+c:J['ball_'+c]+np.array([0,0,.07])})
    for b in OS: e=ar.edit_bones.new(b); e.head=vers_z([J[b]])[0]*E; e.tail=vers_z([fin[b]])[0]*E; e.use_deform=True
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); d.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active=ao; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    X=vers_y(lis(d))/E; W=np.zeros((len(X),len(OS))); gi={g.index:OS.index(g.name) for g in d.vertex_groups}
    for v in d.data.vertices:
        for g in v.groups:
            if g.group in gi: W[v.index,gi[g.group]]=g.weight
    vide=W.sum(1)<1e-4; print('   sans poids',vide.sum(),'/',len(X))
    seg=np.array([[J[b],fin[b]] for b in OS])
    def loin(Q): a,b=seg[:,0],seg[:,1]; ab=b-a; t=np.clip(np.einsum('nkj,kj->nk',Q[:,None]-a[None],ab)/np.maximum(1e-9,(ab**2).sum(1)),0,1); return np.linalg.norm(Q[:,None]-(a[None]+ab[None]*t[...,None]),axis=2)
    if vide.any(): k=1/(loin(X[vide])**4+1e-7); W[vide]=k/k.sum(1,keepdims=True)
    if len(reste): k=1/(loin(reste)**4+1e-7); X=np.concatenate([X,reste]); W=np.concatenate([W,k/k.sum(1,keepdims=True)])
    W/=W.sum(1,keepdims=True); bpy.data.objects.remove(d); bpy.data.objects.remove(ao); return X,W
def reporte(Q,X,W,k=6):
    from scipy.spatial import cKDTree
    d,i=cKDTree(X).query(Q,k=k); w=1/(d**2+1e-6); w/=w.sum(1,keepdims=True); return np.einsum('nk,nkb->nb',w,W[i])
def corrige(Q,W,p,cfg): # zones rigides données à la main : [x0,x1,y0,y1,z0,z1,os,fondu] en fractions de hauteur
    H=1.78
    for x0,x1,y0,y1,z0,z1,os_,f in cfg.get('zones',[]):
        q=Q/H; f=max(f,1e-4); a=np.ones(len(Q))
        for i,(lo,hi) in enumerate(((x0,x1),(y0,y1),(z0,z1))): a*=np.clip((q[:,i]-lo)/f+.5,0,1)*np.clip((hi-q[:,i])/f+.5,0,1)
        T=np.zeros(W.shape[1]); T[OS.index(os_)]=1; W=W*(1-a[:,None])+T*a[:,None]
    j=OS.index('Head'); y=(Q[:,1]-p.J['Head'][1]-.02)/.05; c=np.clip(y,0,1)*(np.abs(Q[:,0])<cfg.get('ltete',.2)*H); 
    if not cfg.get('teteLibre'): W=W*(1-c[:,None]); W[:,j]+=c
    return W/W.sum(1,keepdims=True)
def allege(h,n):
    bpy.ops.object.select_all(action='DESELECT'); b=h.copy(); b.data=h.data.copy(); bpy.context.collection.objects.link(b); b.name='bas'; bpy.context.view_layer.objects.active=b; b.select_set(True); b.data.materials.clear()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0004); bpy.ops.object.mode_set(mode='OBJECT')
    while len(b.data.uv_layers): b.data.uv_layers.remove(b.data.uv_layers[0])
    m=b.modifiers.new('t','TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); t=len(b.data.polygons); m=b.modifiers.new('d','DECIMATE'); m.ratio=min(1,n/t); m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d')
    import bmesh; bm=bmesh.new(); bm.from_mesh(b.data) # miettes flottantes
    vu=set(); L=[]
    for f in bm.faces:
        if f in vu: continue
        pile=[f]; vu.add(f); c=[f]
        while pile:
            g=pile.pop()
            for e in g.edges:
                for q in e.link_faces:
                    if q not in vu: vu.add(q); pile.append(q); c.append(q)
        L.append(c)
    mort=[f for c in L if len(c)<8 and sum(f.calc_area() for f in c)<.0006 for f in c]; bmesh.ops.delete(bm,geom=mort,context='FACES'); bm.to_mesh(b.data); bm.free(); print('  ',t,'->',len(b.data.polygons),'tri,',len(L),'morceaux,',len(mort),'ôtés')
    bpy.ops.object.shade_smooth(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.004,area_weight=.3); bpy.ops.uv.pack_islands(margin=.004,rotate=True); bpy.ops.object.mode_set(mode='OBJECT'); return b
def cuit(h,b,nom,cote=1024):
    S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=4; S.cycles.use_denoising=False
    for m in h.data.materials: # la couleur seule, sans lumière
        N=m.node_tree.nodes; L=m.node_tree.links; bs=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None); out=next(n for n in N if n.type=='OUTPUT_MATERIAL'); em=N.new('ShaderNodeEmission')
        if bs and bs.inputs['Base Color'].is_linked: L.new(bs.inputs['Base Color'].links[0].from_socket,em.inputs['Color'])
        elif bs: em.inputs['Color'].default_value=bs.inputs['Base Color'].default_value
        L.new(em.outputs[0],out.inputs['Surface'])
    im=bpy.data.images.new('cuite',cote,cote,alpha=False); im.generated_color=(.3,.25,.3,1); m=bpy.data.materials.new('bas'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t; b.data.materials.append(m)
    bpy.ops.object.select_all(action='DESELECT'); h.select_set(True); b.select_set(True); bpy.context.view_layer.objects.active=b
    bpy.ops.object.bake(type='EMIT',use_selected_to_active=True,cage_extrusion=.02,max_ray_distance=.06,margin=10,margin_type='EXTEND'); a=np.empty(cote*cote*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(cote,cote,4)[::-1,:,:3]
    s=np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055) if im.colorspace_settings.name!='sRGB' else a; return np.clip(s,0,1)
def tout(nom,n=9000):
    cfg=json.load(open(D+'reperes.json'))[nom]; h,V=charge(nom,cfg); print(nom,len(h.data.vertices),'sommets',len(h.data.polygons),'faces'); p=squelette(nom,cfg,vers_y(V)); X,W=poids(h,p,cfg); b=allege(h,cfg.get('tri',n)); tex=cuit(h,b,nom)
    m=b.data; m.calc_loop_triangles(); nl=len(m.loops); Q=vers_y(lis(b)); U=np.empty(nl*2); m.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(-1,2); Nn=np.empty(nl*3); m.corner_normals.foreach_get('vector',Nn); Nn=vers_y(Nn.reshape(-1,3)); lv=np.empty(nl,int); m.loops.foreach_get('vertex_index',lv); tl=np.array([t.loops for t in m.loop_triangles])
    Wq=corrige(Q,reporte(Q,X,W),p,cfg); I=np.argsort(-Wq,1)[:,:4]; w4=np.take_along_axis(Wq,I,1); w4/=w4.sum(1,keepdims=True)
    # numéro de zone pour l'encre : un trait là où deux membres se croisent
    Z={'Head':.44,'neck_01':.42,'hand':.52,'lowerarm':.5,'upperarm':.48,'clavicle':.46,'spine_03':.46,'spine_02':.46,'spine_01':.46,'pelvis':.55,'thigh':.57,'calf':.59,'foot':.62,'ball':.62}; zid=np.array([Z.get(o,Z.get(o[:-2],.46))+(.015 if o.endswith('_r') else 0) for o in OS]); idv=zid[I[:,0]]
    from PIL import Image; Image.fromarray((tex*255+.5).astype('u1')).save(D+nom+'.png'); np.savez_compressed(D+nom+'.npz',P=Q[lv],N=Nn,U=U,T=tl,I=I[lv],W=w4[lv],Z=idv[lv],J=np.array([p.J[b] for b in OS]),M=np.array([p.M[b] for b in OS]),t=np.array([p.t[b] for b in OS]),taille=p.taille); print(nom,'fini',len(tl),'tri')
if __name__=='__main__':
    for n in sys.argv[1:]:
        try: tout(n)
        except Exception:
            import traceback; traceback.print_exc()
