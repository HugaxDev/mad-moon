// Objets solides des sorts, dessinés dans la scène (ombres et trait d'encre) : cristaux, rochers, fusées, vague…
import * as THREE from '../../vendor/three.module.min.js';
import { encre } from './encre.js';
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _e = new THREE.Euler(), rnd = Math.random;
const h2 = n => { const x = Math.sin(n * 127.1) * 43758.5; return x - Math.floor(x); };
const hex = c => { const n = parseInt(c.slice(1), 16); return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; };
// assemble des formes : [géométrie, couleur|f(x,y,z), alpha, transformation]
function geo(parts) {
  const P = [], N = [], K = []; for (const [g0, c, a = .5, t = {}] of parts) { let g = g0.index ? g0.toNonIndexed() : g0.clone(); if (t.f) { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const q = t.f(p.getX(i), p.getY(i), p.getZ(i)); p.setXYZ(i, ...q); } g.computeVertexNormals(); } if (t.plat) { g.deleteAttribute('normal'); g.computeVertexNormals(); } g.applyMatrix4(_m.compose(_p.set(t.x || 0, t.y || 0, t.z || 0), _q.setFromEuler(_e.set(t.rx || 0, t.ry || 0, t.rz || 0)), _s.set(t.sx ?? t.s ?? 1, t.sy ?? t.s ?? 1, t.sz ?? t.s ?? 1))); const p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); const k = typeof c === 'function' ? c(p.getX(i), p.getY(i), p.getZ(i), Math.floor(i / 3)) : hex(c); K.push(k[0], k[1], k[2], k[3] ?? a); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 4)); return g;
}
const Cyl = (a, b, h, n = 8, o = false) => new THREE.CylinderGeometry(a, b, h, n, 1, o), Boule = (r, n = 10) => new THREE.SphereGeometry(r, n, Math.ceil(n * .7)), Boite = (x, y, z) => new THREE.BoxGeometry(x, y, z), Cone = (r, h, n = 6) => new THREE.ConeGeometry(r, h, n), Tore = (r, t, n = 16, m = 6) => new THREE.TorusGeometry(r, t, m, n);
const cabosse = (r, k, g) => (x, y, z) => { const n = 1 + (h2(Math.round(x * 9) * 1.3 + Math.round(y * 9) * 7.7 + Math.round(z * 9) * 3.1 + g) - .5) * k; return [x * n * r, y * n * r, z * n * r]; };
const ico = (n = 1) => new THREE.IcosahedronGeometry(1, n);
export function formes() {
  const glace = (x, y, z, i) => { const k = h2(i * 3.7), v = .72 + k * .28; return [.86 * v + .16 * y, 1.16 * v + .1 * y, 1.4 * v]; };
  const pic = geo([[Cyl(.0, .34, 1, 6), glace, .74, { y: .5, plat: 1 }], [Cyl(.0, .16, .45, 5), glace, .77, { x: .26, y: .2, rz: -.5, plat: 1 }], [Cyl(.0, .14, .36, 5), glace, .8, { x: -.2, y: .15, z: .14, rz: .6, rx: .3, plat: 1 }]]);
  const roc = geo([[ico(1), (x, y, z, i) => { const v = .8 + h2(i) * .3; return [.62 * v, .5 * v, .38 * v]; }, .55, { f: cabosse(1, .5, 1), plat: 1 }]]);
  const colonnes = []; for (let i = 0; i < 13; i++) { const a = i * 2.4, r = i ? .34 * Math.sqrt(i) : 0, h = 1 - r * .42 + h2(i) * .12; colonnes.push([Cyl(.31, .33, h, 6), (x, y, z, k) => { const v = y > h - .02 ? 1.15 : .85 + h2(i * 9 + k) * .1; return [.72 * v, .55 * v, .4 * v]; }, .5 + (i % 5) * .035, { x: Math.cos(a) * r, z: Math.sin(a) * r, y: h / 2, plat: 1 }]); }
  const pilier = geo(colonnes);
  const lame = new THREE.Shape(); lame.moveTo(.14, .1); lame.quadraticCurveTo(.3, .5, .05, 1.05); lame.quadraticCurveTo(-.16, .6, -.12, .12); const eL = new THREE.ExtrudeGeometry(lame, { depth: .05, bevelEnabled: false }); const L = []; for (let i = 0; i < 4; i++) { const g = eL.clone(); g.rotateZ(i * Math.PI / 2); L.push([g, (x, y, z) => { const r = Math.hypot(x, z); return r > .75 ? [.92, .93, 1] : [.3, .27, .42]; }, .5 + i * .06, { rx: Math.PI / 2, plat: 1 }]); } L.push([Tore(.13, .05, 12, 5), '#d23b2e', .7, { rx: Math.PI / 2 }]); const shuri = geo(L);
  const meteore = geo([[ico(2), (x, y, z, i) => h2(i * 1.7) > .78 ? [2.6, 1.1, .25, 1] : [.2, .13, .14], .5, { f: cabosse(1, .34, 4), plat: 1 }]]);
  const fusee = geo([[Cyl(.2, .2, .9, 10), (x, y) => (Math.floor((y + 1) * 5) % 2 ? [.88, .2, .16] : [.98, .93, .82]), .6, { y: .45 }], [Cone(.29, .42, 10), '#f2b632', .66, { y: 1.1 }], [Cyl(.026, .026, 1.5, 5), '#8a5a33', .52, { y: -.35, x: .2 }], [Cyl(.13, .2, .12, 10), '#2a2036', .5, { y: -.05 }]]);
  const chapeau = geo([[Cyl(.4, .34, .62, 18), '#1c1628', .5, { y: .34 }], [Cyl(.66, .66, .05, 22), '#1c1628', .55, { y: .03 }], [Cyl(.365, .355, .13, 18), '#b04bff', .7, { y: .13 }], [Cyl(.3, .3, .02, 16), '#4a1f7a', .75, { y: .655 }]]);
  const bob = [[Cyl(.42, .5, .22, 14), '#5d3a22', .5, { y: .11 }], [Cyl(.2, .26, 1.25, 12), '#2b2238', .55, { y: .82 }]]; for (let i = 0; i < 8; i++) bob.push([Tore(.27 - i * .008, .045, 16, 6), '#c9763a', .66, { y: .36 + i * .14, rx: Math.PI / 2 }]); bob.push([Tore(.34, .11, 18, 8), '#d9a441', .6, { y: 1.52, rx: Math.PI / 2 }], [Boule(.24, 14), [2.2, 2, .9] && (() => [2.1, 1.9, .8]), 1, { y: 1.82 }]); const bobine = geo(bob);
  const berl = geo([[new THREE.OctahedronGeometry(.42, 1), (x, y, z) => (Math.floor((x + y + z + 4) * 5) % 2 ? [1, .97, .93] : [.93, .24, .36]), .7, { plat: 0 }], [Cone(.24, .34, 6), '#ffd9e4', .6, { x: .52, rz: 1.57 }], [Cone(.24, .34, 6), '#ffd9e4', .6, { x: -.52, rz: -1.57 }]]);
  const br = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 + Math.PI / 2, r = i % 2 ? .22 : .55; br[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } const etoile = geo([[new THREE.ExtrudeGeometry(br, { depth: .12, bevelEnabled: true, bevelSize: .03, bevelThickness: .04, bevelSegments: 1 }), () => [1.7, 1.35, .45], 1, { z: -.06, plat: 1 }], [Cyl(.012, .012, 30, 4), '#8a6a3a', .52, { y: 15.4 }]]);
  const gomme = geo([[Boule(1, 14), '#ff6fb5', .88, { f: cabosse(1, .1, 2) }]]);
  const carte = geo([[Boite(.5, .72, .02), (x, y, z) => Math.abs(z) > .005 && Math.abs(x) + Math.abs(y) * .7 < .17 ? [.8, .1, .2] : [.99, .95, .86], .72, {}]]);
  // la grande vague : profil enroulé, griffes d'écume
  const nx = 44, np_ = 26, VP = [], VI = [], VC = []; for (let j = 0; j <= nx; j++) { const x = j / nx * 2 - 1, bord = 1 - Math.pow(Math.abs(x), 4) * .55, gr = h2(j * 3.1), dent = (j % 4 === 0 ? 1 : j % 4 === 2 ? .45 : .12) * (.6 + gr * .6), hh = bord * (1 + .09 * Math.sin(j * .8) + .05 * Math.sin(j * 2.1));
    for (let i = 0; i <= np_; i++) { const u = i / np_; let y, z; if (u < .5) { const k = u / .5; z = -2.1 + 2.05 * k; y = 1.9 * Math.pow(k, 1.45); } else { const a = (u - .5) / .5 * 3.7; z = -.05 + Math.sin(a) * .66; y = 1.9 - (1 - Math.cos(a)) * .6 + Math.sin(a * .5) * .16; } const pic = u > .4 && u < .66 ? Math.sin((u - .4) / .26 * Math.PI) * dent * .2 : 0; const gri = u > .8 ? (u - .8) * 5 * dent : 0; VP.push(x + Math.sin(u * 5 + j) * .01, (y + pic) * hh - gri * .12, z + gri * .38 + Math.sin(j * .9) * .05);
      const ondul = Math.sin(j * 1.05 + Math.sin(u * 7 + j * .2) * 1.3), ec = u > .4 + (1 - dent) * .06 + .03 * Math.sin(j * 1.7) && u < .6 || u > .84 - dent * .08, fil = ondul > .62 && u > .08, clair = u < .4 ? u / .4 : .8; const q = ec ? [1.05, 1.08, 1.04] : fil ? [.72, .93, .97] : [.06 + .1 * clair, .3 + .28 * clair, .47 + .24 * clair]; VC.push(...q, ec ? .98 : fil ? .9 : .82); } }
  for (let j = 0; j < nx; j++) for (let i = 0; i < np_; i++) { const a = j * (np_ + 1) + i, c = a + np_ + 1; VI.push(a, a + 1, c, a + 1, c + 1, c); } const vg = new THREE.BufferGeometry(); vg.setAttribute('position', new THREE.Float32BufferAttribute(VP, 3)); vg.setAttribute('color', new THREE.Float32BufferAttribute(VC, 4)); vg.setIndex(VI); vg.computeVertexNormals();
  const eclat = geo([[new THREE.TetrahedronGeometry(1), '#d8f3ff', .8, { plat: 1, sx: .6 }]]);
  return { pic, roc, pilier, shuri, meteore, fusee, chapeau, bobine, berl, etoile, gomme, carte, vague: vg, eclat };
}
const CAP = { pic: 90, roc: 70, pilier: 8, shuri: 14, meteore: 6, fusee: 20, chapeau: 4, berl: 12, etoile: 12, gomme: 40, carte: 30, vague: 6, eclat: 60 };
export class Solides {
  constructor(scene) {
    this.geos = formes(); this.L = {}; for (const t in CAP) { const m = encre({ rim: .5, double: t === 'vague' || t === 'carte' }), im = new THREE.InstancedMesh(this.geos[t], m, CAP[t]); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; im.count = 0; im.visible = false; scene.add(im); this.L[t] = { im, l: [], n: CAP[t] }; }
  }
  // o : x,y,z, rx,ry,rz, sx,sy,sz, d durée, f(o,k,dt), reste
  met(t, o) { const L = this.L[t]; if (L.l.length >= L.n) L.l.shift(); o.t = -(o.retard || 0); o.d ??= 1; o.y ??= 0; o.sx ??= 1; o.sy ??= o.sx; o.sz ??= o.sx; L.l.push(o); return o; }
  maj(dt) {
    for (const t in this.L) { const L = this.L[t], M = L.im.instanceMatrix.array; let n = 0, i = 0; for (const o of L.l) { o.t += dt; if (o.t >= 0) { const k = Math.min(1, o.t / o.d); if (o.fin || (k >= 1 && !o.reste) || (o.f && o.f(o, k, dt) === false)) { o.mort = 1; continue; } _q.setFromEuler(_e.set(o.rx || 0, o.ry || 0, o.rz || 0, 'YXZ')); if (o.q) _q.copy(o.q); _m.compose(_p.set(o.x, o.y, o.z), _q, _s.set(o.sx, o.sy, o.sz)).toArray(M, i * 16); i++; } L.l[n++] = o; } L.l.length = n; L.im.count = i; L.im.visible = i > 0; if (i) L.im.instanceMatrix.needsUpdate = true; }
  }
}
