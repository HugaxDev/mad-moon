# MAD MOON : les images des objets. Chaque objet est peint seul, bien droit, puis détouré ; l'inclinaison, le fond et la lumière sont posés chez nous (tools/objets.py) pour que tout aille dans le même sens.
# V : debout, pointe vers le haut (on l'inclinera à 45°) · U : reste droit
OB=dict(
canif=('V',"one single open folding pocket knife, short polished steel blade, warm walnut handle with two brass rivets"),
fiole=('U',"a small round bottom glass flask filled with glowing sapphire blue liquid, cork stopper, tiny bubbles"),
bobine=('U',"a wooden spool wound with thick shiny copper wire, one loose wire end curling with a small yellow spark"),
maille=('U',"a short sleeved chainmail shirt of thick steel rings, front view, leather collar"),
voilette=('U',"a small elegant black felt hat with a violet lace veil hanging in front and a silver pin"),
cuivre=('U',"a heart shaped mechanical device made of polished copper plates with rivets and one round glowing orange window"),
rouage=('U',"one single thick chunky brass gear wheel with eight teeth, front view"),
loupe=('V',"a large magnifying glass, round lens with thick brass rim at the top, turned wooden handle at the bottom"),
sangsue=('U',"a glass jar with a brass lid containing one fat glossy red leech"),
semelle=('U',"one single brown leather ankle shoe with a small golden wing on the heel, side view, toe pointing to the right"),
poincon=('V',"a steel awl, one long sharp conical spike at the top, round turned wooden grip at the bottom"),
sabre=('V',"a short broad curved cutlass sword with a golden basket hilt and red leather grip"),
arc=('V',"a compact mechanical bow standing upright, dark wood limbs, thick copper coils around the grip, taut string"),
lunette=('V',"a long brass sniper scope tube standing upright, big blue glass lens at the top, small adjustment knobs"),
pompe=('U',"a small brass hand pump mounted on a round glass tank full of crimson red liquid"),
foret=('V',"a huge thick spiral steel drill bit pointing up, with a heavy brass ring base, glowing orange tip"),
prisme=('U',"a clear triangular glass prism with a rainbow of light spreading out of its right side"),
orbe=('U',"a cracked violet crystal ball resting on a small golden three claw stand, bright magenta light leaking through the cracks"),
seringue=('V',"a big antique syringe standing upright, needle pointing up, brass rings, glass barrel full of glowing green liquid"),
cuirasse=('U',"a riveted dark steel breastplate with golden edges, front view"),
manteau=('U',"a deep red theatre cape with a high collar and a thick golden clasp, hanging as if worn by an invisible person, front view"),
chaudron=('U',"a round black iron cauldron with two handles, bubbling glowing green soup, a little steam"),
epine=('U',"a round iron shield covered with seven long sharp thorns, front view"),
chrono=('U',"a golden pocket stopwatch with a big push button on top and one red hand, front view"),
grelot=('U',"one single round golden sleigh bell with a cross shaped slit and a small blue ribbon on top"),
b_ressort=('U',"a pair of red leather boots standing on two big shiny steel coil springs, side view, toes pointing to the right"),
b_ferrees=('U',"a pair of heavy grey plate armor boots with golden trim, side view, toes pointing to the right"),
b_feutre=('U',"a pair of soft thick blue felt boots with white fur trim, side view, toes pointing to the right"),
b_alchimie=('U',"a pair of tall brown leather boots with small glowing green vials strapped on the calves, side view, toes pointing to the right"),
b_velours=('U',"a pair of pointed black velvet boots with a violet cuff, side view, toes pointing to the right"),
gatling=('V',"a short ornate golden gatling gun standing upright, six barrels pointing up, red velvet wrapped grip"),
vampire=('U',"a small mechanical bat made of polished copper with spread wings and glowing ruby eyes, front view"),
percefer=('V',"a massive black steel spear head pointing up with a glowing orange cutting edge and a short bound shaft"),
lentille=('V',"a short thick golden telescope standing upright with one huge glowing light blue lens at the top"),
metronome=('U',"a triangular wooden metronome with golden trim, its red glowing needle swinging fast, front view"),
souffle=('U',"a cracked golden theatre mask with an open mouth breathing out a swirl of glowing cyan air, front view"),
forteresse=('U',"a tall heavy tower shield shaped like a stone castle keep with battlements on top and a golden gate, front view"),
brasero=('U',"a black iron brazier bowl on three legs with tall bright orange flames"),
herisson=('U',"a dark iron ball covered in long sharp steel spikes in every direction, one angry glowing red eye in the middle"),
rideau=('U',"a heavy riveted iron theatre safety curtain half lowered in a golden frame, bright light underneath, front view"),
colossal=('U',"a gigantic golden mechanical heart with thick pipes and a blazing orange core, front view"),
etendard=('U',"a tall red war banner with a golden crescent moon emblem on a golden pole, flag flying to the right"),
aimant=('U',"a big red horseshoe magnet with silver tips pointing up, small rocks flying toward the tips"),
chapeau=('U',"a tall midnight blue magician top hat with a glowing golden crescent moon on the front"),
echo=('U',"an open wooden music box with a golden crank, cyan circular sound waves rising from it"),
sablier=('U',"a golden hourglass with glowing golden sand, front view"),
distillateur=('U',"a round copper alembic still with a long curved neck and a violet flame underneath"),
vide=('U',"a perfectly black sphere surrounded by one bright violet ring of light, held by a small dark metal claw"),
givre=('U',"a heart carved out of clear light blue ice with frost spikes"),
poudre=('U',"a small wooden gunpowder barrel with iron hoops and a burning sparkling fuse on top"),
paratonnerre=('V',"a tall copper lightning rod with a golden ball, bright yellow lightning striking its tip"),
minuit=('V',"a slim black dagger with a small white clock dial in the guard, midnight blue glowing edge"),
faux=('V',"a war scythe with a short dark handle and one long curved blade at the top glowing violet"),
masque=('U',"a smooth white porcelain eye mask with golden border and a long violet silk ribbon, front view"),
griffe=('V',"a black leather gauntlet with three long curved steel claws pointing up"),
lampe=('U',"a golden oil lamp with a warm magical flame, spout pointing to the right"),
sifflet=('U',"a shiny golden referee whistle with a short chain, mouthpiece pointing to the left"),
reliquaire=('U',"a small golden shrine box with open doors and holy white light inside, front view"),
plan=('U',"an unrolled old city map with blue ink lines and a brass compass lying on it"),
potion=('U',"a round red healing potion bottle with a cork and a small heart shaped highlight"),
balise=('U',"a small brass camping lantern with a warm yellow flame inside"),
huile=('U',"a small brass oil can with a long thin spout pointing to the right and one golden drop of oil falling"),
piece=('U',"a neat little pile of machine parts, one brass gear, one steel spring and one copper bolt"),
at_forge=('U',"a black iron anvil with a hammer resting on it and glowing orange sparks"),
at_distillerie=('U',"a copper still with a glass flask full of crimson red liquid"),
at_blindage=('U',"a thick blue steel armor plate shaped like a shield with six golden rivets, front view"),
at_horlogerie=('U',"an open golden pocket watch showing its glowing cyan clockwork, front view"),
automate=('U',"the round rusty brass head of an old wind up robot with two glowing orange eyes and a big winding key on top, front view"),
lanterne=('U',"an ornate rooftop street lantern with a big warm golden light"),
)
POS={'V':"The object stands perfectly vertical and straight, pointed end at the very top, handle at the very bottom.",'U':"The object stands upright and level."}
STY=lambda v,s:(f"Video game inventory item, a single object: {s}. {POS[v]} Hand painted digital illustration by a senior concept artist of a famous online arena battle game, thick confident brush strokes, chunky slightly exaggerated proportions, bold simple readable shape, rich saturated colors, polished highlights, crisp dark edges, one strong light coming from the top left and a cool blue rim light on the right side. "
 "The whole object is visible and centered with a wide margin all around. Isolated on a plain flat pure white background, no shadow on the ground, no hand, no person, no text, no letters, no frame.")
