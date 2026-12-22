"""allege.py fichier.glb : normales sur 4 octets, couleurs sur 4 octets, uv retirées quand elles ne servent pas (KHR_mesh_quantization)"""
import sys,json,struct,numpy as np
f=sys.argv[1]; b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]; av=len(b)
D={5126:np.float32,5123:np.uint16,5121:np.uint8,5125:np.uint32,5120:np.int8}; K={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}
def lis(a): A=j['accessors'][a]; V=j['bufferViews'][A['bufferView']]; o=V.get('byteOffset',0)+A.get('byteOffset',0); k=K[A['type']]; return np.frombuffer(B,D[A['componentType']],A['count']*k,o).reshape(-1,k)
acc=[];vue=[];out=bytearray()
def met(x,ct,ty,norm=False,cible=34962,stride=None):
    d=x.tobytes(); o=len(out); out.extend(d); out.extend(b'\0'*(-len(out)%4)); v={'buffer':0,'byteOffset':o,'byteLength':len(d),'target':cible}
    if stride: v['byteStride']=stride
    vue.append(v); a={'bufferView':len(vue)-1,'componentType':ct,'count':len(x),'type':ty}
    if norm: a['normalized']=True
    acc.append(a); return len(acc)-1
for m in j['meshes']:
    for p in m['primitives']:
        q=p['attributes']; P=lis(q['POSITION']); N=lis(q['NORMAL']); C=lis(q['COLOR_0']); U=lis(q['TEXCOORD_0']) if 'TEXCOORD_0' in q else None; I=lis(p['indices'])
        na={'POSITION':met(P,5126,'VEC3')}; acc[-1]['min']=[float(x) for x in P.min(0)]; acc[-1]['max']=[float(x) for x in P.max(0)]
        na['NORMAL']=met(np.hstack([np.round(N*127).astype(np.int8),np.zeros((len(N),1),np.int8)]),5120,'VEC3',True,stride=4); na['COLOR_0']=met(np.round(C/257).astype(np.uint8),5121,'VEC4',True)
        if U is not None and (np.abs(U)>1e-5).any() and not (np.abs(U-[0,1])<1e-5).all(): na['TEXCOORD_0']=met(U,5126,'VEC2')
        p['attributes']=na; p['indices']=met(I.astype(np.uint16 if I.max()<65535 else np.uint32),5123 if I.max()<65535 else 5125,'SCALAR',cible=34963)
j['accessors']=acc; j['bufferViews']=vue; j['buffers']=[{'byteLength':len(out)}]; j['extensionsUsed']=j['extensionsRequired']=['KHR_mesh_quantization']; J=json.dumps(j,separators=(',',':')).encode(); J+=b' '*(-len(J)%4)
open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(out))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(out),0x004E4942)+out); print(av,'→',28+len(J)+len(out))
