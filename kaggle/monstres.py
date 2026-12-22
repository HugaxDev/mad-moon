# MAD MOON : les créatures. Image de référence (Z-Image-Turbo, Apache 2.0) puis modèle 3D (TRELLIS.2, MIT, via pixal3d.cpp, MIT).
import subprocess,sys,os,json,time,traceback,gc,glob,threading
T0=time.time(); OUT='/kaggle/working'; os.chdir(OUT); T='/tmp/p3'; os.makedirs(T,exist_ok=True)
def sh(c,n=700):
    t=time.time(); r=subprocess.run(c,shell=True,capture_output=True,text=True); print('$',c[:160],f'[{r.returncode} {time.time()-t:.0f}s]',r.stdout[-n:],r.stderr[-n:],flush=True); return r.returncode
POSE=("Full body character design sheet for a stylized hero battle game, exactly one character, perfectly centered, strict orthographic front view, symmetrical A-pose, both arms straight and held 45 degrees away from the body, open hands, palms down, legs straight and clearly apart, both feet visible, face looking straight at the camera. ")
STYLE=(" Premium stylized 3D game character, appealing heroic proportions about five heads tall, big expressive eyes, slightly large head hands and boots, bold chunky readable shapes, strong clean silhouette, crisp costume design with layered details, hand painted materials, saturated harmonious color palette, retro futuristic Belle Epoque vertical city mixed with modern anime energy, plain flat light grey background, soft even studio lighting, no cast shadow, no weapon, no text, no logo, entire body inside the frame with margins.")
P=dict(
 golem="A friendly bulky stone golem creature, rounded boulder shoulders, thick short legs, enormous fists, small head with two glowing amber round eyes and no mouth, body made of stacked cream limestone blocks tied with ropes, moss on the shoulders, glowing amber cracks, carved spiral symbol on the chest, cream ochre amber and moss green colors.",
 colosse="A giant clockwork colossus boss creature, humanoid golden and dark iron automaton, huge round clock face as a torso with visible gears, tiny crowned head with one single red glowing lens eye, massive asymmetrical arms, one arm ending as a giant piston hammer fist, thick pillar legs, brass pipes and rivets, dark red enamel plates, gold dark iron and crimson colors.",
 biblio="A floating spooky librarian automaton creature without legs, tall thin body wrapped in a long torn robe made of old book pages and dark green velvet, porcelain face mask with round reading glasses and three glowing green eyes, four thin brass arms held open to the sides, a crown of floating open books, the robe ends in a pointed swirl of paper sheets, ivory dark green and brass colors.",
 larme="A majestic moon tear spirit creature, giant glossy droplet shaped body of pale blue glowing water and pearl, a serene sleeping porcelain moon face inside, a crescent moon halo behind the head, long flowing ribbon tentacles hanging below like a jellyfish, small orbiting silver stars attached, pearl white pale blue and silver colors.",
)
cli=None; pret=threading.Event()
def moteur():
    global cli
    try:
        sh(f'cd {T} && curl -fsSL https://raw.githubusercontent.com/raven38/pixal3d.cpp/main/install/install.sh -o install.sh && head -c 1500 install.sh; grep -n "PREFIX\\|INSTALL_DIR\\|MODELS\\|SKIP\\|VARIANT\\|BACKEND" install.sh | head -40',3000)
        import requests
        R=requests.get('https://api.github.com/repos/raven38/pixal3d.cpp/releases',timeout=60).json(); A=[(r['tag_name'],a['name'],a['browser_download_url']) for r in R for a in r['assets'] if 'linux' in a['name'].lower() and 'cuda' in a['name'].lower()]; print(A[:6],flush=True)
        for t,n,u in A[:6]:
            d=f'{T}/{t}_{n}'.replace('.','_'); os.makedirs(d,exist_ok=True); sh(f'cd {d} && curl -sSL -o a.bin "{u}" && (tar xf a.bin || unzip -q a.bin); find . -name "trellis-cli*" | head -3')
            for c in glob.glob(d+'/**/trellis-cli',recursive=True):
                os.chmod(c,0o755); l=os.path.dirname(c)
                if sh(f'LD_LIBRARY_PATH={l}:{l}/../lib:$LD_LIBRARY_PATH {c} --help 2>&1 | head -60; LD_LIBRARY_PATH={l}:{l}/../lib:$LD_LIBRARY_PATH {c} --help > /tmp/h.txt 2>&1; grep -q -- "--res" /tmp/h.txt',5000)==0: cli=c; break
            if cli: break
        if not cli:
            sh(f'cd {T} && git clone -q --depth 1 --recurse-submodules --shallow-submodules https://github.com/raven38/pixal3d.cpp.git src; ls /usr/local/cuda/bin/nvcc; cd src && cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=75 && cmake --build build --target trellis-cli -j 4',1500); g=glob.glob(T+'/src/build/**/trellis-cli',recursive=True); cli=g[0] if g else None
        print('CLI',cli,flush=True)
        from huggingface_hub import snapshot_download
        snapshot_download('ilintar/trellis2-gguf',local_dir=T+'/models',max_workers=4); sh(f'ls -la {T}/models | head -40; df -h /tmp | tail -1',2500)
    except Exception: traceback.print_exc()
    pret.set()
