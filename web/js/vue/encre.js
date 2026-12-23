// Matières « affiche de 1900 » : trois tons, ombres colorées, hachures, lampes. L'alpha de sortie porte un numéro de pièce, lu par la passe d'impression pour tracer l'encre.
import * as THREE from '../../vendor/three.module.min.js';

export const NL = 8; // lampes dynamiques
export const U = { // uniforms partagés par toutes les matières
  tBruit: { value: null }, uT: { value: 0 }, uLum: { value: new THREE.Color(1.02, .98, .9) }, uOmb: { value: new THREE.Color(.34, .36, .62) }, uAmbH: { value: new THREE.Color(.16, .2, .34) }, uAmbB: { value: new THREE.Color(.2, .11, .12) },
  uSol: { value: new THREE.Vector3(.4, .8, .45).normalize() }, uRim: { value: new THREE.Color(.55, .7, 1) }, uCam: { value: new THREE.Vector3() }, uHero: { value: new THREE.Vector3(0, -99, 0) },
  uCoupe: { value: new THREE.Vector4(0, 0, 1, 1) }, uCoupeK: { value: 0 }, // maison ouverte comme une maison de poupée
  uLampe: { value: Array.from({ length: NL }, () => new THREE.Vector4(0, -99, 0, .1)) }, uLampeC: { value: Array.from({ length: NL }, () => new THREE.Color(0, 0, 0)) }, uHach: { value: .5 },
};

