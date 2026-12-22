// Moteur d'effets : tout est groupé par lots pour rester léger (un appel de dessin par famille).
import * as THREE from '../../vendor/three.module.min.js';
import { FX, PROF, G } from './rendu.js';
import { U, NL } from './encre.js';
const PM = { transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
const rnd = Math.random, _c = new THREE.Color(), _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _e = new THREE.Euler();
export const coul = c => (typeof c === 'string' ? [...new THREE.Color(c).convertLinearToSRGB().toArray()] : c);
const cc = new Map(); export const C = c => { if (typeof c !== 'string') return c; let v = cc.get(c); if (!v) { const n = parseInt(c.slice(1), 16); v = [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; cc.set(c, v); } return v; };
export const F = { point: 0, trait: 1, fumee: 2, flamme: 3, etoile: 4, anneau: 5, eclat: 6, goutte: 7, carte: 8, petale: 9, encre: 10, croix: 11 };

const PV = `attribute vec4 a0,a1,a2,a3,a4; varying vec2 u; varying vec4 vc; varying vec4 vd; varying float vz; uniform float uT; void main(){ float ag=uT-a0.w, k=ag/a1.w; u=position.xy; if(ag<0.||k>=1.){ gl_Position=vec4(2.,2.,2.,1.); return; } float dr=max(a3.w,.001); float e=(1.-exp(-dr*ag))/dr; vec3 p=a0.xyz+a1.xyz*e+vec3(0.,-.5*a3.z*ag*ag,0.); if(a3.z>0.&&p.y<.04) p.y=.04; vec3 v=a1.xyz*exp(-dr*ag)+vec3(0.,-a3.z*ag,0.); float s=mix(a3.x,a3.y,1.-pow(1.-k,2.)); vec4 mv=viewMatrix*vec4(p,1.); float a=a4.x+a4.y*ag; vec2 q; if(a4.z>0.){ vec3 vv=(viewMatrix*vec4(v,0.)).xyz; vec2 d=vv.xy; float l=length(d); d=l>.001?d/l:vec2(0.,1.); q=d*position.y*s*(1.+a4.z*min(l*.12,4.))+vec2(-d.y,d.x)*position.x*s; } else { float c=cos(a),n=sin(a); q=vec2(position.x*c-position.y*n,position.x*n+position.y*c)*s; } mv.xy+=q; vz=-mv.z; vc=vec4(a2.rgb,a4.w); vd=vec4(k,a2.w,fract(a0.w*13.7+a4.x),s); gl_Position=projectionMatrix*mv; }`;
const PF = `varying vec2 u; varying vec4 vc; varying vec4 vd; varying float vz; uniform sampler2D tBruit; ${PROF}
void main(){ float k=vd.x, f=floor(vd.y+.5), r=length(u), a=0., fin=1.-smoothstep(.6,1.,k); vec3 c=vc.rgb; vec2 q=u;
 if(f<.5){ a=pow(max(0.,1.-r),1.6)*fin; c*=1.+a*1.2; }
 else if(f<1.5){ a=smoothstep(1.,.0,abs(u.x)*(1.6+abs(u.y)*2.))*smoothstep(1.,.5,abs(u.y))*fin; c*=1.5; }
 else if(f<2.5){ float n=texture2D(tBruit,u*.1+vd.z*3.+k*.05).a; float d=r+(n-.5)*.9+k*.3; a=smoothstep(.8,.7,d)*(1.-smoothstep(.35,1.,k))*.92; float o=smoothstep(.66,.73,d); float h=smoothstep(-.5,.6,u.y+(n-.5)*1.4+u.x*.3); c=mix(c*.72,c*1.05,step(.5,h)); c=mix(c,c*.3+vec3(.03,.0,.06),o*.6); }
 else if(f<3.5){ float n=texture2D(tBruit,vec2(u.x*.25+vd.z*5.,u.y*.2-k*.9)).a; float w=.62*(1.-smoothstep(-.3,1.,u.y))+.02; float d=abs(u.x+(n-.5)*.6*(u.y+1.))/max(w,.01); a=smoothstep(1.,.86,d)*smoothstep(-1.,-.6,u.y)*step(k,.96-n*.4*(u.y*.5+.5)); c=mix(vec3(1.6,1.25,.55),c*1.25,smoothstep(.25,.6,d+k*.5)); c=mix(c,c*vec3(.55,.2,.15),smoothstep(.75,.95,d)); }
 else if(f<4.5){ float d=pow(abs(u.x),.55)+pow(abs(u.y),.55); a=smoothstep(1.,.8,d)*fin; c*=1.6; }
 else if(f<5.5){ a=smoothstep(.12*(1.-k)+.02,.0,abs(r-.86))*fin; c*=1.4; }
 else if(f<6.5){ q=vec2(u.x*(1.2+vd.z),u.y); a=step(abs(q.x)*1.4+abs(u.y+q.x*.4),.9)*fin; c*=mix(.6,1.25,step(0.,u.x+u.y*.3)); }
 else if(f<7.5){ float d=length(vec2(u.x*1.5,u.y+max(0.,u.y)*.5)); a=smoothstep(.8,.68,d)*(1.-smoothstep(.85,1.,k)); c=mix(c,vec3(1.1),smoothstep(.35,.2,length(u-vec2(-.15,.1)))); }
 else if(f<8.5){ float fl=abs(cos(k*18.+vd.z*9.)); q.x=u.x/max(.12,fl); a=step(abs(q.x),.62)*step(abs(u.y),.9)*fin; float l=step(abs(q.x)+abs(u.y)*.7,.42); c=mix(vec3(1.,.96,.88),c,l); }
 else if(f<9.5){ float d=length(vec2(u.x*2.2,u.y)); a=smoothstep(.92,.8,d+u.y*.12)*fin; c*=mix(.8,1.2,step(0.,u.x)); }
 else if(f<10.5){ float n=texture2D(tBruit,u*.3+vd.z*7.).a; a=smoothstep(.75,.66,r+(n-.5)*.9)*fin; }
 else { a=(smoothstep(.2,.1,abs(u.x))*step(abs(u.y),.8)+smoothstep(.2,.1,abs(u.y))*step(abs(u.x),.8))*fin; a=min(a,1.); c*=1.3; }
 a*=devant(vz,f==2.?1.:.35)*smoothstep(.8,f==2.?2.5+vd.w*2.6:2.6,vz); if(a<.004) discard; gl_FragColor=vec4(c*a,a*(1.-vc.a)); }`;

const COMMUN = `attribute vec4 iC,iP,iR; varying vec4 vC,vP,vR; varying vec2 vU; varying vec3 vW,vN; varying float vz;`;
const LV = pre => `${COMMUN} uniform float uT; ${pre || ''} void main(){ vC=iC; vP=iP; vR=iR; vU=uv; vec3 p=position; vec3 n=normal; ${pre ? 'deforme(p,n);' : ''} vec4 w=modelMatrix*instanceMatrix*vec4(p,1.); vW=w.xyz; vN=normalize(mat3(instanceMatrix)*n); vec4 mv=viewMatrix*w; vz=-mv.z; gl_Position=projectionMatrix*mv; }`;
const LF = corps => `${COMMUN.replace('attribute vec4 iC,iP,iR;', '')} uniform sampler2D tBruit; uniform float uT; uniform vec3 uCam; ${PROF}
float br(vec2 p){ return texture2D(tBruit,p).a; } void main(){ vec3 c=vC.rgb; float a=vC.a, k=vP.y; float m=floor(vP.x+.5); float add=vR.x; ${corps} a=clamp(a,0.,1.); if(a<.004) discard; gl_FragColor=vec4(c*a,a*(1.-add)); }`;

class Lot { // famille d'objets instanciés
  constructor(scene, geo, vs, fs, max, ordre = 0, cote = THREE.DoubleSide) {
    this.max = max; this.l = []; const g = geo.clone(); this.A = ['iC', 'iP', 'iR'].map(n => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; });
    this.im = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: fs, uniforms: { ...FX, uCam: U.uCam }, side: cote, ...PM }), max); this.im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.im.frustumCulled = false; this.im.count = 0; this.im.renderOrder = ordre; scene.add(this.im);
  }
  // o : x,y,z,  sx,sy,sz,  rx,ry,rz,  c,a,  mode, d (durée), p1..p4, add, f(o,k,dt)
  met(o) { if (this.l.length >= this.max) this.l.shift(); o.t = 0; o.d ??= 1; o.a ??= 1; o.a0 = o.a; o.k = 0; o.c = C(o.c || [1, 1, 1]); o.sx ??= 1; o.sy ??= o.sx; o.sz ??= o.sx; o.y ??= 0; this.l.push(o); return o; }
  maj(dt) {
    let n = 0; const M = this.im.instanceMatrix.array, [c, p, r] = this.A.map(a => a.array); for (const o of this.l) {
      o.t += dt; if (o.t < 0) { this.l[n++] = o; continue; } o.k = Math.min(1, o.t / o.d); if (o.fin || (o.t >= o.d && !o.reste)) { o.mort = 1; continue; } if (o.f && o.f(o, o.k, dt) === false) { o.mort = 1; continue; } this.l[n++] = o; }
    this.l.length = n; let i = 0; for (const o of this.l) { if (o.t < 0) continue; if (o.m) o.m.toArray(M, i * 16); else { _q.setFromEuler(_e.set(o.rx || 0, o.ry || 0, o.rz || 0, 'YXZ')); _m.compose(_p.set(o.x, o.y, o.z), _q, _s.set(o.sx, o.sy, o.sz)).toArray(M, i * 16); } const j = i * 4; c[j] = o.c[0]; c[j + 1] = o.c[1]; c[j + 2] = o.c[2]; c[j + 3] = o.a; p[j] = o.mode || 0; p[j + 1] = o.k; p[j + 2] = o.p1 || 0; p[j + 3] = o.p2 || 0; r[j] = o.add ?? 1; r[j + 1] = o.p3 || 0; r[j + 2] = o.p4 || 0; r[j + 3] = o.gr ??= rnd() * 10; i++; }
    this.im.count = i; this.im.visible = i > 0; if (i) { this.im.instanceMatrix.needsUpdate = true; this.A.forEach(a => a.needsUpdate = true); }
  }
}

