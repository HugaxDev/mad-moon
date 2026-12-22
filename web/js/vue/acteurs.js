// La troupe : mages, golems, soldats de plomb, tourelles, Tarasque. Reçoit des photos, rend des positions lisses et des corps animés.
import * as THREE from '../../vendor/three.module.min.js';
import { encre, U } from './encre.js';
import { MAGES, ELS } from '../regles/mages.js';
import { FL } from '../regles/photo.js';
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _e = new THREE.Euler(), rnd = Math.random, hyp = Math.hypot;
const lisse = x => x * x * (3 - 2 * x);
export const ROUGE = [.86, .2, .13], BLEU = [.13, .36, .8];
export const MATIERE = { feu: ['#ff9a5a', 0, .9], eau: ['#6fd0e6', 0, 0], glace: ['#cdeeff', .85, 0], foudre: ['#ffe873', 0, 0], vent: ['#bff0d2', 0, 0], gomme: ['#ff8fc8', 0, 0], ombre: ['#6b4fa8', 0, 0], lumiere: ['#fff3c4', 0, 0], gravite: ['#b98aff', 0, 0] };

// [clip, vitesse, départ, durée affichée, haut du corps seulement]
const G = (n, v = 1, t0 = 0, d, haut = true, x = {}) => ({ n, v, t0, d, haut, ...x });
const ATT = { blaise: [G('Spell_Simple_Shoot', 1.3), G('Punch_Cross', 1.9, .1, .45)], ondine: [G('Spell_Simple_Shoot', 1.2), G('Punch_Jab', 1.8, 0, .42)], nivose: [G('Sword_Light_A', 1), G('Sword_Light_B', 1.1)], pierrot: [G('Melee_Hook', 1), G('Punch_Cross', 1.6, .1, .55)], volta: [G('Spell_Simple_Shoot', 1.6), G('Punch_Jab', 2.2, 0, .36)], mistral: [G('OverhandThrow', 2.4, .25, .42), G('Spell_Simple_Shoot', 1.4)], arlequin: [G('Punch_Jab', 1.8, 0, .42), G('Sword_Light_B', 1.1)], kage: [G('Sword_Light_A', 1.1), G('Punch_Jab', 2, 0, .38), G('Kick', 2, .1, .5, false)], aurore: [G('Spell_Simple_Shoot', 1.2), G('Sword_Light_B', 1)], vertige: [G('Spell_Simple_Shoot', 1.2), G('OverhandThrow', 2.6, .3, .4)], gustave: [G('Punch_Cross', 1.5, .1, .55), G('Melee_Hook', 1.1), G('Punch_Jab', 1.5, 0, .5)], melodie: [G('Sword_Light_A', 1.2), G('Sword_Light_B', 1.2), G('Spell_Simple_Shoot', 1.4)] };
const SORT = {
  blaise: { A: G('Spell_Double_Idle_Loop', 1, 0, .75), B: G('Sword_GroundPound', 1.5, 0, .75), C: G('Slide_Loop', 1, 0, .4, false), U: G('MonsterTransformation', 1.7, 0, 1.3, false) },
  ondine: { A: G('Farm_ScatteringSeeds', 1.9, .1, .7), B: G('Spell_Simple_Shoot', 1), C: G('Sword_GroundPound', 1.6, 0, .7), U: G('Sword_UpperCut', .8, 0, .85, false) },
  nivose: { A: G('Sword_Dash', 2.2, .1, .6), B: G('Sword_UpperCut', 1.1, 0, .65, false), C: G('Slide_Loop', 1, 0, .34, false), U: G('Spell_Double_Idle_Loop', 1, 0, 1.6) },
  pierrot: { A: G('Sword_GroundPound', 1.5, 0, .75, false), B: G('Melee_Uppercut', 1.6, .1, .6, false), C: G('Idle_FoldArms_Loop', 1, 0, .9), U: G('MonsterTransformation', 1.6, 0, 1.4, false) },
  volta: { A: G('Punch_Cross', 2, .15, .45), B: G('OverhandThrow', 2, .2, .55), C: G('Sprint_Loop', 2, 0, .16, false), U: G('Spell_Double_Idle_Loop', 1.4, 0, 1.6) },
  mistral: { A: G('Spell_Double_Shoot_Loop', .7, 0, .45), B: G('OverhandThrow', 1.9, .2, .6), C: G('NinjaJump_Idle_Loop', 1, 0, .8, false), U: G('Celebration', 1.6, .3, 1.4, false) },
  arlequin: { A: G('Fish_Cast', 2.8, .3, .55), B: G('Farm_ScatteringSeeds', 1.8, .1, .7), C: G('Dance_Loop', 1.6, 0, .65, false), U: G('Celebration', 1.8, .3, 1.3, false) },
  kage: { A: G('Sword_Regular_A', 1), B: G('Sword_Light_C', 1.4, 0, .6), C: G('BackFlip', 2.6, .3, .5, false), U: G('NinjaJump_Start', 1.4, 0, .7, false), re: G('Sword_Aerial_A', 1, 0, .4, false) },
  aurore: { A: G('Spell_Simple_Shoot', .9), B: G('Spell_Double_Enter', 1.1, 0, .7), C: G('Spell_Simple_Enter', 1.2, 0, .55), U: G('Dance_Loop', 1.2, 0, 2.2, false) },
  gustave: { A: G('Punch_Cross', 1.1, .08, .8, false), B: G('Spell_Double_Enter', 1.4, 0, .8), C: G('MonsterTransformation', 2, .2, .8, false), U: G('Sword_GroundPound', .8, 0, 1.5, false) },
  melodie: { A: G('Sword_Light_C', 1.2, 0, .6), B: G('Celebration', 2, .3, .7), C: G('Dance_Loop', 1.7, 0, .9, false), U: G('Dance_Loop', 1.3, 0, 2.4, false) },
  vertige: { A: G('Spell_Simple_Shoot', 1), B: G('Sword_GroundPound', 1.6, 0, .7), C: G('Slide_Start', 1.6, 0, .4, false), U: G('Spell_Double_Enter', .8, 0, 1.2) },
};
const EFFORT = new Set(['Idle_Loop']);

