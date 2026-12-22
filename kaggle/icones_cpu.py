# Les icônes, sur processeur (FLUX.2 klein 4B, Apache 2.0). LOT sur NLOT, définis par le carnet.
import subprocess,sys,os,time,gc,traceback,urllib.request
OUT='/kaggle/working'; os.chdir(OUT); T0=time.time()
r=subprocess.run(f'nproc; free -g | head -2; {sys.executable} -m pip install -q -U "diffusers>=0.39" "transformers>=4.57" accelerate',shell=True,capture_output=True,text=True); print(r.stdout[-400:],r.stderr[-600:],flush=True)
I={}; exec(urllib.request.urlopen(BASE+'/kaggle/icones.py').read().decode(),I); STI=I['STI']
L=[(k,STI(v,'navy blue')) for k,v in I['OB'].items()]+[(k,STI(v,'purple')) for k,v in I['SO'].items()]+[(k,STI(v,'teal')) for k,v in I['DI'].items()]; L=L[LOT::NLOT]; print(len(L),'icones',flush=True)
import torch; from diffusers import Flux2KleinPipeline
torch.set_num_threads(os.cpu_count()); pipe=Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B',torch_dtype=torch.bfloat16); print('charge',round(time.time()-T0),flush=True); E={}
for k,p in L:
    t=time.time()
    with torch.no_grad(): e=pipe.encode_prompt(prompt=p,device='cpu',max_sequence_length=192)
    E[k]=e[0] if isinstance(e,(tuple,list)) else e
    if len(E)<4: print('texte',k,round(time.time()-t),flush=True)
pipe.text_encoder=None; gc.collect(); print('textes',round(time.time()-T0),flush=True); os.makedirs('ico',exist_ok=True)
for i,(k,p) in enumerate(L):
    t=time.time()
    try: im=pipe(prompt_embeds=E[k],width=384,height=384,num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator('cpu').manual_seed(11)).images[0]; im.resize((256,256)).save(f'ico/{k}.webp',quality=90); print(i,k,round(time.time()-t),'s',flush=True)
    except Exception: traceback.print_exc()
subprocess.run(f'cd ico && zip -q ../ico{LOT}.zip *.webp; rm -rf ../ico',shell=True)