// ---- disques au sol : 0 alerte, 1 cercle magique, 2 onde de choc, 3 halo, 4 rosace, 5 fissures, 6 anneau de sélection, 7 ligne de visée (rectangle), 8 cône
const DISQUE = `vec2 q=vU*2.-1.; float r=length(q), an=atan(q.y,q.x); float t=uT+vR.w;
 if(m<.5){ if(r>1.) discard; float b=smoothstep(.06,.03,abs(r-.965)); float re=smoothstep(k,k-.02,r)*.32; float h=smoothstep(.45,.5,abs(fract((q.x+q.y)*vP.z*1.1-t*.4)-.5))*.18; a*=max(b,max(re,.10+h)); c*=1.+b*.5; }
 else if(m<1.5){ if(r>1.) discard; float o=smoothstep(0.,.12,k)*smoothstep(1.,.82,k); float a1=an+t*.7, a2=an-t*1.1; float l=smoothstep(.022,.008,abs(r-.95))+smoothstep(.016,.006,abs(r-.88))+smoothstep(.018,.006,abs(r-.55))+smoothstep(.014,.005,abs(r-.5)); float n1=vP.z>0.?vP.z:6.; float et=abs(cos(a1*n1*.5)); l+=smoothstep(.03,.0,abs(r-mix(.55,.88,et)))*step(.5,r)*step(r,.9); float gl=step(.905,r)*step(r,.935)*step(.35,fract(an*9.549*2.+floor(t*2.)*.1)); l+=gl*.8; float pt=length(vec2(fract(a2*n1/6.2832)-.5,(r-.72)*6.)); l+=smoothstep(.12,.07,abs(pt-.22)); l+=smoothstep(.03,.0,abs(r-.32*(1.+.35*cos(a2*n1))))*step(r,.5); a*=clamp(l,0.,1.)*o; a+=vC.a*.12*(1.-r)*o; c*=1.35; }
 else if(m<2.5){ float w=.32*(1.-k)+.03; float n=br(vec2(an*.8,k*.3+vR.w))*.16; float d=abs(r-.86+n*.6); a*=smoothstep(w,.0,d)*(1.-k*k)*step(r,1.)*.8; c*=1.05; }
 else if(m<3.5){ a*=pow(max(0.,1.-r),1.5)*(1.-k*k); }
 else if(m<4.5){ if(r>1.) discard; float o=smoothstep(0.,.1,k)*smoothstep(1.,.9,k); float g=smoothstep(0.,.25,k); r/=g; if(r>1.) discard; float s=12.; float f=fract(an*s/6.2832+.5)-.5; float pe=smoothstep(.02,.0,abs(length(vec2(f*1.6,(r-.72)*2.4))-.33)); float pe2=smoothstep(.02,.0,abs(length(vec2((fract(an*s/6.2832)-.5)*1.5,(r-.42)*2.6))-.3)); float l=pe+pe2+smoothstep(.015,.0,abs(r-.97))+smoothstep(.012,.0,abs(r-.2))+smoothstep(.02,.0,abs(f)*r)*step(.2,r)*.5; vec3 v=.55+.45*cos(vec3(0.,2.1,4.2)+floor(an*s/6.2832+.5)*1.7+floor(r*4.)*2.1+t*.4); c=mix(c*v*1.25+.12,vec3(1.6,1.35,.7),clamp(l,0.,1.)); a*=(.52+.48*clamp(l,0.,1.))*o; }
 else if(m<5.5){ if(r>1.) discard; float n=br(q*.21+vR.w), n2=br(q*.5+vR.w*2.); float cr=smoothstep(.028,.0,abs(fract(n*4.)-.5)*(.4+r)) + smoothstep(.02,.0,abs(fract(an*1.9+n2*.7)-.5)*r)*step(.12,r); a*=clamp(cr,0.,1.)*smoothstep(1.,.35,r+n2*.4)*(1.-smoothstep(.6,1.,k)); }
 else if(m<6.5){ if(r>1.) discard; float l=smoothstep(.08,.04,abs(r-.9)); l*=.55+.45*step(.35,fract(an*1.273+t*.25)); a*=l+.1*(1.-r); }
 else if(m<7.5){ vec2 w=vec2(q.x,vU.y); float b=smoothstep(.9,.97,abs(q.x))+smoothstep(.985,1.,vU.y); float fl=smoothstep(.1,.0,abs(fract(vU.y*vP.z*.35-abs(q.x)*.4-t*1.2)-.5))*.5; a*=(max(b*.8,.16+fl*.35))*smoothstep(0.,.08,vU.y); }
 else { float r2=length(vec2(q.x,q.y+1.))*.5; float a2=abs(atan(q.x,q.y+1.)); if(r2>1.||a2>vP.z) discard; float b=max(smoothstep(.97,.99,r2),smoothstep(vP.z-.03,vP.z,a2)); a*=max(b*.8,.18); }`;
