"""planche.py mage:sort … : photos à plusieurs instants de chaque sort, assemblées"""
import sys,subprocess,os,cv2,numpy as np
J=[];N=[];T=f'/tmp/pl{os.getpid()}'
for a in sys.argv[2:]:
    p=a.split(':'); m,q=p[0],p[1]; ts=[float(x) for x in (p[2] if len(p)>2 and p[2] else '.25,.25,.3,.5').split(',')]; o=p[3] if len(p)>3 else ''
    for i,t in enumerate(ts): J.append((f"(lab('{m}','{q}',{{{o}}}),avance({t}))" if i==0 else f"avance({t})")); N.append((a,i))
e=dict(os.environ,TAILLE=os.environ.get('TAILLE','780x360'),DPR=os.environ.get('DPR','1.25')); r=subprocess.run(['python3','tools/capture.py','_j.html',T+'.png',*J],env=e,capture_output=True,text=True,timeout=170)
print('\n'.join(l for l in (r.stdout+r.stderr).split('\n') if 'error' in l.lower() and 'google' not in l and '404' not in l)[:3000])
L={}
for k,(a,i) in enumerate(N): L.setdefault(a,[]).append(cv2.imread(f'{T}_{k}.jpg'))
W=max(len(v) for v in L.values()); im=[]
for a,v in L.items():
    v=[cv2.resize(x,None,fx=float(os.environ.get('FX','.62')),fy=float(os.environ.get('FX','.62')),interpolation=cv2.INTER_AREA) for x in v]; v+= [np.zeros_like(v[0])]*(W-len(v)); b=np.hstack(v); cv2.putText(b,a[:40],(8,22),0,.6,(255,255,255),3); cv2.putText(b,a[:40],(8,22),0,.6,(0,0,200),1); im.append(b)
cv2.imwrite(sys.argv[1],np.vstack(im),[1,86])
