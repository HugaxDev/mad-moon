"""atlas.py : /home/claude/ico/*.webp (256 px) -> web/assets/icones.webp + web/js/jeu/atlas.js. Contraste et netteté relevés pour rester lisibles en petit."""
import glob,os,sys,math,numpy as np
from PIL import Image,ImageEnhance,ImageFilter
D='/home/claude/ico/'; F=sorted(glob.glob(D+'*.webp')); C=128; N=math.ceil(math.sqrt(len(F))); R=math.ceil(len(F)/N); A=Image.new('RGB',(N*C,R*C),(42,33,64)); K=[]
for i,f in enumerate(F):
    im=Image.open(f).convert('RGB'); w=im.width; m=int(w*.03); im=im.crop((m,m,w-m,w-m)); a=np.asarray(im,float); lo,hi=np.percentile(a,1),np.percentile(a,99.3); a=np.clip((a-lo)/(max(60,hi-lo))*255,0,255).astype('u1'); im=Image.fromarray(a).resize((C,C),Image.LANCZOS); im=ImageEnhance.Color(im).enhance(1.12).filter(ImageFilter.UnsharpMask(1.2,70,2)); A.paste(im,((i%N)*C,(i//N)*C)); K.append(os.path.basename(f)[:-5])
A.save('web/assets/icones.webp',quality=86,method=6); open('web/js/jeu/atlas.js','w').write(f"export const ATLAS = {{ n: {N}, k: '{' '.join(K)}'.split(' ') }};\n"); print(len(K),'icones',N,'x',R,os.path.getsize('web/assets/icones.webp')//1024,'Ko')
