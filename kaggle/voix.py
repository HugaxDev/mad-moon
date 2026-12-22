# Monsieur Loyal : la voix du théâtre. Chatterbox Multilingual (MIT), français. Vérifiée par reconnaissance vocale.
import subprocess,sys,os,json,time,traceback
OUT='/kaggle/working'; os.chdir(OUT)
def sh(c): r=subprocess.run(c,shell=True,capture_output=True,text=True); print('$',c,'\n',r.stdout[-1200:],r.stderr[-1200:],flush=True)
sh(f'{sys.executable} -m pip install -q chatterbox-tts'); sh(f'{sys.executable} -m pip uninstall -q -y torchvision'); sh(f'{sys.executable} -m pip install -q -U "faster-whisper"')
import torch,numpy as np,soundfile as sf
dev='cuda' if torch.cuda.is_available() else 'cpu'; print(dev,os.cpu_count(),flush=True); torch.set_num_threads(os.cpu_count())
if dev=='cpu':
    _l=torch.load
    def L(*a,**k): k['map_location']='cpu'; return _l(*a,**k)
    torch.load=L
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
m=ChatterboxMultilingualTTS.from_pretrained(device=dev); print('charge',m.sr,flush=True)
T=dict(ouverture="Mesdames et messieurs, que le spectacle commence !",acte1="Acte deux ! La pleine lune se lève !",acte2="Acte trois ! La Lune est devenue folle !",eclipse="Éclipse ! Plus rien ne peut la retenir !",premier="Premier sang !",double="Doublé !",triple="Triplé !",quadruple="Quadruplé ! Du jamais vu !",serie="Personne ne peut l'arrêter !",tour_bien="Une tourelle ennemie s'écroule !",tour_mal="Notre tourelle est tombée !",boss="La Tarasque est de sortie !",boss_bien="La Tarasque se bat pour nous !",boss_mal="La Tarasque marche sur nous !",maree="Caprice de la Lune : la grande marée !",apesanteur="Caprice de la Lune : plus de gravité !",etoiles="Caprice de la Lune : une pluie d'étoiles !",sang="Caprice de la Lune : la lune de sang !",morsure="Attention ! La Lune va mordre !",croque="Croqué tout cru !",victoire="Victoire ! Quel triomphe, mes amis !",defaite="Rideau ! C'est la défaite.",coeur="Notre cœur est attaqué !",magie="Une seconde magie s'offre à vous !",folie="Votre folie est à son comble !",scene="En scène !",mage="Choisissez votre mage !",arrive="Un nouvel artiste entre en scène !",ruine="Tout s'écroule !",trente="Plus que trente secondes !")
from faster_whisper import WhisperModel
W=WhisperModel('small',device='cpu',compute_type='int8'); import re,unicodedata,difflib
N=lambda s:re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()).split()
meta={}
for tour in range(3):
    for k,t in T.items():
        if meta.get(k,{}).get('s',0)>=.92: continue
        t0=time.time()
        try:
            torch.manual_seed(100+tour*17+len(k)); w=m.generate(t,language_id='fr',exaggeration=[.75,.6,.9][tour],cfg_weight=[.4,.5,.3][tour],temperature=[.8,.7,.8][tour])
            x=w.squeeze().cpu().numpy().astype('float32'); a=np.abs(x); q=np.where(a>.02*a.max())[0]; x=x[max(0,q[0]-600):q[-1]+2500]; x/=np.abs(x).max()*1.05
            f=f'{k}_{tour}.wav'; sf.write(f,x,m.sr); g=' '.join(s.text for s in W.transcribe(np.interp(np.arange(0,len(x),m.sr/16000),np.arange(len(x)),x).astype('float32'),language='fr')[0]); s=difflib.SequenceMatcher(None,N(t),N(g)).ratio()
            print(k,tour,round(s,2),'|',g,'|',round(len(x)/m.sr,2),'s en',round(time.time()-t0,1),flush=True)
            if s>meta.get(k,{}).get('s',-1): meta[k]=dict(f=f,s=s,g=g,d=len(x)/m.sr)
        except Exception: traceback.print_exc()
        json.dump(meta,open('voix.json','w'),ensure_ascii=False,indent=1)
for k,v in meta.items(): sh(f"ffmpeg -y -loglevel error -i {v['f']} -ac 1 -ar 44100 -b:a 112k {k}.mp3")
sh('tar cf voix.tar *.mp3 voix.json; ls | wc -l')
