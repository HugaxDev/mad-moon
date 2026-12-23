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
    V=lis(h); a=math.radians(cfg.get('tour',0)); R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); V=V@R.T; lo,hi=np.percentile(V,.02,0),np.percentile(V,99.98,0); H=1.78; k=H/(hi[2]-lo[2]); V-=[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]; V*=k; 
    if 'cloche' in cfg: # resserre le haut : [y0, y1, rayon gardé, facteur en largeur, facteur en hauteur]
        y0,y1,r0,kr,ky=cfg['cloche']; G=vers_y(V)/H; w=np.clip((G[:,1]-y0)/(y1-y0),0,1); w=w*w*(3-2*w); ra=np.hypot(G[:,0],G[:,2])+1e-9; k_=np.where(ra>r0,(r0+(ra-r0)*kr)/ra,1); k_=1+(k_-1)*w; G[:,0]*=k_; G[:,2]*=k_; G[:,1]=np.where(G[:,1]>y1,y1+(G[:,1]-y1)*ky,G[:,1]); V=vers_z(G*H)
    for bo,sauf,c,k_ in cfg.get('retaille',[]): # une partie trop grosse : [boîte], [sauf boîte], centre, facteur (fractions de hauteur, repère du jeu)
        G=vers_y(V)/H; dans=lambda b: (G[:,0]>b[0])&(G[:,0]<b[1])&(G[:,1]>b[2])&(G[:,1]<b[3])&(G[:,2]>b[4])&(G[:,2]<b[5]); i=dans(bo)&~dans(sauf); G[i]=np.array(c)+(G[i]-c)*k_; V=vers_z(G*H)
    h.data.vertices.foreach_set('co',V.ravel()); h.data.update(); return h,V
def squelette(nom,cfg,V): # V en repère du jeu
    H=1.78; r={k:np.array(v,float)*H for k,v in cfg.items() if isinstance(v,list) and len(v)==2 and not isinstance(v[0],list)}; p=Perso(nom,taille=cfg.get('taille',1.))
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
    j=OS.index('Head'); y=(Q[:,1]-p.J['Head'][1]-.02)/.05; c=np.clip(y,0,1)*(np.abs(Q[:,0])<cfg.get('ltete',.2)*H); 
    if not cfg.get('teteLibre'): W=W*(1-c[:,None]); W[:,j]+=c
    for x0,x1,y0,y1,z0,z1,os_,f in cfg.get('zones',[]):
        q=Q/H; f=max(f,1e-4); a=np.ones(len(Q))
        for i,(lo,hi) in enumerate(((x0,x1),(y0,y1),(z0,z1))): a*=np.clip((q[:,i]-lo)/f+.5,0,1)*np.clip((hi-q[:,i])/f+.5,0,1)
        T=np.zeros(W.shape[1]); T[OS.index(os_)]=1; W=W*(1-a[:,None])+T*a[:,None]
    return W/W.sum(1,keepdims=True)
def dehors(P,F,nd=64): # les faces qu'on peut voir de l'extérieur
    import trimesh
    from trimesh.ray.ray_pyembree import RayMeshIntersector as R
    m=trimesh.Trimesh(P,F,process=False); r=R(m,scale_to_box=False); C=P[F].mean(1); N=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; vu=np.zeros(len(F),int); k=np.arange(nd)+.5; ph=np.arccos(1-2*k/nd); th=np.pi*(1+5**.5)*k
    for d in np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1):
        i=np.nonzero((np.abs(N@d)>.05)&(vu<2))[0]; s=np.sign(N[i]@d)[:,None]
        if len(i): i=i[s[:,0]>0]; vu[i]+=~r.intersects_any(C[i]+N[i]*6e-4+d*2e-4,np.repeat(d[None],len(i),0))
    return vu>0
def soude(P,F,e=2e-5):
    q=np.round(P/e).astype(np.int64); _,i,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); F=inv[F]; P=P[i]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; _,k=np.unique(np.sort(F,1),axis=0,return_index=True); return P,F[np.sort(k)]
