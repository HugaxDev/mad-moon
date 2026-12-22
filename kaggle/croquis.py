# MAD MOON : croquis des personnages, creatures et objets (Z-Image-Turbo et FLUX.2 klein 4B, Apache 2.0)
import subprocess, sys, os, json, time
OUT='/kaggle/working'; T='/kaggle/tmp'; os.makedirs(T,exist_ok=True); os.chdir(OUT)
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); print('$',c[:200],r.returncode,r.stdout[-800:],r.stderr[-1200:],flush=True); return r.returncode
sh('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader')
sh(f'{sys.executable} -m pip install -q -U "diffusers>=0.39" "transformers>=4.57" accelerate')
POSE=("Full body character design for a stylized 3D action game, one single character, perfectly centered, strict front view, symmetrical A-pose, "
 "arms straight and held 45 degrees away from the torso, hands open, legs straight and slightly apart, feet visible, neutral face looking at camera. ")
STYLE=(" Stylized heroic proportions, slightly large head and hands, bold chunky readable shapes, clean silhouette, painterly hand-painted materials, rich but limited color palette, "
 "1900 Belle Epoque mixed with modern anime cool, plain pure white background, soft even studio lighting, no cast shadow, no text, no props on the ground, entire figure inside the frame.")
P={
 'blaise':"A lean young fire mage man, wild upswept flame-shaped orange hair, round brass goggles on his forehead, sly grin, black neck scarf, open vermilion red tailcoat with burnt jagged tails and gold buttons, bare chest with a black bandage wrap, black high-waisted trousers, bandaged forearms, heavy black boots with red soles.",
 'ondine':"A confident water mage woman inspired by antique deep-sea divers, short wavy teal hair, polished brass diving collar around the neck, fitted dark teal diving suit with brass seams and rivets, asymmetrical translucent fin-like half skirt open at the front, brass bracelets, webbed boots.",
 'nivose':"A tall elegant ice mage nobleman, very long straight white-blue ponytail, pale skin, cold stare, ice-blue military greatcoat with white fur collar and silver frogging, coat open at the front below the waist, white breeches, tall silver boots with ice skate blades.",
 'pierrot':"A massive heavy earth mage dressed as a sad Pierrot clown, broad shoulders and thick neck, white painted face with one black tear, black skullcap, white oversized blouse with big black pompom buttons and a wide pleated ruff collar, wide white trousers, huge forearms and hands made of cracked ochre stone.",
 'volta':"A mischievous lightning mage girl engineer, spiky electric yellow hair shaved on one side, short violet leather jacket with copper coils on the shoulders, cropped black top, big thick rubber gloves, copper tesla coil backpack, tight striped trousers, chunky boots with copper rings.",
 'mistral':"A wind mage aviator woman, long brown braid, round flight goggles pushed up on her head, sage green and cream leather flight jacket, long flowing cream scarf, small folded canvas and wood glider wings on her back, brown breeches, laced high boots.",
 'arlequin':"A slender trickster candy mage harlequin man, sharp smile, black half mask, slicked back magenta hair, tight diamond-patterned suit in magenta, turquoise and black, small striped collar, pink elastic taffy strands wrapped around the wrists, curled pointed shoes.",
 'kage':"A shadow ninja mage inspired by kabuki stagehands, black hood, white lacquered fox half mask with red markings, dark indigo layered kimono jacket tied with a thick red rope belt, torn black scarf, wrapped forearms, baggy ninja trousers, tabi boots.",
 'aurore':"A radiant light mage woman, art nouveau dancer, long wavy golden blond hair, an ornate round golden halo ornament behind her head, ivory and rose bodice with gold filigree, long ivory skirt with a high slit, bare shoulders, golden arm rings, golden sandals.",
 'vertige':"A tall sinister gravity mage illusionist man, tall black top hat with a violet ribbon, thin curled moustache, one glowing violet monocle, long black tailcoat with deep violet lining, high collar, violet cravat, white gloves, striped grey trousers, polished black shoes.",
}
O={
 'golem':(POSE+"A hulking stone golem, body assembled from broken carved limestone blocks, pieces of a statue face as its head, moss and glowing amber cracks, enormous fists, short legs."+STYLE,1024,1024),
 'tarasque':("Stylized 3D game creature design, single creature, full body, three-quarter front view, the Tarasque of Provence folklore as a giant parade monster: lion head with a carved wooden mane and big teeth, spiky green turtle shell with brass studs, six short bear legs, scaly tail with a stinger, painted wood and brass, chunky shapes, plain pure white background, even studio lighting, no shadow, no text.",1024,1024),
 'loup':("Stylized 3D game creature design, single creature, full body, exact side view, standing on four legs, a large wolf made of black ink and shadow with jagged fur tips, long legs, glowing red slit eyes, white mask-like face, plain pure white background, even lighting, no shadow, no text.",1024,1024),
 'baleine':("Stylized 3D game creature design, single creature, full body, side view, a majestic mechanical blue whale with brass plates, rivets and round portholes, wide open pectoral fins, painted teal and cream, plain pure white background, even lighting, no shadow, no text.",1024,1024),
 'lune':("A giant full moon with a human face, strict front view, round sphere, carved like an antique plaster stage prop from 1900, heavy eyelids, big round nose, full cheeks, wide mouth with slight unsettling smile, craters, cream and pale yellow plaster, dramatic but even lighting, plain black background, no text.",1024,1024),
 'tour':("Stylized 3D game prop design, single object, front view, a tall guardian tower statue: a giant bronze hand rising from an ornate art nouveau stone pedestal and holding up a round glass lantern, verdigris bronze, gold ornaments, plain pure white background, even lighting, no shadow, no text.",832,1216),
 'metro':("Stylized 3D game prop design, single object, three-quarter view, an ornate 1900 Paris metro entrance in green cast iron with curved plant-like lamp stalks, amber glass lamps and a glass fan canopy, plain pure white background, even lighting, no shadow, no text.",1024,1024),
 'coeur':("Stylized 3D game prop design, single object, front view, a huge ornate brass and glass reliquary shaped like an anatomical heart, held in a crown of art nouveau brass ribs on a round stone base, faceted ruby crystal inside, plain pure white background, even lighting, no shadow, no text.",1024,1024),
 'fontaine':("Stylized 3D game prop design, single object, front view, a tall fountain statue of a dancing art nouveau woman with flowing veil on a round basin, weathered limestone and verdigris bronze, plain pure white background, even lighting, no shadow, no text.",832,1216),
 'kiosque':("Stylized 3D game prop design, single object, three-quarter view, a green Paris Morris advertising column with a domed roof covered in colorful abstract illustrated posters without letters, chunky shapes, plain pure white background, even lighting, no shadow, no text.",832,1216),
 'place':("Concept art for a stylized 3D action game, wide shot, a crooked 1900 Paris square at night built like a theatre stage set, zinc mansard roofs, warm lit windows, green cast iron lamps, a gigantic plaster moon with a face hanging in the teal and violet sky on visible ropes, painted cardboard clouds, fireworks of blue and orange magic, bold ink outlines, lithograph poster colors, no text.",1344,768),
 'place2':("Concept art for a stylized 3D action game, wide shot, two rival castles facing each other across a crooked 1900 Paris district at night, one glowing red, one glowing blue, destroyed houses, flooded frozen street with ice shards, huge plaster moon with a mad face very close above the roofs, red eclipse sky, bold ink outlines, lithograph poster colors, no text.",1344,768),
}
jobs=[(k,POSE+v+STYLE,832,1216) for k,v in P.items()]+[(k,)+v for k,v in O.items()]
json.dump(jobs,open(T+'/jobs.json','w'))
open(T+'/g.py','w').write(r'''
import sys,json,time,torch,traceback
from PIL import Image
quoi=sys.argv[1]; J=json.load(open('/kaggle/tmp/jobs.json')); d='cuda'
from diffusers import ZImagePipeline, Flux2KleinPipeline
if quoi=='z': pipe=ZImagePipeline.from_pretrained('Tongyi-MAI/Z-Image-Turbo',torch_dtype=torch.bfloat16)
else: pipe=Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B',torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload(); print(quoi,'charge',flush=True)
for s in ([1,2,3] if quoi=='z' else [1,2,3]):
    for k,p,w,h in J:
        t=time.time()
        try:
            a=dict(num_inference_steps=9,guidance_scale=0.0) if quoi=='z' else dict(num_inference_steps=4,guidance_scale=1.0)
            im=pipe(prompt=p,width=w,height=h,generator=torch.Generator('cuda').manual_seed(s*101+len(k)),**a).images[0]
            im.save(f'/kaggle/working/{k}_{quoi}{s}.jpg',quality=93)
            print(quoi,k,s,round(time.time()-t,1),flush=True)
        except Exception: traceback.print_exc()
''')
ps=[subprocess.Popen(f'{sys.executable} {T}/g.py {q}',shell=True,env=dict(os.environ,CUDA_VISIBLE_DEVICES=str(g),PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True',HF_HUB_DISABLE_PROGRESS_BARS='1')) for g,q in ((0,'z'),(1,'f'))]
print([p.wait() for p in ps])
from PIL import Image, ImageDraw
import glob
for k,*_ in jobs:
    f=sorted(glob.glob(f'{k}_[zf]*.jpg'))
    if not f: continue
    ims=[Image.open(x) for x in f]; H=420; ims=[i.resize((int(i.width*H/i.height),H)) for i in ims]
    W=sum(i.width for i in ims); pl=Image.new('RGB',(W,H),'white'); x=0
    for i,n in zip(ims,f): pl.paste(i,(x,0)); ImageDraw.Draw(pl).text((x+6,4),n,fill='red'); x+=i.width
    pl.save(f'planche_{k}.jpg',quality=85)
sh('tar cf planches.tar planche_*.jpg; ls | wc -l')
