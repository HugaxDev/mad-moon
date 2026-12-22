# MAD MOON : les douze mages. Image de référence (Z-Image-Turbo, Apache 2.0) puis modèle 3D (TRELLIS.2, MIT, via pixal3d.cpp, MIT).
import subprocess,sys,os,json,time,traceback,gc,glob,threading
T0=time.time(); OUT='/kaggle/working'; os.chdir(OUT); T='/tmp/p3'; os.makedirs(T,exist_ok=True)
def sh(c,n=700):
    t=time.time(); r=subprocess.run(c,shell=True,capture_output=True,text=True); print('$',c[:160],f'[{r.returncode} {time.time()-t:.0f}s]',r.stdout[-n:],r.stderr[-n:],flush=True); return r.returncode
POSE=("Full body character design sheet for a stylized hero battle game, exactly one character, perfectly centered, strict orthographic front view, symmetrical A-pose, both arms straight and held 45 degrees away from the body, open hands, palms down, legs straight and clearly apart, both feet visible, face looking straight at the camera. ")
STYLE=(" Premium stylized 3D game character, appealing heroic proportions about five heads tall, big expressive eyes, slightly large head hands and boots, bold chunky readable shapes, strong clean silhouette, crisp costume design with layered details, hand painted materials, saturated harmonious color palette, 1900 Belle Epoque Paris mixed with modern anime energy, plain flat light grey background, soft even studio lighting, no cast shadow, no weapon, no text, no logo, entire body inside the frame with margins.")
P=dict(
 blaise="A cocky young fire mage man, tall upswept flame shaped orange hair with yellow tips, brass goggles on his forehead, sly grin, open vermilion red tailcoat with burnt jagged tails, gold buttons and gold trim, bare toned chest with black bandage wraps, black high waisted trousers with a gold belt buckle, bandaged forearms, heavy black boots with glowing orange soles.",
 ondine="A confident water mage woman inspired by antique deep sea divers, dark skin, short wavy bright teal hair, large polished brass diving collar around the neck, fitted deep teal diving suit with brass rivets and seams, asymmetrical translucent aqua fin shaped half skirt open at the front, brass bracelets, webbed brass boots.",
 nivose="A tall elegant ice duelist nobleman, very long straight white blue ponytail, pale skin, sharp cold blue eyes, ice blue military greatcoat with thick white fur collar and silver frogging, open at the front below the waist, white breeches, tall silver boots with ice skate blades, small ice crystals on the shoulders.",
 pierrot="A huge heavy earth mage dressed as a sad Pierrot clown, very broad shoulders and thick neck, white painted face with one black tear, black skullcap, white oversized blouse with big black pompom buttons and a wide pleated ruff collar, wide white trousers, gigantic forearms and fists made of cracked ochre stone with glowing amber cracks.",
 volta="A mischievous lightning mage girl engineer, spiky electric yellow hair shaved on one side, big grin, short violet leather jacket with copper coils on the shoulders, cropped black top, oversized thick rubber gloves, copper tesla coil backpack with two prongs, striped black and violet trousers, chunky boots with copper rings.",
 mistral="A brave wind mage aviator woman, long brown braid, round flight goggles pushed up on her head, sage green and cream leather flight jacket, long flowing cream scarf, folded canvas and wood glider wings on her back, brown breeches, laced high boots.",
 arlequin="A slender trickster candy mage harlequin man, wide sharp smile, black half mask, slicked back magenta hair, tight diamond patterned suit in magenta turquoise and black, striped ruffled collar, thick pink taffy ropes wrapped around the wrists, curled pointed shoes with bells.",
 kage="A shadow ninja mage inspired by kabuki stagehands, black hood, white lacquered fox half mask with red markings, dark indigo layered kimono jacket tied with a thick red rope belt, torn black scarf, wrapped forearms, baggy ninja trousers, white tabi boots, purple smoke patterns on the sleeves.",
 aurore="A radiant light mage woman, art nouveau dancer, very long wavy golden blond hair, a large ornate round golden halo ornament behind her head, ivory and rose bodice with gold filigree, long ivory skirt with a high slit showing one leg, bare shoulders, golden arm rings, golden sandals.",
 vertige="A tall sinister gravity mage illusionist man, very tall black top hat with a violet ribbon, thin curled moustache, one glowing violet monocle, long black tailcoat with deep violet lining, high collar, violet cravat, white gloves, striped grey trousers, polished black shoes.",
 gustave="A colossal friendly iron automaton tank hero, massive barrel torso and huge shoulders built from riveted dark iron plates and bronze lattice girders like the Eiffel tower, a furnace window glowing orange in the chest, small domed head with two round glowing amber eyes and an iron moustache, enormous gauntlet hands, thick short legs with heavy iron boots, dark green and bronze paint, brass rivets.",
 melodie="A joyful sound mage support woman, opera singer and band leader, warm brown skin, voluminous curly dark red hair, a huge shiny brass gramophone horn rising behind her shoulder, elegant royal blue short marching band jacket with golden epaulettes and cords, long ruffled turquoise skirt open at the front, white gloves, golden music note earrings, white laced boots.",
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
    del pipe
except Exception: traceback.print_exc()
gc.collect(); torch.cuda.empty_cache()
from PIL import Image,ImageDraw
F=sorted(glob.glob('img/*.png'),key=lambda f:(f.split('_')[-1],f))
if F:
    S=Image.new('RGB',(12*180,((len(F)+11)//12)*290),'black'); d=ImageDraw.Draw(S)
    for i,f in enumerate(F): im=Image.open(f).convert('RGB'); im.thumbnail((178,268)); S.paste(im,((i%12)*180,(i//12)*290)); d.text(((i%12)*180+4,(i//12)*290+272),os.path.basename(f)[:-4],fill='yellow')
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
