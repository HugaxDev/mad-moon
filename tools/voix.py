"""Voix du présentateur : /home/claude/voix/*.mp3 (et /home/claude/voix2/) -> web/audio/voix.mp3 + voix.json"""
import subprocess,json,os,numpy as np
SR=32000; BON='ouverture acte1 acte2 eclipse tour_mal maree apesanteur etoiles morsure magie mage arrive coeur'.split(); L={}
def lit(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-af','highpass=f=90,acompressor=threshold=-20dB:ratio=3:attack=4:release=120,loudnorm=I=-15:TP=-1.2:LRA=7','-f','f32le','-'],capture_output=True).stdout,'<f4')
for d,noms in(('/home/claude/voix',BON),('/home/claude/voix2',None)):
    if not os.path.isdir(d): continue
    for f in sorted(os.listdir(d)):
        k=f[:-4]
        if f.endswith('.mp3') and (noms is None or k in noms): L[k]=os.path.join(d,f)
P=[np.zeros(int(.3*SR),'f4')]; pos=.3; M={}
for k,f in L.items():
    x=lit(f); m=np.abs(x); q=np.where(m>.02)[0]; x=x[max(0,q[0]-int(.03*SR)):q[-1]+int(.12*SR)].copy(); n=int(.06*SR); x[-n:]*=np.linspace(1,0,n); d=len(x)/SR; M[k]=[round(pos,3),round(d+.05,3)]; P+=[x,np.zeros(int(.25*SR),'f4')]; pos+=d+.25
y=np.concatenate(P); (np.clip(y,-1,1)*32767).astype('<i2').tofile('/tmp/v.raw'); subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar',str(SR),'-ac','1','-i','/tmp/v.raw','-b:a','72k','web/audio/voix.mp3'],check=True); json.dump(M,open('web/audio/voix.json','w'),separators=(',',':')); print(len(M),'voix',round(len(y)/SR,1),'s',os.path.getsize('web/audio/voix.mp3')//1024,'Ko',{k:v[1] for k,v in M.items()})
