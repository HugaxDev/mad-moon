// La Lune : elle regarde, cligne, grimace, se rapproche… et mord.
import * as THREE from '../../vendor/three.module.min.js';
import { encre, U } from './encre.js';
const HUM = { neutre: [0, .15, 0, 0], rit: [.0, .7, 0, .8], sourit: [0, 1, 0, 0], colere: [0, 0, 1, 0], gueule: [1, 0, .5, 0], surprise: [.35, 0, 0, 0], folle: [.25, 1, .6, .3], triste: [0, -.6, .1, 0] };
export class Lune {
  constructor(scene, glb) {
    const G = {}; glb.scene.traverse(o => { if (o.isMesh) G[o.name] = o.geometry; }); this.mat = encre({ rim: .0, lune: true }); this.g = new THREE.Group(); const m = this.m = new THREE.Mesh(G.lune, this.mat); m.morphTargetInfluences = [0, 0, 0, 0]; this.g.add(m); this.w = [0, .1, 0, 0]; this.but = HUM.neutre; this.cli = 2; this.ouv = 1; this.ouvB = 1;
    this.yeux = [-1, 1].map(s => { const y = new THREE.Group(); const a = .35 * s, b = .15, r = .82; y.position.set(Math.sin(a) * Math.cos(b) * r, Math.sin(b) * r, Math.cos(a) * Math.cos(b) * r); y.scale.setScalar(.205); const o = new THREE.Mesh(G.oeil, this.mat), h = new THREE.Mesh(G.paupiere, this.mat), l = new THREE.Mesh(G.paupiere, this.mat); y.add(o, h, l); y.userData = { o, h, l, s }; this.g.add(y); return y; });
    this.dh = new THREE.Mesh(G.dents, this.mat); this.db = new THREE.Mesh(G.dents, this.mat); this.g.add(this.dh, this.db); this.g.traverse(o => { o.frustumCulled = false; });
    // cordes et poulies de théâtre
    const c = new THREE.CylinderGeometry(.012, .012, 6, 5); c.translate(0, 3.7, 0); this.cordes = new THREE.Group(); const mc = encre({ vc: false, teinte: '#b98a4e', id: .3 }); for (const [x, z] of [[-.55, 0], [.55, 0], [0, -.3]]) { const k = new THREE.Mesh(c, mc); k.position.set(x, 0, z); k.frustumCulled = false; this.cordes.add(k); } this.g.add(this.cordes); scene.add(this.g); this.pos = new THREE.Vector3(150, 58, -48); this.ech = 21; this.att = null; this.vise = new THREE.Vector3(); this.halo = 0; this.t = 0; this.tete = new THREE.Vector3();
  }
  humeur(n, d = 2.5) { this.but = HUM[n] || HUM.neutre; this.fin = this.t + d; if (n === 'surprise') this.ouvB = 1.25; if (n === 'colere') this.ouvB = .72; if (n === 'rit' || n === 'sourit') this.ouvB = .7; }
  // la Lune plonge et mord en (x,z) au bout de d secondes
  mord(x, z, r, d) { this.att = { x, z, r, d, t: 0 }; }
  maj(dt, cam, acte, vise, camp, folie) {
    this.t += dt; const t = this.t, g = this.g, s = camp ? -1 : 1; if (this.fin && t > this.fin) { this.fin = 0; this.but = acte === 2 ? HUM.folle : HUM.neutre; this.ouvB = acte === 2 ? 1.15 : 1; }
    // place dans le ciel, au-dessus du camp adverse ; elle descend d'acte en acte
    const P = [[172, 25, -34, 17], [160, 28, -20, 23], [128, 27, -10, 31]][acte], k = 1 - Math.exp(-dt * .35); if (!this.fige) this.pos.lerp(new THREE.Vector3(P[0] * s, P[1] + Math.sin(t * .5) * 1.2, P[2] * s), k); if (!this.fige) this.ech += (P[3] - this.ech) * k; this.vise.lerp(vise, 1 - Math.exp(-dt * 3));
    let px = this.pos.x, py = this.pos.y, pz = this.pos.z, e = this.ech, mord = 0; const a = this.att; let bas = 0; const M4 = new THREE.Matrix4(), HA = new THREE.Vector3(0, 1, 0), qn = new THREE.Quaternion();
    if (a) { // elle fond sur la cible, gueule ouverte, et la bouche se referme sur le cercle
      a.t += dt; const u = a.t / a.d, r = a.r * 1.25; let haut = 0; if (u < 1) { bas = Math.min(1, Math.pow(Math.max(0, (u - .1) / .72), 1.3)); mord = Math.min(1, u * 2); haut = 15 * (1 - Math.pow(Math.max(0, (u - .3) / .7), 3)); } else { const w = a.t - a.d; mord = w < .2 ? 1 - w / .1 : 0; bas = w < .75 ? 1 : 1 - Math.min(1, (w - .75) / 1.5); haut = Math.max(0, w - .45) * 7; if (w > 2.25) this.att = null; }
      const q = bas * bas * (3 - 2 * bas), cx = cam.position.x - a.x, cz = cam.position.z - a.z, l = Math.hypot(cx, cz) || 1, pi = u < 1 ? .62 - .3 * u : .3 + Math.sin(Math.min(1, (a.t - a.d) * 6) * Math.PI) * .2, dir = new THREE.Vector3(cx / l * Math.cos(pi), -Math.sin(pi), cz / l * Math.cos(pi)); qn.setFromRotationMatrix(M4.lookAt(dir, new THREE.Vector3(), HA)); const bo = new THREE.Vector3(0, -.62, .8).multiplyScalar(r).applyQuaternion(qn); px += (a.x - bo.x - px) * q; py += (a.y0 ?? 0) + (.6 - bo.y + haut - py) * q; pz += (a.z - bo.z - pz) * q; e += (r - e) * q; this.bas = q; g.quaternion.slerp(qn, q > .02 ? 1 - Math.exp(-dt * 10) : 0);
    } else this.bas = 0;
    g.position.set(px, py, pz); g.scale.setScalar(e); if (!a) { const but = new THREE.Vector3(this.vise.x * .4 + cam.position.x * .6, 6, this.vise.z * .4 + cam.position.z * .6); if (this.fige) but.copy(cam.position); qn.setFromRotationMatrix(M4.lookAt(but, g.position, HA)); g.quaternion.slerp(qn, 1 - Math.exp(-dt * 1.6)); if (acte === 2) g.rotateZ(Math.sin(t * .7) * .004); } this.cordes.visible = !a;
    const b = this.but, ki = 1 - Math.exp(-dt * (a ? 14 : 5)); for (let i = 0; i < 4; i++) { let v = b[i]; if (i === 3 && b === HUM.rit) v = .5 + .5 * Math.sin(t * 13); if (a) v = i === 0 ? mord : i === 2 ? .8 : 0; this.w[i] += (v - this.w[i]) * ki; this.m.morphTargetInfluences[i] = this.w[i]; }
    // yeux
    this.cli -= dt; let cl = 0; if (this.cli < 0) { cl = Math.sin(Math.min(1, -this.cli / .2) * Math.PI); if (this.cli < -.2) this.cli = 1.5 + Math.random() * 4; } this.ouv += (this.ouvB - this.ouv) * ki; const inv = new THREE.Matrix4().copy(g.matrixWorld).invert(), vl = this.vise.clone().applyMatrix4(inv); for (const y of this.yeux) { const u = y.userData, dx = vl.x - y.position.x, dy = vl.y - y.position.y, dz = Math.max(.3, vl.z - y.position.z); let ry = Math.atan2(dx, dz), rx = -Math.atan2(dy, Math.hypot(dx, dz)); if (acte === 2 && !a) { ry += Math.sin(t * 2.3 + u.s) * .12 * u.s; } u.o.rotation.set(Math.max(-.5, Math.min(.5, rx)), Math.max(-.55, Math.min(.55, ry)), 0); const o = Math.max(0, this.ouv * (1 - cl)); u.h.rotation.set(.45 - o * 1.12 + this.w[2] * .1, 0, u.s * (this.w[2] * -.36 + .08)); u.l.rotation.set(Math.PI + .2 + o * .42 - Math.max(0, this.w[1]) * .34, 0, 0); }
    const o = this.w[0] + this.w[3] * .42; this.dh.position.set(0, -.43 + o * .15, .86 - o * .1); this.db.position.set(0, -.52 - o * .3, .85 - o * .33); this.db.scale.set(1 - o * .28, 1, 1); this.db.rotation.x = Math.PI; this.db.rotation.y = Math.PI; this.dh.visible = this.db.visible = o > .06;
    const r = folie; this.mat.uniforms.uTeinte.value.setRGB(1.12 + r * .25, 1.1 - r * .55, 1.02 - r * .62);
  }
}
