# Secours sans carte graphique : mêmes thèmes, même modèle, un carnet par thème. THEMES et BUDGET (minutes) sont donnés par le lanceur.
import subprocess, sys, os, json, time, traceback, gc
T0=time.time(); OUT='/kaggle/working'; os.chdir(OUT)
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); print('$',c,'\n',r.stdout[-900:],r.stderr[-900:],flush=True); return r.returncode
sh(f'{sys.executable} -m pip install -q -U "diffusers>=0.39" "transformers>=4.57" accelerate soundfile'); sh(f'{sys.executable} -m pip uninstall -q -y torchvision torchaudio' ) if 0 else None
sh('lscpu | grep -i "model name\|^cpu(s)\|avx512_bf16\|amx" | cut -c1-200; free -g | head -2')
import torch, soundfile as sf, numpy as np
torch.set_num_threads(os.cpu_count()); print(torch.__version__,os.cpu_count(),flush=True)
from diffusers import AceStepPipeline
src=open('/proc/self/cmdline').read()
import urllib.request,re
P=urllib.request.urlopen(RACINE+'/kaggle/musique.py').read().decode(); J=eval(re.search(r"J=(\[.*?\n\])",P,re.S)[1]); J=[j for j in J if j[0] in THEMES]; J.sort(key=lambda j:THEMES.index(j[0]))
pipe=AceStepPipeline.from_pretrained('ACE-Step/acestep-v15-xl-turbo-diffusers',torch_dtype=torch.float32,low_cpu_mem_usage=True); print('charge',round(time.time()-T0),'s',flush=True)
meta=[]
def gen(pr,dur,bpm,key,s,sig):
    t=time.time()
    def pas(p,i,ts,k): print('  pas',i,round(time.time()-t),'s',flush=True); return k
    k=dict(prompt=pr,lyrics='[Instrumental]',audio_duration=float(dur),bpm=bpm,keyscale=key,timesignature=sig,num_inference_steps=8,generator=torch.Generator('cpu').manual_seed(s))
    try: pipe.vae.enable_tiling()
    except Exception as e: print('tuiles',e)
    try: r=pipe(callback_on_step_end=pas,**k)
    except TypeError: r=pipe(**k)
    a=getattr(r,'audios',None); a=r[0] if a is None else a; x=a[0].float().cpu().numpy() if hasattr(a[0],'cpu') else np.asarray(a[0]); m=float(np.abs(x).max()); return x/max(1,m*1.02)
k=0
for tour in range(4):
    for nom,dur,bpm,key,sig,pr,seeds in J:
        if tour>=len(seeds): continue
        if k and (time.time()-T0)/60+DUREE*dur/150>BUDGET: print('budget atteint'); continue
        t=time.time()
        try:
            x=gen(pr,dur,bpm,key,seeds[tour],sig); f=f'{nom}_{seeds[tour]}'; sf.write(f+'.wav',x.T,48000,subtype='PCM_16'); sh(f'ffmpeg -y -loglevel error -i {f}.wav -b:a 192k {f}.mp3; rm {f}.wav'); DUREE=max(DUREE if k else 0,(time.time()-t)/60*150/dur); k+=1; meta.append(dict(f=f,nom=nom,seed=seeds[tour],t=time.time()-t,rms=float(np.sqrt((x**2).mean())))); print(meta[-1],flush=True)
        except Exception: traceback.print_exc()
        json.dump(meta,open('meta.json','w'),indent=1); gc.collect()
