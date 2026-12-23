# Les mêmes images d'objets, sur les processeurs d'une machine à TPU (beaucoup de cœurs, pas de file d'attente) : FLUX.2 klein 4B (Apache 2.0), quatre étapes.
import subprocess,sys,os,time,gc,traceback,glob
T0=time.time(); OUT='/kaggle/working'; os.chdir(OUT); os.makedirs('obj',exist_ok=True)
r=subprocess.run(f'nproc; lscpu | grep -E "Model name|amx|avx512_bf16" | cut -c1-90; free -g | head -2; {sys.executable} -m pip install -q torch torchvision --index-url https://download.pytorch.org/whl/cpu; {sys.executable} -m pip install -q -U "diffusers>=0.39" "transformers>=4.57" accelerate kornia timm einops',shell=True,capture_output=True,text=True); print(r.stdout[-700:],r.stderr[-700:],flush=True)
import importlib.util; sp=importlib.util.spec_from_file_location('objets','objets.py'); O=importlib.util.module_from_spec(sp); sp.loader.exec_module(O)
from huggingface_hub import snapshot_download
snapshot_download('black-forest-labs/FLUX.2-klein-4B',ignore_patterns=['flux-2-klein*','*.gguf']); snapshot_download('ZhengPeng7/BiRefNet'); print('fichiers',round(time.time()-T0),flush=True)
N=os.cpu_count(); W=max(1,min(6,N//24)); K=list(O.OB)
OUV='''
import sys,os,time,traceback,importlib.util; i,W,TH=map(int,sys.argv[1:4]); os.environ['OMP_NUM_THREADS']=str(TH); T0=time.time()
import torch,numpy as np; from PIL import Image; torch.set_num_threads(TH); from diffusers import Flux2KleinPipeline; from torchvision import transforms as TR; from transformers import AutoModelForImageSegmentation
sp=importlib.util.spec_from_file_location('objets','objets.py'); O=importlib.util.module_from_spec(sp); sp.loader.exec_module(O)
pipe=Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B',torch_dtype=torch.bfloat16); pipe.set_progress_bar_config(disable=True); bi=AutoModelForImageSegmentation.from_pretrained('ZhengPeng7/BiRefNet',trust_remote_code=True).float().eval(); tf=TR.Compose([TR.Resize((1024,1024)),TR.ToTensor(),TR.Normalize([.485,.456,.406],[.229,.224,.225])]); print(i,'pret',round(time.time()-T0),flush=True)
for g in (3,11):
    for n,k in enumerate(list(O.OB)):
        if n%W!=i: continue
        t=time.time()
        try:
            im=pipe(prompt=O.STY(*O.OB[k]),width=704,height=704,num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator('cpu').manual_seed(g)).images[0].convert('RGB'); t1=time.time()
            with torch.no_grad(): m=bi(tf(im)[None])[-1].sigmoid()[0,0].numpy()
            im.putalpha(Image.fromarray((m*255).astype('u1')).resize(im.size,Image.LANCZOS)); im.resize((512,512),Image.LANCZOS).save(f'obj/{k}_{g}.webp',quality=92); print(i,g,k,round(t1-t),round(time.time()-t1),'s total',round(time.time()-T0),flush=True)
        except Exception: traceback.print_exc()
'''
open('/tmp/ouv.py','w').write(OUV); P=[subprocess.Popen([sys.executable,'-u','/tmp/ouv.py',str(i),str(W),str(max(1,N//2//W))]) for i in range(W)]
while any(p.poll() is None for p in P):
    time.sleep(120); F=glob.glob('obj/*.webp'); print(len(F),'images',round(time.time()-T0),flush=True)
subprocess.run('cd obj && zip -q ../obj.zip *.webp; rm -rf ../obj ../__pycache__',shell=True); print('fini',round(time.time()-T0),flush=True)
