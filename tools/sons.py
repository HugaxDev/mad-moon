# Bruitages de MAD MOON : prises de son réelles du domaine public (voir CREDITS.md), superposées à de la synthèse. Une seule planche mp3 + un index.
import numpy as np, json, os, subprocess, glob, sys
from scipy.signal import butter, sosfilt, fftconvolve, sawtooth
SR=44100; SRC='/home/claude/sons_src/'; OUT='web/audio/'; os.makedirs(OUT,exist_ok=True); rng=np.random.default_rng(7)
IDX={}
P={'75-cc0-breaking':'B','40-cc0-water':'W','80-cc0-creature':'C','80-cc0-rpg':'R','100-cc0-sfx-2':'T','100-cc0-sfx':'S','100-cc0-metal':'M','30-cc0-sfx':'L','25-cc0-bang':'F','35-wooden':'K','37-hits':'H','swishes':'Z','spring-sounds':'D','fire-staff':'FS'}
for f in glob.glob(SRC+'z-*/**/*',recursive=True):
    if f.lower().endswith(('.ogg','.wav','.mp3','.flac')):
        d=f.split('/z-')[1].split('/')[1]; b=os.path.basename(f).rsplit('.',1)[0].replace('bfh1_','').replace('sfx100v2_','').replace('.mp3',''); k=next((v for q,v in P.items() if d.startswith(q)),'X'); IDX[k+':'+b]=f
