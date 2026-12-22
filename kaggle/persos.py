# MAD MOON : les quinze héros. Image de référence (Z-Image-Turbo, Apache 2.0) puis modèle 3D (TRELLIS.2, MIT, via pixal3d.cpp, MIT).
import subprocess,sys,os,json,time,traceback,gc,glob,threading
T0=time.time(); OUT='/kaggle/working'; os.chdir(OUT); T='/tmp/p3'; os.makedirs(T,exist_ok=True)
def sh(c,n=700):
    t=time.time(); r=subprocess.run(c,shell=True,capture_output=True,text=True); print('$',c[:160],f'[{r.returncode} {time.time()-t:.0f}s]',r.stdout[-n:],r.stderr[-n:],flush=True); return r.returncode
POSE=("Full body character design sheet for a stylized hero battle game, exactly one character, perfectly centered, strict orthographic front view, symmetrical A-pose, both arms straight and held 45 degrees away from the body, open hands, palms down, legs straight and clearly apart, both feet visible, face looking straight at the camera. ")
STYLE=(" Premium stylized 3D game character, appealing heroic proportions about five heads tall, big expressive eyes, slightly large head hands and boots, bold chunky readable shapes, strong clean silhouette, crisp costume design with layered details, hand painted materials, saturated harmonious color palette, retro futuristic Belle Epoque vertical city mixed with modern anime energy, plain flat light grey background, soft even studio lighting, no cast shadow, no weapon, no text, no logo, entire body inside the frame with margins.")
P=dict(
 drovak="A colossal friendly steam dockworker tank hero, massive barrel torso and huge shoulders, thick short legs, bald head with a big rust red braided beard, brass diving collar, heavy riveted iron chest boiler with a round furnace window glowing orange, two short brass exhaust pipes on the back, striped sailor undershirt, thick leather suspenders, rusty chain wrapped around the left forearm, giant iron gauntlets, heavy iron boots, navy blue rust orange and brass colors.",
 morhune="A towering ancient stonemason tank hero, half man half cathedral statue, left half of the body and one arm made of pale carved limestone with cracks glowing amber, right half weathered skin, long square stone beard, carved stone pauldron shaped like a gargoyle head, heavy ochre leather apron, thick rope belt, enormous stone fists, heavy stone feet, sand grey ochre and moss green colors.",
 tharnak="A gigantic bell ringer tank hero, hunched broad shoulders, kind strong face with a wide jaw and short dark mohawk, a huge polished bronze church bell worn on his back like a turtle shell rising above his shoulders, engraved bronze shoulder guards, deep purple monk tunic with gold embroidery, thick bandaged forearms, massive hands, bare feet with bronze ankle rings, bronze purple and gold colors.",
 vesperine="An elegant long range sharpshooter woman hero, 1930s big game huntress, sharp confident face, bobbed platinum hair, one brass lens monocle over the left eye, burgundy fitted long hunting coat open at the front with a high collar, cream shirt, dark green neck scarf, leather bandolier with big brass cartridges, tight beige riding breeches, tall brown laced boots, burgundy cream and brass colors.",
 kazuro="An agile short blade ninja duelist man hero, spiky black hair tied up with a red cord, a scar over the nose, long crimson scarf, sleeveless charcoal armored vest with lacquered red plates, wrapped bandaged arms, baggy dark grey hakama trousers tied at the calves, split toe black boots with red straps, small empty sheaths on the hips, charcoal crimson and white colors.",
 saiko="A playful crossbow acrobat girl hero, big round goggles on the forehead, two high mint green pigtails, freckles, yellow and black short racing jacket with lightning stripes, black leather harness with hooks and cable reels on the waist, black shorts over striped tights, one mechanical brass spring leg brace, chunky yellow sneakers boots, mint yellow and black colors.",
 elendrae="A graceful alchemist mage woman hero, dark brown skin, long silver white braided hair, asymmetrical midnight blue art nouveau robe open at the front over fitted trousers, gold filigree collar, wide belt holding three large glowing round glass flasks one orange fire one aqua water one pale green wind, glass tubes along one sleeve, golden sandals boots, midnight blue gold and multicolor glow.",
 lux="A tall charismatic cabaret illusionist assassin man hero, very tall black top hat with a violet ribbon, thin curled moustache, sly smile, one violet glowing eye, long black tailcoat with deep violet silk lining and playing card motifs, violet cravat, white gloves, striped grey trousers, polished pointed shoes with white spats, black violet and white colors.",
 kairen="A calm young portal keeper support hero, slim androgynous boy, short dark blue hair with a glowing cyan streak, large floating style circular collar shaped like an open brass ring behind the neck, layered white and cobalt traveler coat with clock face embroidery, wide sleeves with glowing cyan round runes, dark leggings, white boots with cyan soles, white cobalt and cyan colors.",
 kobaru="An anthropomorphic clockwork monkey assassin hero standing upright on two legs, long strong arms and big hands, bronze and copper articulated plates over dark brown fur, expressive monkey face with big glowing amber eyes and a brass jaw, wind up key on the back, small red bellhop vest with gold buttons and a tiny round bellhop hat, long segmented metal tail, handlike feet, copper brown and red colors.",
 zerio="A slender rubber tightrope walker hero, very long limbs, wide mischievous smile, black half mask, slicked back magenta hair with a curl, tight diamond patterned suit in magenta turquoise and black, striped ruffled collar, thick stretchy pink bubblegum bands wrapped around forearms and shins, curled pointed shoes, magenta turquoise and black colors.",
 nimae="A mysterious rooftop shaman girl hero, long straight pale lavender hair with crow feathers, white and black crow skull mask raised on top of the head, glowing pale blue eyes, short layered dark teal poncho with luminous blue embroidered runes and feather fringes, bone and silver necklaces, wrapped legs, soft dark boots, small blue spirit lantern on the belt, teal lavender and pale blue colors.",
 oriax="A levitating telekinetic scholar mage man hero, shaved head with glowing violet geometric tattoo lines, short white goatee, intense glowing violet eyes, high collared emerald green long coat with floating looking broken stone shoulder pieces, gold rings around both forearms, loose dark trousers, brass armored boots, emerald violet and stone grey colors.",
 veyl="A silent alley assassin woman hero, hooded dark indigo short cloak, white lacquered fox half mask with red markings, black fitted stealth suit with overlapping leather plates, deep violet glowing eyes, big shuriken holster on the thigh, torn long indigo scarf, wrapped forearms, split toe silent boots, indigo black and red colors.",
 orsk="A burly inventive architect engineer hero, stocky strong man with a big ginger moustache and safety glasses, rolled up white shirt sleeves, orange construction vest with many pockets, brass exoskeleton frame on the back with two folded mechanical crane arms close to the body, rolled blueprints in a back tube, thick beige trousers with knee pads, heavy steel toe boots, orange steel blue and cream colors.",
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
