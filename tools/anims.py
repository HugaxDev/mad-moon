"""Animations CC0 de Quaternius (Universal Animation Library 1 et 2) -> web/assets/anims.bin + squelette de repos pour tools/rig.py"""
import json,struct,numpy as np,sys
R='/home/claude/madmoon/src/anim/tv/quaternius/'; F=[R+'universal-animation-library/Unreal-Godot/UAL1.glb',R+'universal-animation-library-2/Unreal-Godot/UAL2.glb']
OS=['pelvis','spine_01','spine_02','spine_03','neck_01','Head','clavicle_l','upperarm_l','lowerarm_l','hand_l','clavicle_r','upperarm_r','lowerarm_r','hand_r','thigh_l','calf_l','foot_l','ball_l','thigh_r','calf_r','foot_r','ball_r']
CLIPS={0:['Climb_Up_Loop','Pistol_Aim_Neutral','Pistol_Shoot','Pistol_Idle_Loop','Fixing_Kneeling','Sword_Idle','Push_Loop','Idle_Loop','Jog_Fwd_Loop','Sprint_Loop','Jog_Bwd_Loop','Jog_Left_Loop','Jog_Right_Loop','Walk_Loop','Walk_Formal_Loop','Spell_Simple_Enter','Spell_Simple_Idle_Loop','Spell_Simple_Shoot','Spell_Simple_Exit','Spell_Double_Enter','Spell_Double_Idle_Loop','Spell_Double_Shoot_Loop','Spell_Double_Exit','Roll','Hit_Chest','Hit_Head','Hit_Stomach','Death01','Death02','Dance_Loop','Celebration','BackFlip','Crying','Swim_Idle_Loop','Punch_Cross','Punch_Jab','Kick','Crouch_Idle_Loop','Drink','Jump_Start','Jump_Loop','Jump_Land','Idle_LookAround_Loop','Idle_Tired_Loop','Interact','Dodge_Left','Dodge_Right','Idle_Talking_Loop'],
 1:['Bow_Aim_Neutral','Idle_Shield_Loop','Sword_Block','Mining_Loop','Shield_OneShot','Sword_Heavy_B','Sword_Heavy_C','Sword_Aerial_B','Walk_Carry_Loop','Melee_Combo','Sword_Aerial_Idle_Loop','OverhandThrow','Sword_Light_A','Sword_Light_B','Sword_Light_C','Sword_Regular_A','Sword_Regular_B','Sword_Regular_C','Sword_GroundPound','Sword_UpperCut','Sword_Dash','Melee_Uppercut','Melee_Hook','Shield_Dash','Slide_Start','Slide_Loop','Slide_Exit','NinjaJump_Start','NinjaJump_Idle_Loop','NinjaJump_Land','LiftAir','LiftAir_Idle_Loop','LiftAir_Fall_Impact','Hit_Knockback','Idle_FoldArms_Loop','Surprise','MonsterTransformation','Idle_No_Loop','Yes','Zombie_Run_Fwd_Loop','Zombie_Walk_Fwd_Loop','Zombie_Idle_Loop','Zombie_Scratch','Bow_Shoot','Chest_Open','LayToIdle','KipUp','Sword_Heavy_A','Sword_Aerial_A','Farm_ScatteringSeeds','Idle_Lantern_Loop','Bow_Notch','DoubleJump','Fish_Cast']}
def charge(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bi=b[20+n+8:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); c={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; t={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]; return np.frombuffer(bi,t,a['count']*c,o).reshape(-1,c)
    return j,acc
def slerp(a,b,t):
    d=(a*b).sum(-1,keepdims=True); b=np.where(d<0,-b,b); q=a+(b-a)*t; return q/np.linalg.norm(q,axis=-1,keepdims=True)
meta={'os':OS,'fps':20,'clips':{}}; data=[]; off=0; repos={}
for k,p in enumerate(F):
    j,acc=charge(p); N=[n.get('name') for n in j['nodes']]; ix={n:i for i,n in enumerate(N)}
    par={}
    for i,n in enumerate(j['nodes']):
        for c in n.get('children',[]): par[c]=i
    if k==0:
        print('parents',{b:N[par[ix[b]]] for b in OS}); 
        for b in OS+['root']: n=j['nodes'][ix[b]]; repos[b]={'t':n.get('translation',[0,0,0]),'r':n.get('rotation',[0,0,0,1]),'p':N[par[ix[b]]] if ix[b] in par else None}
    noms={a['name']:a for a in j['animations']}
    for c in CLIPS[k]:
        if c not in noms: print('absent',c); continue
        a=noms[c]; tr={}
        for ch in a['channels']:
            n=N[ch['target']['node']]; s=a['samplers'][ch['sampler']]; tr[(n,ch['target']['path'])]=(acc(s['input'])[:,0],acc(s['output']),s.get('interpolation','LINEAR'))
        T=max(t[0][-1] for t in tr.values()); nf=max(2,int(round(T*20))+1); ts=np.linspace(0,T,nf); Q=np.zeros((nf,len(OS),4)); X=np.zeros((nf,3))
        for bi_,b in enumerate(OS):
            t=tr.get((b,'rotation')); 
            if t is None: Q[:,bi_]=j['nodes'][ix[b]].get('rotation',[0,0,0,1]); continue
            i=np.clip(np.searchsorted(t[0],ts,'right')-1,0,len(t[0])-1); i2=np.minimum(i+1,len(t[0])-1); d=np.maximum(t[0][i2]-t[0][i],1e-6); u=np.clip((ts-t[0][i])/d,0,1)[:,None]; Q[:,bi_]=slerp(t[1][i],t[1][i2],u)
        t=tr.get(('pelvis','translation')); 
        for a_ in range(3): X[:,a_]=np.interp(ts,t[0],t[1][:,a_]) if t else j['nodes'][ix['pelvis']]['translation'][a_]
        # root (certains clips le bougent) : on l'ignore
        meta['clips'][c]={'n':nf,'o':off,'d':round(float(T),4)}; q=np.clip(np.round(Q*32767),-32767,32767).astype('<i2').reshape(nf,-1); x=np.clip(np.round(X*8000),-32767,32767).astype('<i2'); f=np.concatenate([x,q],1); data.append(f); off+=nf
D=np.concatenate(data); print(D.shape,D.nbytes//1024,'Ko'); m=json.dumps(meta,separators=(',',':')).encode(); m+=b' '*((4-len(m)%4)%4)
open('/home/claude/madmoon/web/assets/anims.bin','wb').write(struct.pack('<I',len(m))+m+D.tobytes())
# T de référence (positions et rotations du squelette de repos)
json.dump({'os':OS,'repos':repos},open('/home/claude/madmoon/src/anim/repos.json','w'))
print({b:np.round(repos[b]['t'],3).tolist() for b in OS})
