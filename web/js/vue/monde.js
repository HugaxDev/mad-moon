// Le quartier : sol gravé, maisons en pièces détachables, décor autour, ciel, objets.
import * as THREE from '../../vendor/three.module.min.js';
import { encre, U, LUMIERE } from './encre.js';
import { G } from './rendu.js';
import { MAISONS, BUTINS, dedans, OBJETS, COEUR, BASSIN, L, H, RUE, MURS } from '../regles/carte.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(4217);
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = V(), _s = V(1, 1, 1), _q2 = new THREE.Quaternion(), HAUT = V(0, 1, 0);

// ---------- Champ des éléments : deux textures où l'eau, la glace, le feu… s'étalent et se rétractent
export const CW = 264, CH = 128, CK = 2; // 2 points par mètre
export class Champ {
  constructor() {
    const mk = () => { const t = new THREE.DataTexture(new Uint8Array(CW * CH * 4), CW, CH); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
    this.a = mk(); this.b = mk(); this.v = new Float32Array(CW * CH * 8); this.c = new Float32Array(CW * CH * 8); this.zones = new Map(); this.usure = mk(); // usure : R brûlé, G gravats, B craquelé, A givre
  }
  // a : eau, glace, gomme/caramel, boue — b : feu, électricité, blizzard, vapeur
  maj(dt, t) {
    const c = this.c, v = this.v, lo = this.lo ||= new Int16Array(CH).fill(CW), hi = this.hi ||= new Int16Array(CH).fill(-1), LG = CW * 8; let chg = false; for (let j = 0; j < CH; j++) if (hi[j] >= 0) c.fill(0, j * LG + lo[j] * 8, j * LG + (hi[j] + 1) * 8);
    for (const z of this.zones.values()) {
      const k = { eau: 0, glace: 1, gomme: 2, caramel: 2, boue: 3, feu: 4, blizzard: 6, vapeur: 7 }[z.el]; if (k === undefined) continue; z.vie = Math.min(1, (z.vie || 0) + dt * 3.5); const R = z.r * z.vie + .25, i0 = Math.max(0, (z.x - R + L) * CK | 0), i1 = Math.min(CW - 1, (z.x + R + L) * CK | 0), j0 = Math.max(0, (z.z - R + 32) * CK | 0), j1 = Math.min(CH - 1, (z.z + R + 32) * CK | 0);
      for (let j = j0; j <= j1; j++) { if (i0 < lo[j]) lo[j] = i0; if (i1 > hi[j]) hi[j] = i1; } for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const dx = i / CK - L - z.x, dz = j / CK - 32 - z.z, d = Math.sqrt(dx * dx + dz * dz); if (d > R) continue; const q = Math.min(1, (R - d) / 1.1), n = (j * CW + i) * 8; if (q > c[n + k]) c[n + k] = q; if (z.el === 'caramel') c[n + 4] = Math.max(c[n + 4], q * .8); if (z.elec > t) c[n + 5] = Math.max(c[n + 5], q); if (z.el === 'blizzard') c[n + 1] = Math.max(c[n + 1], q * .7); }
    }
    const a = this.a.image.data, b = this.b.image.data, up = Math.min(1, dt * 7), dn = Math.min(1, dt * 2.2);
    for (let j = 0; j < CH; j++) { if (hi[j] < 0) continue; let a0 = CW, a1 = -1; for (let q = lo[j], i = j * CW + q, n = j * CW + hi[j]; i <= n; i++, q++) { const m = i * 8, p = i * 4; for (let k = 0; k < 8; k++) { const x = v[m + k], y = c[m + k]; if (x || y) { if (q < a0) a0 = q; if (q > a1) a1 = q; } if (x !== y) { chg = true; let w = x + (y - x) * (y > x ? up : dn); if (Math.abs(w - y) < .004) w = y; v[m + k] = w; (k < 4 ? a : b)[p + (k & 3)] = w * 255; } } } lo[j] = a0; hi[j] = a1; }
    if (chg) this.a.needsUpdate = this.b.needsUpdate = true;
  }
  marque(x, z, r, k, f) { const d = this.usure.image.data, R = r + .5, i0 = Math.max(0, (x - R + L) * CK | 0), i1 = Math.min(CW - 1, (x + R + L) * CK | 0), j0 = Math.max(0, (z - R + 32) * CK | 0), j1 = Math.min(CH - 1, (z + R + 32) * CK | 0); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const q = Math.hypot(i / CK - L - x, j / CK - 32 - z); if (q > R) continue; const n = (j * CW + i) * 4 + k; d[n] = Math.min(255, Math.max(d[n], (1 - Math.max(0, q - r * .45) / (R - r * .45)) * f * 255)); } this.usure.needsUpdate = true; }
}

