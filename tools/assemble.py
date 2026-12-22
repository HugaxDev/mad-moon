"""assemble.py nom… : /home/claude/persos/<nom>.npz + .png -> web/assets/persos.glb et web/assets/persos/<nom>.webp. Garde aussi les anciens modèles nommés par GARDE."""
import json,struct,sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from couture import OS,R0
from PIL import Image,ImageFilter
D='/home/claude/persos/'; S='/home/claude/madmoon/web/assets/'
bl=b'';vues=[];acc=[];mesh=[];noeuds=[]
def pose(a,t,comp,cible=34962,stride=None,**k):
    global bl
    bl+=b'\0'*((4-len(bl)%4)%4); v={'buffer':0,'byteOffset':len(bl),'byteLength':a.nbytes,'target':cible}
    if stride: v['byteStride']=stride
    vues.append(v); bl+=a.tobytes(); acc.append({'bufferView':len(vues)-1,'componentType':comp,'count':len(a),'type':t,**k}); return len(acc)-1
os.makedirs(S+'persos',exist_ok=True)
for nom in sys.argv[1:]:
    z=np.load(D+nom+'.npz'); W=z['W']; W=np.round(W*255).astype(int); W[:,0]+=255-W.sum(1); T=np.concatenate([np.round(z['P'],4),np.round(z['N']*127),np.round(np.clip(z['U'],0,1)*65535),np.round(z['Z'][:,None]*255),z['I'],W],1); U,inv=np.unique(T,axis=0,return_inverse=True); inv=inv.ravel()[z['T'].ravel()]
    P=U[:,:3].astype('<f4'); N=np.concatenate([U[:,3:6],np.zeros((len(U),1))],1).astype('i1'); uv=U[:,6:8].copy(); uv[:,1]=65535-uv[:,1]; C=np.concatenate([np.full((len(U),3),255),U[:,8:9]],1).astype('u1')
    a={'POSITION':pose(P,'VEC3',5126,min=P.min(0).tolist(),max=P.max(0).tolist()),'NORMAL':pose(N,'VEC3',5120,stride=4,normalized=True),'TEXCOORD_0':pose(uv.astype('<u2'),'VEC2',5123,normalized=True),'COLOR_0':pose(C,'VEC4',5121,normalized=True),'JOINTS_0':pose(U[:,9:13].astype('u1'),'VEC4',5121),'WEIGHTS_0':pose(U[:,13:17].astype('u1'),'VEC4',5121,normalized=True)}
    i=pose(inv.astype('<u2' if len(U)<65536 else '<u4'),'SCALAR',5123 if len(U)<65536 else 5125,34963); mesh.append({'name':nom,'primitives':[{'attributes':a,'indices':i}]}); r=lambda v:[round(float(q),4) for q in np.ravel(v)]
    noeuds.append({'name':nom,'mesh':len(mesh)-1,'extras':{'os':OS,'t':{b:r(z['t'][k]) for k,b in enumerate(OS)},'J':{b:r(z['J'][k]) for k,b in enumerate(OS)},'M':{b:r(z['M'][k]) for k,b in enumerate(OS)},'ch':[],'taille':float(z['taille']),'tex':1}})
    im=Image.open(D+nom+'.png').convert('RGB'); im.save(S+f'persos/{nom}.webp',quality=84,method=6); print(nom,len(inv)//3,'tri',len(U),'som',os.path.getsize(S+f'persos/{nom}.webp')//1024,'Ko')
j={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':list(range(len(noeuds)))}],'nodes':noeuds,'meshes':mesh,'accessors':acc,'bufferViews':vues,'buffers':[{'byteLength':len(bl)}],'extras':{'rot':{b:R0[b]['r'] for b in OS+['root']},'par':{b:R0[b]['p'] for b in OS}}}
bl+=b'\0'*((4-len(bl)%4)%4); j['buffers'][0]['byteLength']=len(bl); jb=json.dumps(j,separators=(',',':')).encode(); jb+=b' '*((4-len(jb)%4)%4); open(S+'persos.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(jb)+len(bl))+struct.pack('<II',len(jb),0x4E4F534A)+jb+struct.pack('<II',len(bl),0x004E4942)+bl); print('persos.glb',(28+len(jb)+len(bl))//1024,'Ko')
