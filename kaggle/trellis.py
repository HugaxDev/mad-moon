# MAD MOON : les images choisies (kaggle/refs/<nom>.png) deviennent des modèles 3D (TRELLIS.2, MIT, via pixal3d.cpp, MIT). SHA = version du dépôt, NOMS = liste.
import subprocess,sys,os,json,time,traceback,gc,glob,threading,urllib.request
T0=time.time(); OUT='/kaggle/working'; os.chdir(OUT); T='/tmp/p3'; os.makedirs(T,exist_ok=True)
def sh(c,n=700):
    t=time.time(); r=subprocess.run(c,shell=True,capture_output=True,text=True); print('$',c[:160],f'[{r.returncode} {time.time()-t:.0f}s]',r.stdout[-n:],r.stderr[-n:],flush=True); return r.returncode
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
os.makedirs('/tmp/img',exist_ok=True); F=[]
for n in NOMS:
    try: urllib.request.urlretrieve(f'https://raw.githubusercontent.com/HugaxDev/mad-moon/{SHA}/kaggle/refs/{n}.png',f'/tmp/img/{n}.png'); F.append(f'/tmp/img/{n}.png')
    except Exception as x: print('image absente',n,x,flush=True)
import torch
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