if __name__=='__main__':
    import subprocess,sys,os,time,gc,traceback
    T0=time.time(); OUT='/kaggle/working' if os.path.isdir('/kaggle/working') else os.getcwd(); os.chdir(OUT); os.makedirs('obj',exist_ok=True)
    r=subprocess.run(f'nvidia-smi -L; {sys.executable} -m pip install -q -U "diffusers>=0.39" "transformers>=4.57" accelerate kornia timm einops',shell=True,capture_output=True,text=True); print(r.stdout[-500:],r.stderr[-500:],flush=True)
    import torch,numpy as np; from PIL import Image; from diffusers import ZImagePipeline
    n=torch.cuda.device_count(); d2=f'cuda:{n-1}'; M='Tongyi-MAI/Z-Image-Turbo'; K=list(OB); E={}; te=ZImagePipeline.from_pretrained(M,transformer=None,vae=None,torch_dtype=torch.bfloat16,low_cpu_mem_usage=True); te.text_encoder.to(d2) # le texte d'abord, seul, puis le peintre : tient dans une petite machine
    with torch.no_grad():
        for k in K:
            e=te.encode_prompt(prompt=STY(*OB[k]),device=d2,do_classifier_free_guidance=False); e=e[0] if isinstance(e,tuple) else e; E[k]=[x.to('cpu') for x in (e if isinstance(e,list) else [e])]
    del te; gc.collect(); torch.cuda.empty_cache(); print('textes',round(time.time()-T0),flush=True); pipe=ZImagePipeline.from_pretrained(M,text_encoder=None,tokenizer=None,torch_dtype=torch.bfloat16,low_cpu_mem_usage=True).to('cuda:0'); pipe.set_progress_bar_config(disable=True); print('peintre',round(time.time()-T0),flush=True)
    from transformers import AutoModelForImageSegmentation; from torchvision import transforms as TR
    try: bi=AutoModelForImageSegmentation.from_pretrained('ZhengPeng7/BiRefNet',trust_remote_code=True).to(d2).float().eval()
    except Exception: traceback.print_exc(); bi=None
    tf=TR.Compose([TR.Resize((1024,1024)),TR.ToTensor(),TR.Normalize([.485,.456,.406],[.229,.224,.225])])
    for g in (3,11,27):
        for i,k in enumerate(K):
            t=time.time()
            try:
                im=pipe(prompt_embeds=[x.to('cuda:0') for x in E[k]],height=768,width=768,num_inference_steps=9,guidance_scale=0.0,generator=torch.Generator('cuda:0').manual_seed(g)).images[0].convert('RGB')
                if bi is not None:
                    with torch.no_grad(): m=bi(tf(im)[None].to(d2))[-1].sigmoid()[0,0].cpu().numpy()
                    im=im.copy(); im.putalpha(Image.fromarray((m*255).astype('u1')).resize(im.size,Image.LANCZOS))
                im.resize((512,512),Image.LANCZOS).save(f'obj/{k}_{g}.webp',quality=92)
                if i%12==0: print(g,i,k,f'{time.time()-t:.1f}s total {time.time()-T0:.0f}',flush=True)
            except Exception: traceback.print_exc()
        subprocess.run(f'cd obj && zip -q ../obj_{g}.zip *_{g}.webp',shell=True)
    subprocess.run('rm -rf obj',shell=True); print('fini',round(time.time()-T0),flush=True)
