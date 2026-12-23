"""mosaique.py sortie.jpg largeur colonnes images… : planche contact légendée."""
import sys,os
from PIL import Image,ImageDraw
o,w,c,*F=sys.argv[1:]; w=int(w); c=int(c); V=[]
for f in F: im=Image.open(f).convert('RGB'); im.thumbnail((w,9999),Image.LANCZOS); V.append((os.path.basename(f)[:-4],im))
H=max(v.height for _,v in V)+16; S=Image.new('RGB',(w*min(c,len(V)),H*((len(V)+c-1)//c)),'white'); d=ImageDraw.Draw(S)
for i,(n,v) in enumerate(V): S.paste(v,(i%c*w,i//c*H)); d.text((i%c*w+4,i//c*H+H-14),n,fill='black')
S.save(o,quality=90); print(S.size)
