// Chaîne de rendu : scène (couleur + profondeur) → effets lumineux → halos → impression (encre, papier, territoires).
import * as THREE from '../../vendor/three.module.min.js';
import { U } from './encre.js';
const PLEIN = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }';
const quad = new THREE.Mesh(new THREE.BufferGeometry(), null); quad.geometry.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); quad.geometry.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2)); quad.frustumCulled = false;
const sceneQ = new THREE.Scene(); sceneQ.add(quad); const camQ = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
export const ND = 3; // territoires affichés à la fois
export const FX = { tProf: { value: null }, uPV: { value: new THREE.Vector2(.1, 500) }, uRes: { value: new THREE.Vector2(1, 1) }, uT: U.uT, tBruit: U.tBruit, uHero: U.uHero }; // partagé avec les effets
export const PROF = /*glsl*/`uniform sampler2D tProf; uniform vec2 uPV,uRes; float lin(float z){ return uPV.x*uPV.y/(uPV.y-z*(uPV.y-uPV.x)); } float devant(float z,float doux){ float d=lin(texture2D(tProf,gl_FragCoord.xy/uRes).x); return clamp((d-z)/doux,0.,1.); }`;

export const G = { // réglages d'impression, animés par la partie
  tProf: { value: null }, tScene: { value: null }, tVue: { value: null }, uVueK: { value: 1 }, tFx: { value: null }, tB1: { value: null }, tB2: { value: null }, tBruit: U.tBruit, uT: U.uT, uPV: FX.uPV, uPix: { value: new THREE.Vector2() }, uInv: { value: new THREE.Matrix4() }, uCam: U.uCam,
  uEncre: { value: new THREE.Color('#1a1330') }, uTrait: { value: 1.15 }, uBrume: { value: new THREE.Color('#6d4a78') }, uBrume2: { value: new THREE.Color('#e08a5a') }, uDist: { value: 95 }, uTeinte: { value: new THREE.Color(1, 1, 1) }, uSat: { value: 1.08 }, uExpo: { value: 1 }, uChoc: { value: 0 }, uChocC: { value: new THREE.Color('#ff2a1a') }, uVig: { value: .32 }, uAberr: { value: 0 }, uRadial: { value: 0 }, uCentre: { value: new THREE.Vector2(.5, .5) },
  uDom: { value: Array.from({ length: ND }, () => new THREE.Vector4(0, 0, .01, 0)) }, uDomT: { value: new Float32Array(ND) }, uLent: { value: new THREE.Vector4(0, 0, 0, 0) }, uMort: { value: 0 }, uDanger: { value: 0 }, uFade: { value: 1 }, uSang: { value: 0 }, uOnde: { value: [new THREE.Vector4(), new THREE.Vector4()] }, uLignes: { value: new THREE.Vector4() }, uGens: { value: Array.from({ length: 7 }, () => new THREE.Vector4(0, -99, 0, 0)) },
};
const IMPRESSION = /*glsl*/`
varying vec2 v; uniform sampler2D tScene,tProf,tVue,tFx,tB1,tB2,tBruit; uniform float uVueK,uT,uTrait,uDist,uSat,uExpo,uChoc,uVig,uAberr,uRadial,uMort,uDanger,uFade,uSang; uniform vec2 uPV,uPix,uCentre; uniform mat4 uInv; uniform vec3 uCam,uEncre,uBrume,uBrume2,uTeinte,uChocC; uniform vec4 uDom[${ND}]; uniform float uDomT[${ND}]; uniform vec4 uLent,uOnde[2],uLignes,uGens[7];
float lin(float z){ return uPV.x*uPV.y/(uPV.y-z*(uPV.y-uPV.x)); }
float lum(vec3 c){ return dot(c,vec3(.3,.59,.11)); }
void main(){
  vec2 uv=v; float asp=uPix.y/uPix.x; // uPix = 1/résolution
  if(uLent.w>0.){ vec2 d=uv-uLent.xy; d.x*=uPix.y/uPix.x; float r=length(d)/uLent.z; if(r<1.){ float f=pow(1.-r,2.)*uLent.w; float a=f*2.2; vec2 e=vec2(d.x*cos(a)-d.y*sin(a),d.x*sin(a)+d.y*cos(a))*(1.-f*.65); e.x/=uPix.y/uPix.x; uv=uLent.xy+e; } }
  for(int i=0;i<2;i++){ vec4 O=uOnde[i]; if(O.w>0.){ vec2 d=uv-O.xy; d.x*=uPix.y/uPix.x; float l=length(d), w=(l-O.z)/.05; vec2 n=d/max(l,.001); n.x/=uPix.y/uPix.x; uv-=n*exp(-w*w)*O.w*.035; } }
  if(uRadial>0.){ uv=mix(uv,uCentre,uRadial*.04*(texture2D(tBruit,vec2(atan(uv.y-uCentre.y,uv.x-uCentre.x)*1.3,uT*3.)).r)); }
  float z0=texture2D(tProf,uv).x; float d0=lin(z0); vec4 s=texture2D(tScene,uv);
  vec3 c=s.rgb; if(uAberr>0.){ vec2 o=(uv-.5)*uAberr*.02; c.r=texture2D(tScene,uv+o).r; c.b=texture2D(tScene,uv-o).b; }
  // --- trait d'encre
  float ep=uTrait*(1.+.6*(texture2D(tBruit,uv*7.).a-.5)); vec2 px=uPix*ep; float bord=0.;
  float dn=lin(texture2D(tProf,uv+vec2(0.,px.y)).x),ds=lin(texture2D(tProf,uv-vec2(0.,px.y)).x),de=lin(texture2D(tProf,uv+vec2(px.x,0.)).x),dw=lin(texture2D(tProf,uv-vec2(px.x,0.)).x);
  float an=texture2D(tScene,uv+vec2(0.,px.y)).a,as_=texture2D(tScene,uv-vec2(0.,px.y)).a,ae=texture2D(tScene,uv+vec2(px.x,0.)).a,aw=texture2D(tScene,uv-vec2(px.x,0.)).a;
  float c2=max(abs(dn+ds-2.*d0),abs(de+dw-2.*d0)); bord=smoothstep(.02,.05,c2/(d0*.9+1.)); float mi=max(max(abs(an-as_),abs(ae-aw)),max(abs(s.a-an),abs(s.a-ae))); bord=max(bord,smoothstep(.015,.04,mi)*.8*smoothstep(70.,20.,d0));
  bool lune=abs(s.a-.9725)<.0025; float loin=lune?0.:smoothstep(25.,120.,d0); bord*=1.-loin*.85; if(d0>uPV.y*.9) bord*=.0;
  // --- monde
  vec4 w=uInv*vec4(uv*2.-1.,z0*2.-1.,1.); vec3 P=w.xyz/w.w; vec3 dir=normalize(P-uCam);
  // --- brume d'air
  float f=1.-exp(-pow(d0/uDist,1.6)); vec3 br=mix(uBrume2,uBrume,smoothstep(-.02,.16,dir.y)); if(d0<uPV.y*.9) c=mix(c,br,lune?min(f,.12):f*.92);
  // --- brouillard : ce que personne n'éclaire pâlit et bleuit
  if(d0<uPV.y*.9&&!lune&&abs(P.x)<92.&&P.z>-34.2&&P.z<43.4&&P.y<20.){ vec2 q=(P.xz+vec2(92.,36.))/vec2(184.,80.); vec3 V=texture2D(tVue,q).rgb; float vu=P.y<5.5&&P.z>21.?V.r:P.y<12.6?V.g:V.b; if(P.y>5.5&&P.z>30.) vu=max(vu,.6); float k=(1.-smoothstep(.1,.6,vu+(texture2D(tBruit,P.xz*.08+uT*.01).a-.5)*.25))*uVueK*smoothstep(4.,9.,d0); float lg=lum(c); c=mix(c,mix(vec3(lg),c,.35)*vec3(.38,.44,.66)+vec3(.015,.02,.05),k*.86); }
  // --- territoires : l'intérieur est réimprimé dans une autre encre
  float couv=0.; for(int i=0;i<${ND};i++){ vec4 D=uDom[i]; if(D.w<=0.) continue; vec2 q=P.xz-D.xy; float r=length(q); float R=D.z*D.w; bool ciel=d0>uPV.y*.5; float dedansCam=step(length(uCam.xz-D.xy),R+2.5); float m=ciel?dedansCam:smoothstep(R,R-.25,r); if(m<=0.) continue; if(!ciel) for(int j=0;j<7;j++){ vec4 H=uGens[j]; vec3 h=P-H.xyz; if(h.y>.1&&h.y<2.5*H.w&&dot(h.xz,h.xz)<.62*H.w*H.w) m*=.22; } { float m0=m; m*=1.-.62*couv; couv=max(couv,m0); } float l=lum(c); vec3 k=c; float ty=uDomT[i]; float g=texture2D(tBruit,gl_FragCoord.xy/256.).g;
    if(ty<.5){ k=mix(vec3(.05,.03,.16),vec3(1.,.72,.45),smoothstep(.05,.9,l))*1.1; } // feu : nuit de fête
    else if(ty<1.5){ k=mix(vec3(.03,.13,.24),vec3(.55,.95,.95),smoothstep(.0,.8,l)); }
    else if(ty<2.5){ k=mix(vec3(.07,.2,.44),vec3(.84,.95,1.),smoothstep(.02,.95,l)); }
    else if(ty<3.5){ k=mix(vec3(.16,.09,.06),vec3(.98,.8,.52),smoothstep(.02,.8,l)); }
    else if(ty<4.5){ k=mix(vec3(.1,.03,.24),vec3(1.,.95,.45),smoothstep(.12,.75,l)); }
    else if(ty<5.5){ float a=atan(q.y,q.x); float tr=smoothstep(.42,.5,abs(fract(a*1.2+r*.35-uT*1.4)-.5)); k=mix(vec3(.05,.2,.2),vec3(.85,1.,.88),smoothstep(.0,.75,l))+tr*.12; }
    else if(ty<6.5){ vec2 h=gl_FragCoord.xy/7.; float p=length(fract(h)-.5); k=mix(vec3(.96,.2,.55),vec3(1.,.93,.86),step(p,.18+l*.75)); }
    else if(ty<7.5){ k=mix(vec3(.02,.01,.03),vec3(.98,.93,.8),step(.34+(g-.5)*.12,l)); k=mix(k,vec3(.9,.05,.05),step(.12,c.r-max(c.g,c.b))); }
    else if(ty<8.5){ k=mix(vec3(.5,.24,.2),vec3(1.,.97,.8),smoothstep(-.05,.6,l)); }
    else if(ty<9.5){ k=mix(vec3(.9,.75,1.),vec3(.07,.0,.16),smoothstep(.0,.7,l)); }
    else if(ty<10.5){ k=mix(vec3(.1,.07,.06),vec3(1.,.74,.42),smoothstep(.04,.8,l)); }
    else { float w=.5+.5*sin(r*2.6-uT*8.), q=.5+.5*sin(r*2.6-uT*8.+2.6); k=mix(vec3(.2,.05,.34),vec3(1.,.8,.86),smoothstep(.02,.8,l))+vec3(1.,.72,.2)*w*w*w*w*.22+vec3(.25,.5,1.)*q*q*q*q*.2; }
    c=mix(c,k,m*.88); if(!ciel){ float an2=smoothstep(.35,.0,abs(r-R)); c=mix(c,vec3(1.,.95,.85),an2*.8); } }
  c=mix(c,uEncre,bord*.86);
  // --- effets et halos
  vec4 fx=texture2D(tFx,uv); vec3 b1=texture2D(tB1,uv).rgb,b2=texture2D(tB2,uv).rgb; float gr=texture2D(tBruit,gl_FragCoord.xy/256.).g; vec3 halo=b1*.55+b2*.75; { float mx=max(fx.r,max(fx.g,fx.b)); fx.rgb*=mx>1.1?(1.1+1.5*(1.-exp(-(mx-1.1)*.42)))/mx:1.; } c=c*(1.-clamp(fx.a,0.,1.))+fx.rgb; { vec3 h=halo*(.82+.36*gr); float mh=max(h.r,max(h.g,h.b)); c+=h/(1.+mh*.55); }
  // --- étalonnage
  c*=uTeinte*uExpo; float l=lum(c); c=mix(vec3(l),c,uSat); c=mix(c,vec3(l*.75,l*.78,l*.9),uMort); if(uSang>0.) c=mix(c,vec3(l*1.25,l*.28,l*.3),uSang*.35);
  { float M=max(c.r,max(c.g,c.b)); if(M>.78){ float T=.78+.26*(1.-exp(-(M-.78)*1.15)); vec3 t=c*T/M; float bl=1.-exp(-max(0.,M-1.25)*.34); c=mix(t,vec3(T),bl*.72); } } // épaule douce : la couleur reste, seul le cœur blanchit
  // --- papier
  float pa=texture2D(tBruit,gl_FragCoord.xy/300.).r; c*=.965+.055*pa; c=mix(c,c*vec3(1.03,1.,.94),.6); c+=(gr-.5)*.035;
  if(uLignes.z>0.){ vec2 d=v-uLignes.xy; d.x*=uPix.y/uPix.x; float r=length(d), an=atan(d.y,d.x); float n=texture2D(tBruit,vec2(an*1.6+uLignes.w,.37)).r*.6+texture2D(tBruit,vec2(an*4.7-uLignes.w,.71)).r*.4; float L=smoothstep(.55,.6,n)*smoothstep(.24,.62,r); c=mix(c,vec3(1.,.97,.9),L*uLignes.z); }
  // --- image de choc
  if(uChoc>0.){ float k=step(.42+(gr-.5)*.3,lum(c)); vec3 n=mix(vec3(1.,.97,.9),vec3(.04,.02,.06),k); n=mix(n,uChocC,step(.5,lum(fx.rgb))*.85); c=mix(c,n,uChoc); }
  vec2 e=v-.5; float vg=dot(e,e); c*=1.-uVig*smoothstep(.12,.62,vg); if(uDanger>0.) c=mix(c,vec3(.75,.05,.05),uDanger*smoothstep(.12,.5,vg)*.75);
  gl_FragColor=vec4(pow(clamp(c*uFade,0.,1.),vec3(.96)),1.);
}`;
const BRILLE = `varying vec2 v; uniform sampler2D tFx,tScene; void main(){ vec4 f=texture2D(tFx,v); vec4 s=texture2D(tScene,v); vec3 c=max(f.rgb-.55,0.)*.9; if(s.a>.985) c+=s.rgb*.5; if(abs(s.a-.9725)<.0025) c+=max(s.rgb-.62,0.)*.42; gl_FragColor=vec4(min(c,vec3(6.)),1.); }`;
const FLOU = `varying vec2 v; uniform sampler2D t; uniform vec2 d; void main(){ vec3 c=texture2D(t,v).rgb*.227; c+=(texture2D(t,v+d*1.385).rgb+texture2D(t,v-d*1.385).rgb)*.316; c+=(texture2D(t,v+d*3.231).rgb+texture2D(t,v-d*3.231).rgb)*.0703; gl_FragColor=vec4(c,1.); }`;
const pm = (f, u) => new THREE.ShaderMaterial({ vertexShader: PLEIN, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false, blending: THREE.NoBlending });