_c={}
def brut(n):
    if n not in _c:
        r=subprocess.run(['ffmpeg','-v','error','-i',IDX[n],'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; x=np.frombuffer(r,'<f4').reshape(-1,2).T.astype('f8'); m=np.abs(x).max(0); q=np.where(m>.012*m.max())[0]; x=x[:,max(0,q[0]-40):q[-1]+1]; _c[n]=x/np.abs(x).max()
    return _c[n]
def f(x,typ,fc,o=2): return sosfilt(butter(o,np.clip(np.array(fc)/(SR/2),1e-4,.99),typ,output='sos'),x)
t_=lambda s:np.arange(int(s*SR))/SR; br=lambda s:rng.normal(size=int(s*SR))
def E(n,h=1,g=1,a=0,d=None,lp=None,hp=None,inv=0,deb=0,fo=.03): # prise : hauteur, gain, attaque, durée, filtres, à l'envers
    x=brut(n)[:,int(deb*SR):]; 
    if h!=1: i=np.arange(0,x.shape[1]-1,h); x=np.vstack([np.interp(i,np.arange(x.shape[1]),c) for c in x])
    if d: x=x[:,:int(d*SR)]
    if inv: x=x[:,::-1]
    if lp: x=f(x,'low',lp)
    if hp: x=f(x,'high',hp)
    N=x.shape[1]; e=np.ones(N); k=min(N,int(fo*SR)); e[N-k:]*=np.linspace(1,0,k)**1.5
    if a: k=min(N,int(a*SR)); e[:k]*=np.linspace(0,1,k)**1.5
    x=x*e; return x/max(1e-9,np.abs(x).max())*g
def mix(*L,T=None): # (son, départ) ou son
    L=[(q if isinstance(q,tuple) else (q,0)) for q in L]; L=[(np.vstack([x,x]) if np.ndim(x)==1 else x,s) for x,s in L]; N=max(x.shape[1]+int(s*SR) for x,s in L); o=np.zeros((2,N))
    for x,s in L: i=int(s*SR); o[:,i:i+x.shape[1]]+=x
    return o
def rev(T=1.6,pre=.012,lp=5200):
    n=int(T*SR); o=[]
    for c in (0,1): x=rng.normal(size=n)*np.exp(-np.arange(n)/SR*6.2/T); o.append(np.concatenate([np.zeros(int(pre*SR)),f(f(x,'low',lp),'high',200)]))
    o=np.array(o); return o/np.sqrt((o**2).sum(1,keepdims=True))
RG=rev(2.2); RP=rev(.8,.006,7000)
def R(x,r=RP,w=.15): x=np.vstack([x,x]) if x.ndim==1 else x; W=np.array([fftconvolve(x[c],r[c]) for c in (0,1)]); W[:,:x.shape[1]]*=w; W[:,x.shape[1]:]*=w; W[:,:x.shape[1]]+=x; return W
hz=lambda m:440*2**((m-69)/12)
def sin(fr,d,dec): t=t_(d); return np.sin(2*np.pi*fr*t)*np.exp(-t*dec)
def chute(a,b,v,d,dec,g=1,sat=1.4): t=t_(d); return np.tanh(sat*np.sin(2*np.pi*np.cumsum(b+(a-b)*np.exp(-t*v))/SR)*np.exp(-t*dec))*g*np.minimum(1,t/.002)
def boum(g=1,d=1.1,a=150,b=36): return chute(a,b,22,d,4.6,g)+f(br(d),'low',420)*np.exp(-t_(d)*9)*.5*g
def cloche(n,d=1.2,v=4,g=1): t=t_(d); return sum(np.sin(2*np.pi*hz(n)*r*t)*np.exp(-t*v*q)*a for r,q,a in((1,1,1),(2.0,1.4,.5),(2.76,2.2,.35),(5.4,3.6,.18)))*g*np.minimum(1,t/.002)*.5
def souffle(d,a,b,pic=.4,g=1,larg=.35): # bruit balayé
    t=t_(d); n=br(d); y=np.zeros_like(t); K=7
    for i in range(K): u=i/(K-1); c=a*(b/a)**u; y+=f(n,'band',[c*(1-larg*.5),c*(1+larg)])*np.exp(-((t/d-u)/.16)**2)
    e=np.where(t/d<pic,(t/d/pic)**1.6,((1-t/d)/(1-pic))**1.4); return y/np.abs(y).max()*e*g
def zap(d=.25,a=2600,b=260,g=1): t=t_(d); F=b+(a-b)*np.exp(-t*18); return f(np.sign(np.sin(2*np.pi*np.cumsum(F*(1+.35*np.sign(np.sin(2*np.pi*97*t))*rng.random(len(t))**.2))/SR)),'low',5200)*np.exp(-t*13)*g*.6
def cuivre(notes,T,dec=2.2,g=1): # accord de cuivres
    t=t_(T); x=np.zeros_like(t)
    for s,ns,d in notes:
        i=int(s*SR); u=t[:len(t)-i]; y=sum(sawtooth(2*np.pi*hz(n)*u*(1+.0022*k)+k) for n in ns for k in(-1,0,1)); c=900+3600*np.exp(-u*5); y=.55*f(y,'low',1500)+.45*f(y,'low',4200)*np.exp(-u*3); x[i:]+=y*np.minimum(1,u/.014)*np.exp(-np.maximum(0,u-d)*7)*.1
    return x*g
S={}
def met(n,*v): S[n]=[x if x.ndim==2 else np.vstack([x,x]) for x in v]
Zw=lambda i,h=1,g=1:E(f'Z:swish-{i}',h,g)
# ---- attaques simples (courtes, douces, trois versions)
met('att_feu',*[mix(E(f'R:spell_fire_0{a}',h,.8,d=.5,hp=180),Zw(i,1.1,.5)) for a,h,i in((7,1.35,3),(1,1.6,5),(2,1.5,8))])
met('att_eau',*[mix(E(f'W:splash_{a}',h,.8),Zw(i,1.25,.3),(E('W:bubble_02',1.3,.35),.05)) for a,h,i in(('10',1.2,2),('09',1.25,4),('06',1.35,6))])
met('att_glace',*[mix(E(f'B:glass_hit_0{a}',h,.6),cloche(n,.5,11,.5),Zw(i,1.4,.3)) for a,h,n,i in((1,1.2,96,1),(2,1.3,99,3),(1,1.4,101,5))])
met('att_terre',*[mix(E(f'R:item_stone_0{a}',.8,.7),chute(170,70,30,.25,16,.7),E(f'B:rock_falling_0{b}',.9,.35)) for a,b in((2,4),(3,7),(4,8))])
met('att_foudre',*[mix(zap(.2,a,300,.55),E('X:spark',h,.55,d=.3,hp=500)) for a,h in((2600,1.2),(3100,1.4),(2300,1.05))])
met('att_vent',*[mix(Zw(i,.8,.9),souffle(.3,500,2600,.3,.45)) for i in(7,9,4)])
met('att_gomme',*[mix(E(f'S:plop_0{a}',h,.8),chute(b,c,14,.2,14,.45)) for a,h,b,c in((1,1,620,240),(2,1.2,740,280),(1,1.25,540,300))])
met('att_ombre',*[mix(E(f'R:blade_0{a}',.8,.6),Zw(i,.7,.6),chute(110,60,14,.25,14,.4)) for a,i in((1,2),(2,6),(3,8))])
met('att_lumiere',*[mix(cloche(n,.6,9,.55),(cloche(n+7,.5,11,.35),.035),souffle(.25,2500,7000,.3,.2)) for n in(86,88,91)])
met('att_gravite',*[mix(chute(a,b,-3,.32,9,.7,2),E('R:spell_01',.6,.4,lp=2500)) for a,b in((70,190),(80,220),(60,170))])
# ---- impacts
met('touche',*[mix(E(f'H:hit{a}',1.1,.8,d=.3),chute(180,80,30,.15,24,.4)) for a in('24','28','25','22')])
met('recu',*[mix(E(f'H:hit{a}',.8,.9,d=.4),chute(130,50,24,.3,12,.7)) for a in('35','31','19')])
met('bouclier',mix(E('M:metal_hit_02',.9,.4),cloche(79,.8,6,.5),(cloche(86,.7,7,.35),.05)))
met('pouf',mix(souffle(.35,900,250,.12,.9),chute(140,60,24,.2,16,.4)),mix(E('T:air_03',.8,.8),chute(150,60,24,.2,16,.4)))
met('pop',E('S:plop_02',1.3,1),E('W:bubble_03',1.2,1),E('S:plop_01',1.5,1))
met('casse',mix(E('B:wood_breaking_03',.9,.9),(E('B:rock_falling_05',1,.6),.05)),mix(E('M:wood_breaking_01',.9,.9),(E('B:rock_falling_06',.9,.6),.07)),mix(E('B:rock_breaking_03',1,.9),(E('M:wood_falling_01',1,.6),.08)))
met('gravat',E('R:stones_01',1,1),E('R:stones_02',1,1),E('B:rock_falling_09',1,1))
met('verre',*[R(mix(E(f'B:glass_breaking_0{a}',1,.9),(E(f'B:glass_falling_0{b}',1.1,.5),.12)),RP,.14) for a,b in((1,2),(3,3),(6,4))])
met('gele',R(mix(E('X:LedasLuzta',1,.8),E('X:coldsnap',1.3,.5,d=.8),cloche(98,.7,8,.25)),RP,.2),R(mix(E('X:LedasLuzta2',1,.8),E('X:LedasLuzta4',1.2,.5),cloche(103,.7,8,.25)),RP,.2),R(mix(E('X:LedasLuzta5',.9,.9),cloche(93,.8,7,.3)),RP,.2))
met('lame',Zw(1,1,.9),Zw(4,1.1,.9),Zw(10,1,.9)); met('esquive',mix(Zw(7,1.2,.9),souffle(.28,700,3000,.3,.4)),mix(Zw(9,1.15,.9),souffle(.26,800,2600,.3,.4)))
met('boing',E('S:spring_03',1.2,.9),E('S:spring_07',1.1,.9),E('S:spring_09',1,.9))
met('sbire',mix(E('M:wood_falling_04',1.2,.7),E('R:item_wood_02',1.2,.5)),mix(E('B:wood_falling_02',1.2,.8),E('S:wooden_02',1.2,.4)),mix(E('M:wood_hit_08',1.1,.8),(E('M:wood_falling_03',1.2,.5),.06)))
met('ko',R(mix(boum(.8,.9),E('H:hit02',.6,.7),(cuivre([(0,(50,53,57),.18),(.2,(45,49,52),.4)],1.2,g=.8),.05)),RG,.2))
# ---- explosions, éléments
fw=lambda a,h=1,g=1:E(f'F:{a}',h,g)
met('explose',*[R(mix(boum(.9,1.1,160,34+i*3),fw(a,.72,.8),(E(f'B:rock_falling_0{b}',.9,.35),.12)),RP,.16) for i,(a,b) in enumerate((('bang_06',1),('bang_10',3),('cannon_02',5)))])
met('feu',R(mix(E('R:spell_fire_03',.85,.9),fw('bang_02',.8,.35),chute(120,48,18,.5,7,.5)),RP,.1),R(mix(E('R:spell_fire_04',.9,.9),fw('bang_07',.8,.35),chute(120,48,18,.5,7,.5)),RP,.1))
met('canon',*[mix(fw(a,1.25,.8),chute(210,70,34,.25,15,.6)) for a in('cannon_03','cannon_04','cannon_05')])
met('tour',R(mix(fw('shot_01',.7,.6),cloche(62,.9,5,.45),chute(300,90,16,.4,9,.6)),RP,.18),R(mix(fw('shot_02',.7,.6),cloche(62,.9,5,.45),chute(320,90,16,.4,9,.6)),RP,.18))
met('eclabousse',mix(E('W:splash_01',.9,.9),(E('W:splash_12',1,.4),.1)),mix(E('W:splash_05',.95,.9),(E('W:splash_08',1,.4),.08)),mix(E('W:splash_07',.9,.9),(E('W:splash_03',1.1,.4),.1)))
met('plouf',R(mix(E('X:splash1_0',.75,.9),E('W:splash_04',.7,.6),chute(110,42,16,.6,7,.7)),RP,.12))
met('vague',R(mix(E('X:cannon_miss_0',.8,.9,a=.05),(E('W:splash_11',.7,.6),.15),souffle(1.3,250,1100,.45,.6)),RP,.12)); met('bulle',mix(E('W:bubble_01',.8,.9),(E('W:bubble_03',.7,.6),.12),chute(200,420,-2,.4,6,.25)))
met('vapeur',mix(E('X:steam_hisses',1,.8,d=1.3,fo=.7) if 'X:steam_hisses' in IDX else souffle(1.2,5000,1800,.08,.9,.8),(E('L:water_boiling',1.2,.4,d=1,a=.1,fo=.5),.1)))
met('pierre',*[mix(E(f'B:rock_breaking_0{a}',.85,.9),chute(120,48,22,.4,9,.7),(E(f'R:stones_0{b}',.9,.4),.1)) for a,b in((1,1),(2,2),(3,4))])
met('eboule',R(mix(boum(.8,1.3,120,32),E('X:cave_in_-_starninjas_0',.8,.9),(E('K:impactwood04',.8,.7),.1),(E('R:stones_03',.8,.6),.35),(E('B:falling_04',.8,.5),.5),(E('B:glass_falling_02',1,.25),.3)),RG,.16),R(mix(boum(.8,1.3,120,32),E('K:impactwood06',.75,.8,d=2.4,fo=.8),(E('B:rock_falling_01',.7,.7),.12),(E('B:rock_breaking_01',.7,.7),.02),(E('R:stones_03',.75,.5),.5)),RG,.16))
met('splotch',mix(E('W:slime_09',.8,.9),chute(300,110,14,.25,12,.4)),mix(E('W:slime_13',.8,.9),chute(260,100,14,.25,12,.4)),mix(E('R:creature_slime_02',.9,.9),chute(280,90,14,.25,12,.4)))
met('ecrase',R(mix(chute(150,30,9,.9,4.5,1,2.2),E('X:impactcrunch02',.7,.6),fw('cannon_01',.6,.5)),RP,.16)); met('gronde',R(mix(E('X:move_boulder_0',.7,.6),f(br(1.6),'low',130)*np.sin(np.pi*t_(1.6)/1.6)*1.4,chute(70,34,3,1.4,2,.5)),RG,.12))
met('blizzard',R(mix(E('X:freeze',1,.8,d=2,fo=.8),souffle(1.8,700,3600,.35,.6,.8),cloche(100,1,5,.12)),RG,.14))
met('eclair',R(mix(E('X:electricspell2',1.1,.6,d=.7,fo=.3),zap(.35,4200,200,.6),fw('shot_03',.8,.6),chute(160,50,24,.4,10,.5)),RP,.15),R(mix(E('X:continuousspark',.9,.7),zap(.3,3600,220,.6),fw('shot_02',.9,.6),chute(150,50,24,.4,10,.5)),RP,.15))
met('arc',mix(E('X:electricspell',1.25,.7,d=.7,fo=.3),zap(.3,3000,400,.5)),mix(E('X:electricspell2',1.4,.7,d=.6,fo=.3),zap(.3,3400,380,.5)))
met('tonnerre',R(mix(E('T:thunder_01',.9,1,d=3.4,fo=1.4),zap(.3,5000,150,.5),fw('bang_10',.7,.7),boum(.8,1.6,120,30)),RG,.2))
met('artifice',*[R(mix(souffle(.35,900,3400,.8,.25),(fw(a,1,.9),.3),(sum(np.concatenate([np.zeros(int(rng.random()*.6*SR)),sin(3000+rng.random()*4000,.3,24)*.14,np.zeros(SR)])[:SR] for _ in range(22)),.42)),RG,.14) for a in('fw_01','fw_03','fw_05')]); met('fusee',mix(E('F:fw_04',1.1,.8,d=1.5,fo=.5),souffle(.9,500,4200,.7,.5)))
# ---- sorts
met('lance',R(mix(Zw(7,.9,.7),E('X:ice',1.2,.6,d=.8,fo=.3),cloche(95,.6,8,.25)),RP,.15)); met('siffle',mix(souffle(1.0,3400,700,.85,.7,.12),(lambda t:np.sin(2*np.pi*np.cumsum(1900-1250*(t/1.0)**1.4)/SR)*np.minimum(1,t/.1)*np.clip((1-t)/.08,0,1)*.4)(t_(1.0))))
met('tornade',R(mix(souffle(1.8,260,1300,.4,.9,.9),souffle(1.6,900,2600,.5,.4,.3),E('T:air_01',.8,.6,d=1.8,a=.2,fo=.6)),RP,.1)); met('rafale',R(mix(E('T:air_02',.9,.8),souffle(.7,350,2400,.2,.9,.8),chute(120,50,18,.4,9,.5)),RP,.1)); met('envol',mix(souffle(.7,400,2800,.35,.9,.6),Zw(9,.7,.6)))
met('elastique',R(mix(E('S:spring_01',.9,.8),chute(130,320,5,.5,6,.4)),RP,.08),R(mix(E('S:spring_05',.85,.8),chute(120,360,6,.45,6,.4)),RP,.08))
met('bonbon',mix(E('R:item_gem_04',1.1,.5),cloche(84,.6,7,.4),(cloche(88,.6,7,.4),.07),(cloche(91,.8,6,.45),.14)))
met('loup',R(mix(E('C:howl',.62,.8),E('R:creature_monster_03',.75,.5)),RP,.2),R(mix(E('X:silent_beast_growl_2',.9,.9,d=1.2,fo=.4)),RP,.12)); met('shuriken',*[mix(E(f'R:blade_0{a}',1.4,.7),Zw(i,1.5,.7),sin(3900,.18,28)*.12) for a,i in((1,2),(2,11),(3,13))])
met('ombre',R(mix(E('X:fout-02',1,.7,d=.9,fo=.4),souffle(.6,1400,260,.25,.6,.7),chute(90,46,8,.6,6,.5)),RP,.15),R(mix(E('X:fout-01',1.1,.7,d=.9,fo=.4),souffle(.6,1600,240,.25,.6,.7),chute(90,46,8,.6,6,.5)),RP,.15))
met('orbe',R(mix(E('X:magical_1_0',.7,.6),chute(60,150,2,1.1,2.4,.6,2.2)*(1+.4*np.sin(2*np.pi*9*t_(1.1)))),RP,.15)); met('etoile',R(mix(E('X:magical_4',1,.6),*[(cloche(n,.7,6,.35),i*.06) for i,n in enumerate((93,89,86,81))],(chute(150,50,20,.5,8,.5),.2)),RP,.2))
met('halo',R(mix(E('X:healing',1,.6,d=1.7,fo=.7),*[(cloche(n,1.4,3,.3),i*.07) for i,n in enumerate((74,78,81,86))]),RG,.2)); met('rayon',R(mix(E('X:magical_7_0',.9,.6),sawtooth(2*np.pi*220*t_(.9))*np.exp(-t_(.9)*3.4)*.18,sawtooth(2*np.pi*331*t_(.9))*np.exp(-t_(.9)*3.4)*.14,souffle(.9,5000,1200,.08,.5,.6),chute(180,50,18,.6,6,.5)),RP,.18))
met('prisme',R(mix(E('B:glass_hit_01',.8,.4),*[(cloche(n,1.1,4,.3),i*.045) for i,n in enumerate((81,86,90,93,98))]),RG,.22)); met('patine',mix(E('M:metal_sheet_05',1.4,.3),souffle(.6,3000,6000,.3,.6,.5),E('R:blade_02',1.3,.4)))
met('requin',R(mix(E('X:splash2_0',.75,.9),E('C:monster_04',.6,.5),(E('C:eat_01',.7,.6),.3),chute(100,40,14,.6,7,.6)),RP,.12)); met('atterrit',mix(chute(140,45,20,.4,9,.9),E('R:stones_04',.8,.5),E('H:hit07',.7,.4))); met('griffe',R(mix(E('R:blade_01',.6,.6),E('R:creature_roar_02',.7,.6),(E('B:rock_breaking_02',.8,.6),.08),chute(130,42,18,.5,8,.7)),RP,.14))
bal=(lambda t:sum(np.sin(2*np.pi*np.cumsum(F0*k*(1+.02*np.sin(2*np.pi*4.6*t)))/SR)*a for F0 in [np.interp(t/2.6,(0,.2,.55,1),(120,235,170,82))] for k,a in((1,1),(2,.5),(3,.28),(4.02,.12)))*np.sin(np.pi*t/2.6)**.8*.5)(t_(2.6)); met('baleine',R(mix(bal,(E('X:splash1_0',.55,.6),.9),(E('X:cannon_miss_0',.6,.6),1.0)),RG,.35))
# ---- incantations et ultimes
IN=dict(feu=mix(E('R:spell_fire_06',1,.7,a=.1),cloche(62,.8,4,.2)),eau=mix(E('W:loop_bubbles_1',1.2,.6,d=.9,a=.1,fo=.4),cloche(74,.8,4,.3)),glace=mix(E('X:ice',1.4,.6,d=.8,fo=.4),cloche(98,.8,5,.25)),terre=mix(E('X:move_boulder_0',.9,.7),chute(60,90,3,.8,3,.5)),foudre=mix(E('X:continuousspark',.8,.6),zap(.5,900,2400,.3)),vent=mix(souffle(.9,350,1800,.6,.9,.6)),gomme=mix(E('S:spring_04',.8,.7),chute(140,300,4,.5,5,.4)),ombre=mix(E('X:fout-02',.8,.7,d=1,a=.1,fo=.4),chute(55,75,3,.8,3,.5)),lumiere=mix(E('X:magical_2',1,.6),cloche(81,.9,4,.3),(cloche(88,.9,4,.25),.08)),gravite=mix(E('X:magical_3',.6,.6),chute(50,120,2,.9,2.4,.6,2.2)))
AC=dict(feu=(50,57,62,65),eau=(48,55,60,64),glace=(52,59,64,67),terre=(43,50,55,58),foudre=(50,56,62,68),vent=(53,60,65,69),gomme=(48,58,62,64),ombre=(46,49,53,58),lumiere=(50,57,62,66),gravite=(44,50,56,61))
for k,x in IN.items(): met('incante_'+k,R(x,RP,.14)); met('ult_'+k,R(mix(cuivre([(0,AC[k],.16),(.19,AC[k],.75)],1.5,g=1.5),(x*.7,.1),boum(.8,1.2,130,34),(fw('cannon_02',.6,.5),0)),RG,.22))
met('domaine',R(mix(E('X:portal',1,.5) if 'X:portal' in IDX else souffle(1.4,300,3000,.5,.4),cuivre([(0,(38,45,50,56),1.1)],2,g=1.4),boum(.9,1.6,110,28),E('S:gong_01',.5,.6)),RG,.28))
# ---- bêtes, lune, partie
met('tarasque',R(mix(E('X:t-rex_calls',.8,.9,d=2.2,fo=.7),E('C:roar_02',.45,.7),E('X:steamwhistle_0',.6,.2,d=1.4,a=.2,fo=.5),chute(90,38,3,1.6,2,.5)),RG,.22))
met('lune',R(mix(cuivre([(0,(26,38,39,44),1.8)],3,g=1.6),E('S:gong_02',.4,.7),(E('C:monster_07',.4,.6),.3),boum(.8,2,80,26)),RG,.35)); met('croque',R(mix(E('K:impactwood21',.6,.9,d=3,fo=1),E('X:cave_in_-_starninjas_0',.6,.9),(E('C:eat_01',.35,.8),0),(E('C:eat_04',.35,.7),.45),boum(1.1,2,140,26),(E('R:stones_03',.6,.6),.7),(E('B:glass_breaking_06',.8,.3),.1)),RG,.22))
met('combo',R(mix(cuivre([(0,(62,69,74),.07),(.1,(65,72,77),.07),(.2,(69,74,81),.4)],1.1,g=1.3),E('S:bell_03',1.2,.35),fw('bang_01',.9,.3)),RG,.2)); met('fanfare',R(cuivre([(0,(62,66,69),.12),(.17,(62,66,69),.08),(.28,(62,66,69),.08),(.4,(66,69,74),.2),(.66,(69,74,78),.9)],2.2,g=1.3),RG,.28))
met('niveau',R(mix(*[(cloche(n,.9,5,.45),i*.065) for i,n in enumerate((74,78,81,86))],cuivre([(.2,(62,69,74),.25)],.9,g=.7)),RP,.2)); met('revient',R(mix(souffle(.8,400,4000,.7,.5,.5),*[(cloche(n,1,4,.35),.4+i*.07) for i,n in enumerate((69,74,78,81))]),RG,.22))
met('folie',R(mix(cuivre([(0,(50,56,62),.14),(.16,(53,59,65),.14),(.32,(56,62,68,74),.6)],1.5,g=1.2),E('X:goblin',1,.3) if 'X:goblin' in IDX else cloche(80,1,4,.2)),RG,.2)); met('gong',R(mix(E('S:gong_01',.6,1),E('S:gong_02',.45,.7),boum(.5,1.4,90,34)),RG,.3)); met('caprice',R(mix(E('S:gong_02',.7,.7),*[(cloche(n,1.4,3,.3),i*.12) for i,n in enumerate((86,80,85,79))],souffle(1.4,600,2600,.5,.3)),RG,.3))
for i,ns in enumerate(((50,57,62,65),(46,53,58,62),(45,51,57,60,66))): met(f'acte{i}',R(mix(E('S:gong_01',.55-.08*i,.8),cuivre([(0,ns,.12),(.2,ns,.12),(.4,ns,1.2)],2.4,g=1.5),(boum(.8,1.5,120,32),.4),(E('T:thunder_01',.8,.4*i,d=2.5,fo=1) if i else cloche(74,1,3,.2),.4)),RG,.28))
met('rideau',R(mix(E('Z:swish-7',.4,.6),souffle(1.3,300,900,.4,.8,.7),*[(E('M:wood_hit_05',.8,.6),1.0+i*.0) for i in range(1)]),RP,.1)); met('choix',mix(E('R:item_misc_02',1,.6),cloche(81,.4,14,.4))); met('refus',mix(E('M:wood_hit_02',.7,.7),chute(170,120,6,.2,12,.5))); met('offre',R(mix(E('R:book_02',1.1,.6),*[(cloche(n,1,5,.4),.1+i*.08) for i,n in enumerate((81,85,88))]),RP,.2))
met('clic',mix(E('S:switch_01',1.3,.8),sin(1700,.05,80)*.4)); met('pas',*[E(f'T:footstep_0{a}',1.1,.8) for a in(1,2)],*[E(f'T:footstep_wood_0{a}',1,.6) for a in(1,2)]); met('coeur',R(mix(chute(90,44,18,.3,12,1),(chute(80,42,18,.3,12,.7),.2)),RP,.1))
# ---- fer, son, économie et duels
met('att_fer',*[mix(E(f'M:metal_hit_0{a}',b,.75,d=.35,fo=.15),Zw(i,.8,.5),chute(210,80,30,.2,18,.5)) for a,b,i in((1,.9,2),(3,.85,5),(5,.95,9))])
nt=lambda n,d=.5,v=8: mix(cloche(n,d,v,.6),sin(hz(n),d,v)*.3)
met('att_son',*[mix(nt(n,.5),(nt(n+4,.4),.05),Zw(i,1.5,.2)) for n,i in((74,2),(77,4),(81,6))])
IN2=dict(fer=mix(E('R:chain_02',.9,.7,d=.7,fo=.3),E('M:metal_sheet_02',.7,.4,d=.8,fo=.4),chute(70,110,3,.7,4,.4)),son=mix(*[(nt(n,.6,7),i*.055) for i,n in enumerate((69,74,78,81))],souffle(.5,900,3200,.5,.2))); AC2=dict(fer=(43,50,55,59),son=(50,57,62,66,69))
for k,x in IN2.items(): met('incante_'+k,R(x,RP,.14)); met('ult_'+k,R(mix(cuivre([(0,AC2[k],.16),(.19,AC2[k],.75)],1.5,g=1.5),(x*.7,.1),boum(.8,1.2,130,34),(E('M:metal_slam_01',.6,.7),0) if k=='fer' else (E('S:bell_01',.8,.5),.05)),RG,.22))
met('piece',*[mix(E(f'R:item_coins_0{a}',1.25,.6,d=.3,fo=.12),cloche(n,.3,16,.25)) for a,n in((1,93),(2,96),(3,98))]); met('tresor',R(mix(E('R:item_coins_04',1,.8),*[(cloche(n,.6,7,.35),i*.05) for i,n in enumerate((86,90,93))]),RP,.15)); met('caisse',R(mix(E('S:bell_03',1.35,.5),(E('R:item_coins_02',1,.7),.06),E('M:lock_open_01',1.2,.5)),RP,.12))
met('loge',mix(E('Z:swish-7',.7,.5),(E('R:item_coins_03',.9,.4),.05),(E('S:door_open',1.1,.4,d=.5,fo=.2),0))); met('trappe',R(mix(E('M:door_open_01',.8,.6),(E('R:chain_01',.9,.5),.1),chute(80,150,2,1,2.4,.4),*[(cloche(m,.6,6,.2),.2+i*.18) for i,m in enumerate((69,74,78,81))]),RP,.15))
met('parfait',R(mix(souffle(.3,900,5200,.25,.5),*[(cloche(m,.9,5,.4),i*.03) for i,m in enumerate((81,88,93))],E('R:blade_02',1.5,.35)),RP,.22)); met('choc',*[R(mix(E(f'M:metal_hit_0{a}',.8,.5),fw('bang_07',1.1,.6),zap(.18,3000,300,.35),boum(.6,.8,170,46)),RP,.18) for a in(2,4)])
met('forge',R(mix(E('M:metal_slam_01',.8,.8),E('M:metal_hit_04',.7,.6),cloche(57,1.1,4,.3),chute(150,48,20,.5,8,.7)),RP,.2),R(mix(E('T:metal_hit_01',.75,.8),E('M:metal_hit_05',.7,.5),cloche(55,1.1,4,.3),chute(150,48,20,.5,8,.7)),RP,.2))
met('aimant',R(mix(chute(50,190,1.6,.9,2,.6,2.4)*(1+.5*np.sin(2*np.pi*24*t_(.9))),E('R:chain_03',.8,.5,d=.9,fo=.3),(E('M:metal_hit_02',.8,.7),.18)),RP,.15)); met('cymbale',R(mix(E('S:metal_08',1,.4),f(br(1.8),'high',4200)*np.exp(-t_(1.8)*3.2)*.55,f(br(1.8),'band',[1800,5200])*np.exp(-t_(1.8)*5)*.4,E('S:gong_02',1.3,.35,d=1.6,fo=.6),chute(180,60,22,.4,9,.6)),RG,.2))
for i,m in enumerate((74,78,81,86,83,90,93,98)): met(f'note{i}',R(mix(nt(m,.7,5.5),(cuivre([(0,(m-24,m-12),.1)],.4,g=.5),0)),RP,.2))
met('crescendo',R(mix(cuivre([(i*.13,(57+j,61+j,64+j),.1) for i,j in enumerate((0,2,5,9))]+[(.52,(69,73,76,81),.5)],1.5,g=1.3),*[(E('H:hit07',1.2,.25+.1*i,d=.12),i*.13) for i in range(5)]),RG,.18)); met('temps',R(mix(boum(.8,.7,150,44),cuivre([(0,(50,57,62,66),.16)],.7,g=1.2),E('S:bell_02',1.2,.25),f(br(.5),'high',5000)*np.exp(-t_(.5)*12)*.3),RP,.18))
# ---- les maisons
met('porte',R(mix(E('S:door_open',1,.7,d=.7,fo=.3),(E('S:bell_03',1.5,.22),.12)),RP,.12),R(mix(E('M:door_open_01',1.1,.6,d=.7,fo=.3),(E('S:bell_03',1.7,.2),.14)),RP,.12))
met('fouille',mix(E('R:book_02',.8,.6),(E('R:item_wood_02',1,.6),.16),(E('R:item_misc_02',.8,.5),.42),(E('M:wood_hit_05',1.3,.3),.6)),mix(E('R:item_wood_02',.9,.6),(E('R:book_02',.9,.5),.2),(E('M:lock_open_01',1.2,.35),.5)))
met('cran',mix(E('M:lock_open_01',1.5,.7,d=.2,fo=.1),E('S:switch_01',.8,.6)),mix(E('S:switch_01',.7,.8),E('M:metal_hit_03',1.6,.25,d=.2,fo=.12)))
met('coffre',R(mix(E('M:metal_slam_01',.75,.7),E('M:lock_open_01',.8,.7),(E('M:door_open_01',.6,.7),.12),(E('R:item_coins_04',.9,1),.3),(E('R:item_coins_02',1,.8),.55),*[(cloche(n,.8,5,.35),.34+i*.06) for i,n in enumerate((81,86,90,93,98))]),RP,.2))
met('tiroir',mix(E('M:wood_hit_05',1.1,.5),(E('R:item_coins_01',1.1,.7),.08),(E('R:item_wood_02',1,.4),.02)),mix(E('M:wood_hit_08',1.1,.5),(E('R:item_coins_03',1.1,.7),.08)))
met('piece_c',mix(E('R:chain_01',1.3,.6,d=.4,fo=.2),(E('M:metal_hit_01',1.5,.3,d=.3,fo=.2),.06),*[(cloche(n,.6,7,.35),.1+i*.07) for i,n in enumerate((78,83,90))]))
met('potion',R(mix(E('W:bubble_01',1.1,.7),(E('W:bubble_03',.9,.6),.14),(E('S:plop_02',1.2,.5),.02),(E('X:healing',1.2,.5,d=1.2,fo=.6),.16),*[(cloche(n,.9,5,.3),.2+i*.07) for i,n in enumerate((74,81,86))]),RP,.16))
met('alarme',R(mix(*[(mix(E('S:bell_02',1.15,.5,d=.16,fo=.05),cloche(88,.14,18,.7),sin(hz(100),.13,14)*.25),i*.095) for i in range(24)]),RG,.16))
met('tunnel',R(mix(E('M:door_open_01',.7,.7),chute(260,50,5,.7,4,.6),souffle(.7,1400,240,.3,.6,.7),(E('R:stones_02',.8,.5),.35),(E('S:plop_01',.7,.5),.55)),RP,.18))
# ---- niveaux : même force ressentie, puis gain par sorte
def force(x):
    y=f(f(x.mean(0),'high',90),'high',90); w=int(.18*SR); p=np.convolve(y**2,np.ones(w)/w,'same') if len(y)>w else np.array([(y**2).mean()]); return np.sqrt(p.max())
G=dict(piece_c=.15,porte=.1,fouille=.11,cran=.1,coffre=.27,tiroir=.14,potion=.17,alarme=.24,tunnel=.2,piece=.07,tresor=.13,caisse=.17,loge=.12,trappe=.16,parfait=.2,choc=.27,forge=.24,aimant=.24,cymbale=.28,note=.13,crescendo=.22,temps=.24,att_=.11,touche=.12,recu=.2,pas=.05,clic=.1,choix=.13,refus=.13,sbire=.1,lame=.09,esquive=.13,pop=.12,pouf=.13,boing=.14,canon=.16,tour=.2,bouclier=.14,incante_=.15,casse=.18,gravat=.12,verre=.16,gele=.17,shuriken=.12,ult_=.3,croque=.34,eboule=.3,tonnerre=.32,explose=.27,plouf=.26,ecrase=.27,baleine=.28,lune=.3,tarasque=.3,domaine=.28,combo=.24,acte=.28,ko=.26,fanfare=.22,niveau=.18,folie=.2,gong=.24)
M={}; pist=[]; pos=.5; marque=np.zeros((2,int(pos*SR))); marque[:,int(.1*SR):int(.1*SR)+60]=np.array([.9,-.9]*30); pist.append(marque)
for n,V in S.items():
    M[n]=[]
    for x in V:
        x=x[:,:int(4.2*SR)]; k=min(x.shape[1],int(.05*SR)); x=x.copy(); x[:,-k:]*=np.linspace(1,0,k); m=np.abs(x).max(0); q=np.where(m>.004*m.max())[0]; x=x[:,:q[-1]+1]; c=next((v for a,v in G.items() if n.startswith(a)),.2); x=x*c/force(x); x=np.tanh(x*1.05)/1.05; pk=np.abs(x).max(); x*=min(1,.95/pk)
        d=x.shape[1]/SR; M[n].append([round(pos,4),round(d,3),1]); g=int(.07*SR); pist+=[x,np.zeros((2,g))]; pos+=d+g/SR
    if len(M[n])==1: M[n]=M[n][0]
Y=np.hstack(pist); (Y.T.clip(-1,1)*32767).astype('<i2').tofile('/tmp/s.raw'); subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','2','-i','/tmp/s.raw','-ac','1','-b:a','80k',OUT+'sons.mp3'],check=True)
json.dump({'_':.1,**M},open(OUT+'sons.json','w'),separators=(',',':')); print(len(S),'sons',sum(len(v) for v in S.values()),'versions',round(Y.shape[1]/SR,1),'s',os.path.getsize(OUT+'sons.mp3')//1024,'Ko')
import pickle; pickle.dump({n:[a.astype('f4') for a in V] for n,V in S.items()},open('/tmp/sons.pkl','wb'))
import re
us=sorted({IDX[k].split('/z-')[1].split('/')[1] for k in _c}); L=[]
for d in us:
    for q in glob.glob(SRC+'r-*.md'):
        m=re.search(r'<b><a href="'+re.escape(d)+r'">([^<]+)</a></b><br><sub>by (.*?) · <a href="([^"]+)"',open(q).read())
        if m: L.append(f'- {m[1]}, par {m[2]} : {m[3]}'); break
    else: L.append(f'- {d}')
json.dump(L,open('/tmp/credits.json','w'),ensure_ascii=False); print('\n'.join(L))