// ---- sphères : 0 soleil, 1 bulle d'eau, 2 trou noir, 3 lumière, 4 onde sphérique, 5 bouclier, 6 bonbon, 7 orage
const SPHERE = `vec3 V=normalize(uCam-vW), N=normalize(vN); float f=max(0.,dot(V,N)); vec2 q=vU*vec2(2.,1.); float t=uT*.35+vR.w;
 if(m<.5){ float n=br(q*.7+vec2(t*.35,-t*.2))*.6+br(q*1.7-t*.4)*.4; float b=smoothstep(.36,.62,n); c=mix(c*vec3(.95,.35,.12),mix(c*1.6,vec3(2.2,1.9,.95),b*.7),b); c+=vec3(1.4,.6,.1)*pow(1.-f,3.); a*=smoothstep(0.,.18,f+n*.2); }
 else if(m<1.5){ float n=br(q*.5+t*.3), n2=br(q*.5+.33-t*.25); float l=smoothstep(.05,.0,abs(n-n2)); float e=pow(1.-f,2.2); c=mix(c,vec3(.9,1.1,1.1),clamp(e*1.2+l*.7,0.,1.)); vec3 R=reflect(-V,N); float s=smoothstep(.86,.93,dot(R,normalize(vec3(.4,.8,.4)))); c+=s*1.2; a*=clamp(.16+e*.85+l*.35+s,0.,1.); }
 else if(m<2.5){ float e=pow(1.-f,1.6); float n=br(vec2(atan(N.z,N.x)*.5+t*2.,N.y*.7)); c=mix(vec3(.0,.0,.02),c*2.4,smoothstep(.45,.95,e+n*.25)); a*=1.; }
 else if(m<3.5){ c=mix(c*1.1,vec3(2.,1.9,1.6),pow(f,1.5)); a*=smoothstep(0.,.7,f); }
 else if(m<4.5){ float n=br(q*1.2+vR.w); float e=pow(1.-f,2.4)+.05; a*=e*(1.-k)*(1.2+n); c*=1.8; }
 else if(m<5.5){ float e=pow(1.-f,2.); vec2 h=vec2(q.x*16.+floor(vU.y*14.)*.5*mod(floor(vU.y*14.),2.),vU.y*14.); float hx=smoothstep(.42,.5,max(abs(fract(h.x)-.5),abs(fract(h.y)-.5))); a*=clamp(e*.9+hx*.28*(.4+.6*br(q*.4-t)),0.,1.); c*=1.25; }
 else if(m<6.5){ float s=step(.5,fract((vU.x+vU.y*.8)*5.+t*.6)); c=mix(c,vec3(1.2,1.12,1.05),s); c*=.6+.5*f; c+=pow(1.-f,3.)*.6; }
 else { float n=br(q+floor(uT*15.)*.31), n2=br(q+floor(uT*15.)*.77+.5); float l=smoothstep(.03,.0,abs(n-n2)); c=mix(c*.6,vec3(2.2,2.2,1.6),l); a*=clamp(l+pow(1.-f,2.)*.7+.08,0.,1.); }`;
