# Croquis sur processeur (FLUX.2 klein 4B, Apache 2.0). LOT = numero de lot, defini par le carnet.
import subprocess, sys, os, json, time, re, gc, traceback
OUT='/kaggle/working'; os.chdir(OUT)
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); print('$',c[:160],r.returncode,r.stdout[-600:],r.stderr[-900:],flush=True)
sh('nproc; free -g | head -2; lscpu | grep -E "Model name|amx|avx512" | cut -c1-200')
sh(f'{sys.executable} -m pip install -q -U "diffusers>=0.39" "transformers>=4.57" accelerate')
import urllib.request
src=urllib.request.urlopen(BASE+'/kaggle/croquis.py').read().decode()
d={}; exec(src[src.index('POSE='):src.index('json.dump(jobs')],d); jobs={k:(p,w,h) for k,p,w,h in d['jobs']}
LOTS=[['blaise','golem','tarasque','arlequin'],['ondine','lune','kage','loup'],['nivose','volta','tour','coeur'],['pierrot','mistral','fontaine','metro'],['aurore','vertige','baleine','place']]
import torch
from diffusers import Flux2KleinPipeline
torch.set_num_threads(os.cpu_count()); t0=time.time()
pipe=Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B',torch_dtype=torch.bfloat16); print('charge',round(time.time()-t0),flush=True)
E={}
for k in LOTS[LOT]:
    t=time.time()
    with torch.no_grad(): e=pipe.encode_prompt(prompt=jobs[k][0],device='cpu')
    E[k]=e[0] if isinstance(e,(tuple,list)) else e; print('texte',k,round(time.time()-t),flush=True)
pipe.text_encoder=None; gc.collect()
for s in (1,2,3):
    for k in LOTS[LOT]:
        t=time.time(); p,w,h=jobs[k]; w=int(w*.77)//16*16; h=int(h*.77)//16*16
        try:
            im=pipe(prompt_embeds=E[k],width=w,height=h,num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator('cpu').manual_seed(s*101+len(k))).images[0]
            im.save(f'{k}_f{s}.jpg',quality=94); print(k,s,(w,h),round(time.time()-t),'s',flush=True)
        except Exception: traceback.print_exc()
