# Les quinze persos, image de référence nette et simple (FLUX.2 klein 4B, Apache 2.0), sur processeur. LOT sur NLOT.
import subprocess,sys,os,time,gc,traceback
OUT='/kaggle/working'; os.chdir(OUT); T0=time.time()
r=subprocess.run(f'nproc; free -g | head -2; {sys.executable} -m pip install -q -U "diffusers>=0.39" "transformers>=4.57" accelerate',shell=True,capture_output=True,text=True); print(r.stdout[-400:],r.stderr[-600:],flush=True)
POSE="Front view of one single full body video game character, standing, symmetrical, arms straight and held away from the body at 45 degrees, open empty hands, legs apart, feet flat and visible, facing the camera. "
STYLE=" Handcrafted stylized 3D game hero model by a professional game studio, heroic cartoon proportions, large clean simple shapes, smooth matte surfaces with flat hand painted colors, only three main colors, very few small details, big chunky boots and hands, thick folds, crisp edges, readable from far away, distinct silhouette, plain light grey background, even soft light, no text, no weapon, nothing floating around, whole body inside the frame."
P=dict(
 drovak="Huge steam dock worker, barrel chest, tiny bald head with a big square rust orange beard, one round furnace window glowing orange in the middle of a smooth dark iron chest plate, two short brass chimney pipes behind the shoulders, navy blue work trousers, giant round iron gloves, heavy iron boots. Colors: navy blue, rust orange, dark iron.",
 morhune="Giant old stonemason made half of stone, broad square body, long carved rectangular stone beard, calm face, left arm and shoulder entirely made of big smooth sandstone blocks with thin glowing amber cracks, plain ochre leather apron, thick rope belt, bare stone feet. Colors: sandstone, ochre, moss green.",
 tharnak="Gigantic gentle bell ringer, hunched back, wide jaw, short dark mohawk, a large smooth polished bronze church bell carried on his back like a turtle shell, deep purple monk tunic, thick white bandages on the forearms, bronze ankle rings, bare feet. Colors: bronze, deep purple, white.",
 vesperine="Elegant 1930s big game huntress woman, sharp chin length platinum hair, one round brass monocle, long burgundy hunting coat with a tall collar and clean lines, cream riding trousers, tall brown boots, one leather bandolier with three big brass bullets. Colors: burgundy, cream, brass.",
 kazuro="Lean ninja duelist man, spiky black hair tied up high with a red cord, long red scarf around the neck, charcoal sleeveless jacket with one lacquered red shoulder plate, white bandaged forearms, very baggy dark grey trousers tied at the calves, black split toe boots. Colors: charcoal, red, white.",
 saiko="Playful crossbow acrobat girl, two long mint green pigtails, big round yellow goggles on the forehead, short yellow racing jacket with one black lightning stripe, black shorts and leggings, one big brass coil spring around the right shin, oversized yellow sneakers. Colors: yellow, black, mint green.",
 elendrae="Graceful alchemist woman, dark brown skin, very long thick silver braid, sleeveless midnight blue coat with a clean golden border, three big round glass flasks on a wide golden belt, one orange, one blue, one green, slim dark trousers, golden boots. Colors: midnight blue, gold, silver.",
 lux="Tall thin stage magician man, very tall black top hat with a violet ribbon, curled moustache, sly smile, long black tailcoat with bright violet lining, white gloves, white shirt front, narrow striped trousers, long pointed black shoes with white spats. Colors: black, violet, white.",
 kairen="Young portal traveler boy, messy dark blue hair with one glowing cyan streak, a big flat brass ring standing behind the neck like a halo collar, long white traveler coat with cobalt blue sleeves, cyan glowing round emblem on the chest, white boots with cyan soles. Colors: white, cobalt blue, cyan.",
 kobaru="Clockwork monkey hero standing on two legs, long strong arms and big hands, dark brown fur with smooth copper plates on the chest shoulders and shins, big glowing amber eyes, big brass wind up key on the back, small round red bellhop hat and short red vest with two gold buttons, long copper tail. Colors: brown, copper, red.",
 zerio="Slim rubber tightrope walker man with very long legs and arms, wide smile, black eye mask, slicked back magenta hair with one curl, tight suit with large magenta and turquoise diamonds, white ruffled round collar, thick pink rubber bands around the forearms, curled pointed shoes. Colors: magenta, turquoise, white.",
 nimae="Mysterious rooftop shaman girl, long straight pale lavender hair, white crow skull mask raised on top of the head, wide dark teal poncho ending in big black feathers with one large glowing blue crow symbol, bandaged legs, soft dark boots, small glowing blue lantern on the belt. Colors: dark teal, lavender, glowing blue.",
 oriax="Telekinetic scholar man, shaved head with three glowing green lines, short white goatee, long emerald green coat with a very high collar, two big smooth floating looking stone shoulder pieces, thick gold rings around both forearms, dark trousers, brass boots. Colors: emerald green, stone grey, gold.",
 veyl="Silent alley assassin woman, deep indigo hood and short cape, smooth white fox mask with two red marks, fitted black suit with indigo leather plates, one big steel throwing star on the hip, bandaged forearms, split toe black boots. Colors: indigo, black, white.",
 orsk="Stocky engineer architect man, huge ginger moustache, round safety glasses, rolled up white shirt sleeves, orange work vest, two folded brass mechanical arms behind the back, big roll of blue blueprints on the back, beige trousers with steel knee pads, heavy steel boots. Colors: orange, steel blue, cream.",
)
K=list(P)[LOT::NLOT]; print(K,flush=True)
import torch; from diffusers import Flux2KleinPipeline
torch.set_num_threads(os.cpu_count()); pipe=Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B',torch_dtype=torch.bfloat16); print('charge',round(time.time()-T0),flush=True); E={}
for k in K:
    with torch.no_grad(): e=pipe.encode_prompt(prompt=POSE+P[k]+STYLE,device='cpu',max_sequence_length=320)
    E[k]=e[0] if isinstance(e,(tuple,list)) else e
pipe.text_encoder=None; gc.collect(); print('textes',round(time.time()-T0),flush=True)
for s in range(1,7):
    for k in K:
        t=time.time()
        if t-T0>BUDGET: sys.exit(0)
        try: im=pipe(prompt_embeds=E[k],width=640,height=960,num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator('cpu').manual_seed(s*101+len(k))).images[0]; im.save(f'{k}_{s}.jpg',quality=95); print(k,s,round(time.time()-t),'s',flush=True)
        except Exception: traceback.print_exc()