export class Rendu {
  constructor(toile, qualite = 2) {
    const r = this.r = new THREE.WebGLRenderer({ canvas: toile, antialias: false, alpha: false, powerPreference: 'high-performance', stencil: false }); r.autoClear = false; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.info.autoReset = false;
    this.scene = new THREE.Scene(); this.fx = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(52, 1.8, .25, 420); this.scene.matrixWorldAutoUpdate = true;
    this.lampe = new THREE.DirectionalLight(0xffffff, 1); this.lampe.castShadow = true; this.scene.add(this.lampe, this.lampe.target); const s = this.lampe.shadow; s.mapSize.set(1536, 1536); s.camera.near = 1; s.camera.far = 120; s.bias = -.0006; s.normalBias = .04; this.porteeOmbre(24);
    const H = THREE.HalfFloatType; this.rs = new THREE.WebGLRenderTarget(4, 4, { minFilter: THREE.NearestFilter, magFilter: THREE.LinearFilter }); this.rs.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); this.rs.texture.generateMipmaps = false;
    const o = { type: H, depthBuffer: false }; this.rf = new THREE.WebGLRenderTarget(4, 4, o); this.a1 = new THREE.WebGLRenderTarget(4, 4, o); this.a2 = this.a1.clone(); this.b1 = this.a1.clone(); this.b2 = this.a1.clone();
    G.tScene.value = this.rs.texture; G.tProf.value = FX.tProf.value = this.rs.depthTexture; G.tFx.value = this.rf.texture; G.tB1.value = this.a1.texture; G.tB2.value = this.b1.texture;
    this.mI = pm(IMPRESSION, G); this.mB = pm(BRILLE, { tFx: G.tFx, tScene: G.tScene }); this.mF = pm(FLOU, { t: { value: null }, d: { value: new THREE.Vector2() } });
    this.qualite = qualite; this.t = 0; this.n = 0; this.ms = 16;
  }
  porteeOmbre(k) { const c = this.lampe.shadow.camera; c.left = c.bottom = -k; c.right = c.top = k; c.updateProjectionMatrix(); this.po = k; }
  taille(w, h, dpr) {
    this.w = w; this.h = h; const q = [.62, .85, 1][this.qualite] ?? 1, max = [900, 1500, 2300][this.qualite], k = Math.min(dpr * q, max / Math.max(w, h)) * (this.echelle || 1); const W = Math.round(w * k), Hh = Math.round(h * k); this.W = W; this.H = Hh;
    this.r.setPixelRatio(1); this.r.setSize(W, Hh, false); this.rs.setSize(W, Hh); const f = [.5, .5, .6][this.qualite]; this.rf.setSize(W * f | 0, Hh * f | 0); this.a1.setSize(W >> 2, Hh >> 2); this.a2.setSize(W >> 2, Hh >> 2); this.b1.setSize(W >> 4, Hh >> 4); this.b2.setSize(W >> 4, Hh >> 4);
    this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); G.uPix.value.set(1 / W, 1 / Hh); FX.uRes.value.set(this.rf.width, this.rf.height); G.uTrait.value = Math.max(.8, Hh / 760); FX.uPV.value.set(this.cam.near, this.cam.far); const s = [1024, 1536, 2048][this.qualite]; if (this.lampe.shadow.mapSize.x !== s) { this.lampe.shadow.mapSize.set(s, s); this.lampe.shadow.map?.dispose(); this.lampe.shadow.map = null; }
  }
  passe(mat, cible) { quad.material = mat; this.r.setRenderTarget(cible); this.r.render(sceneQ, camQ); }
  flou(a, b) { this.mF.uniforms.t.value = a.texture; this.mF.uniforms.d.value.set(1 / a.width, 0); this.passe(this.mF, b); this.mF.uniforms.t.value = b.texture; this.mF.uniforms.d.value.set(0, 1 / a.height); this.passe(this.mF, a); }
  rendre(cx, cz, cy = 0) {
    const r = this.r, c = this.cam; r.info.reset(); this.n++; c.updateMatrixWorld(); U.uCam.value.setFromMatrixPosition(c.matrixWorld); G.uInv.value.multiplyMatrices(c.matrixWorld, c.projectionMatrixInverse);
    // l'ombre suit la vue, calée sur ses propres pixels
    const L = this.lampe, S = U.uSol.value, pas = this.po * 2 / L.shadow.mapSize.x * 4; const tx = Math.round(cx / pas) * pas, tz = Math.round(cz / pas) * pas; L.target.position.set(tx, cy, tz); L.position.set(tx + S.x * 60, cy + S.y * 60, tz + S.z * 60); r.shadowMap.autoUpdate = false; if (this.qualite > 0 || this.n % 2) r.shadowMap.needsUpdate = true;
    r.setRenderTarget(this.rs); r.setClearColor(this.fondC || 0x000000, this.fondC === undefined ? 0 : .9); r.clear(); r.render(this.scene, c);
    r.setRenderTarget(this.rf); r.setClearColor(0, 0); r.clear(true, false, false); r.render(this.fx, c);
    this.passe(this.mB, this.a1); this.flou(this.a1, this.a2); this.mF.uniforms.t.value = this.a1.texture; this.mF.uniforms.d.value.set(1 / this.a1.width, 0); this.passe(this.mF, this.b1); this.flou(this.b1, this.b2); this.flou(this.b1, this.b2);
    this.passe(this.mI, null); if (this.sur) { r.setRenderTarget(null); r.render(this.sur, c); }
  }
}