const SOLV = `#include <common>
#include <shadowmap_pars_vertex>
varying vec3 vP; void main(){ vec3 transformed=position; vec3 objectNormal=normal; vec3 transformedNormal=normalMatrix*objectNormal; vec4 mvPosition=modelViewMatrix*vec4(transformed,1.); vec4 worldPosition=modelMatrix*vec4(transformed,1.); vP=worldPosition.xyz; gl_Position=projectionMatrix*mvPosition;
#include <shadowmap_vertex>
}`;
const SOLF = `#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
varying vec3 vP; uniform sampler2D tEv,tPa,tDa,tA,tB,tU; uniform float uActe,uMaree;
${LUMIERE}
float seg(vec2 p,vec2 a,vec2 b){ vec2 ab=b-a; return length(p-a-ab*clamp(dot(p-a,ab)/dot(ab,ab),0.,1.)); }
void main(){
  vec2 p=vP.xz; float ax=abs(p.x), az=abs(p.y); float w=texture2D(tBruit,p*.05).a-.5; vec2 cu=(p+vec2(${L}.,32.))/vec2(${(CW / CK).toFixed(1)},${(CH / CK).toFixed(1)});
  // rues : deux grandes, une allée centrale, trois traverses, la place, les cours
  vec2 q=vec2(ax,az); float rue=min(min(seg(q,vec2(0.,${RUE}.),vec2(38.,${RUE}.)),seg(q,vec2(38.,${RUE}.),vec2(46.,13.))),seg(q,vec2(46.,13.),vec2(52.,3.)))-4.6; float cour=length(vec2(ax-53.,p.y))-10.5; float place=length(p)-11.2; float allee=az-3.6, trav=abs(ax-27.)-2.6; if(ax>46.) allee=9.; if(az>18.) trav=9.;
  float d1=min(rue,cour), d2=min(allee,trav); vec3 ev=texture2D(tEv,p/11.).rgb, pa=texture2D(tPa,p/4.3+.13).rgb, da=texture2D(tDa,p/9.).rgb;
  float mEv=smoothstep(.12,-.12,d1+w*.1), mPl=smoothstep(.12,-.12,place), mPa=smoothstep(.1,-.1,d2);
  vec3 t=da; vec3 c1=vec3(.62,.56,.56), c2=vec3(.74,.69,.65); // trottoir en dalles
  t=mix(t,pa,mPa); c1=mix(c1,vec3(.44,.42,.5),mPa); c2=mix(c2,vec3(.56,.53,.58),mPa);
  t=mix(t,ev,max(mEv,mPl)); vec3 ce1=vec3(.45,.37,.41), ce2=vec3(.72,.6,.53); c1=mix(c1,ce1,max(mEv,mPl)); c2=mix(c2,ce2,max(mEv,mPl));
  if(ax>66.||az>31.){ c1*=.8; c2*=.8; }
  float eqm=smoothstep(8.,46.,ax); vec3 eq=p.x<0.?vec3(1.12,.9,.84):vec3(.86,.96,1.16); c1*=mix(vec3(1.),eq,eqm); c2*=mix(vec3(1.),eq,eqm);
  float bd=min(abs(min(d1,place)),mix(9.,abs(d2),step(.0,min(d1,place)-.2))); float bordure=smoothstep(.2,.14,abs(bd-.12)); // bordure de trottoir
  vec3 alb=mix(c1,c2,t.r)*(.86+.2*t.b); alb=mix(alb,vec3(.82,.77,.7),bordure*.8);
  float joint=t.g*(1.-bordure); 
  // sols des maisons : damier de marbre, plancher, carreaux de faïence, parquet de scène
  if(ax>14.5&&ax<39.&&az>5.&&az<15.){ vec2 pp=p.x<0.?-p:p; int ty=pp.x<27.?(pp.y<0.?0:1):(pp.y<0.?2:3); vec2 l=pp-vec2(ty<2?20.:34.,pp.y<0.?-10.:10.); vec2 hb=vec2(ty<2?5.:4.5,4.5); if(abs(l.x)<hb.x&&abs(l.y)<hb.y){ float d=length(vP-uCam), li=smoothstep(26.,8.,d); vec3 c0; float jt=0.; float gr0=texture2D(tBruit,l*.31).a;
    if(ty==0){ vec2 g=l+.5; vec2 f=abs(fract(g)-.5); jt=smoothstep(.46,.485,max(f.x,f.y)); c0=mix(vec3(.2,.18,.24),vec3(.86,.82,.74),mod(floor(g.x)+floor(g.y),2.)); c0*=.9+.2*gr0; float ta=abs(l.x)-1.15; if(ta<0.){ c0=vec3(.58,.09,.13)*(.88+.25*gr0); c0=mix(c0,vec3(.9,.66,.26),smoothstep(-.2,-.17,ta)*smoothstep(-.06,-.09,ta)); jt=0.; } }
    else if(ty==1){ float r=floor(l.x/.42); float y=l.y+fract(r*.37)*2.6; vec2 f=vec2(abs(fract(l.x/.42)-.5),abs(fract(y/2.6)-.5)); jt=max(smoothstep(.45,.48,f.x),smoothstep(.49,.496,f.y)); float to=fract(sin(r*7.1+floor(y/2.6)*3.7)*43.7); c0=mix(vec3(.52,.36,.21),vec3(.70,.51,.31),to)*(.85+.3*gr0); }
    else if(ty==2){ vec2 g=l/.62; vec2 f=abs(fract(g)-.5); jt=smoothstep(.455,.48,max(f.x,f.y)); vec2 e=abs(fract(g+.5)-.5); float pt=step(e.x+e.y,.2); c0=mix(vec3(.88,.91,.85),vec3(.2,.52,.42),pt)*(.92+.14*gr0); }
    else { vec2 g=vec2(l.x+l.y,l.x-l.y)*.7; float b=step(.5,fract(g.x*.5)); vec2 f=abs(fract(vec2(b>.5?g.x:g.y,b>.5?g.y:g.x)*vec2(3.,.5))-.5); jt=smoothstep(.44,.48,f.x); c0=mix(vec3(.34,.18,.15),vec3(.46,.25,.18),b)*(.85+.3*gr0); float ta=length(l-vec2(-.6,0.))-2.3; if(ta<0.){ c0=mix(vec3(.42,.05,.12),vec3(.86,.6,.24),smoothstep(-.32,-.28,ta)*smoothstep(-.12,-.16,ta)+smoothstep(.05,.0,abs(length(l-vec2(-.6,0.))-1.1-.18*cos(atan(l.y,l.x+.6)*8.)))); jt=0.; } }
    float seuil=smoothstep(hb.y-.02,hb.y-.1,abs(l.y)); alb=mix(alb,c0,seuil); joint=mix(joint,jt,seuil); } }
  // médaillon de la place : rosace en laiton
  float rp=length(p), an=atan(p.y,p.x); if(rp<11.){ float ros=smoothstep(.1,.05,abs(rp-10.2))+smoothstep(.08,.04,abs(rp-7.6)); ros+=smoothstep(.05,.02,abs(rp-(8.9+.75*cos(an*12.))))*step(7.6,rp); alb=mix(alb,vec3(.86,.62,.28),clamp(ros,0.,1.)*.85); joint*=1.-clamp(ros,0.,1.); }
  float rc=length(vec2(ax-51.,p.y)); if(rc<9.){ float ros=smoothstep(.12,.06,abs(rc-8.2))+smoothstep(.07,.03,abs(rc-5.2))+smoothstep(.07,.03,abs(rc-(6.7+.9*cos(atan(p.y,ax-51.)*8.)))); vec3 ce=p.x<0.?vec3(.85,.25,.15):vec3(.2,.45,.9); alb=mix(alb,ce,clamp(ros,0.,1.)*.8); }
  vec4 us=texture2D(tU,cu); float gn=texture2D(tBruit,p*.23).a; float br=smoothstep(gn*.8,gn*.8+.35,us.r); alb=mix(alb,vec3(.13,.1,.13),br*.85); float gv=smoothstep(gn*.9,gn*.9+.25,us.g); vec3 gc=mix(vec3(.5,.43,.38),vec3(.72,.64,.54),step(.5,texture2D(tBruit,p*.9).g)); alb=mix(alb,gc,gv*.8); joint=max(joint*(1.-gv*.6),smoothstep(.75,.9,us.b)*step(.55,texture2D(tBruit,p*.31).a));
  float loin=length(vP-uCam); joint*=smoothstep(60.,14.,loin); alb*=1.-joint*.62;
  vec3 N=vec3(0.,1.,0.); float om=getShadowMask();
  vec2 cw=cu+vec2(texture2D(tBruit,p*.11+uT*.004).a-.5,texture2D(tBruit,p.yx*.11).a-.5)*.012; vec4 A=texture2D(tA,cw), B=texture2D(tB,cw); float id=.02;
  float eau=smoothstep(.3,.36,A.r), gl=smoothstep(.34,.4,A.g), go=smoothstep(.34,.4,A.b), bo=smoothstep(.3,.5,A.a);
  vec3 lum=vec3(0.);
  if(bo>0.){ float m=texture2D(tBruit,p*.35+uT*.01).a; alb=mix(alb,mix(vec3(.26,.17,.12),vec3(.4,.28,.18),step(.5,m)),bo); id=mix(id,.06,step(.5,bo)); }
  vec3 c;
  if(eau>0.){ vec2 fl=p*.16; float r1=texture2D(tBruit,fl+vec2(uT*.02,uT*.013)).a, r2=texture2D(tBruit,fl*1.7-vec2(uT*.017,-uT*.021)).a; float vg=abs(r1-r2); float cau=smoothstep(.055,.0,vg); N=normalize(vec3((r1-.5)*.7,1.,(r2-.5)*.7)); vec3 e=mix(vec3(.05,.27,.36),vec3(.1,.5,.55),smoothstep(.3,.75,A.r+r1*.25)); e=mix(e,alb*vec3(.4,.8,.85),.28); c=peindre(e,N,vP,mix(.55,1.,om),1.,.8); c+=vec3(.55,.95,.9)*cau*.42; float bordE=smoothstep(.3,.33,A.r)*smoothstep(.46,.4,A.r+(r1-.5)*.12); c=mix(c,vec3(.93,1.,.97),bordE*.9);
    vec3 R=reflect(normalize(vP-uCam),N); float sp=smoothstep(.93,.985,dot(R,uSol)); c+=vec3(1.,.95,.75)*sp*1.2; vec3 cs=peindre(alb,vec3(0.,1.,0.),vP,om,1.,0.); c=mix(cs,c,eau); id=mix(id,.93,step(.5,eau)); }
  else c=peindre(alb,N,vP,om,1.,0.);
  if(gl>0.){ float cr=texture2D(tBruit,p*.12).a, cr2=texture2D(tBruit,p*.12+.03).a; float f1=smoothstep(.02,.0,abs(fract(cr*5.)-.5)), f2=smoothstep(.03,.0,abs(fract(cr2*3.+p.x*.05)-.5)); vec3 g=mix(vec3(.45,.75,.92),vec3(.86,.97,1.),step(.5,fract(cr*2.5))*.7+.15); g=peindre(g,vec3(0.,1.,0.),vP,mix(.6,1.,om),1.,.5); g=mix(g,vec3(1.),f1*.8); g=mix(g,vec3(.2,.45,.7),f2*.5); vec3 R=reflect(normalize(vP-uCam),normalize(vec3(cr-.5,2.,cr2-.5))); g+=vec3(.9,.95,1.)*smoothstep(.9,.97,dot(R,uSol))*.8; float be=smoothstep(.34,.36,A.g)*smoothstep(.5,.42,A.g); g=mix(g,vec3(1.),be); c=mix(c,g,gl); id=mix(id,.9,step(.5,gl)); }
  if(go>0.){ float b1=texture2D(tBruit,p*.2+uT*.01).a; float ch=smoothstep(.2,.5,B.r); vec3 g=mix(vec3(.96,.32,.6),vec3(1.,.62,.78),step(.52,b1)); g=mix(g,mix(vec3(.75,.24,.05),vec3(1.,.6,.15),step(.5,b1)),ch); g=peindre(g,normalize(vec3(b1-.5,1.,.5-b1)),vP,mix(.6,1.,om),1.,1.); g+=smoothstep(.6,.63,texture2D(tBruit,p*.35-uT*.02).b)*.25; c=mix(c,g,go); id=mix(id,.87,step(.5,go)); }
  if(B.r>.02){ float n=texture2D(tBruit,p*.3-vec2(0.,uT*.12)).a*.6+texture2D(tBruit,p*.75+uT*.05).a*.4; float f=smoothstep(.12,.7,B.r*1.15-n*.45); c=mix(c,vec3(.1,.04,.04),f*.6); float br2=smoothstep(.42,.6,n+B.r*.18); c+=mix(vec3(1.3,.28,.03),vec3(1.7,1.05,.3),br2)*f*br2*1.1; c+=vec3(.5,.12,.02)*f; }
  if(B.g>.05&&eau>.1){ float e1=texture2D(tBruit,p*.22+floor(uT*14.)*.37).a, e2=texture2D(tBruit,p*.22+floor(uT*14.)*.71+.4).a; float ar=smoothstep(.022,.0,abs(e1-e2)); c+=vec3(1.4,1.3,.5)*ar*B.g*1.4+vec3(.2,.2,.04)*B.g; }
  if(B.b>.05){ float s=texture2D(tBruit,p*.12+vec2(uT*.5,uT*.2)).a; c=mix(c,vec3(.93,.98,1.),smoothstep(.45,.7,s)*B.b*.6); }
  gl_FragColor=vec4(c,id);
}`;