// ---- colonnes (cylindre ouvert, uv.y vers le haut) : 0 tornade, 1 pilier de lumière, 2 rideau, 3 geyser, 4 aura, 5 mur de feu, 6 traits de vitesse
const COLV = `void deforme(inout vec3 p, inout vec3 n){ float m=floor(iP.x+.5), k=iP.y, h=uv.y; if(m<.5){ float r=.25+.75*pow(h,1.3); p.xz*=r; float a=uT*3.+h*5.+iR.w; p.x+=sin(a)*.12*(.3+h); p.z+=cos(a*.8)*.12*(.3+h); } else if(m<1.5){ p.xz*=1.; } else if(m<2.5){ float a=atan(p.z,p.x); float r=1.+.035*sin(a*46.)+.02*sin(a*17.+uT*1.5); p.xz*=r; } else if(m<3.5){ p.xz*=.55+.7*h*h+.1*sin(h*9.-uT*14.); } else if(m<4.5){ p.xz*=1.+.25*h; } else if(m<5.5){ p.xz*=1.-.15*h; } }`;
const COLONNE = `float h=vU.y, t=uT+vR.w; vec3 V=normalize(uCam-vW); float f=abs(dot(V,normalize(vec3(vN.x,0.,vN.z))));
 if(m<.5){ float n=br(vec2(vU.x*2.-t*.9-h*.6,h*.7-t*.25)), n2=br(vec2(vU.x*3.-t*1.4,h*1.3+.4)); float b=smoothstep(.45,.52,n*.65+n2*.35+(1.-f)*.12); a*=(b*.85+.12)*smoothstep(0.,.05,h)*smoothstep(1.,.8,h)*smoothstep(0.,.1,k)*smoothstep(1.,.88,k); c=mix(c*.55,c*1.25,step(.5,n2)); float o=smoothstep(.45,.47,n*.65+n2*.35+(1.-f)*.12)*smoothstep(.52,.49,n*.65+n2*.35+(1.-f)*.12); c=mix(c,vec3(.1,.08,.15),o*.6); }
 else if(m<1.5){ a*=smoothstep(2.,8.,vz)*smoothstep(1.,.0,h)*pow(f,1.6)*smoothstep(0.,.1,k)*(1.-smoothstep(.5,1.,k)); c*=1.5; }
 else if(m<2.5){ float an=vU.x*6.2832; float pl=sin(an*46.+sin(h*3.)*.4); vec3 r=mix(c*.42,c*1.15,smoothstep(-.6,.8,pl)); float ba=smoothstep(.055,.05,h)+smoothstep(.012,.006,abs(h-.075)); r=mix(r,vec3(1.1,.8,.3)*(.7+.4*pl),clamp(ba,0.,1.)); float fe=smoothstep(.93,.94,h-.03*abs(sin(an*10.))); r=mix(r,vec3(1.1,.8,.3),fe); float ou=smoothstep(0.,.14,k)*smoothstep(1.,.88,k); float vi=1.-ou; if(h<vi) discard; float pr=smoothstep(2.,9.,vz); c=r; a*=.94*mix(.25,1.,pr); }
 else if(m<3.5){ float n=br(vec2(vU.x*2.,h*.8-t*1.5)); a*=smoothstep(.3,.42,n+(.5-h)*.35)*smoothstep(1.,.75,h+k*.5)*(1.-smoothstep(.7,1.,k)); c=mix(c,vec3(1.1),step(.62,n+h*.12)); }
 else if(m<4.5){ float n=br(vec2(vU.x*3.,h*.5-t*.7)); a*=smoothstep(.0,.1,h)*pow(1.-h,1.4)*(.35+.9*smoothstep(.45,.7,n))*(1.-smoothstep(.7,1.,k)); c*=1.3; }
 else if(m<5.5){ float n=br(vec2(vU.x*4.,h*.6-t*1.1)); float g=n+(.62-h); a*=smoothstep(.42,.52,g)*(1.-smoothstep(.8,1.,k)); c=mix(c,vec3(2.,1.6,.6),smoothstep(.65,.95,g)); }
 else { float n=br(vec2(vU.x*9.,h*.15-t*2.)); a*=smoothstep(.62,.7,n)*smoothstep(0.,.3,h)*smoothstep(1.,.6,h)*(1.-k); }`;