export class Troupe {
  constructor(scene, atelier, monde, E, sommets) {
    this.scene = scene; this.A = atelier; this.M = monde; this.E = E; this.par = new Map(); this.camp = 0; this.moi = 0; this.photos = []; const g = this.geo = monde.geo;
    this.IM = {}; for (const t of ['sbire_m', 'sbire_d', 'sbire_g']) { const n = 44, geo = g[t].clone(), at = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); at.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('aVie', at); const im = new THREE.InstancedMesh(geo, encre({ sbire: true, rim: .3 }), n); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; im.count = 0; scene.add(im); this.IM[t[6]] = { im, at, n }; }
    this.debris = []; // soldats qui volent en morceaux
  }
  couleur(eq) { return eq === 2 ? [.55, .35, .1] : eq === this.camp ? BLEU : ROUGE; }
  // --- naissance d'une unité
  ajoute(f) {
    const [id, type, eq, genre, mage, r, pvm, taille, rue, rang, place, nom, maitre, cos, titre] = f; if (this.par.has(id)) return this.par.get(id);
    const a = { id, type, eq, genre, mage, r, pvm, pv: pvm, pvA: pvm, taille, rue, rang, place, nom, maitre, cos, titre, b: [], x: 0, z: 0, vx: 0, vz: 0, cap: 0, fl: 0, y: 0, haut: 2.1, ne: U.uT.value, vu: 0, coup: 0, flash: 0, ph: rnd() * 6, mar: 0, att: 0, nAtt: 0 }; this.par.set(id, a);
    if (type === 'h' || genre === 'clone') { a.corps = this.A.acteur(mage); a.haut = a.corps.M.taille * 1.78 + .25; this.scene.add(a.corps.g); if (cos) a.corps.mat.uniforms.uCos.value = cos; else if (genre === 'clone') a.corps.mat.uniforms.uCos.value = this.par.get(maitre)?.cos || 0; if (genre === 'clone') a.corps.mat.uniforms.uTeinte.value.set('#5a3f8a'); }
    else if (genre === 'golem' || genre === 'colosse') { a.corps = this.A.acteur('golem', { ech: genre === 'colosse' ? 2.35 : .98 * taille, loco: genre === 'colosse' ? { av: 'Walk_Loop', ar: 'Walk_Loop', g: 'Walk_Loop', d: 'Walk_Loop' } : {} }); a.haut = genre === 'colosse' ? 5.4 : 2.5 * taille; this.scene.add(a.corps.g); }
    else if (genre === 'bobine') { a.mesh = this.met(this.bobineGeo(), {}); a.haut = 2.3; }
    else if (type === 't') { a.mesh = this.met(this.geo.tour, { equipe: this.couleur(eq), occulte: true }); a.haut = 7; a.flamme = 1; }
    else if (type === 'c') { a.mesh = this.met(this.geo.coeur_cage, { equipe: this.couleur(eq), occulte: true }); a.coeur = this.met(this.geo.coeur, {}); a.coeur.material.uniforms.uTeinte.value.setRGB(...(eq === this.camp ? [.3, .75, 1.6] : [1.7, .35, .25])); a.haut = 8; a.battement = 0; }
    else if (genre === 'tarasque') { a.mesh = this.met(this.geo.tarasque, { bete: [.75, -.45, -1.55, 1.75] }); a.haut = 4.6; if (type === 'g') a.mesh.material.uniforms.uTeinte.value.setRGB(...(eq === this.camp ? [.85, 1, 1.25] : [1.25, .85, .8])); }
    return a;
  }
  met(geo, o) { const m = new THREE.Mesh(geo, encre({ rim: .3, ...o })); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; this.scene.add(m); return m; }
  bobineGeo() { return this.gb ||= this.sol?.geos.bobine; }
  enleve(id) { const a = this.par.get(id); if (!a) return; this.par.delete(id); if (a.corps) a.corps.libere(); if (a.mesh) { a.mesh.removeFromParent(); a.mesh.material.dispose(); } if (a.coeur) a.coeur.removeFromParent(); a.parti = 1; }
  // --- photo reçue
  recoit(p) {
    if (p.n) for (const f of p.n) this.ajoute(f); const vus = new Set(), u = p.u;
    for (let i = 0; i < u.length; i += 6) { const a = this.par.get(u[i]); if (!a) continue; vus.add(a.id); const e = { t: p.t, x: u[i + 1] / 100, z: u[i + 2] / 100, cap: u[i + 3] / 100, pv: u[i + 4], fl: u[i + 5] }; const d = a.b.at(-1); if (a.saut && p.t >= a.saut - .001) { e.saut = 1; a.saut = 0; } a.b.push(e); if (a.b.length > 12) a.b.shift(); if (!d) { a.x = e.x; a.z = e.z; a.cap = e.cap; a.pv = a.pvA = e.pv; } }
    for (const a of this.par.values()) if (!vus.has(a.id) && a.type !== 'h' && a.b.length && !a.finT) a.finT = p.t;
    if (p.h) for (const h of p.h) { const a = this.par.get(h[0]); if (a) { a.h = h; a.pvm = h[13]; a.echM = h[15] / 100; a.boucl = h[5]; } } if (p.s) this.score = p.s;
  }
  place(a, tr) { // position lissée au temps tr
    const b = a.b, n = b.length; if (!n) return; let i = n - 1; while (i > 0 && b[i].t > tr) i--; const p = b[i], q = b[Math.min(n - 1, i + 1)]; let x, z, c = p.cap; if (q === p) { const k = Math.min(.12, Math.max(0, tr - p.t)), o = b[n - 2]; const dt = o ? p.t - o.t : 0; if (o && dt > .01 && !p.saut && !(p.fl & (FL.air | FL.stun | FL.gel))) { x = p.x + (p.x - o.x) / dt * k; z = p.z + (p.z - o.z) / dt * k; } else { x = p.x; z = p.z; } } else if (q.saut) { x = p.x; z = p.z; } else { const u = Math.max(0, Math.min(1, (tr - p.t) / (q.t - p.t))); x = p.x + (q.x - p.x) * u; z = p.z + (q.z - p.z) * u; c = u > .5 ? q.cap : p.cap; } const e = tr >= q.t || q.t - tr < .02 ? q : p; a.fl = e.fl; a.pv = e.pv; return [x, z, c];
  }
  // --- gestes
  attaque(a, gros) { if (a.genre === 'colosse') { a.corps.joue('Sword_GroundPound', { v: 1.6, d: .72 }); return; } if (a.genre === 'golem') { a.corps.joue(a.nAtt++ % 2 ? 'Melee_Hook' : 'Punch_Cross', { v: 1.3, d: .6 }); return; } if (a.corps) { const L = ATT[a.mage] || ATT.blaise, g = L[gros ? L.length - 1 : a.nAtt++ % L.length]; a.corps.joue(g.n, { v: g.v, t0: g.t0, d: g.d, haut: g.haut, fi: .05 }); a.attT = U.uT.value; } else { a.att = .001; } }
  sort(a, mage, q) { const g = SORT[mage]?.[q]; if (!a.corps || !g) return; a.corps.joue(g.n, { v: g.v, t0: g.t0, d: g.d, haut: g.haut, fi: .05, boucle: /_Loop$/.test(g.n) }); a.attT = U.uT.value; }
  touche(a, v) { a.flash = 1; if (a.corps) a.corps.coup = Math.min(1.6, a.corps.coup + v / a.pvm * 6 + .15); }
  // --- image
  maj(dt, tr, cam) {
    const t = U.uT.value, cpt = { m: 0, d: 0, g: 0 }, EX = this.E;
    for (const a of this.par.values()) {
      if (a.finT && tr >= a.finT + .02) { if (a.type === 's') this.casse(a); else if (a.genre) this.disparait?.(a); this.enleve(a.id); continue; }
      const P = this.place(a, tr); if (!P) continue; let [x, z, cap] = P; if (a.pred) { x = a.pred.x; z = a.pred.z; if (a.pred.cap !== undefined) cap = a.pred.cap; }
      const vx = dt ? (x - a.x) / dt : 0, vz = dt ? (z - a.z) / dt : 0, k = 1 - Math.exp(-dt * 16), rap = hyp(vx, vz) > 28; if (!rap) { a.vx += (vx - a.vx) * k; a.vz += (vz - a.vz) * k; } a.x = x; a.z = z; a.flash = Math.max(0, a.flash - dt * 7); a.pvA += (a.pv - a.pvA) * (1 - Math.exp(-dt * 3.2)); if (a.pv > a.pvA) a.pvA = a.pv; const f = a.fl, v = hyp(a.vx, a.vz);
      // hauteur : projeté en l'air, envol, mort
      let y = 0; if (a.air) { a.air.t += dt; const u = a.air.t / a.air.d; if (u >= 1) a.air = null; else { const q = u < .22 ? lisse(u / .22) : u > .8 ? 1 - Math.pow((u - .8) / .2, 2) : 1; y = q * a.air.h + (f & FL.bulle ? Math.sin(t * 3) * .12 : 0); } } if (a.vol) { a.vol.t += dt; const u = a.vol.t / a.vol.d; if (u >= 1) a.vol = null; else y = a.vol.h * 4 * u * (1 - u); } a.y = y;
      if (a.corps) this.corps(a, dt, x, z, cap, y, t, v); else if (a.type === 's') this.sbire(a, dt, cap, y, cpt, v); else if (a.type === 't') this.tour(a, dt, t); else if (a.type === 'c') this.coeur(a, dt, t); else if (a.genre === 'tarasque') this.tarasque(a, dt, cap, v, t); else if (a.genre === 'bobine' && a.mesh) { const e = lisse(Math.min(1, (t - a.ne) * 5)); a.mesh.position.set(x, 0, z); a.mesh.scale.set(e, e * (1 + .25 * Math.sin(e * 3.14)), e); a.mesh.material.uniforms.uEtat.value.x = a.flash * .5; }
    }
    this.volants(dt, cpt); for (const g in this.IM) { const I = this.IM[g]; I.im.count = cpt[g]; I.im.visible = cpt[g] > 0; if (cpt[g]) { I.im.instanceMatrix.needsUpdate = true; I.at.needsUpdate = true; } }
  }
  corps(a, dt, x, z, cap, y, t, v) {
    const c = a.corps, f = a.fl, u = c.mat.uniforms.uEtat.value, h = a.h; const mort = a.type === 'h' && a.pv <= 0 && a.mortT !== undefined; let ne = Math.min(1, (t - a.ne) * (a.genre === 'colosse' ? 1.1 : 3)); if (a.genre === 'golem' || a.genre === 'colosse') { const e = c.M.taille * (a.genre === 'colosse' ? 2.35 : .98 * a.taille); c.ech = e * (.35 + .65 * lisse(ne)); c.y = 0; } else if (a.type === 'h') { a.ech = (a.ech || 1) + ((a.echM || 1) - (a.ech || 1)) * Math.min(1, dt * 3); c.ech = c.M.taille * a.ech; }
    if (a.type === 'h' && a.pv <= 0) { // au tapis
      if (a.mortT === undefined) { a.mortT = t; c.joue(rnd() < .5 ? 'Death01' : 'Death02', { v: 1.5, tient: true, fi: .06 }); a.air = a.vol = null; } const d = t - a.mortT; c.y = Math.max(0, y); u.set(a.flash * .7, 0, 0, Math.max(0, Math.min(1, (d - 1.3) / .9)) * .95); c.g.visible = d < 2.3; if (c.g.visible) c.maj(dt, x, z, 0, 0, a.capM ?? cap); a.capM ??= cap; return;
    }
    if (a.mortT !== undefined) { a.mortT = undefined; a.capM = undefined; c.act = null; c.g.visible = true; a.apparait = t; }
    const cache = f & FL.cache, inv = f & FL.invis; c.g.visible = !cache && !(inv && a.eq !== this.camp && !(a.revele > t)); if (!c.g.visible) { c.maj(0, x, z, 0, 0, cap); return; }
    const gel = f & FL.gel, stun = f & FL.stun, air = f & FL.air; a.gelV = (a.gelV || 0) + ((gel ? 1 : f & FL.givre2 ? .35 : f & FL.givre1 ? .18 : 0) - (a.gelV || 0)) * Math.min(1, dt * 14); a.bruV = (a.bruV || 0) + ((f & FL.brule ? 1 : 0) - (a.bruV || 0)) * Math.min(1, dt * 8);
    const M = a.el && MATIERE[a.el]; let dis = inv && !(f & FL.abri) ? .42 : 0; if (a.apparait && t - a.apparait < .7) dis = Math.max(dis, 1 - (t - a.apparait) / .7); if (a.genre === 'clone') dis = Math.max(dis, .16); u.set(Math.min(1, a.flash * .75), M ? Math.max(M[1], a.gelV) : a.gelV, M ? Math.max(M[2], a.bruV * .8) : a.bruV * .85, dis); if (a.genre === 'golem') c.mat.uniforms.uTeinte.value.lerp(this.tc ||= new THREE.Color(), 0).set(M ? M[0] : '#ffffff');
    // posture de base selon l'état
    let idle = 'Idle_Loop', av = 'Jog_Fwd_Loop'; if (air) idle = 'LiftAir_Idle_Loop'; else if (stun) idle = 'Idle_Tired_Loop'; else if (a.fete) idle = a.fete; if (v > 7.6 && !air) av = 'Sprint_Loop'; if (a.genre === 'colosse') av = 'Walk_Loop'; if (a.mage === 'aurore' && a.type === 'h' && idle === 'Idle_Loop') idle = 'Idle_Loop'; c.loco.idle = idle; c.loco.av = av; c.y = y;
    if (a.roule) { a.roule.t += dt; if (a.roule.t > a.roule.d) a.roule = null; }
    const vis = (t - (a.attT || -9) < .75) || (f & FL.prep); const immobile = air || stun; const dir = v > .6 && !vis && !a.vise ? Math.atan2(a.vx, a.vz) : cap; const pas = gel ? 0 : dt;
    if (gel) { c.maj(0, x, z, 0, 0, cap); c.g.position.x += Math.sin(t * 60) * .012; } else c.maj(pas, x, z, immobile ? 0 : a.vx, immobile ? 0 : a.vz, a.type === 'h' || a.genre === 'clone' ? dir : cap, { vif: vis ? 26 : 13 });
  }
  sbire(a, dt, cap, y, cpt, v) {
    const I = this.IM[a.genre], i = cpt[a.genre]; if (i >= I.n) return; cpt[a.genre]++; let dc = ((cap - a.cap + 9.42478) % 6.283185) - 3.14159; if (dc < -3.14159) dc += 6.283185; a.cap += dc * Math.min(1, dt * 10); a.mar += (Math.min(1, v / 2.5) - a.mar) * Math.min(1, dt * 8); a.ph += dt * (4 + v * 2.1); if (a.att > 0) { a.att += dt * 2.6; if (a.att >= 1) a.att = 0; } const e = Math.min(1, (U.uT.value - a.ne) * 4), s = (a.genre === 'g' ? 1.35 : .98) * lisse(e);
    _q.setFromEuler(_e.set(a.fl & FL.air ? Math.sin(U.uT.value * 4 + a.id) * .5 : 0, a.cap, a.fl & (FL.air | FL.stun) ? Math.sin(U.uT.value * 5 + a.id) * .3 : 0, 'YXZ')); _m.compose(_p.set(a.x, y, a.z), _q, _s.set(s, s, s)).toArray(I.im.instanceMatrix.array, i * 16); const w = I.at.array, j = i * 4; w[j] = a.fl & (FL.gel | FL.stun) ? 0 : a.ph; w[j + 1] = a.fl & FL.gel ? 0 : a.mar; w[j + 2] = a.att; w[j + 3] = (a.eq === this.camp ? 1 : 0) + (a.flash > .35 ? .5 : 0); a.haut = a.genre === 'g' ? 2.3 : 1.75;
  }
  casse(a) { const n = a.genre === 'g' ? 1 : 1, d = hyp(a.x - (a.dx ?? a.x - 1), a.z - (a.dz ?? a.z)) || 1; const kx = (a.x - (a.dx ?? a.x - .1)) / d, kz = (a.z - (a.dz ?? a.z - .1)) / d; for (let i = 0; i < n; i++) this.debris.push({ g: a.genre, eq: a.eq, x: a.x, y: .1 + a.y, z: a.z, vx: kx * (3 + rnd() * 3), vy: 5 + rnd() * 3, vz: kz * (3 + rnd() * 3), rx: 0, ry: a.cap, rz: 0, wx: (rnd() - .5) * 16, wz: (rnd() - .5) * 16, t: 0, s: a.genre === 'g' ? 1.35 : .98 }); this.E.gerbe({ x: a.x, y: .8, z: a.z, n: 7, c: [this.couleur(a.eq), '#ffd98a', '#f4ead2'], f: 6, s: .16, v: 5, d: .6, g: 14 }); }
  volants(dt, cpt) { for (let i = this.debris.length - 1; i >= 0; i--) { const d = this.debris[i]; d.t += dt; if (d.t > 1.3) { this.debris.splice(i, 1); continue; } d.vy -= 20 * dt; d.x += d.vx * dt; d.y += d.vy * dt; d.z += d.vz * dt; if (d.y < .15) { d.y = .15; d.vy *= -.35; d.vx *= .6; d.vz *= .6; d.wx *= .5; d.wz *= .5; } d.rx += d.wx * dt; d.rz += d.wz * dt; const I = this.IM[d.g], n = cpt[d.g]; if (n >= I.n) continue; cpt[d.g]++; const s = d.s * (d.t > .9 ? 1 - (d.t - .9) / .4 : 1); _m.compose(_p.set(d.x, d.y, d.z), _q.setFromEuler(_e.set(d.rx, d.ry, d.rz)), _s.set(s, s, s)).toArray(I.im.instanceMatrix.array, n * 16); I.at.array.set([0, 0, 0, d.eq === this.camp ? 1 : 0], n * 4); } }
  tour(a, dt, t) { const m = a.mesh; if (!m) return; m.position.set(a.x + (a.flash > .3 ? (rnd() - .5) * .08 : 0), 0, a.z); m.rotation.y = a.id; m.material.uniforms.uEtat.value.x = a.flash * .35; a.recul = Math.max(0, (a.recul || 0) - dt * 4); m.scale.set(1 + a.recul * .05, 1 - a.recul * .05, 1 + a.recul * .05); }
  coeur(a, dt, t) { const m = a.mesh; if (!m) return; m.position.set(a.x, 0, a.z); m.material.uniforms.uEtat.value.x = a.flash * .25; const q = a.pv / a.pvm, f = 1 + (1 - q) * 1.6, b = (t * f) % 1, p = Math.exp(-b * 9) + .6 * Math.exp(-Math.max(0, b - .22) * 9) * (b > .22 ? 1 : 0); a.coeur.position.set(a.x, 3.3, a.z); a.coeur.rotation.y = t * .5; a.coeur.scale.setScalar((1.02 + .16 * p) * (a.fini ? 0 : 1)); a.p = p; if (a.lum) { a.lum.i = .7 + p * .8; } }
  tarasque(a, dt, cap, v, t) { if (!a.mesh) return; let dc = ((cap - a.cap + 9.42478) % 6.283185) - 3.14159; if (dc < -3.14159) dc += 6.283185; a.cap += dc * Math.min(1, dt * 5); a.mar += (Math.min(1, v / 2.5) - a.mar) * Math.min(1, dt * 6); a.ph += dt * (1.6 + v * 1.7); if (a.att > 0) { a.att += dt * 1.7; if (a.att >= 1) a.att = 0; } const m = a.mesh, u = m.material.uniforms, n = Math.min(1, (t - a.ne) * .7); const g = a.att ? (a.att < .35 ? -a.att / .35 * .7 : -.7 + Math.min(1, (a.att - .35) / .12) * 1.7 - Math.max(0, a.att - .6) * 2.5) : 0; m.position.set(a.x, (lisse(n) - 1) * 4.5, a.z); m.rotation.y = a.cap; u.uVie.value.set(a.ph, a.mar, g, Math.sin(a.ph * .5) * .25 * a.mar); u.uEtat.value.set(a.flash * .5, a.fl & FL.gel ? 1 : 0, a.fl & FL.brule ? .7 : 0, 0); }
}
