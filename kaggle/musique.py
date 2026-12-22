import subprocess, sys, os, json, time, traceback, gc
OUT='/kaggle/working'; os.chdir(OUT)
def sh(c): 
    r=subprocess.run(c,shell=True,capture_output=True,text=True); print('$',c,'\n',r.stdout[-1500:],r.stderr[-1500:],flush=True); return r.returncode
sh('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader')
sh(f'{sys.executable} -m pip install -q -U "diffusers>=0.39" "transformers>=4.57" accelerate soundfile')
sh(f'{sys.executable} -m pip install -q audiobox_aesthetics')
os.environ['PYTORCH_CUDA_ALLOC_CONF']='expandable_segments:True'
import torch, soundfile as sf, numpy as np
print(torch.__version__, torch.cuda.is_available(), torch.cuda.device_count(), flush=True)
from diffusers import AceStepPipeline
import diffusers; print('diffusers',diffusers.__version__)
os.environ['PYTORCH_CUDA_ALLOC_CONF']='expandable_segments:True'
D1='cuda:1' if torch.cuda.device_count()>1 else 'cuda:0'
pipe=AceStepPipeline.from_pretrained('ACE-Step/acestep-v15-xl-turbo-diffusers',torch_dtype=torch.bfloat16)
vae=pipe.vae
for n,c in pipe.components.items():
    if isinstance(c,torch.nn.Module): print(n,type(c).__name__,round(sum(p.numel() for p in c.parameters())*2/1e9,2),'Go',flush=True)
pipe=pipe.to('cuda:0')
print('charge',flush=True)
def dec(lat):
    vae.to(D1); L=lat.to(D1,dtype=vae.dtype); print('latents',tuple(L.shape),flush=True)
    ch=getattr(vae.config,'decoder_input_channels',64)
    if L.shape[1]!=ch: L=L.transpose(1,2)
    T=L.shape[-1]; W,O=500,50; out=None; hop=None
    with torch.no_grad():
        i=0
        while i<T:
            j=min(T,i+W); x=vae.decode(L[...,i:j]).sample.float().cpu()[0]
            hop=hop or round(x.shape[-1]/(j-i)); 
            if out is None: out=x
            else:
                o=O*hop; f=torch.linspace(0,1,o); y=out[...,-o:]*(1-f)+x[...,:o]*f; out=torch.cat([out[...,:-o],y,x[...,o:]],-1)
            if j==T: break
            i=j-O
    vae.to('cuda:0'); return out.numpy()
def gen(pr,dur,bpm,key,s,sig='4'):
    k=dict(prompt=pr,lyrics='[Instrumental]',audio_duration=float(dur),bpm=bpm,keyscale=key,timesignature=sig,num_inference_steps=8,generator=torch.Generator('cuda').manual_seed(s))
    r=pipe(output_type='latent',**k); lat=getattr(r,'audios',None); lat=r[0] if lat is None else lat
    torch.cuda.empty_cache(); x=dec(lat); m=float(np.abs(x).max()); return x/max(1,m*1.02)
x=gen('soft piano',10,112,'D minor',1); print('essai',x.shape,float(np.abs(x).max()),flush=True)
J=[
 ('menu',96,96,'D minor','3',"whimsical mysterious Belle Epoque Parisian waltz, instrumental, music box and celesta lead melody, warm accordion, pizzicato strings, soft upright bass, brushed cymbals, moonlit theatre, magical, catchy memorable tune, pristine mix",[11,22,33,44]),
 ('acte1',150,118,'D minor','4',"electro swing, instrumental, mischievous sneaky groove, plucked upright bass, tight modern drums, clarinet and muted trumpet riffs, accordion chops, pizzicato strings, vintage 1900 Paris fair, playful, punchy, catchy hook, pristine mix",[5,17,29,41]),
 ('acte2',150,126,'D minor','4',"dark cabaret electro swing, instrumental, driving four on the floor kick, fat bass, brass section stabs, fast gypsy violin melody, accordion, tension rising, battle music, big drop, energetic, punchy pristine mix",[5,17,29,41]),
 ('acte3',150,150,'D minor','4',"epic frantic battle music, instrumental, mad carnival, church organ, pounding orchestral drums, heavy distorted bass, breakbeat, frenzied violins, low brass, choir pads, dark moon, danger, huge, climactic, pristine mix",[3,8,13,21]),
 ('victoire',24,120,'D major','4',"triumphant short brass band fanfare, instrumental, circus parade, snare rolls, trumpets, trombones, cymbal crash, joyful Belle Epoque celebration, big final chord",[1,2,3,4]),
 ('defaite',20,76,'D minor','4',"sad comic ending, instrumental, lonely accordion and tuba, slow tired waltz, theatrical curtain falls, bittersweet, final note",[1,2,3]),
]
meta=[]
for nom,dur,bpm,key,sig,pr,seeds in J:
    for s in seeds:
        t=time.time()
        try:
            x=gen(pr,dur,bpm,key,s,sig)
            f=f'{nom}_{s}.wav'; sf.write(f,x.T,48000,subtype='PCM_16')
            meta.append(dict(f=f,nom=nom,seed=s,dur=x.shape[-1]/48000,peak=float(np.abs(x).max()),rms=float(np.sqrt((x**2).mean())),t=time.time()-t)); print(meta[-1],flush=True)
        except Exception: traceback.print_exc()
        json.dump(meta,open('meta.json','w'),indent=1)
del pipe,vae; gc.collect(); torch.cuda.empty_cache()
try:
    from audiobox_aesthetics.infer import initialize_predictor
    P=initialize_predictor()
    r=P.forward([{'path':m['f']} for m in meta])
    for m,x in zip(meta,r): m['aes']=x; print(m['f'],x,flush=True)
except Exception: traceback.print_exc()
json.dump(meta,open('meta.json','w'),indent=1)
try:
    from transformers import ClapModel, ClapProcessor
    import torchaudio
    M=ClapModel.from_pretrained('laion/clap-htsat-unfused').cuda().eval(); PR=ClapProcessor.from_pretrained('laion/clap-htsat-unfused')
    txt=['instrumental music without vocals','a person singing','distorted noisy low quality audio','electro swing with clarinet and accordion','music box waltz','epic orchestral battle music','brass band fanfare']
    for m in meta:
        x,_=sf.read(m['f']); x=x.mean(1) if x.ndim>1 else x
        segs=[x[int(k*48000):int(k*48000)+480000] for k in np.linspace(5,max(6,len(x)/48000-12),5)]
        i=PR(text=txt,audio=segs,return_tensors='pt',padding=True,sampling_rate=48000).to('cuda')
        with torch.no_grad(): o=M(**i).logits_per_audio.softmax(-1).mean(0).cpu().numpy()
        m['clap']={t:round(float(v),3) for t,v in zip(txt,o)}; print(m['f'],m['clap'],flush=True)
except Exception: traceback.print_exc()
json.dump(meta,open('meta.json','w'),indent=1)
for m in meta:
    sh(f"ffmpeg -y -loglevel error -i {m['f']} -b:a 160k {m['f'][:-4]}.mp3 && rm {m['f']}")
print(os.listdir('.'))