def composantes(P,F):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    E=np.concatenate([F[:,:2],F[:,1:]]); return connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(P),len(P))),False)[1]
def aire(P,F): return np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1)/2
def range_(P,F): u,i=np.unique(F,return_inverse=True); return P[u],i.reshape(-1,3)
def allege(h,n,ytete=None):
    import fast_simplification as fs,xatlas
    m=h.data; m.calc_loop_triangles(); P=lis(h); F=np.empty(len(m.loop_triangles)*3,'i4'); m.loop_triangles.foreach_get('vertices',F); F=F.reshape(-1,3); t=len(F); P,F=soude(P,F)
    v=dehors(P,F); G=np.zeros(len(P)); np.add.at(G,F[v].ravel(),1); v=v|(G[F]>0).all(1); F=F[v]; P,F=range_(P,F); c=composantes(P,F); A=np.bincount(c[F[:,0]],aire(P,F)); F=F[A[c[F[:,0]]]>.0012]; P,F=range_(P,F); print('  ',t,'faces, visibles',len(F))
    # on arrondit un peu avant d'alléger : les stries ne mangent plus de triangles
    for agg in (5,6,7,8,9,10):
        p,f=fs.simplify(P.astype('f4'),F.astype('i4'),target_count=n,agg=agg); p,f=soude(p,f,1e-5)
        if len(f)<n*1.12: break
    c=composantes(p,f); A=np.bincount(c[f[:,0]],aire(p,f)); f=f[A[c[f[:,0]]]>.0012]; p,f=range_(p,f); print('   allégé',len(f),'agg',agg,'morceaux',len(np.unique(c)))
    # normales lues sur le modèle fin
    from scipy.spatial import cKDTree
    Nf=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); C=P[F].mean(1); nl=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); nv=np.zeros_like(p); [np.add.at(nv,f[:,i],nl) for i in range(3)]; nv/=np.linalg.norm(nv,axis=1,keepdims=True)+1e-12; d,i=cKDTree(C).query(p,k=48,distance_upper_bound=.03); ok=i<len(C); i=np.where(ok,i,0); w=ok*np.exp(-(np.where(ok,d,1)/.013)**2)*(np.einsum('nki,ni->nk',Nf[i],nv)>0); ns=np.einsum('nk,nki->ni',w,Nf[i])+nv*1e-7; ns/=np.linalg.norm(ns,axis=1,keepdims=True)+1e-12; ns=np.where((ns*nv).sum(1,keepdims=True)>.25,ns,nv)
    at=xatlas.Atlas(); g=1+.75*np.clip(((p[:,2]-ytete)/.05 if ytete else np.zeros(len(p)))+.5,0,1); at.add_mesh((p*g[:,None]).astype('f4'),f.astype('u4'),ns.astype('f4')); co=xatlas.ChartOptions(); co.max_iterations=3; co.normal_deviation_weight=1.2; po=xatlas.PackOptions(); po.padding=3; po.resolution=1024; po.bruteForce=False; po.rotate_charts=True; at.generate(co,po); vm,idx,uv=at[0]; print('   îlots',at.chart_count,'remplissage',round(float(at.utilization),2),'sommets',len(vm))
    x=bpy.data.meshes.new('bas'); x.from_pydata(p.tolist(),[],f.tolist()); b=bpy.data.objects.new('bas',x); bpy.context.collection.objects.link(b); L=x.uv_layers.new(name='u'); L.data.foreach_set('uv',uv[idx.ravel()].astype('f4').ravel()); bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); bpy.context.view_layer.objects.active=b; bpy.ops.object.shade_smooth(); b['n']=ns.ravel().tolist(); return b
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
    s=np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055) if im.colorspace_settings.name!='sRGB' else a; s=np.clip(s,0,1); f=D+nom+'_teinte.npy'
    if os.path.exists(f):
        from teinte import applique
        s=applique(s.astype(float),np.load(f))
    return s