export const LUMIERE = /*glsl*/`
uniform sampler2D tBruit; uniform float uT; uniform vec3 uLum,uOmb,uAmbH,uAmbB,uSol,uRim,uCam,uHero; uniform vec4 uLampe[${NL}]; uniform vec3 uLampeC[${NL}]; uniform float uHach;
float hachures(vec3 p, vec3 n){ vec3 a=abs(n); vec2 q=a.y>a.x&&a.y>a.z?p.xz:(a.x>a.z?p.zy:p.xy); float d=length(p-uCam); float e=log2(max(d,2.)*.16); float f=exp2(floor(e)); float k=fract(e);
  float w=texture2D(tBruit,q*.21).a*.9; float s1=abs(fract((q.x+q.y)*2.6/f+w*.35)-.5)*2., s2=abs(fract((q.x+q.y)*1.3/f+w*.35)-.5)*2.; return mix(smoothstep(.25,.7,s1),smoothstep(.25,.7,s2),k); }
vec3 peindre(vec3 alb, vec3 N, vec3 P, float om, float ao, float rim){
  vec3 V=normalize(uCam-P); float gr=texture2D(tBruit,P.xz*.37+P.y*.29).b-.5; float nl=dot(N,uSol);
  float l=smoothstep(-.02,.1,nl+gr*.22)*om; float l2=smoothstep(.45,.62,nl+gr*.2)*om;
  vec3 c=alb*mix(uOmb,uLum,l*.82+l2*.18); c+=alb*mix(uAmbB,uAmbH,N.y*.5+.5);
  float h=hachures(P,N); c*=1.-(1.-l)*(1.-h)*.26*uHach;
  vec3 L=vec3(0.); for(int i=0;i<${NL};i++){ vec3 d=uLampe[i].xyz-P; float r=length(d); float a=clamp(1.-r/uLampe[i].w,0.,1.); if(a<=0.) continue; a*=a; float w=.3+.7*smoothstep(-.1,.35,dot(N,d/max(r,.01))); L+=uLampeC[i]*a*w; }
  c+=(alb*.85+.12)*L; c*=mix(.52,1.,ao);
  float f=pow(1.-max(dot(N,V),0.),3.)*smoothstep(-.3,.6,N.y+.3); c+=uRim*f*rim*(.35+.65*om); return c; }
`;
const SOMMET = /*glsl*/`
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec2 vU;
#ifdef INST
attribute vec4 aInst; varying vec4 vI;
#endif
#ifdef SBIRE
attribute vec4 aVie; uniform float uT; varying vec4 vVie;
#endif
uniform float uEpais;
#ifdef BETE
uniform vec4 uVie; uniform vec4 uPiv;
#endif
#if defined(VENT)||defined(NAGE)
uniform float uT;
#endif
void main(){
  vU=uv;
  #ifdef USE_COLOR_ALPHA
  vC=color;
  #elif defined(USE_COLOR)
  vC=vec4(color,.5);
  #else
  vC=vec4(1.,1.,1.,.5);
  #endif
  #include <beginnormal_vertex>
  #include <begin_vertex>
  #ifdef SBIRE
  { // uv.x = membre (0 corps,1 jambe g,2 jambe d,3 bras g,4 bras d,5 tête), uv.y = hauteur du pivot. aVie : x phase, y marche, z attaque, w couleur d'équipe
    vVie=aVie; float m=floor(uv.x+.5), ph=aVie.x, a=0.; float mar=aVie.y;
    if(m==1.) a=sin(ph)*.75*mar; if(m==2.) a=-sin(ph)*.75*mar; if(m==3.) a=-sin(ph)*.5*mar; if(m==4.) a=mix(sin(ph)*.5*mar,-1.9+sin(aVie.z*3.14159)*2.3,step(.001,aVie.z));
    if(m>0.&&m<5.){ float y=transformed.y-uv.y; float c=cos(a),s=sin(a); transformed.yz=vec2(uv.y+y*c-transformed.z*s, y*s+transformed.z*c); objectNormal.yz=vec2(objectNormal.y*c-objectNormal.z*s,objectNormal.y*s+objectNormal.z*c); }
    float r=sin(ph)*.13*mar; transformed.xy=vec2(transformed.x*cos(r)-transformed.y*sin(r),transformed.x*sin(r)+transformed.y*cos(r)); transformed.y+=abs(cos(ph))*.07*mar; if(m==5.) transformed.x+=sin(ph*.5+1.)*.03;
  }
  #endif
  #ifdef BETE
  { // uVie : phase, marche, coup de gueule, torsion ; uPiv : z des pattes avant, milieu, arrière, hauteur du cou
    float m=floor(uv.x+.5), ph=uVie.x, mar=uVie.y;
    if(m>0.&&m<5.){ float pz=position.z>.1?uPiv.x:(position.z<-1.05?uPiv.z:uPiv.y); float sg=(m==1.||m==4.)?1.:-1.; if(position.z<-1.05) sg=-sg; float a=sin(ph)*sg*.62*mar; float y=transformed.y-uv.y,z=transformed.z-pz,c=cos(a),s=sin(a); transformed.y=uv.y+y*c-z*s+max(0.,cos(ph)*sg)*.14*mar; transformed.z=pz+y*s+z*c; }
    else { transformed.y+=abs(sin(ph))*.07*mar; if(m==5.){ float a=-uVie.z*.75+sin(ph*.5)*.08*mar+.05*sin(uVie.x*.3); float y=transformed.y-uPiv.w,z=transformed.z-uPiv.x*.7,c=cos(a),s=sin(a); transformed.y=uPiv.w+y*c-z*s; transformed.z=uPiv.x*.7+y*s+z*c+uVie.z*.5; } else if(position.z<-1.2){ transformed.x+=sin(ph*.7+position.z*.9)*.18*(-1.2-position.z)*(.3+mar); } }
    transformed.x+=uVie.w*transformed.y*.2;
  }
  #endif
  #ifdef NAGE
  transformed.x+=sin(uT*9.+position.z*3.2)*.13*smoothstep(.6,-1.,position.z);
  #endif
  #ifdef VENT
  { float k=smoothstep(1.,5.,position.y); vec4 w0=modelMatrix*vec4(position,1.); transformed.x+=sin(uT*1.3+w0.x*.4+position.y*.6)*.07*k; transformed.z+=cos(uT*1.1+w0.z*.4)*.05*k; }
  #endif
  #include <morphnormal_vertex>
  #include <morphtarget_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <defaultnormal_vertex>
  #include <skinning_vertex>
  #include <project_vertex>
  #include <worldpos_vertex>
  #include <shadowmap_vertex>
  vec4 wp=vec4(transformed,1.);
  mat3 mn=mat3(modelMatrix);
  #ifdef USE_INSTANCING
  wp=instanceMatrix*wp; mn=mn*mat3(instanceMatrix);
  #endif
  #ifdef INST
  vI=aInst;
  #endif
  #ifdef TUILE
  vU=vec2((mod(aInst.w,4.)+mix(.012,.988,uv.x))*.25,(floor(aInst.w*.25)+mix(.01,.99,uv.y))*.5);
  #endif
  vP=(modelMatrix*wp).xyz; vN=normalize(mn*objectNormal);
}`;
const FRAGMENT = /*glsl*/`
#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec2 vU;
uniform vec3 uTeinte; uniform float uId, uRimF, uGlow, uCos; uniform vec4 uEtat; // uEtat : flash, gel, brûle, dissout
#ifdef EQUIPE
uniform vec3 uEq;
#endif
#ifdef CARTE
uniform sampler2D tCarte;
#endif
#ifdef INST
varying vec4 vI; // brûlure, dégâts, ton, équipe
#endif
#ifdef SBIRE
varying vec4 vVie;
#endif
#ifdef COUPE
uniform vec4 uCoupe; uniform float uCoupeK;
#endif
${LUMIERE}
float bayer(vec2 p){ p=floor(mod(p,4.)); float a=mod(p.x*2.+p.y*3.+floor(p.y*.5)*1.,4.); return fract(sin(dot(p,vec2(12.989,78.233)))*43758.5453); }
void main(){
  #ifdef COUPE
  if(uCoupeK>0.){ vec2 q=abs(vP.xz-uCoupe.xy)-uCoupe.zw-1.9; if(max(q.x,q.y)<0.){ vec2 dc=normalize(uCam.xz-uHero.xz); float av=dot(vP.xz-uHero.xz,dc); float lim=7.+mix(13.,mix(2.7,.6,smoothstep(.7,1.5,av)),uCoupeK*uCoupeK*(3.-2.*uCoupeK)); if(vP.y>lim) discard;
  #ifdef INST
  if(!gl_FrontFacing){ gl_FragColor=vec4(.2,.1,.22,.5); return; }
  #endif
  } }
  #endif
  vec3 N=normalize(vN); if(!gl_FrontFacing) N=-N; vec4 k=vC;
  #ifdef CARTE
  vec4 tx=texture2D(tCarte,vU);
  #ifndef TUILE
  tx.rgb=pow(tx.rgb,vec3(.8))*1.05; { float g_=dot(tx.rgb,vec3(.33)); tx.rgb=max(vec3(0.),mix(vec3(g_),tx.rgb,1.14)); }
  #endif
  k.rgb*=tx.rgb;
  #endif
  #ifdef TUILE
  float em=smoothstep(.62,.9,tx.a), mur=smoothstep(.45,.3,tx.a); k.a=.5;
  #endif
  vec3 alb=k.rgb*uTeinte; float id=k.a;
  if(uCos>.5&&id>.395){ float l=dot(k.rgb,vec3(.32,.52,.16)), mx=max(k.r,max(k.g,k.b)), mn=min(k.r,min(k.g,k.b)); float v=clamp(l*.75+mx*.35-(mx-mn)*.08-(1.-smoothstep(.12,.3,mx-mn))*smoothstep(.66,.84,l)*.6,0.,1.); vec3 q=uCos<1.5?mix(mix(vec3(.05,.05,.16),vec3(.2,.24,.62),smoothstep(.05,.5,v)),vec3(.82,.88,1.),smoothstep(.55,.95,v)):uCos<2.5?mix(mix(vec3(.14,.02,.05),vec3(.62,.05,.1),smoothstep(.05,.42,v)),vec3(1.,.76,.28),smoothstep(.5,.85,v)):mix(mix(vec3(.2,.17,.38),vec3(.62,.6,.86),smoothstep(.05,.5,v)),vec3(1.,.97,.84),smoothstep(.45,.85,v)); float gd=.9;
  #ifdef CARTE
  { vec3 t=tx.rgb; float M=max(t.r,max(t.g,t.b)), m2=min(t.r,min(t.g,t.b)), S=(M-m2)/max(M,.01), H=(t.g-t.b)/max(M-m2,.01); float peau=step(t.b,t.g)*step(t.g,t.r)*smoothstep(.12,.2,H)*smoothstep(.78,.66,H)*smoothstep(.18,.28,S)*smoothstep(.80,.66,S)*smoothstep(.12,.22,M); gd*=1.-peau; }
  #endif
  alb=mix(k.rgb,q,gd)*uTeinte; }
  #ifdef INST
  #ifdef TUILE
  float tei=mur;
  #else
  float tei=step(.05,id)*step(id,.15);
  #endif
  if(tei>0.) alb*=mix(vec3(1.),mix(mix(vec3(1.12,.95,.8),vec3(.98,.98,1.02),step(.33,vI.z)),vec3(1.1,.82,.74),step(.66,vI.z)),.8*tei);
  float br=vI.x, gb=texture2D(tBruit,vP.xy*.13+vP.z*.11).a; float ch=smoothstep(gb*.8,gb*.8+.18,br); alb=mix(alb,vec3(.07,.05,.06),ch*.92); float brz=smoothstep(.0,.09,br-gb*.8+.03)*smoothstep(.16,.06,br-gb*.8+.03);
  #endif
  #ifdef OCCULTE
  { vec3 a=uCam,b=uHero+vec3(0.,1.1,0.); vec3 ab=b-a; float t=clamp(dot(vP-a,ab)/dot(ab,ab),0.,1.); float d=length(vP-a-ab*t); float R=1.1+1.6*t; if(t<.94&&d<R&&bayer(gl_FragCoord.xy)>smoothstep(R*.45,R,d)) discard; if(length(vP-uCam)<1.6&&bayer(gl_FragCoord.xy)<.8) discard; }
  #endif
  if(uEtat.w>0.&&texture2D(tBruit,vP.xy*.6+vP.z*.3).a<uEtat.w) discard;
  float om=getShadowMask();
  vec3 c=peindre(alb,N,vP,om,1.,uRimF);
  #ifdef SBIRE
  vec3 eq=vVie.w<.9?vec3(.86,.2,.13):vec3(.13,.36,.8); if(id>.3&&id<.4) c=peindre(eq,N,vP,om,1.,uRimF); c=mix(c,vec3(1.3,1.2,1.),step(.25,fract(vVie.w))*.75);
  #endif
  #ifdef EQUIPE
  if(id>.3&&id<.4) c=peindre(uEq,N,vP,om,1.,uRimF);
  #endif
  #ifdef TUILE
  c=mix(c,k.rgb*uTeinte*uGlow,em); if(em>.8) id=1.;
  #endif
  if(id>.985){ c=k.rgb*uTeinte*uGlow; if(uCos>2.5) c=vec3(1.4,1.3,.95)*(.8+.3*sin(uT*3.)); }
  if(uCos>2.5){ vec3 V=normalize(uCam-vP); c+=vec3(.75,.72,.95)*pow(1.-max(dot(N,V),0.),2.2)*(.55+.2*sin(uT*2.2+vP.y*3.)); }
  #ifdef INST
  c=mix(c,vec3(2.2,.7,.12),brz*(.6+.4*sin(uT*7.+vP.y*4.))); if(id>.985){ c*=1.-ch; if(vI.y>.5) c*=.12; }
  #endif
  // états : gel (bleu glacé), brûlure (braises), flash (coup reçu)
  if(uEtat.y>0.){ float g=dot(c,vec3(.3,.5,.2)); vec3 gl=mix(vec3(.16,.42,.62),vec3(.86,.98,1.),smoothstep(.1,.75,g+N.y*.25)); c=mix(c,gl,uEtat.y*.9); }
  if(uEtat.z>0.){ float e=texture2D(tBruit,vP.xy*.4-vec2(0.,uT*.5)).a; c=mix(c,vec3(1.8,.55,.1),uEtat.z*smoothstep(.5,.8,e)*.8); }
  c=mix(c,vec3(1.5,1.45,1.3),uEtat.x);
  #ifdef LUNE
  { vec3 V=normalize(uCam-vP), Lq=normalize(V+vec3(0.,.55,0.)+vec3(V.z,0.,-V.x)*.45); float nl=dot(N,Lq), gr2=texture2D(tBruit,vC.xy*3.+vP.xy*.02).b-.5; float a=smoothstep(.12,.2,nl+gr2*.1), b=smoothstep(.62,.7,nl+gr2*.1); c=alb*mix(vec3(.5,.46,.72),vec3(1.,.97,.9),a*.8+b*.2)*1.08; c+=pow(1.-max(dot(N,V),0.),3.)*vec3(.35,.4,.5); }
  gl_FragColor=vec4(c,.9725); return;
  #endif
  gl_FragColor=vec4(c,uId>0.?fract(uId+id*.37)*.97:id);
}`;