// ---------- Ciel peint
const CIELF = `varying vec3 d; uniform sampler2D tBruit; uniform float uT,uNuit,uRouge; uniform vec3 uZen,uHor,uMil; void main(){ vec3 n=normalize(d); float h=n.y; float a=atan(n.z,n.x); vec3 c=mix(uHor,uMil,smoothstep(-.02,.2,h)); c=mix(c,uZen,smoothstep(.12,.62,h)); float b=texture2D(tBruit,vec2(a*.9,h*2.2)+uT*.0012).a, b2=texture2D(tBruit,vec2(a*1.9,h*4.6)-uT*.002).a; float q=b*.62+b2*.38+.1*(1.-h); float nu=smoothstep(.52,.56,q)*.55+smoothstep(.62,.66,q)*.45; vec3 cn=mix(mix(uZen,uMil,.7)*1.15+.05,uHor*.9+.12,smoothstep(.42,.02,h)); c=mix(c,cn,nu*.42*smoothstep(.8,.25,h)*smoothstep(-.02,.06,h)); float ray=smoothstep(.5,.54,abs(fract(a*7.64)-.5)*2.); c+=uHor*.05*ray*smoothstep(.45,.0,h);
  vec2 g=vec2(a*22.,h*34.); vec2 f=fract(g)-.5; vec4 r=texture2D(tBruit,(floor(g)+.5)/256.*7.); float et=step(.8,r.g)*smoothstep(.16,.0,length(f-(r.ra-.5)*.6)*(1.3+.7*sin(uT*2.+r.b*40.))); c+=vec3(1.,.93,.75)*et*uNuit*smoothstep(.06,.3,h); c=mix(c,vec3(.5,.06,.08)*(1.2-h)+c*.25,uRouge); gl_FragColor=vec4(c,0.); }`;

