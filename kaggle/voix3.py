# L'annonceur de MAD MOON 3. Chatterbox Multilingual (MIT), français. Vérifiée par reconnaissance vocale.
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
T=dict(mage="Choisis ton rôle.",arrive="Un nouveau joueur arrive.",debut="Faites sonner minuit chez l'ennemi.",premier="Premier sang !",double="Doublé !",triple="Triplé, magnifique !",quadruple="Quadruplé, du jamais vu !",equipe="Toute l'équipe est au tapis !",tour_bien="Tourelle ennemie détruite.",tour_mal="Nous avons perdu une tourelle.",acces_bien="La voie est ouverte. Attaquez l'horloge !",acces_mal="Notre porte est tombée. Défendez l'horloge !",onze_eux="Encore une heure, et c'est minuit chez eux.",onze_nous="Attention, il est presque minuit chez nous.",biblio="Le Bibliothécaire est là.",colosse="Le Colosse se réveille.",larme="La Larme de Lune est sur le pont.",colosse_bien="Le Colosse est tombé. Éveillez vos objets.",colosse_mal="L'ennemi a battu le Colosse.",larme_bien="La Lune est avec nous. Poussez !",larme_mal="La Lune est avec eux. Tenez bon.",nuit="La nuit tombe sur la ville.",folle="La Lune a de plus en plus faim.",victoire="Minuit ! Victoire !",defaite="Il est minuit. La Lune passe à table.",serie="Personne ne l'arrête.")
from faster_whisper import WhisperModel
W=WhisperModel('small',device='cpu',compute_type='int8'); import re,unicodedata,difflib
N=lambda s:re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()).split()
meta={}
DEB=time.time()
for tour in range(5):
    for k,t in T.items():
        if meta.get(k,{}).get('s',0)>=.92 or time.time()-DEB>9000: continue
        t0=time.time()
        try:
            torch.manual_seed(100+tour*17+len(k)); w=m.generate(t,language_id='fr',exaggeration=[.6,.7,.5,.8,.6][tour],cfg_weight=[.5,.45,.6,.4,.5][tour],temperature=[.7,.8,.65,.8,.9][tour])
            x=w.squeeze().cpu().numpy().astype('float32'); a=np.abs(x); q=np.where(a>.02*a.max())[0]; x=x[max(0,q[0]-600):q[-1]+2500]; x/=np.abs(x).max()*1.05
            f=f'{k}_{tour}.wav'; sf.write(f,x,m.sr); G=list(W.transcribe(np.interp(np.arange(0,len(x),m.sr/16000),np.arange(len(x)),x).astype('float32'),language='fr',word_timestamps=True)[0]); w_=[q for z in G for q in z.words]; nv=len(N(t)); w_=w_[:nv+1] if len(w_)>nv+2 else w_; g=' '.join(q.word.strip() for q in w_); x=x[:int((w_[-1].end+.22)*m.sr)] if w_ else x; x[-int(.05*m.sr):]*=np.linspace(1,0,int(.05*m.sr)); sf.write(f,x,m.sr); s=difflib.SequenceMatcher(None,N(t),N(g)).ratio()
            print(k,tour,round(s,2),'|',g,'|',round(len(x)/m.sr,2),'s en',round(time.time()-t0,1),flush=True)
            if s>meta.get(k,{}).get('s',-1): meta[k]=dict(f=f,s=s,g=g,d=len(x)/m.sr)
        except Exception: traceback.print_exc()
        json.dump(meta,open('voix.json','w'),ensure_ascii=False,indent=1)
for k,v in meta.items(): sh(f"ffmpeg -y -loglevel error -i {v['f']} -ac 1 -ar 44100 -b:a 112k {k}.mp3")
sh('tar cf voix.tar *.mp3 voix.json; ls | wc -l')