const cache = {};
export function encre(o = {}) {
  const def = {}; if (o.inst) def.INST = 1; if (o.sbire) def.SBIRE = 1; if (o.carte) def.CARTE = 1; if (o.occulte) def.OCCULTE = 1; if (o.vent) def.VENT = 1; if (o.bete) def.BETE = 1; if (o.nage) def.NAGE = 1; if (o.equipe) def.EQUIPE = 1; if (o.lune) def.LUNE = 1; if (o.coupe) def.COUPE = 1; if (o.tuile) { def.TUILE = 1; def.CARTE = 1; }
  const m = new THREE.ShaderMaterial({ vertexShader: SOMMET, fragmentShader: FRAGMENT, defines: def, lights: true, vertexColors: o.vc !== false, side: o.double ? THREE.DoubleSide : THREE.FrontSide,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), ...U, uTeinte: { value: new THREE.Color(o.teinte || '#ffffff') }, uId: { value: o.id || 0 }, uRimF: { value: o.rim ?? .25 }, uGlow: { value: o.glow ?? 1 }, uCos: { value: 0 }, uEtat: { value: new THREE.Vector4(0, 0, 0, 0) }, uEpais: { value: 0 }, tCarte: { value: o.carte || o.tuile || null }, uVie: { value: new THREE.Vector4() }, uPiv: { value: new THREE.Vector4(...(o.bete || [0, 0, 0, 0])) }, uEq: { value: new THREE.Color(...(o.equipe || [1, 1, 1])) } } });
  m.blending = THREE.NoBlending; return m;
}