def illumine(b,tex,cfg): # repeint les sources de lumière : couleur vive, cœur presque blanc
    L=cfg.get('lueurs',[]); C=len(tex)
    if not L: return tex
    P=vers_y(lis(b))/1.78; m=b.data; m.calc_loop_triangles(); U=np.empty(len(m.loops)*2); m.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(-1,2)
    for x,y,ray,c in L:
        col=np.array([int(c[i:i+2],16)/255 for i in(1,3,5)]); pr=np.hypot(P[:,0]-x,P[:,1]-y)<ray*2.2; zz=np.percentile(P[pr,2],60)-.02 if pr.any() else 9
        for t in m.loop_triangles:
            v=list(t.vertices)
            if not pr[v].any() or P[v,2].max()<zz: continue
            u=U[list(t.loops)]*C; u[:,1]=C-u[:,1]; x0,y0=np.floor(u.min(0)).astype(int)-1; x1,y1=np.ceil(u.max(0)).astype(int)+2; X,Y=np.meshgrid(np.arange(max(0,x0),min(C,x1)),np.arange(max(0,y0),min(C,y1))); T=np.array([u[1]-u[0],u[2]-u[0]]).T
            if abs(np.linalg.det(T))<1e-6: continue
            q=np.linalg.inv(T)@np.stack([X.ravel()+.5-u[0,0],Y.ravel()+.5-u[0,1]]); w=np.stack([1-q[0]-q[1],q[0],q[1]],1); ok=(w>-.08).all(1); p3=w[ok]@P[v]; d=np.hypot(p3[:,0]-x,p3[:,1]-y)/ray; k=np.clip((1.04-d)/.1,0,1)[:,None]; yy,xx=Y.ravel()[ok],X.ravel()[ok]; coeur=np.clip(1-d*1.5,0,1)[:,None]; tex[yy,xx]=tex[yy,xx]*(1-k)+k*np.clip(col+(1-col)*coeur*.75,0,1)
    return tex
def tout(nom,n=11000):
    cfg=json.load(open(D+'reperes.json'))[nom]; h,V=charge(nom,cfg); print(nom,len(h.data.vertices),'sommets',len(h.data.polygons),'faces'); p=squelette(nom,cfg,vers_y(V)); X,W=poids(h,p,cfg); b=allege(h,cfg.get('tri',n),cfg['tete'][1]*1.78); tex=cuit(h,b,nom); tex=illumine(b,tex,cfg)
    m=b.data; m.calc_loop_triangles(); nl=len(m.loops); Q=vers_y(lis(b)); U=np.empty(nl*2); m.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(-1,2); lv=np.empty(nl,int); m.loops.foreach_get('vertex_index',lv); Nn=vers_y(np.array(b['n'][:]).reshape(-1,3))[lv]; tl=np.array([t.loops for t in m.loop_triangles])
    brille=np.zeros(len(Q),bool); zf=np.median(Q[:,2])
    for x,y,ray,_ in cfg.get('lueurs',[]): k=np.hypot(Q[:,0]/1.78-x,Q[:,1]/1.78-y)<ray*1.02; brille|=k&(Q[:,2]>(np.percentile(Q[k,2],60)-.03 if k.any() else 9))
    Wq=corrige(Q,reporte(Q,X,W),p,cfg); I=np.argsort(-Wq,1)[:,:4]; w4=np.take_along_axis(Wq,I,1); w4/=w4.sum(1,keepdims=True)
    # numéro de zone pour l'encre : un trait là où deux membres se croisent
    Z={'Head':.44,'neck_01':.42,'hand':.52,'lowerarm':.5,'upperarm':.48,'clavicle':.46,'spine_03':.46,'spine_02':.46,'spine_01':.46,'pelvis':.55,'thigh':.57,'calf':.59,'foot':.62,'ball':.62}; zid=np.array([Z.get(o,Z.get(o[:-2],.46))+(.015 if o.endswith('_r') else 0) for o in OS]); idv=zid[I[:,0]]
    from PIL import Image; Image.fromarray((tex*255+.5).astype('u1')).save(D+nom+'.png'); np.savez_compressed(D+nom+'.npz',P=Q[lv],N=Nn,U=U,T=tl,I=I[lv],W=w4[lv],Z=np.where(brille,1.,idv)[lv],J=np.array([p.J[b] for b in OS]),M=np.array([p.M[b] for b in OS]),t=np.array([p.t[b] for b in OS]),taille=p.taille); print(nom,'fini',len(tl),'tri')
if __name__=='__main__':
    for n in sys.argv[1:]:
        try: tout(n)
        except Exception:
            import traceback; traceback.print_exc()