threading.Thread(target=moteur).start()
os.makedirs('img',exist_ok=True)
sh(f'{sys.executable} -m pip install -q -U "diffusers>=0.39" "transformers>=4.57" accelerate')
import torch
try:
    from diffusers import ZImagePipeline
    pipe=ZImagePipeline.from_pretrained('Tongyi-MAI/Z-Image-Turbo',torch_dtype=torch.bfloat16,low_cpu_mem_usage=True)
    pipe.enable_model_cpu_offload(gpu_id=0); print('images prêtes',round(time.time()-T0),flush=True); w,h=704,1056
    for s in (7,21):
        for n,p in P.items():
            t=time.time()
            for essai in range(2):
                try: im=pipe(prompt=POSE+p+STYLE,height=h,width=w,num_inference_steps=9,guidance_scale=0.0,generator=torch.Generator('cuda:0').manual_seed(s)).images[0]; im.save(f'img/{n}_{s}.png'); print(n,s,f'{time.time()-t:.0f}s',flush=True); break
                except torch.OutOfMemoryError as e: print('mémoire',n,str(e)[:120],flush=True); gc.collect(); torch.cuda.empty_cache(); w,h=640,960
    import urllib.request; I={}; exec(urllib.request.urlopen('https://raw.githubusercontent.com/HugaxDev/mad-moon/main/kaggle/icones.py').read().decode(),I); I['dessine'](pipe,torch,os,time,2400,T0); sh('cd ico && zip -q ../ico.zip *.webp; rm -rf ../ico')
    del pipe
except Exception: traceback.print_exc()
gc.collect(); torch.cuda.empty_cache()
from PIL import Image,ImageDraw
F=sorted(glob.glob('img/*.png'),key=lambda f:(int(f.split('_')[-1][:-4]),f))
if F:
    S=Image.new('RGB',(15*180,((len(F)+14)//15)*290),'black'); d=ImageDraw.Draw(S)
    for i,f in enumerate(F): im=Image.open(f).convert('RGB'); im.thumbnail((178,268)); S.paste(im,((i%15)*180,(i//15)*290)); d.text(((i%15)*180+4,(i//15)*290+272),os.path.basename(f)[:-4],fill='yellow')
    S.save('planche.jpg',quality=88)
pret.wait(); print('3D à',round(time.time()-T0),'s',flush=True)
if cli and F:
    os.makedirs('glb',exist_ok=True); file=list(F); lk=threading.Lock(); l=os.path.dirname(cli)
    def ouvrier(g):
        while True:
            with lk:
                if not file or time.time()-T0>BUDGET: return
                f=file.pop(0)
            n=os.path.basename(f)[:-4]; t=time.time()
            r=subprocess.run(f'CUDA_VISIBLE_DEVICES={g} LD_LIBRARY_PATH={l}:{l}/../lib:$LD_LIBRARY_PATH timeout 1500 {cli} {f} glb/{n}.glb --models {T}/models --seed 42 --res 1024 --bg-removal birefnet --require-gpu > /tmp/{n}_{g}.log 2>&1',shell=True).returncode
            print(n,'gpu',g,'code',r,f'{time.time()-t:.0f}s',os.path.exists(f'glb/{n}.glb') and os.path.getsize(f'glb/{n}.glb')//1024,'Ko',flush=True)
            if r: print(open(f'/tmp/{n}_{g}.log',errors='replace').read()[-900:],flush=True)
    Q=[threading.Thread(target=ouvrier,args=(g,)) for g in range(max(1,torch.cuda.device_count()))]; [q.start() for q in Q]; [q.join() for q in Q]
sh('ls -la /kaggle/working/glb; du -sh /kaggle/working')