export class Monde {
  constructor(scene, glb, tex, rendu) {
    this.scene = scene; this.champ = new Champ(); this.geo = {}; glb.scene.traverse(o => { if (o.isMesh) { this.geo[o.name] = o.geometry; o.geometry.computeBoundingBox(); } });
    // sol
    const g = new THREE.PlaneGeometry(260, 170, 1, 1).rotateX(-Math.PI / 2); for (const t of [tex.eventail, tex.paves, tex.dalles]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; }
    this.sol = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader: SOLV, fragmentShader: SOLF, lights: true, blending: THREE.NoBlending, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), ...U, tEv: { value: tex.eventail }, tPa: { value: tex.paves }, tDa: { value: tex.dalles }, tA: { value: this.champ.a }, tB: { value: this.champ.b }, tU: { value: this.champ.usure }, uActe: { value: 0 }, uMaree: { value: 0 } } })); this.sol.receiveShadow = true; scene.add(this.sol);
    this.cielU = { tBruit: U.tBruit, uT: U.uT, uNuit: { value: .3 }, uRouge: { value: 0 }, uZen: { value: new THREE.Color('#1d3b63') }, uMil: { value: new THREE.Color('#7a4a7d') }, uHor: { value: new THREE.Color('#f0935a') } };
    this.ciel = new THREE.Mesh(new THREE.SphereGeometry(380, 32, 20), new THREE.ShaderMaterial({ vertexShader: 'varying vec3 d; void main(){ d=position; vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position=p.xyww; }', fragmentShader: CIELF, uniforms: this.cielU, side: THREE.BackSide, depthWrite: false, blending: THREE.NoBlending })); this.ciel.frustumCulled = false; this.ciel.renderOrder = 10; scene.add(this.ciel);
    this.atelier(rendu); this.pieces(); this.autour(); this.meubles();
  }
  // --- façades peintes : chaque pièce est photographiée de face, à l'encre, une fois pour toutes
  atelier(r) {
    this.TU = { mur_fen: 0, mur_balcon: 1, mur_porte: 2, mur_vitrine: 3, mur_plein: 4, toit_pan: 5, toit_lucarne: 6, noir: 7 }; const TW = 256, TH = 320, W = TW * 4, H_ = TH * 2, a = new THREE.WebGLRenderTarget(W, H_, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); a.depthTexture = new THREE.DepthTexture(W, H_, THREE.UnsignedIntType); const b = this.tuiles = new THREE.WebGLRenderTarget(W, H_, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }); b.texture.anisotropy = 4;
    const mt = new THREE.ShaderMaterial({ vertexColors: true, uniforms: { uNoir: { value: 0 } }, blending: THREE.NoBlending, side: THREE.DoubleSide, vertexShader: 'varying vec4 c; varying vec3 n; void main(){ c=color; n=normal; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec4 c; varying vec3 n; uniform float uNoir; void main(){ vec3 k=c.rgb*(.8+.2*step(-.1,n.y)+.06*step(.5,n.y)); float a=c.a>.985?1.:(c.a>.05&&c.a<.15)?.25:.5; if(uNoir>.5&&a>.9){ k=vec3(.12,.13,.2); a=.5; } gl_FragColor=vec4(k,a); }' });
    const cam = new THREE.OrthographicCamera(-1.25, 1.25, 3, 0, .1, 20), sc = new THREE.Scene(), me = new THREE.Mesh(this.geo.mur_fen, mt); cam.position.set(0, 0, 10); sc.add(me); r.setRenderTarget(a); r.setClearColor(0xe0cfae, .25); r.clear(); r.shadowMap.autoUpdate = false; r.shadowMap.needsUpdate = false;
    for (const t in this.TU) { const i = this.TU[t]; me.geometry = this.geo[t === 'noir' ? 'mur_fen' : t]; mt.uniforms.uNoir.value = t === 'noir' ? 1 : 0; const toit = t.startsWith('toit'); cam.top = toit ? 2.1 : 3; cam.updateProjectionMatrix(); a.viewport.set(i % 4 * TW, Math.floor(i / 4) * TH, TW, TH); a.scissor.copy(a.viewport); a.scissorTest = true; r.setRenderTarget(a); r.render(sc, cam); } a.scissorTest = false; a.viewport.set(0, 0, W, H_);
    const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, blending: THREE.NoBlending, uniforms: { t: { value: a.texture }, d: { value: a.depthTexture } }, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `varying vec2 v; uniform sampler2D t,d; void main(){ vec2 e=vec2(1.3/${W}.,1.3/${H_}.); vec4 c=texture2D(t,v); float z=texture2D(d,v).x*19.9, b=0.; vec3 k=c.rgb; for(int i=0;i<4;i++){ vec2 o=i==0?vec2(e.x,0.):i==1?vec2(-e.x,0.):i==2?vec2(0.,e.y):vec2(0.,-e.y); b=max(b,smoothstep(.018,.05,texture2D(d,v+o).x*19.9-z)); b=max(b,smoothstep(.1,.3,length(texture2D(t,v+o).rgb-k))*.8); } gl_FragColor=vec4(mix(c.rgb,vec3(.1,.075,.19),b*.72),mix(c.a,.5,b)); }` })); q.frustumCulled = false; sc.remove(me); sc.add(q); r.setRenderTarget(b); r.render(sc, cam); r.setRenderTarget(null); a.dispose(); mt.dispose();
    this.matTuile = encre({ inst: true, tuile: b.texture, rim: .1, vc: false }); // les panneaux : un pour les murs, un incliné pour les toits
    const mur = new THREE.PlaneGeometry(2.5, 3).translate(0, 1.5, .12), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1.25, 0, .12, 1.25, 0, .12, 1.25, 2.1, -.88, -1.25, 2.1, -.88], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2)); g.setIndex([0, 1, 2, 0, 2, 3]); g.computeVertexNormals(); this.pan = { mur, toit: g }; const c = new THREE.BoxGeometry(.95, 1.5, .5).translate(0, .75, 0).toNonIndexed(), kc = new Float32Array(c.attributes.position.count * 4); for (let i = 0; i < kc.length; i += 4) { const h = c.attributes.position.getY(i / 4) > 1.4; kc.set(h ? [.86, .78, .63, .22] : [.66, .33, .24, .3], i); } c.setAttribute('color', new THREE.BufferAttribute(kc, 4)); this.pan.chem = c;
  }
  panneaux(g, n) { const q = new THREE.BufferGeometry(); for (const k in g.attributes) q.setAttribute(k, g.attributes[k]); q.setIndex(g.index); const at = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); at.setUsage(THREE.DynamicDrawUsage); q.setAttribute('aInst', at); const im = new THREE.InstancedMesh(q, this.matTuile, n); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.frustumCulled = false; im.count = 0; im.receiveShadow = false; this.scene.add(im); return { im, at, n: 0 }; }
  // --- maisons : chaque pièce est une instance, détachable
  pieces() {
    this.P = []; const par = {}; this.maisons = MAISONS.map(m => ({ ...m, q: 1, pieces: [], mort: 0, feu: 0, vis: true, cible: 0 }));
    const pose = (M, t, x, y, z, ry, sx = 1, sy = 1, sz = 1, et = 0, extra = {}) => { const b = this.geo[t].boundingBox; const p = { t, M, et, x, y, z, ry, sx, sy, sz, ton: M.ton, etat: 0, brule: 0, noir: 0, i: 0, cx: (b.min.x + b.max.x) / 2 * sx, cy: (b.min.y + b.max.y) / 2 * sy, cz: (b.min.z + b.max.z) / 2 * sz, hx: (b.max.x - b.min.x) / 2 * sx, hy: (b.max.y - b.min.y) / 2 * sy, hz: (b.max.z - b.min.z) / 2 * sz, m: new THREE.Matrix4(), ...extra };
      _q.setFromAxisAngle(HAUT, ry); p.m.compose(_p.set(x, y, z), _q, _s.set(sx, sy, sz)); p.o = V(p.cx, p.cy, p.cz).applyQuaternion(_q).add(_p); M.pieces.push(p); this.P.push(p); (par[t] ||= []).push(p); return p; };
    for (const M of this.maisons) {
      M.ton = rnd(); const hw = M.w / 2, hd = M.d / 2;
      if (M.t === 'arcade') { for (const s of [-1, 1]) { pose(M, 'arche', M.x + s * M.w / 4, 0, M.z + hd - .5, 0, M.w / 2 / 3.5, 1, 1, 0); pose(M, 'arche', M.x + s * M.w / 4, 0, M.z - hd + .5, Math.PI, M.w / 2 / 3.5, 1, 1, 0); } for (let i = 0; i < 2; i++) pose(M, 'toit_dalle', M.x + (i - .5) * M.w / 2, 5, M.z + hd - .2, Math.PI, M.w / 2 / 2.5, 1, (M.d - .4) / 3, 1); for (const s of [-1, 1]) pose(M, 'mur_plein', M.x + s * (hw - .2), 3.2, M.z, s * Math.PI / 2, (M.d - 1.6) / 2.5, .6, 1, 1); M.top = 5.3; continue; }
      const U_ = M.u, cotes = [{ a: 0, n: Math.round(M.w / 2.5), l: M.w, x: 0, z: hd }, { a: Math.PI, n: Math.round(M.w / 2.5), l: M.w, x: 0, z: -hd }, { a: Math.PI / 2, n: Math.round(M.d / 2.5), l: M.d, x: hw, z: 0 }, { a: -Math.PI / 2, n: Math.round(M.d / 2.5), l: M.d, x: -hw, z: 0 }];
      for (let f = 0; f < M.h; f++) {
        for (const c of cotes) { const porte = Math.floor(rnd() * c.n); for (let i = 0; i < c.n; i++) { const u = (i + .5) * c.l / c.n - c.l / 2, r = rnd(); if (U_ && !f && !(Math.abs(c.a) === Math.PI / 2)) { if (i === 1) pose(M, 'ent_' + U_, M.x + c.x - Math.sin(c.a) * .11, 0, M.z + c.z - Math.cos(c.a) * .11, c.a, M.w / 10, 1, 1, 0); if (i === 1 || i === 2) continue; } const t = f === 0 ? (i === porte && !U_ ? 'mur_porte' : r < .6 ? 'mur_vitrine' : r < .85 ? 'mur_fen' : 'mur_plein') : r < .55 ? 'mur_fen' : r < .85 ? 'mur_balcon' : 'mur_plein'; const cs = Math.cos(c.a), sn = Math.sin(c.a), ep = .11; pose(M, t, M.x + c.x + cs * u - sn * ep * 0 - Math.sin(c.a) * ep, f * 3, M.z + c.z - sn * u - Math.cos(c.a) * ep, c.a, c.l / c.n / 2.5, 1, 1, f); } }
        for (const sx of [-1, 1]) for (const sz of [-1, 1]) pose(M, 'coin', M.x + sx * (hw - .08), f * 3, M.z + sz * (hd - .08), 0, 1, 1, 1, f);
        const nx = Math.round(M.w / 2.5), nz = Math.round(M.d / 3); if (f) for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) pose(M, 'plancher', M.x + (i + .5) * M.w / nx - hw, f * 3, M.z + (j + 1) * M.d / nz - hd - .05, 0, M.w / nx / 2.5, 1, M.d / nz / 3, f);
      }
      const y = M.h * 3, a = .42, dq = 2.1 * Math.sin(a), dt = 2.1 * Math.cos(a);
      for (const c of cotes) { const l = c.l - 2 * dq, n = Math.max(1, Math.round(l / 2.5)); for (let i = 0; i < n; i++) { const u = (i + .5) * l / n - l / 2, cs = Math.cos(c.a), sn = Math.sin(c.a); pose(M, rnd() < .5 ? 'toit_lucarne' : 'toit_pan', M.x + c.x + cs * u, y, M.z + c.z - sn * u, c.a, l / n / 2.5, 1, 1, M.h); } }
      const coins = [[-1, 1, 0], [1, 1, Math.PI / 2], [1, -1, Math.PI], [-1, -1, -Math.PI / 2]]; for (const [sx, sz, r] of coins) pose(M, 'toit_coin', M.x + sx * hw, y, M.z + sz * hd, r, 1, 1, 1, M.h);
      const lw = M.w - 2 * dq, ld = M.d - 2 * dq, nx = Math.round(lw / 2.5), nz = Math.max(1, Math.round(ld / 3)); for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) pose(M, 'toit_dalle', M.x + (i + .5) * lw / nx - lw / 2, y + dt, M.z + (j + 1) * ld / nz - ld / 2, 0, lw / nx / 2.5, 1, ld / nz / 3, M.h + 1);
      for (let i = 0; i < 2; i++) pose(M, 'cheminee', M.x + (i ? 1 : -1) * lw * .32, y + dt + .1, M.z + (rnd() - .5) * ld * .5, rnd() < .5 ? 0 : Math.PI / 2, 1, .9 + rnd() * .4, 1, M.h + 2); M.top = y + dt + 2;
    }
    this.matMur = encre({ inst: true, occulte: true, double: false, rim: .12 }); this.matCoupe = encre({ inst: true, occulte: true, coupe: true, double: true, rim: .12 }); this.IM = {};
    const serie = (t, n, ombre) => { const g = this.geo[t], q = new THREE.BufferGeometry(); for (const k in g.attributes) q.setAttribute(k, g.attributes[k]); q.setIndex(g.index); const at = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); at.setUsage(THREE.DynamicDrawUsage); q.setAttribute('aInst', at); const im = new THREE.InstancedMesh(q, this.matMur, n); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.castShadow = ombre; im.receiveShadow = true; im.frustumCulled = false; im.count = 0; this.scene.add(im); return { im, at, n: 0 }; };
    for (const t in par) this.IM[t] = { s: [serie(t, par[t].length, false), serie(t, par[t].length, true)], l: par[t] }; this.TM = this.panneaux(this.pan.mur, 420); this.TT = this.panneaux(this.pan.toit, 220);
    // l'ombre d'une maison intacte : deux boîtes invisibles
    const mo = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }), bo = new THREE.BoxGeometry(1, 1, 1), lb = []; for (const M of this.maisons) { M.omb = []; const bx = (x, y, z, a, b, c) => { M.omb.push(lb.length); lb.push(new THREE.Matrix4().compose(V(M.x + x, y, M.z + z), _q.identity(), V(a, b, c))); }; if (M.t === 'arcade') { bx(0, 4.9, 0, M.w, .5, M.d); for (const u of [-1, 1]) for (const v of [-1, 0, 1]) bx(v * (M.w / 2 - .4), 2.4, u * (M.d / 2 - .5), .7, 4.8, .8); } else { bx(0, M.h * 1.5, 0, M.w, M.h * 3, M.d); bx(0, M.h * 3 + .95, 0, M.w - 1.2, 1.9, M.d - 1.2); } M.ombV = true; } this.omb = new THREE.InstancedMesh(bo, mo, lb.length); lb.forEach((m, i) => this.omb.setMatrixAt(i, m)); this.lb = lb; this.omb.castShadow = true; this.omb.frustumCulled = false; this.scene.add(this.omb);
    // les intérieurs, et ce qu'on y fouille
    const mi = this.matInt = encre({ rim: .08, coupe: true, occulte: true, double: true }), mb = this.matBut = encre({ rim: .3, occulte: true }); for (const M of this.maisons) if (M.u) { const m = M.int = new THREE.Mesh(this.geo['int_' + M.u], mi); m.position.set(M.x, 0, M.z); m.rotation.y = M.s < 0 ? Math.PI : 0; m.receiveShadow = true; this.scene.add(m); }
    this.butins = BUTINS.map(b => { const m = new THREE.Mesh(this.geo['bu_' + b.k + '1'], mb); m.position.set(b.x, 0, b.z); const a = b.x > b.X + .01 ? 1 : b.x < b.X - .01 ? -1 : b.s; m.rotation.y = b.k === 'trappe' ? -b.s * Math.PI / 2 : -a * Math.PI / 2; m.receiveShadow = true; this.scene.add(m); return { ...b, mesh: m, la: 0 }; }); for (const b of this.butins) this.plein_(b.i, b.k === 'trappe');
    this.sous_ = new Map(); this.dans = -1; this.actives = []; this.sale = true; this.sph = new THREE.Sphere(); this.fru = new THREE.Frustum();
  }
  sou(i, x, z) { this.sous_ ||= new Map(); const m = new THREE.Mesh(this.geo.sous, this.matBut); m.position.set(x, 0, z); m.castShadow = true; this.scene.add(m); this.sous_.set(i, m); return m; }
  plein_(i, v) { const b = this.butins[i]; b.la = v ? 1 : 0; b.mesh.geometry = this.geo['bu_' + b.k + (v || b.k === 'trappe' ? 1 : 0)]; }
  // le joueur entre ou sort : le toit se lève, le mur côté caméra s'abaisse
  ouvre(dt, x, z) {
    const e = this.etatM ||= { maisons: [] }; this.maisons.forEach((m, i) => e.maisons[i] = !m.mort); const d = dedans(x, z, e); if (d !== this.dans) { this.dans = d; if (d >= 0) { const m = this.maisons[d]; if (this.coupeI !== d) U.uCoupeK.value = 0; this.coupeI = d; U.uCoupe.value.set(m.x, m.z, m.w / 2, m.d / 2); } this.sale = true; }
    const k = U.uCoupeK, c = d >= 0 ? 1 : 0; if (k.value !== c) { k.value = c > k.value ? Math.min(1, k.value + dt / .42) : Math.max(0, k.value - dt / .3); this.sale = true; } if (this.coupeI !== undefined && this.maisons[this.coupeI].mort) k.value = 0; const mt = k.value > 0 ? this.matCoupe : this.matMur; if (mt !== this.matA) { this.matA = mt; for (const t in this.IM) for (const s of this.IM[t].s) s.im.material = mt; }
  }
  // Remplit les instances des seules maisons visibles
  remplis(cam, force) {
    this.fru.setFromProjectionMatrix(_m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const c = cam.position; let ch = force || this.sale;
    for (const M of this.maisons) { this.sph.center.set(M.x, 5, M.z); this.sph.radius = 11; const v = this.fru.intersectsSphere(this.sph) || Math.hypot(M.x - c.x, M.z - c.z) < 20; if (v !== M.vis) { M.vis = v; ch = true; } }
    for (const M of this.maisons) { const d = Math.hypot(M.x - c.x, M.z - c.z), loin = M.q === 1 && !M.mort && M.feu <= 0 && M.t !== 'arcade' && d > (M.loin ? 27 : 30); if (loin !== !!M.loin) { M.loin = loin; ch = true; } const ab = M.q < 1 || M.mort; if (ab !== !!M.ab) { M.ab = ab; ch = true; } const ov = !ab && this.dans !== M.i; if (ov !== M.ombV) { M.ombV = ov; for (const i of M.omb) this.omb.setMatrixAt(i, ov ? this.lb[i] : _m.makeScale(0, 0, 0)); this.omb.instanceMatrix.needsUpdate = true; } if (M.int) M.int.visible = M.vis && !M.mort && d < 34; } for (const b of this.butins) { const M = this.maisons[b.m]; b.mesh.visible = M.int.visible && (this.dans === b.m || Math.hypot(b.x - c.x, b.z - c.z) < 19); }
    if (!ch && !this.actives.length) return; this.sale = false; const TM = this.TM, TT = this.TT, TU = this.TU; TM.n = TT.n = 0;
    for (const t in this.IM) { const { s, l } = this.IM[t]; s[0].n = s[1].n = 0; const tu = TU[t], ca = t === 'plancher',  co = t === 'coin'; for (const p of l) { const M = p.M; if (p.etat === 3 || (!M.vis && p.etat !== 1) || (ca && !M.ab && !(M.u && p.et === 1 && !M.loin))) continue; let q; if (M.loin) { if (co) continue; q = tu === undefined ? s[0] : tu > 4 ? TT : TM; } else q = s[M.ab ? 1 : 0]; const n = q.n++, b = q.at.array; p.m.toArray(q.im.instanceMatrix.array, n * 16); b[n * 4] = p.brule; b[n * 4 + 1] = p.noir; b[n * 4 + 2] = p.ton; b[n * 4 + 3] = tu ?? 0; } for (const q of s) { q.im.count = q.n; q.im.visible = q.n > 0; if (q.n) { q.im.instanceMatrix.needsUpdate = true; q.at.needsUpdate = true; } } }
    for (const q of [TM, TT]) { q.im.count = q.n; q.im.visible = q.n > 0; q.im.instanceMatrix.needsUpdate = true; q.at.needsUpdate = true; }
  }
  detache(p, ox, oy, oz, f, delai = 0) { if (p.etat) return; p.etat = 1; p.d = delai; p.q = new THREE.Quaternion().setFromAxisAngle(HAUT, p.ry); const dx = p.o.x - ox, dy = p.o.y - oy, dz = p.o.z - oz, d = Math.hypot(dx, dy, dz) + .8, k = f / d; p.v = V(dx / d * k * 3.4 + (rnd() - .5) * 2.4, Math.abs(dy) / d * k * 1.6 + rnd() * f * .55, dz / d * k * 3.4 + (rnd() - .5) * 2.4); p.w = V((rnd() - .5) * 5, (rnd() - .5) * 3, (rnd() - .5) * 5).multiplyScalar(.4 + f * .12); p.t0 = 0; p.garde = rnd() < .3; p.n = 0; this.actives.push(p); }
  degats(i, q, x, z, el, f) { // entaille autour de l'impact
    const M = this.maisons[i]; if (M.mort) return []; M.q = q; const vise = Math.floor((1 - q) * M.pieces.length * .5); const o = []; if (el === 'feu') M.feu = 1; if (vise > M.cible) { const n = vise - M.cible; M.cible = vise; const c = M.pieces.filter(p => !p.etat).sort((a, b) => (Math.hypot(a.o.x - x, a.o.y - 2.2, a.o.z - z) + (a.t === 'coin' || a.t === 'plancher' ? 2 : 0)) - (Math.hypot(b.o.x - x, b.o.y - 2.2, b.o.z - z) + (b.t === 'coin' || b.t === 'plancher' ? 2 : 0))).slice(0, n); for (const p of c) { this.detache(p, x + (M.x - x) * .25, 1.2, z + (M.z - z) * .25, 2.2 + f); o.push(p); } this.soutien(M); } this.sale = true; return o;
  }
  soutien(M) { // ce qui n'est plus porté tombe
    const st = {}; for (const p of M.pieces) if (!p.etat && /^(mur|ent)/.test(p.t)) (st[p.et] ||= []).push(p); for (const p of M.pieces) { if (p.etat || !p.et || p.t === 'arche') continue; const des = (st[Math.min(p.et, M.h) - 1] || []); if (M.t !== 'arcade' && !des.some(q => Math.hypot(q.o.x - p.o.x, q.o.z - p.o.z) < 4.6)) this.detache(p, p.o.x, p.o.y + 1, p.o.z, .4, rnd() * .25); }
  }
  ruine(i, x, z, el) { const M = this.maisons[i]; if (M.mort) return; M.mort = 1; M.q = 0; const gr = el === 'gravite'; for (const p of M.pieces) if (!p.etat) { const d = Math.hypot(p.o.x - x, p.o.z - z); this.detache(p, x, gr ? 8 : .5, z, gr ? 1.5 : 3.4, d * .035 + (gr ? 0 : p.et * .05)); if (gr) p.v.y = 6 + rnd() * 6; } this.sale = true; this.champ.marque(M.x, M.z, Math.max(M.w, M.d) * .62, 1, 1); }
  aspire(x, z, r, dt, y = 4, f = 26) { for (const p of this.actives) { const dx = x - p.o.x, dz = z - p.o.z, dy = y - p.o.y, d = Math.hypot(dx, dz) + .3; if (d > r) continue; const k = f * dt / d; p.v.x += (dx - dz * .8) * k; p.v.z += (dz + dx * .8) * k; p.v.y += (dy * 1.6 + 12) * dt; p.t0 = Math.min(p.t0, 1); } }
  souffle(x, z, r, f) { for (const p of this.P) if (p.etat === 1 || p.etat === 2) { const dx = p.o.x - x, dz = p.o.z - z, d = Math.hypot(dx, dz); if (d < r) { if (p.etat === 2) { p.etat = 1; p.d = 0; p.t0 = 0; this.actives.push(p); } const k = f * (1 - d / r) / (d + .5); p.v.set(dx * k, f * (.5 + rnd() * .5), dz * k); p.w.set((rnd() - .5) * 8, (rnd() - .5) * 8, (rnd() - .5) * 8); } } }
  maj(dt, t, cam) {
    const pes = this.apesanteur ? -5 : -19;
    for (let i = this.actives.length - 1; i >= 0; i--) {
      const p = this.actives[i]; if (p.d > 0) { p.d -= dt; continue; } p.t0 += dt; const v = p.v; v.y += pes * dt; p.o.addScaledVector(v, dt);
      const w = p.w.length(); if (w > .01) { _q2.setFromAxisAngle(_p.copy(p.w).divideScalar(w), w * dt); p.q.premultiply(_q2); }
      // demi-hauteur de la boîte tournée
      const x = p.q.x, y = p.q.y, z = p.q.z, u = p.q.w, r10 = 2 * (x * y + u * z), r11 = 1 - 2 * (x * x + z * z), r12 = 2 * (y * z - u * x), bas = Math.abs(r10) * p.hx + Math.abs(r11) * p.hy + Math.abs(r12) * p.hz; const eau = this.champ.v[((Math.max(0, Math.min(CH - 1, (p.o.z + 32) * CK | 0))) * CW + Math.max(0, Math.min(CW - 1, (p.o.x + L) * CK | 0))) * 8] > .5;
      if (p.o.y < bas * .96) { p.o.y = bas * .96; p.n++; if (v.y < -4 && p.n < 3) this.choc?.(p, -v.y); v.y *= v.y < -2 ? -.28 : 0; v.x *= .72; v.z *= .72; p.w.multiplyScalar(.7);
        // bascule vers la face la plus plate
        const m = Math.min(p.hx, p.hy, p.hz), ax = m === p.hx ? 0 : m === p.hy ? 1 : 2; _p.set(ax === 0 ? 1 : 0, ax === 1 ? 1 : 0, ax === 2 ? 1 : 0).applyQuaternion(p.q); if (_p.y < 0) _p.negate(); const an = Math.acos(Math.min(1, _p.y)); if (an > .02) { const cx = -_p.z, cz = _p.x, l = Math.hypot(cx, cz) || 1; p.w.x += -cx / l * an * -9 * dt * 4; p.w.z += -cz / l * an * -9 * dt * 4; } else if (v.lengthSq() < .05) p.w.set(0, 0, 0); }
      if (eau && p.o.y < .5) v.x += Math.sin(t + p.o.z) * dt * 2;
      if (p.t0 > 5.5 && !p.garde) { p.o.y -= dt * .7; if (p.o.y < -2.2) { p.etat = 3; this.actives.splice(i, 1); this.sale = true; continue; } } else if (p.t0 > 4.5 && p.garde && v.lengthSq() < .3) { p.etat = 2; this.actives.splice(i, 1); this.sale = true; }
      p.m.compose(_p.set(0, 0, 0), p.q, _s.set(p.sx, p.sy, p.sz)); _p.set(p.cx, p.cy, p.cz).applyQuaternion(p.q); p.m.setPosition(p.o.x - _p.x, p.o.y - _p.y, p.o.z - _p.z);
    }
    for (const M of this.maisons) if (M.feu > 0) { const vif = M.enFeu > t; M.feu = vif ? 1 : Math.max(0, M.feu - dt * .1); for (const p of M.pieces) { const b = Math.min(1.1, p.brule + (vif ? dt * (.07 + .05 * p.ton) * (1.2 - Math.min(1, Math.hypot(p.o.x - M.fx, p.o.z - M.fz) / 14)) : 0)); p.brule = b; } this.sale = true; }
    this.remplis(cam);
  }
  // --- décor autour de l'arène
  autour() {
    const L_ = [], pose = (t, x, y, z, ry, sx = 1, sy = 1, sz = 1, ton) => L_.push({ t, m: new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromAxisAngle(HAUT, ry), V(sx, sy, sz)), ton });
    const rang = (x0, z0, dx, dz, n, ry, dist) => { let i = 0; while (i < n) { const w = 3 + Math.floor(rnd() * 3), et = 3 + Math.floor(rnd() * 3), ton = rnd(), rec = (rnd() - .5) * 1.6 + dist, nx = -dz, nz = dx; for (let k = 0; k < w && i < n; k++, i++) { const x = x0 + dx * 2.5 * i + Math.sin(ry) * -rec, z = z0 + dz * 2.5 * i - Math.cos(ry) * rec; for (let f = 0; f < et; f++) pose(rnd() < .55 ? 'loin_fen' : 'loin_noir', x, f * 3, z, ry, 1, 1, 1, ton); pose('loin_toit', x, et * 3, z, ry, 1, 1, 1, ton); if (rnd() < .3) pose('cheminee', x - Math.sin(ry) * 1.3, et * 3 + 1.9, z - Math.cos(ry) * 1.3, ry, 1, 1, 1, ton); } } };
    rang(-68, -34, 1, 0, 56, 0, 0); rang(68, 34, -1, 0, 56, Math.PI, 0); rang(-71, 34, 0, -1, 28, Math.PI / 2, 0); rang(71, -34, 0, 1, 28, -Math.PI / 2, 0);
    rang(-80, -47, 1, 0, 64, 0, 3); rang(80, 47, -1, 0, 64, Math.PI, 3);
    const par = { loin_fen: [], loin_noir: [], loin_toit: [], cheminee: [] }; for (const p of L_) par[p.t].push(p); const mu = this.panneaux(this.pan.mur, par.loin_fen.length + par.loin_noir.length), to = this.panneaux(this.pan.toit, par.loin_toit.length); this.lointain = [mu.im, to.im]; const met = (P, l, tu) => { for (const p of l) { const n = P.n++; P.im.setMatrixAt(n, p.m); P.at.array.set([0, 0, p.ton, tu(p)], n * 4); } P.im.count = P.n; P.im.instanceMatrix.needsUpdate = P.at.needsUpdate = true; }; const T = this.TU, bal = rnd; met(mu, par.loin_fen, () => { const r = bal(); return r < .16 ? T.mur_balcon : r < .22 ? T.mur_plein : T.mur_fen; }); met(mu, par.loin_noir, () => T.noir); met(to, par.loin_toit, () => bal() < .6 ? T.toit_lucarne : T.toit_pan);
    const gc = this.pan.chem.clone(); gc.setAttribute('aInst', new THREE.InstancedBufferAttribute(new Float32Array(par.cheminee.length * 4), 4)); this.matLoin = encre({ inst: true, rim: .1 }); const ic = new THREE.InstancedMesh(gc, this.matLoin, par.cheminee.length); par.cheminee.forEach((p, i) => ic.setMatrixAt(i, p.m)); ic.frustumCulled = false; this.scene.add(ic);
    // nuages de carton, suspendus à des câbles
    this.nuages = []; const mn = encre({ rim: .3, teinte: '#ffffff' }), cable = new THREE.CylinderGeometry(.09, .09, 90, 4); cable.translate(0, 47, 0); const mc = encre({ vc: false, teinte: '#3a2c3f' }); for (let i = 0; i < 11; i++) { const g = new THREE.Group(), m = new THREE.Mesh(this.geo[i % 2 ? 'nuage1' : 'nuage2'], mn); g.add(m); for (const s of [-1.4, 1.4]) { const c = new THREE.Mesh(cable, mc); c.position.set(s, 1.2, 0); g.add(c); } const a = i / 11 * Math.PI * 2 + .2, R = 95 + (i % 3) * 22; g.position.set(Math.cos(a) * R, 50 + (i * 7 % 5) * 7, Math.sin(a) * R * .8); g.scale.setScalar(5 + (i % 4) * 1.6); g.lookAt(0, g.position.y, 0); g.userData = { a, R, y: g.position.y, v: .004 + (i % 3) * .003 }; this.scene.add(g); this.nuages.push(g); }
    this.matNuage = mn;
  }
  // --- mobilier : réverbères, colonnes, arbres, bancs, objets actifs
  meubles() {
    const l = { lampadaire: [], morris: [], arbre: [], banc: [], barriere: [], caisse: [], metro: [] }; const met = (t, x, z, r = 0, s = 1) => { l[t].push([x, z, r, s]); l[t].push([-x, -z, r + Math.PI, s]); };
    this.lum = []; for (const [x, z] of [[8, 16.6], [24.5, 16.6], [30, -16.6], [42, 27.4], [10, 27.4], [26, 27.6], [40, -27.4], [6, -27.6], [47, 9], [47, -9], [14.2, 4.6], [14.2, -4.6], [40.5, 4.4]]) { met('lampadaire', x, z); this.lum.push([x, 3.5, z], [-x, 3.5, -z]); }
    met('morris', 11.4, 10.2); met('morris', 44, -19); met('morris', 29.8, 5.6); met('arbre', 20, 29.3, 0, 1.1); met('arbre', 33, 29.3, 1, .95); met('arbre', 5, 29.3, 2, 1); met('arbre', 47, 27, 1, 1.15); met('arbre', 13, -29.3, 2, 1.05); met('arbre', 28, -29.3, 0, 1); met('banc', 16, 28.4, Math.PI); met('banc', 36.6, 28.4, Math.PI); met('banc', 9.6, -28.4); met('banc', 40.4, -4.6, 0); met('barriere', 57, 6.2, Math.PI / 2); met('barriere', 57, -6.2, Math.PI / 2); met('caisse', 40.2, 5, .3); met('caisse', 40.9, 5.6, .8, .7); met('caisse', 25.6, -16.4, .2); met('metro', 60.5, 20, -Math.PI / 2, 1.1);
    const mat = encre({ rim: .2, occulte: true }), mv = encre({ rim: .15, vent: true, occulte: true }); for (const t in l) { const im = new THREE.InstancedMesh(this.geo[t], t === 'arbre' ? mv : mat, l[t].length); l[t].forEach(([x, z, r, s], i) => im.setMatrixAt(i, _m.compose(_p.set(x, 0, z), _q.setFromAxisAngle(HAUT, r), _s.setScalar(s)))); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; this.scene.add(im); }
    this.mat = mat; const murG = new THREE.BoxGeometry(1, 1, 1), balG = new THREE.CylinderGeometry(.13, .19, 1, 8), mm = encre({ vc: false, teinte: '#d8c8ac', id: .21, occulte: true }), mb = encre({ vc: false, teinte: '#c2ae90', id: .27, occulte: true }), po = encre({ vc: false, teinte: '#e6b24a', id: .6, occulte: true }), bl = [], LB = [[], [], []], bo = (x, y, z, sx, sy, sz, k = 0) => { LB[k].push(new THREE.Matrix4().compose(V(x, y, z), _q.identity(), V(sx, sy, sz))); }; // balustrades basses : elles arrêtent les pas, pas le regard
    for (const [x, z, a, b] of MURS) { bo(x, .17, z, a * 2, .34, b * 2); bo(x, 1.12, z, a * 2 + .16, .2, b * 2 + .16); for (const s of [-1, 1]) { bo(x, .72, z + s * (b - .3), a * 1.5, 1.44, .6, 1); bo(x, 1.72, z + s * (b - .3), 1, 1, 1, 2); } const n = Math.floor((b * 2 - 1.4) / .55); for (let i = 0; i < n; i++) for (const s of a > 1.1 ? [-.7, .7] : [-.6, .6]) bl.push([x + s * a * .8, z - b + .95 + i * .55]); } [[murG, mm], [murG, mb], [new THREE.SphereGeometry(.34, 12, 9), po]].forEach(([g, mt], k) => { const im = new THREE.InstancedMesh(g, mt, LB[k].length); LB[k].forEach((m, i) => im.setMatrixAt(i, m)); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; this.scene.add(im); }); const ib = new THREE.InstancedMesh(balG, mb, bl.length); bl.forEach(([x, z], i) => ib.setMatrixAt(i, _m.compose(_p.set(x, .67, z), _q.identity(), _s.set(1, .72, 1)))); ib.castShadow = ib.receiveShadow = true; ib.frustumCulled = false; this.scene.add(ib);
    for (const M of this.maisons) if (M.u) this.lum.push([M.x - M.w * .22, 2.2, M.z], [M.x + M.w * .22, 2.2, M.z]);
    this.objets = OBJETS.map(o => { const m = new THREE.Mesh(this.geo[o.t === 'gaz' ? 'gaz' : 'citerne'], mat); m.position.set(o.x, 0, o.z); m.castShadow = m.receiveShadow = true; this.scene.add(m); return m; });
  }
  ambiance(dt, t) { for (const n of this.nuages) { const u = n.userData; u.a += u.v * dt; n.position.set(Math.cos(u.a) * u.R, u.y + Math.sin(t * .4 + u.a * 5) * .8, Math.sin(u.a) * u.R * .8); n.lookAt(0, n.position.y, 0); } }
}