export class Effets {
  constructor(scene, dur = 1) {
    this.scene = scene; this.N = Math.round(5200 * dur); const q = new THREE.PlaneGeometry(2, 2), g = this.pg = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); this.pa = [0, 1, 2, 3, 4].map(i => { const a = new THREE.InstancedBufferAttribute(new Float32Array(this.N * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute('a' + i, a); return a; }); this.pa[0].array.fill(-99); this.pa[1].array.fill(.001); g.instanceCount = this.N; this.pi = 0; this.pn = 0;
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader: PV, fragmentShader: PF, uniforms: FX, ...PM })); m.frustumCulled = false; m.renderOrder = 5; scene.add(m); this.dens = dur;
    this.sol = new Lot(scene, new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), LV(), LF(DISQUE), 90, 0); this.sph = new Lot(scene, new THREE.SphereGeometry(1, 28, 18), LV(), LF(SPHERE), 60, 3, THREE.FrontSide); this.col = new Lot(scene, new THREE.CylinderGeometry(1, 1, 1, 64, 14, true).translate(0, .5, 0), LV(COLV), LF(COLONNE), 40, 2);
    this.rubans(); this.lumi = []; this.taches = []; this.secousse = 0; this.t = 0; this.grades = [];
  }
  // particule : p(position) v(vitesse) d(durée) c(couleur) f(forme) s0,s1(tailles) g(gravité) r(frein) rot,vr,etire,add
  part(x, y, z, vx, vy, vz, d, c, f, s0, s1 = 0, g = 0, r = 0, add = f === 3 ? .3 : 1, etire = 0, rot = rnd() * 6.28, vr = 0, retard = 0) {
    const i = this.pi * 4, [A, B, D, E, H] = this.pa; c = C(c); A.array[i] = x; A.array[i + 1] = y; A.array[i + 2] = z; A.array[i + 3] = this.t + retard; B.array[i] = vx; B.array[i + 1] = vy; B.array[i + 2] = vz; B.array[i + 3] = d; D.array[i] = c[0]; D.array[i + 1] = c[1]; D.array[i + 2] = c[2]; D.array[i + 3] = f; E.array[i] = s0; E.array[i + 1] = s1; E.array[i + 2] = g; E.array[i + 3] = r; H.array[i] = rot; H.array[i + 1] = vr; H.array[i + 2] = etire; H.array[i + 3] = add; this.pi = (this.pi + 1) % this.N; this.pn++;
  }
  // gerbe : n particules en boule/anneau/jet
  gerbe(o) { const n = Math.max(1, Math.round(o.n * this.dens)), cs = Array.isArray(o.c) ? o.c : [o.c]; for (let i = 0; i < n; i++) { const a = rnd() * 6.283, u = o.plat ? rnd() * .3 : Math.acos(1 - rnd() * (o.demi === false ? 2 : 1)), sn = o.plat ? 1 : Math.sin(u), cs2 = o.plat ? rnd() * .35 : Math.cos(u), v = (o.v || 4) * (.35 + rnd() * .85); let vx = Math.cos(a) * sn * v, vy = cs2 * v * (o.haut ?? 1), vz = Math.sin(a) * sn * v; if (o.dx !== undefined) { const e = o.ecart ?? .35; vx = o.dx * v + (rnd() - .5) * e * v; vz = o.dz * v + (rnd() - .5) * e * v; vy = (o.dy || 0) * v + (rnd() - .5) * e * v; } const R = (o.r || 0) * Math.sqrt(rnd()), b = rnd() * 6.283; this.part(o.x + Math.cos(b) * R, (o.y ?? .6) + (o.h || 0) * rnd(), o.z + Math.sin(b) * R, vx, vy, vz, (o.d || .7) * (.55 + rnd() * .7), cs[(rnd() * cs.length) | 0], o.f ?? 0, (o.s || .2) * (.6 + rnd() * .8), (o.s1 ?? 0) * (.6 + rnd() * .8), o.g || 0, o.fr ?? 1.5, o.add ?? 1, o.etire || 0, undefined, (rnd() - .5) * (o.vr || 0), (o.etale || 0) * rnd()); } }
  // ---- rubans et éclairs : une seule géométrie reconstruite à chaque image
  rubans() { const M = this.RM = 5200; this.rp = new Float32Array(M * 3); this.rc = new Float32Array(M * 4); this.ru = new Float32Array(M * 3); const g = this.rg = new THREE.BufferGeometry(), at = (n, a, k) => { const b = new THREE.BufferAttribute(a, k); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, b); }; at('position', this.rp, 3); at('col', this.rc, 4); at('u', this.ru, 3);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader: 'attribute vec4 col; attribute vec3 u; varying vec4 vc; varying vec3 vu; varying float vz; void main(){ vc=col; vu=u; vec4 m=viewMatrix*vec4(position,1.); vz=-m.z; gl_Position=projectionMatrix*m; }', fragmentShader: `varying vec4 vc; varying vec3 vu; varying float vz; uniform sampler2D tBruit; uniform float uT; ${PROF} void main(){ float b=abs(vu.x); vec3 c=vc.rgb; float a=vc.a; if(vu.z<.5){ float n=texture2D(tBruit,vec2(vu.y*.35-uT*.6,vu.x*.2)).a; a*=smoothstep(1.,.35,b+n*.35*vu.y); c=mix(c,c*1.5+.35,smoothstep(.5,.0,b)); } else if(vu.z<1.5){ float k=smoothstep(1.,.0,b); a*=k; c=mix(c,vec3(2.4),smoothstep(.45,.1,b)); } else { a*=smoothstep(1.,.86,b); c=mix(c*.7,c*1.25,step(.2,vu.x)); c=mix(c,vec3(.12,.05,.12),smoothstep(.74,.86,b)*.8); } a*=devant(vz,.2); if(a<.004) discard; float add=vu.z>1.5?0.:1.; gl_FragColor=vec4(c*a,a*(1.-add)); }`, uniforms: FX, side: THREE.DoubleSide, ...PM })); m.frustumCulled = false; m.renderOrder = 4; this.scene.add(m); this.tr = []; this.ecl = []; }
  // trainée attachée à une fonction de position
  trainee(o) { o.pts = []; o.t = 0; o.c = C(o.c); o.l ??= .3; o.w ??= .3; this.tr.push(o); return o; }
  // éclair entre deux points (tableaux [x,y,z]) ; o.w largeur, o.d durée, o.amp zigzag, o.br branches
  eclair(a, b, o = {}) { this.ecl.push({ a, b, t: 0, d: o.d || .22, w: o.w || .16, c: C(o.c || '#ffe97a'), amp: o.amp ?? .12, n: o.n || 12, g: rnd() * 99, br: o.br || 0, k: 0, fa: o.fa, fb: o.fb, mode: o.mode ?? 1, sag: o.sag || 0 }); }
  construis(cam) {
    let n = 0; const P = this.rp, K = this.rc, W = this.ru, M = this.RM - 8, cx = cam.position.x, cy = cam.position.y, cz = cam.position.z;
    const bande = (pts, w, c, a, mode, eff) => { const m = pts.length; for (let i = 0; i < m - 1 && n < M; i++) { for (const [k, s] of [[i, -1], [i, 1], [i + 1, -1], [i + 1, -1], [i, 1], [i + 1, 1]]) { const p = pts[k], q = pts[Math.min(m - 1, k + 1)], r = pts[Math.max(0, k - 1)]; let tx = q[0] - r[0], ty = q[1] - r[1], tz = q[2] - r[2]; const vx = cx - p[0], vy = cy - p[1], vz = cz - p[2]; let nx = ty * vz - tz * vy, ny = tz * vx - tx * vz, nz = tx * vy - ty * vx; const l = Math.hypot(nx, ny, nz) || 1, f = k / (m - 1), ww = w * (eff ? Math.pow(f, .7) : 1) * s / l; const j = n * 3; P[j] = p[0] + nx * ww; P[j + 1] = p[1] + ny * ww; P[j + 2] = p[2] + nz * ww; W[j] = s; W[j + 1] = 1 - f; W[j + 2] = mode; const h = n * 4; K[h] = c[0]; K[h + 1] = c[1]; K[h + 2] = c[2]; K[h + 3] = a * (eff ? f : 1); n++; } } };
    for (const o of this.tr) if (o.pts.length > 1) bande(o.pts, o.w, o.c, o.a ?? .9, o.mode || 0, true);
    for (const e of this.ecl) { const A = e.fa ? e.fa() : e.a, B = e.fb ? e.fb() : e.b; if (!A || !B) continue; const s = Math.floor(this.t * 24) * 1.7 + e.g, L = Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]), pts = [], h = i => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5; return x - Math.floor(x) - .5; }; for (let i = 0; i <= e.n; i++) { const f = i / e.n, z = e.amp * L * Math.sin(f * 3.1416) * 1.4, zz = e.mode === 2 ? 0 : z; pts.push([A[0] + (B[0] - A[0]) * f + h(i) * zz, A[1] + (B[1] - A[1]) * f + h(i + 50) * zz - e.sag * Math.sin(f * 3.1416), A[2] + (B[2] - A[2]) * f + h(i + 90) * zz]); } const al = e.mode === 2 ? 1 : 1 - e.k * e.k; bande(pts, e.w, e.c, al, e.mode); for (let b = 0; b < e.br; b++) { const i = 2 + Math.floor((h(b + 7) + .5) * (e.n - 4)), p = pts[i], q = []; for (let j = 0; j < 5; j++) q.push([p[0] + h(b * 9 + j) * L * .1 * j * .7, p[1] + (h(b * 5 + j) - .15) * L * .09 * j, p[2] + h(b * 3 + j + 40) * L * .1 * j * .7]); bande(q, e.w * .5, e.c, al * .8, 1); } }
    this.rg.setDrawRange(0, n); for (const a in this.rg.attributes) { const b = this.rg.attributes[a]; b.clearUpdateRanges?.(); b.addUpdateRange?.(0, n * b.itemSize); b.needsUpdate = true; }
  }
  // ---- lumières, secousses, ambiance
  lum(x, y, z, r, c, d = .4, i = 1, o = {}) { const l = { x, y, z, r, c: C(c), d, i, t: 0, ...o }; this.lumi.push(l); return l; }
  secoue(f, x, z) { const d = x === undefined ? 0 : Math.hypot(x - U.uHero.value.x, z - U.uHero.value.z); this.secousse = Math.min(1.6, Math.max(this.secousse, f * Math.max(0, 1 - d / 34))); }
  choc(f = 1, d = .09, c = '#ff2a1a') { this.chocs = { t: 0, d, f }; G.uChocC.value.setRGB(...C(c)); }
  grade(c, expo, d, monte = .15) { this.grades.push({ c: C(c), expo, d, t: 0, monte }); }
  apres(d, f) { this.taches.push({ t: this.t + d, f }); }
  pendant(d, f) { this.taches.push({ t: this.t, fin: this.t + d, f, deb: this.t, d }); }
  maj(dt, cam, base) {
    this.t = U.uT.value; for (let i = this.taches.length - 1; i >= 0; i--) { const a = this.taches[i]; if (a.fin) { if (this.t >= a.fin || a.f((this.t - a.deb) / a.d, dt) === false) this.taches.splice(i, 1); } else if (this.t >= a.t) { this.taches.splice(i, 1); a.f(); } }
    this.sol.maj(dt); this.sph.maj(dt); this.col.maj(dt); if (this.pn) { this.pa.forEach(a => a.needsUpdate = true); this.pn = 0; }
    for (let i = this.tr.length - 1; i >= 0; i--) { const o = this.tr[i]; o.t += dt; const p = o.fin ? null : o.p(); if (p) { const l = o.pts.at(-1); if (!l || Math.hypot(p[0] - l[0], p[1] - l[1], p[2] - l[2]) > .12) o.pts.push([p[0], p[1], p[2], this.t]); else { l[0] = p[0]; l[1] = p[1]; l[2] = p[2]; } } else o.fin = true; while (o.pts.length && this.t - o.pts[0][3] > o.l) o.pts.shift(); if (o.pts.length > 40) o.pts.shift(); if (o.fin && o.pts.length < 2) this.tr.splice(i, 1); }
    for (let i = this.ecl.length - 1; i >= 0; i--) { const e = this.ecl[i]; e.t += dt; e.k = e.t / e.d; if (e.k >= 1) this.ecl.splice(i, 1); } this.construis(cam);
    // lampes : les huit plus utiles
    const L = []; for (let i = this.lumi.length - 1; i >= 0; i--) { const l = this.lumi[i]; l.t += dt; if (l.fin || (l.t > l.d && !l.reste)) { this.lumi.splice(i, 1); continue; } if (l.f) l.f(l); const k = l.reste ? 1 : 1 - Math.pow(l.t / l.d, 1.5), v = l.i * k * (l.vac ? .85 + .15 * Math.sin(this.t * 13 + l.x) : 1); L.push([l, v, v * l.r / (3 + Math.hypot(l.x - U.uHero.value.x, l.z - U.uHero.value.z))]); } for (const b of base || []) { const d = Math.hypot(b[0] - U.uHero.value.x, b[2] - U.uHero.value.z); if (d < 26) L.push([{ x: b[0], y: b[1], z: b[2], r: 7, c: [1, .62, .28] }, .75, .22 / (1 + d * .06)]); } L.sort((a, b) => b[2] - a[2]); for (let i = 0; i < NL; i++) { const q = L[i]; if (q) { U.uLampe.value[i].set(q[0].x, q[0].y, q[0].z, q[0].r); U.uLampeC.value[i].setRGB(q[0].c[0] * q[1], q[0].c[1] * q[1], q[0].c[2] * q[1]); } else U.uLampe.value[i].set(0, -99, 0, .1); }
    this.secousse *= Math.exp(-dt * 6.5); if (this.chocs) { this.chocs.t += dt; G.uChoc.value = this.chocs.t < this.chocs.d ? this.chocs.f : 0; if (this.chocs.t >= this.chocs.d) this.chocs = null; }
    let r = 1, g = 1, b = 1, e = 1; for (let i = this.grades.length - 1; i >= 0; i--) { const q = this.grades[i]; q.t += dt; if (q.t > q.d) { this.grades.splice(i, 1); continue; } const k = Math.min(1, q.t / q.monte) * Math.min(1, (q.d - q.t) / Math.max(.01, q.d * .45)); r *= 1 + (q.c[0] - 1) * k; g *= 1 + (q.c[1] - 1) * k; b *= 1 + (q.c[2] - 1) * k; e *= 1 + (q.expo - 1) * k; } this.gr = [r, g, b, e];
  }
}
