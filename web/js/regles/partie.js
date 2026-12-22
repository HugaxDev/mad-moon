// Les règles, sans rien d'affiché. Même code dans le téléphone (solo) et sur le serveur (en ligne).
import { MAGES, SECOND, POUVOIRS } from './mages.js';
import { MAISONS, BUTINS, dedans, OBJETS, COEUR, DEPART, BASSIN, BONBONS, L, H, RUE, tourelles, trajet, pousse, bloque, dansBoite, Grille } from './carte.js';
import { pense } from './robots.js'; import { ACCESSOIRES, FORT, CASES, DEPART_SOUS, REVENTE, TRAPPE, POCHE, COMPOSANTS, conseil, bat, prixDe, PRIX_PARTITION } from './loge.js';

export const DT = .05;
export const ACTES = [0, 320, 740], ECLIPSE = 1140;
export const XP = n => 140 + 78 * (n - 1); // de n à n+1
export const NIVMAX = 12, NIV_ULT = 4, NIV_MAGIE = 5, NIV_POUVOIR = [3, 7, 9, 11];
const POIDS = { shuriken: 1, bulle: 1, elastique: 1, poing: 3, lance: 2, loup: 2, orbe: 3, vague: 3, tornade: 3 };
const hyp = Math.hypot, CC = { stun: 1, gel: 1, air: 1, root: 1 };

const DUREES = { coffre: 4.2, caisse: 1.5, bocal: .9, tiroir: .8, trappe: 1.1 };
export const COMBOS = {
  banquise: 'BANQUISE', courtcircuit: 'COURT-CIRCUIT', vapeur: 'VAPEUR', boue: 'BOUE', caramel: 'CARAMEL', fournaise: 'FOURNAISE',
  eclats: 'ÉCLATS', blizzard: 'BLIZZARD', prisme: 'PRISME', arcenciel: 'ARC-EN-CIEL', singularite: 'SINGULARITÉ', eclipse: 'ÉCLIPSE', golem: 'GOLEM ÉLÉMENTAIRE', tornade: 'TORNADE', rouille: 'ROUILLE', forge: 'FORGE', tsunami: 'ONDE DE CHOC',
};

export class Partie {
  // equipes : [[{mage, nom, bot: 0..2 | null}, ×3], [×3]]
  constructor({ graine = 1, equipes, rythme = 1 }) {
    this.t = 0; this.rythme = rythme; this.evs = []; this.agenda = []; this.nid = 1; this.g = graine >>> 0 || 1; this.fini = null; this.acte = 0;
    this.u = []; this.idx = new Map(); this.tirs = []; this.zones = []; this.ronds = []; this.dangers = []; this.domaines = [];
    this.maisons = MAISONS.map(m => ({ ...m, pvm: m.pv, feu: 0, mort: 0 })); this.objets = OBJETS.map((o, i) => ({ ...o, i, mort: 0 }));
    this.bonbons = BONBONS.map((b, i) => ({ ...b, i, t: 40 }));
    this.obst = { maisons: MAISONS.map(() => true), ronds: this.ronds }; this.grille = new Grille(); this.grilleG = new Grille(); this.butins = BUTINS.map(b => ({ ...b, la: 0, t: b.k === 'coffre' ? 80 : b.k === 'trappe' ? 0 : 18 })); this.or = []; 
    this.coeurs = COEUR.map((c, e) => this.cree('c', e, c.x, c.z, { r: 2.4, pv: 3500, res: .1 }));
    this.tours = tourelles().map(t => this.cree('t', t.e, t.x, t.z, { r: 1.35, pv: [2350, 2550, 2700][t.rang], rue: t.rue, rang: t.rang, res: .12, tir: 0, chauffe: 0 }));
    for (const s of [...this.coeurs, ...this.tours]) this.ronds.push({ x: s.x, z: s.z, r: s.r, fixe: true, u: s.id });
    this.zones.push({ id: this.nid++, el: 'eau', x: 0, z: 0, r: BASSIN.r, f: 1e9, perm: true, eq: 2 });
    this.heros = [];
    equipes.forEach((q, e) => q.forEach((j, i) => { const h = this.heros_(e, i, j); this.heros.push(h); }));
    this.vague = 0; this.tVague = 8; this.tBoss = 300; this.boss = null; this.tCaprice = 150; this.caprice = null; this.dernierCaprice = ''; this.tMorsure = 0; this.score = [0, 0]; this.combosEq = [0, 0]; this.nMorsures = 0;
    this.grille.maj(this.obst); this.grilleG.maj(this.obst, true);
  }
  al() { let t = this.g += 0x6D2B79F5; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }
  auHasard(a) { return a.length ? a[Math.floor(this.al() * a.length)] : null; }
  ev(o) { this.evs.push(o); }
  apres(d, f) { this.agenda.push({ t: this.t + d, f }); }
  par(id) { return this.idx.get(id); }
  cree(type, eq, x, z, p = {}) { const u = { id: this.nid++, type, eq, x, z, cap: eq ? -Math.PI / 2 : Math.PI / 2, vx: 0, vz: 0, r: .5, pv: 100, res: 0, et: {}, kx: 0, kz: 0, kt: 0, ne: this.t, ...p }; u.pvm = u.pv; this.u.push(u); this.idx.set(u.id, u); return u; }

  heros_(e, i, j) {
    const M = MAGES[j.mage], d = DEPART[e], z = (i - 1) * 3.2;
    const h = this.cree('h', e, d.x, z, { r: .55, pv: M.pv, mage: j.mage, nom: j.nom || M.nom, bot: j.bot ?? null, cos: j.cos | 0, titre: j.titre || 0, place: i, niv: 1, xp: 0, cds: { A: 0, B: 0, C: 0, U: 0, D: 0 }, folie: 0, tirT: 0, coups: 0, pouvoirs: [], poche: [], ab: -1, objets: {}, part: 0, sous: DEPART_SOUS, d0: 0, mag2: null, offre: null, attente: [],
      cmd: { mx: 0, mz: 0, att: 0, cap: null }, touches: {}, mortT: 0, serie: 0, dash: 2, dashT: 0, ia: {}, st: { k: 0, d: 0, a: 0, deg: 0, soin: 0, recu: 0, ctrl: 0, combos: 0, duos: 0, tours: 0, maisons: 0, sbires: 0, boss: 0, croque: 0, xp: 0, gros: 0, sous: 0, parf: 0 } });
    this.recalcule(h, true); return h;
  }
  recalcule(h, plein) {
    const M = MAGES[h.mage], m = { deg: 0, pv: 0, vit: 0, cd: 0, vol: 0, mur: 0, combo: 0, folie: 0, epine: 0, cad: 0, dash: 0, dashplus: 0, prix: 0, taille: 0, sursaut: 0, chasse: 0, regen: 0, seul: 0, maestro: 0, echo: 0, execute: 0, perce: 0, anti: 0, bouee: 0, armB: 0, armS: 0, tenace: 0, sels: 0, bis: 0, aura: 0 };
    for (const p of h.pouvoirs) for (const k in POUVOIRS[p].m) m[k] += POUVOIRS[p].m[k];
    for (const o in h.objets) { const q = ACCESSOIRES[o].m[h.objets[o] - 1]; for (const k in q) m[k] += q[k]; }
    h.m = m; const n = h.niv - 1, q = h.pvm ? h.pv / h.pvm : 1;
    h.pvm = Math.round(M.pv * M.bal * (1 + .085 * n) * (1 + m.pv)); h.pv = plein ? h.pvm : h.pvm * q;
    h.vit = M.vit * (1 + m.vit); h.mDeg = M.bal * (1 + .075 * n) * (1 + m.deg); h.res = M.res; h.cad = M.cad / (1 + m.cad); h.dashMax = 2 + m.dashplus; h.taille = 1 + m.taille; h.r = .55 * h.taille;
  }

  // --- recherche d'unités
  ennemis(eq, x, z, r, type) { const o = []; for (const c of this.u) { if (c.mort || c.eq === eq || (type && c.type !== type) || c.et.intouch) continue; const dx = c.x - x, dz = c.z - z, R = r + c.r; if (dx * dx + dz * dz <= R * R) o.push(c); } return o; }
  amis(eq, x, z, r, type) { const o = []; for (const c of this.u) { if (c.mort || c.eq !== eq || (type && c.type !== type)) continue; const dx = c.x - x, dz = c.z - z, R = r + c.r; if (dx * dx + dz * dz <= R * R) o.push(c); } return o; }
  proche(a, x, z) { let b = null, d = 1e9; for (const c of a) { const q = (c.x - x) ** 2 + (c.z - z) ** 2; if (q < d) { d = q; b = c; } } return b; }
  rond(h, x, z, r, f) { for (const c of this.ennemis(h.eq, x, z, r)) f(c); this.heurte(h, x, z, r, 45); }
  couloir(h, dx, dz, l, w, f, sec) { this.couloirA(h, h.x, h.z, dx, dz, l, w, f, sec); }
  couloirA(h, x, z, dx, dz, l, w, f, sec) {
    for (const c of this.ennemis(h.eq, x + dx * l / 2, z + dz * l / 2, l / 2 + w)) { const a = (c.x - x) * dx + (c.z - z) * dz, b = Math.abs((c.x - x) * dz - (c.z - z) * dx); if (a > -c.r && a < l + c.r && b < w + c.r) f(c); }
    if (!sec) for (let i = 1; i <= 3; i++) this.heurte(h, x + dx * l * i / 3.3, z + dz * l * i / 3.3, w, 40);
  }

  // --- états
  etat(c, k, d, v = 1, src) {
    if (c.mort || (CC[k] && (c.type === 't' || c.type === 'c' || c.et.carapace))) return;
    if (CC[k] || k === 'aveugle' || k === 'muet') {
      if (c.type === 'b') { if (k === 'air') return; d *= .3; }
      if (c.type === 'h' && c.m.sels && k !== 'root' && k !== 'aveugle' && src && this.t > (c.selsT || 0)) { c.selsT = this.t + 30; this.ev({ e: 'sels', i: c.id }); return; }
      if (c.type === 'h') { d *= 1 - c.m.tenace; if (this.t > (c.tenT || 0)) c.ten = 0; d *= 1 - Math.min(.7, c.ten || 0); if (CC[k]) { c.ten = (c.ten || 0) + .3; c.tenT = this.t + d + 3.5; } if (src?.st) src.st.ctrl += d; }
      if (k === 'air' && this.caprice?.n === 'apesanteur') d *= 1.6;
      if ((CC[k] && k !== 'root' || k === 'muet') && c.prep) c.prep = null;
      if (c.elan && !c.elan.intouch) c.elan = null;
    }
    const e = c.et[k], f = this.t + d; if (e && e.f > f && e.v >= v) return;
    c.et[k] = { f: e ? Math.max(e.f, f) : f, v: e ? Math.max(e.v, v) : v, s: src?.id }; if (CC[k] || k === 'aveugle' || k === 'muet') this.ev({ e: 'etat', i: c.id, k, d: +d.toFixed(2) });
  }
  air(c, d, src, style) { if (c.type === 't' || c.type === 'c') return; this.etat(c, 'air', d, 1, src); if (style && c.et.air) c.et.air.style = style; }
  recul(c, dx, dz, dist, d, force) { if (c.type === 't' || c.type === 'c' || c.type === 'b' || c.fixe || (c.et.carapace && !force)) return; const q = hyp(dx, dz) || 1; if (c.genre === 'colosse') dist *= .3; c.kx = dx / q * dist / d; c.kz = dz / q * dist / d; c.kt = this.t + d; }
  givre(h, c, n) { if (c.type === 't' || c.type === 'c' || c.mort) return; if (c.et.gel || this.t < (c.gelT || 0)) return; const e = c.et.givre, v = Math.min(4, (e ? e.v : 0) + n); c.et.givre = { f: this.t + 4, v }; if (v >= 4) { delete c.et.givre; c.gelT = this.t + 4.5; this.etat(c, 'gel', 1.1, 1, h); } }
  bouclier(h, c, v, d) { const e = c.et.bouclier; c.et.bouclier = { f: this.t + d, v: (e ? e.v * .5 : 0) + v * (h.type === 'h' ? 1 + .05 * (h.niv - 1) : 1) }; this.ev({ e: 'bouclier', i: c.id, d }); }
  soin(h, c, v) { if (c.mort || c.type === 't' || c.type === 'c') return; v *= h?.type === 'h' ? 1 + .055 * (h.niv - 1) : 1; if (c.et.anti) v *= 1 - c.et.anti.v; const a = c.pv; c.pv = Math.min(c.pvm, c.pv + v); if (h?.st && c.type === 'h') h.st.soin += c.pv - a; if (c.pv - a > 12) this.ev({ e: 'soin', i: c.id, v: Math.round(c.pv - a) }); }
  saute(h, x, z) { const p = pousse(x, z, h.r, this.obst); this.ev({ e: 'saute', i: h.id, x: h.x, z: h.z, X: p[0], Z: p[1] }); h.x = p[0]; h.z = p[1]; h.force = this.t + .1; }
  elan(h, dx, dz, dist, d, o = {}) { h.elan = { dx, dz, v: dist / d, f: this.t + d, vus: new Set(), pas: 0, ...o }; h.cap = Math.atan2(dx, dz); if (o.intouch) h.et.intouch = { f: this.t + d + .02, v: 1 }; this.ev({ e: 'elan', i: h.id, d, vol: !!o.vol, k: o.traine || (o.eclair ? 'foudre' : o.ombre ? 'ombre' : o.vol ? 'vent' : '') }); }

  // --- dégâts
  degats(src, c, v, el, o = {}) {
    if (!c || c.mort || c.et.intouch || this.fini) return 0;
    const S = src && src.type === 'h' ? src : src?.maitre ? this.par(src.maitre) : null, struct = c.type === 't' || c.type === 'c'; let faible = 0;
    if (struct && !this.prenable(c)) { this.ev({ e: 'pare', i: c.id }); return 0; }
    if (S) {
      v *= S.mDeg; if (struct) v *= (o.base ? 1.1 : .65) * (1 + S.m.mur) * (this.sbirePres(c) ? 1 : .35);
      if (struct && S.mage === 'gustave') v *= 1.6;
      if (S.m.seul && !this.amis(S.eq, S.x, S.z, 11, 'h').some(a => a !== S)) v *= 1.22;
      if (S.mage === 'kage' && c.type === 'h' && o.base && Math.cos(c.cap - Math.atan2(c.x - S.x, c.z - S.z)) > .35) v *= 1.4;
      if (S.mage === 'vertige' && c.et.air) v *= 1.25;
      if (S.auraV) v *= 1 + S.auraV; if (S.et.tempo) v *= 1 + S.et.tempo.v;
      if (c.type === 'h') { if (bat(el, MAGES[c.mage].el)) { v *= 1 + FORT; faible = 1; } if (S.m.execute && c.pv < c.pvm * .35) v *= 1 + S.m.execute; if (S.m.maestro) { const M = S.mae ||= { n: 0, f: 0 }; if (this.t > M.f) M.n = 0; v *= 1 + .03 * M.n; if (!o.base && !o.lien && !o.epine) { M.n = Math.min(5, M.n + (this.t > (M.p || 0) ? 1 : 0)); M.p = this.t + .3; M.f = this.t + 6; } } if (S.m.anti && !o.epine) c.et.anti = { f: this.t + 3, v: S.m.anti }; }
    }
    if (this.caprice?.n === 'sang' && !struct) v *= 1.22; if (src?.type === 't' && c.mage === 'gustave') v *= .65;
    if (this.acte === 2 && struct) v *= 1.5;
    if (c.et.mouille) { if (el === 'foudre') v *= 1.25; else if (el === 'feu') { v *= .85; delete c.et.mouille; o = {}; } else if (el === 'glace' && !struct) this.givre(src, c, 1); }
    if (c.type === 'h' && c.m.seul && !this.amis(c.eq, c.x, c.z, 11, 'h').some(a => a !== c)) v *= .88;
    if (c.type === 's' && src?.type === 'h' && !o.base) v *= .85;
    if (c.et.carapace) v *= .7; { const pe = S?.m.perce || 0, R = 1 - (1 - Math.max(-.2, (c.res || 0) - (c.et.rouille ? .2 : 0))) * (1 - (c.type === 'h' ? o.base ? c.m.armB : c.m.armS : 0)); v *= 1 - R * (1 - pe); } v *= .97 + this.al() * .06;
    if (src?.et?.aveugle && o.base) { this.ev({ e: 'rate', i: c.id }); return 0; }
    if (c.lien && c.lien.f > this.t && !o.lien && !o.epine) for (const id of c.lien.m) if (id !== c.id) { const q = this.par(id); if (q && !q.mort && q.lien === c.lien) this.degats(src, q, v * .4 / (S ? S.mDeg : 1), 'gomme', { lien: 1 }); }
    if (o.brule && !struct) { const e = c.et.brule; c.et.brule = { f: this.t + 2.6, v: Math.max(o.brule, e?.v || 0), s: src?.id || 0 }; }
    let q = v; const b = c.et.bouclier; if (b) { const pe = 1 + (S?.m.perce || 0), a = Math.min(b.v, q * pe); b.v -= a; q -= a / pe; if (b.v <= 0) { delete c.et.bouclier; this.ev({ e: 'brise', i: c.id }); } }
    if (c.et.dernier && q >= c.pv) q = Math.max(0, c.pv - 1);
    c.pv -= q; c.frappe = this.t; if (c.rentre && v > 1) this.annuleT(c);
    if (S) {
      S.actif = this.t; if (c.type === 'h') { c.touches[S.id] = this.t; S.st.deg += v; c.st.recu += v; S.st.gros = Math.max(S.st.gros, v); }
      const vol = S.m.vol + (this.caprice?.n === 'sang' ? .12 : 0); if (vol && !struct) { const a = S.pv; S.pv = Math.min(S.pvm, S.pv + v * vol * (c.type === 'h' ? 1 : .4) * (1 - (S.et.anti?.v || 0))); }
      if (S.niv >= NIV_ULT) this.folie(S, c.type === 'h' ? v / c.pvm * 34 : c.type === 'b' ? .35 : struct ? .6 : .25);
      if (c.type === 'h' && c.m.epine && src.type === 'h' && !o.epine && !o.lien) this.degats(c, src, v * c.m.epine / c.mDeg, 'terre', { epine: 1 });
    }
    if (c.type === 'h' && c.niv >= NIV_ULT) this.folie(c, v / c.pvm * 14);
    this.ev({ e: 'deg', i: c.id, s: src?.id || 0, v: Math.round(v), el, b: o.base ? 1 : 0, ...(faible ? { f: 1 } : {}) });
    if (c.type === 'h' && c.m.sursaut && c.pv > 0 && c.pv < c.pvm * .25 && this.t > (c.sursautT || 0)) { c.sursautT = this.t + 50; this.bouclier(c, c, c.pvm * .28, 4); }
    if (c.type === 'h' && c.m.bouee && c.pv > 0 && c.pv < c.pvm * .3 && this.t > (c.boueeT || 0)) { c.boueeT = this.t + 45; this.bouclier(c, c, c.pvm * c.m.bouee, 4); }
    if (c.genre === 'golem' && S && S.eq === c.eq) return v;
    if (c.pv <= 0) this.tue(c, src, S, el); return v;
  }
  folie(h, v) { if (h.folie >= 100 || h.niv < NIV_ULT) return; h.folie = Math.min(100, h.folie + v * (1 + h.m.folie)); if (h.folie >= 100) this.ev({ e: 'folie', i: h.id }); }
  prenable(c) {
    if (c.type === 't') { if (c.rang === 1) return !this.tours.some(t => t.eq === c.eq && t.rue === c.rue && t.rang === 0 && !t.mort); if (c.rang === 2) return [-1, 1].some(r => !this.tours.some(t => t.eq === c.eq && t.rue === r && t.rang < 2 && !t.mort)); return true; }
    return this.t >= ECLIPSE || this.tours.some(t => t.eq === c.eq && t.rang === 2 && t.mort);
  }
  sbirePres(c) { return this.t >= ECLIPSE || this.u.some(s => !s.mort && s.eq !== c.eq && s.eq !== 2 && (s.type === 's' || s.genre === 'tarasque' || s.genre === 'golem' || s.genre === 'colosse') && hyp(s.x - c.x, s.z - c.z) < 11); }

  tue(c, src, S, el) {
    if (c.mort) return; c.mort = this.t; c.pv = 0;
    if (c.type === 'h') {
      const T = 5 + c.niv * 1.35 + [0, 2, 9][this.acte]; c.mortT = this.t + T; c.st.d++; c.rentre = null; c.elan = null; c.prep = null; c.lien = null;
      if (!S) { let b = 0; for (const i in c.touches) if (c.touches[i] > b && this.t - c.touches[i] < 9) { b = c.touches[i]; S = this.par(+i); } }
      const aides = Object.keys(c.touches).filter(i => this.t - c.touches[i] < 9 && +i !== S?.id).map(i => this.par(+i)).filter(a => a && a.eq !== c.eq);
      let or = 0, prime = 0;
      if (S && S.eq !== c.eq) {
        prime = c.serie >= 2 ? Math.min(420, (c.serie - 1) * 75) : 0; or = Math.round((215 + 11 * c.niv) * (1 - .15 * Math.min(4, c.d0)) + prime + (this.score[0] + this.score[1] === 0 ? 100 : 0)); or = Math.round(or * (1 + 2 * this.retard(S.eq))); this.paie(S, or, c); for (const a of aides) this.paie(a, Math.round((or - prime) * (aides.length > 1 ? .4 : .55)), c); S.d0 = 0; c.d0++;
        S.st.k++; S.serie++; this.score[S.eq]++; const p = 95 + 24 * c.niv + (c.serie > 2 ? 60 : 0), ecart = 1 + Math.max(-.4, Math.min(.8, (c.niv - S.niv) * .16)); this.gagne(S, p * ecart); aides.forEach(a => { a.st.a++; this.gagne(a, p * .6); this.folie(a, 8); }); this.folie(S, 14);
        if (this.t - (S.dernierK || -99) < 10) S.multi = (S.multi || 1) + 1; else S.multi = 1; S.dernierK = this.t; if (S.m.chasse) for (const k in S.cds) S.cds[k] = Math.min(S.cds[k], this.t);
        if (S.multi > 1) S.st.multi = Math.max(S.st.multi || 0, S.multi);
      } else this.score[1 - c.eq]++;
      this.ev({ e: 'mort', i: c.id, s: S?.id || 0, a: aides.map(a => a.id), m: S?.multi || 1, T, el, par: src?.type || (src ? 'x' : 'lune'), fin: c.serie, or, prime }); c.serie = 0; c.touches = {}; c.et = {};
      if (this.score[0] + this.score[1] === 1) this.ev({ e: 'premier', i: S?.id || 0 });
    } else if (c.type === 's') {
      this.ev({ e: 'mort', i: c.id, s: src?.id || 0, el }); const v = { m: 17, d: 14, g: 38 }[c.genre] * (1 + this.t / 900); if (S) S.st.sbires++;
      const A = this.amis(1 - c.eq, c.x, c.z, 15, 'h'); const n = A.length; A.forEach(a => this.gagne(a, v * (a === S ? 1.25 : 1) / Math.pow(n, .62))); const or = { m: 17, d: 15, g: 42 }[c.genre] * (1 + this.t / 1400), mien = S && src?.type === 'h' || S && src?.maitre; if (mien) this.paie(S, Math.round(or), c, 1); const reste = A.filter(a => a !== S || !mien); reste.forEach(a => this.paie(a, or * (mien ? .4 : .5) / reste.length));
    } else if (c.type === 'g') { this.ev({ e: 'mort', i: c.id, s: src?.id || 0, el }); if (S && c.genre !== 'clone') this.gagne(S, 12); }
    else if (c.type === 't') {
      this.ev({ e: 'tour', i: c.id, s: S?.id || 0 }); const k = this.ronds.findIndex(r => r.u === c.id); if (k >= 0) this.ronds.splice(k, 1); this.grille.maj(this.obst);
      if (S) S.st.tours++; for (const h of this.heros) if (h.eq !== c.eq) { this.gagne(h, 130 + 40 * c.rang); this.paie(h, 110 + 30 * c.rang + (h === S ? 90 : 0), h, 2); }
    } else if (c.type === 'b') {
      const eq = S ? S.eq : 1 - (src?.eq || 0); this.ev({ e: 'boss', k: 'mort', eq, i: c.id }); if (S) S.st.boss++; this.boss = null; this.tBoss = this.t + 210;
      for (const h of this.heros) if (h.eq === eq) { this.gagne(h, 170); this.paie(h, 150, h, 2); this.folie(h, 30); h.et.bravoure = { f: this.t + 80, v: 1 }; }
      let rue = 1, best = 1e9; for (const r of [-1, 1]) { const v = this.tours.filter(t => t.eq !== eq && t.rue === r && !t.mort).reduce((a, t) => a + t.pv, 0); if (v < best) { best = v; rue = r; } }
      this.apres(3, () => { const g = this.cree('g', eq, 0, 0, { genre: 'tarasque', pv: 3000 + this.t * 1.6, deg: 130, r: 1.7, vit: 3.6, cad: 1.5, por: 3.2, res: .2, rue, ttl: this.t + 100, taille: 1 }); g.trajet = this.trajetDepuis(eq, rue, 0); this.ev({ e: 'boss', k: 'allie', eq, i: g.id }); });
    } else if (c.type === 'c') { this.fini = { eq: 1 - c.eq, t: this.t }; this.ev({ e: 'fin', eq: 1 - c.eq }); }
  }
  // --- la Loge : sous, accessoires, trappe
  retard(e) { const g = [0, 0]; for (const h of this.heros) g[h.eq] += h.st.sous; return Math.max(0, Math.min(.25, (g[1 - e] - g[e]) / (g[0] + g[1] + 2500))); } // l'équipe menée gagne un peu plus vite
  paie(h, v, o, k = 0) { if (!h?.st || v <= 0) return; h.sous += v; h.st.sous += v; if (o && v >= 4) this.ev({ e: 'sous', i: h.id, v: Math.round(v), x: +o.x.toFixed(1), z: +o.z.toFixed(1), k }); }
  loge(h) { return !!h.mort || hyp(h.x - DEPART[h.eq].x, h.z) < 9.5; }
  achete(h, k) { const A = Object.hasOwn(ACCESSOIRES, k) && ACCESSOIRES[k]; if (!A || this.fini || !this.loge(h)) return false; const n = h.objets[k] || 0, p = prixDe(h.objets, k, h.poche); if (n >= 2 || h.sous < p || (!n && Object.keys(h.objets).length >= CASES)) return false; h.sous -= p; { const q = h.poche.indexOf(A.comp); if (q >= 0) h.poche.splice(q, 1); } h.objets[k] = n + 1; this.recalcule(h); this.ev({ e: 'achat', i: h.id, k, n: n + 1 }); return true; }
  partition(h, n) { if (this.fini || h.part || (n !== 1 && n !== 2) || !this.loge(h) || h.sous < PRIX_PARTITION) return false; h.sous -= PRIX_PARTITION; h.part = n; this.ev({ e: 'part', i: h.id, n }); return true; }
  rivet(h, c) { if (c.type === 'h' && h.mage === 'gustave') this.bouclier(h, h, 40 + h.pvm * .03, 3.5); }
  tempo(h) { if (h.mage !== 'melodie') return; for (const a of this.amis(h.eq, h.x, h.z, 8, 'h')) { this.etat(a, 'vite', 1.8, .12, h); this.etat(a, 'tempo', 1.8, .07, h); } }
  vend(h, k) { if (!Object.hasOwn(h.objets, k) || this.fini || !this.loge(h)) return false; const A = ACCESSOIRES[k], v = Math.round((A.prix[0] + (h.objets[k] > 1 ? A.prix[1] : 0)) * REVENTE); delete h.objets[k]; h.sous += v; this.recalcule(h); this.ev({ e: 'vente', i: h.id, k, v }); return true; }
  rentre(h) { if (h.mort || h.rentre || this.fini || h.prep || h.elan || h.et.stun || h.et.gel || h.et.air || h.et.root || this.loge(h)) return false; h.rentre = { t: this.t, f: this.t + TRAPPE }; this.ev({ e: 'trappe', i: h.id, d: TRAPPE }); return true; }
  annuleT(h) { h.rentre = null; this.ev({ e: 'trappe-', i: h.id }); }
  parfait(h) { if (this.t < (h.parfT || 0)) return; h.parfT = this.t + 1.2; h.st.parf++; for (const k of ['A', 'B', 'C', 'D']) h.cds[k] = Math.max(this.t, h.cds[k] - 1.5); this.folie(h, 5); this.paie(h, 8, h); this.ev({ e: 'parfait', i: h.id }); }
  gagne(h, v) {
    if (h.niv >= NIVMAX) return; const moy = this.heros.reduce((a, q) => a + q.niv, 0) / this.heros.length; v *= this.rythme * (1 + Math.max(-.25, Math.min(.5, (moy - h.niv) * .18))); h.xp += v; h.st.xp += v;
    while (h.niv < NIVMAX && h.xp >= XP(h.niv)) {
      h.xp -= XP(h.niv); h.niv++; const a = h.pvm; this.recalcule(h); if (!h.mort) h.pv = Math.min(h.pvm, h.pv + (h.pvm - a) + 40); this.ev({ e: 'niv', i: h.id, n: h.niv });
      if (h.niv === NIV_MAGIE) h.attente.push('magie'); if (NIV_POUVOIR.includes(h.niv)) h.attente.push('pouvoir');
    }
    this.propose(h);
  }
  propose(h) {
    if (h.offre || !h.attente.length) return; const type = h.attente.shift(); let c;
    const tire = (a, n) => { a = [...a]; const o = []; while (o.length < n && a.length) o.push(a.splice(Math.floor(this.al() * a.length), 1)[0]); return o; };
    if (type === 'magie') c = tire(Object.keys(MAGES).filter(m => m !== h.mage), 3);
    else { const libres = Object.keys(POUVOIRS).filter(p => !h.pouvoirs.includes(p)); c = [...tire(libres.filter(p => !POUVOIRS[p].noir), 2), ...tire(libres.filter(p => POUVOIRS[p].noir), 1)]; }
    h.offre = { type, c, t: this.t }; this.ev({ e: 'offre', i: h.id, type, c });
  }
  choisit(h, k) { const o = h.offre; if (!o || !o.c[k]) return; h.offre = null; if (o.type === 'magie') { h.mag2 = o.c[k]; h.cds.D = this.t + 1; } else { h.pouvoirs.push(o.c[k]); this.recalcule(h); if (POUVOIRS[o.c[k]].m.pv > 0) h.pv = Math.min(h.pvm, h.pv + h.pvm * .15); } this.ev({ e: 'choix', i: h.id, type: o.type, c: o.c[k] }); this.propose(h); }

  // --- maisons et objets
  heurte(h, x, z, r, v, el) {
    for (const m of this.maisons) if (!m.mort && dansBoite(x, z, r, m.x, m.z, m.w / 2, m.d / 2)) this.degMaison(h, m, v, el || MAGES[h?.mage]?.el, x, z);
    for (const o of this.objets) if (!o.mort && hyp(o.x - x, o.z - z) < r + .8) this.creve(h, o);
  }
  casse(h, x, z, r, v) { for (const m of this.maisons) if (!m.mort && dansBoite(x, z, r, m.x, m.z, m.w / 2, m.d / 2)) this.degMaison(h, m, v, MAGES[h?.mage]?.el, x, z); }
  degMaison(h, m, v, el, x, z) {
    if (h?.m) v *= h.mDeg * (1 + h.m.mur); m.pv -= v; if (el === 'feu') { m.feu = this.t + 7; m.feuS = h?.id; } else if (el === 'eau' || el === 'glace') m.feu = 0;
    const px = Math.max(m.x - m.w / 2, Math.min(m.x + m.w / 2, x)), pz = Math.max(m.z - m.d / 2, Math.min(m.z + m.d / 2, z));
    if (m.pv <= 0) this.ruine(h, m, px, pz, el); else this.ev({ e: 'maison', i: m.i, q: +(m.pv / m.pvm).toFixed(2), x: +px.toFixed(1), z: +pz.toFixed(1), el, v: Math.round(v) });
  }
  ruine(h, m, x, z, el) {
    if (m.mort) return; m.mort = this.t; m.pv = 0; this.obst.maisons[m.i] = false; this.grille.maj(this.obst); this.grilleG.maj(this.obst, true); this.ev({ e: 'ruine', i: m.i, x, z, el }); this.repand(m, x, z); for (const c of this.heros) if (c.ab === m.i && !c.mort) { this.degats(c.eq === h?.eq ? null : h, c, c.eq === h?.eq ? 70 : 120, 'terre'); this.etat(c, 'stun', .7, 1, h); c.ab = -1; c.fo = null; } if (h?.st) { h.st.maisons++; this.gagne(h, 26); this.paie(h, 25, { x, z }); }
    for (const c of this.u) if (!c.mort && c.type !== 't' && c.type !== 'c' && c.eq !== h?.eq && dansBoite(c.x, c.z, 2.4 + c.r, m.x, m.z, m.w / 2, m.d / 2)) { this.degats(h, c, 130, 'terre'); this.air(c, .5, h); }
  }
  // --- fouiller les maisons
  fouille(h, fige) {
    const t = this.t, m = dedans(h.x, h.z, this.obst); if (m !== h.ab) { h.ab = m; this.ev({ e: 'seuil', i: h.id, m }); }
    if (m >= 0 && t > (h.vuT || 0) && !this.heros.some(o => o.eq !== h.eq && !o.mort && (o.ab === m || hyp(o.x - h.x, o.z - h.z) < 3.6))) h.et.invis = { f: t + .16, v: 1, abri: 1 }; // à l'abri des regards
    let b = null, best = 1.75; if (m >= 0 && !fige && !h.prep && !h.elan && !h.cmd.att && h.kt < t) for (const q of this.butins) if (q.m === m && q.la && !(q.k === 'bocal' && h.pv > h.pvm * .93) && !(q.k === 'trappe' && t < (h.caveT || 0))) { const d = hyp(q.X - h.x, q.Z - h.z) + (q.k === 'trappe' ? .5 : 0); if (d < best) { best = d; b = q; } }
    if (!b) { if (h.fo) { h.fo = null; this.ev({ e: 'fouille-', i: h.id }); } return; } const D = DUREES[b.k]; if (h.fo?.i !== b.i) { h.fo = { i: b.i, t: 0, d: D }; this.ev({ e: 'fouille', i: h.id, b: b.i, d: D }); } h.fo.t += DT; if (h.fo.t >= D) { h.fo = null; this.prend(h, b); }
  }
  prend(h, b) {
    const t = this.t, o = { e: 'butin', i: b.i, h: h.id, k: b.k }; if (b.k === 'trappe') { const c = this.butins.find(q => q.k === 'trappe' && q !== b); h.caveT = t + 12; if (!this.obst.maisons[c.m]) { this.ev({ ...o, k: 'eboule' }); return; } const x = h.x, z = h.z; h.x = c.X; h.z = c.Z; h.force = t + .3; h.vuT = 0; this.ev({ e: 'tunnel', i: h.id, x: +x.toFixed(1), z: +z.toFixed(1), X: h.x, Z: h.z }); return; }
    b.la = 0; b.t = t + { coffre: 170, caisse: 85, bocal: 60, tiroir: 55 }[b.k]; h.st.fouilles = (h.st.fouilles || 0) + 1;
    if (b.k === 'coffre') { o.v = Math.round(190 + Math.min(150, t * .16)); this.paie(h, o.v, b, 3); this.gagne(h, 45); for (const a of this.heros) if (a.eq === h.eq && a !== h) this.paie(a, 60, a, 3); this.ev({ e: 'alarme', m: b.m, i: h.id, eq: h.eq }); h.vuT = t + 3; }
    else if (b.k === 'caisse') { if (h.poche.length >= POCHE) { o.v = 75; this.paie(h, 75, b, 3); } else { const v = this.al() < .55 && conseil({ mage: h.mage, objets: h.objets }, this.heros.filter(q => q.eq !== h.eq)); o.c = v && !h.poche.includes(ACCESSOIRES[v].comp) ? ACCESSOIRES[v].comp : this.auHasard(Object.keys(COMPOSANTS).filter(c => !h.poche.includes(c))); h.poche.push(o.c); } this.gagne(h, 12); }
    else if (b.k === 'bocal') { this.soin(null, h, h.pvm * .32); for (const k of ['lent', 'root', 'brule', 'anti', 'muet', 'aveugle']) delete h.et[k]; this.etat(h, 'vite', 2.5, .2, h); }
    else { this.gagne(h, 10); if (this.al() < .16 && h.niv >= 4) { o.lettre = 1; this.folie(h, 22); } else { o.v = Math.round(32 + this.al() * 34 + t * .025); this.paie(h, o.v, b, 3); } }
    this.ev(o);
  }
  repand(m, x, z) { for (const b of this.butins) if (b.m === m.i) { if (b.la) { const [n, v] = { coffre: [6, 38], caisse: [2, 32], tiroir: [1, 40] }[b.k] || [0, 0]; for (let i = 0; i < n; i++) { const a = this.al() * 6.28, r = 1 + this.al() * 3.4, p = pousse(b.x + Math.cos(a) * r, b.z + Math.sin(a) * r, .5, this.obst), o = { i: this.nid++, x: +p[0].toFixed(1), z: +p[1].toFixed(1), v, f: this.t + 30, d: this.t + .9 }; this.or.push(o); this.ev({ e: 'or', i: o.i, x: o.x, z: o.z, v }); } } b.la = 0; b.t = 1e9; } }
  ruineProche(x, z, r) { return this.maisons.some(m => m.mort && dansBoite(x, z, r, m.x, m.z, m.w / 2, m.d / 2)); }
  creve(h, o) {
    if (o.mort) return; o.mort = this.t + 45; this.ev({ e: 'objet', i: o.i }); const s = h || { eq: 2, id: 0 };
    if (o.t === 'citerne') this.sol(s, 'eau', o.x, o.z, 5.2, 11);
    else { for (const c of this.ennemis(s.eq, o.x, o.z, 3.6)) { this.degats(h, c, 95, 'feu', h ? { brule: 24 } : {}); this.recul(c, c.x - o.x, c.z - o.z, 2.2, .25); } this.sol(s, 'feu', o.x, o.z, 3.2, 5); for (const m of this.maisons) if (!m.mort && dansBoite(o.x, o.z, 4, m.x, m.z, m.w / 2, m.d / 2)) this.degMaison(h, m, 120, 'feu', o.x, o.z); }
  }
  rondFixe(h, x, z, r, d, el) { if (!this.grille.libre(x, z)) return; const o = { id: this.nid++, x, z, r, f: this.t + d, el, eq: h.eq }; this.ronds.push(o); this.ev({ e: 'bloc', i: o.id, x: +x.toFixed(2), z: +z.toFixed(2), r, d, el }); for (const c of this.u) if (!c.mort && c.type !== 't' && c.type !== 'c' && hyp(c.x - x, c.z - z) < r + c.r) { const p = pousse(c.x, c.z, c.r, this.obst); c.x = p[0]; c.z = p[1]; c.force = this.t + .1; } }

  // --- éléments au sol
  sol(h, el, x, z, r, ttl) {
    const q = { el: el === 'halo' ? 'lumiere' : el }; if (el !== 'halo') { const n = this.reagit(el, x, z, r, h); if (n === 'pris') return null; }
    for (const o of this.zones) if (o.el === el && !o.perm && o.eq === h.eq && hyp(o.x - x, o.z - z) < 1.1 && Math.abs(o.r - r) < 1) { o.f = Math.max(o.f, this.t + ttl); this.ev({ e: 'zmaj', i: o.id, el, r: o.r, d: +(o.f - this.t).toFixed(1) }); return o; }
    const o = { id: this.nid++, el, x, z, r, f: this.t + ttl, eq: h.eq, s: h.id, ne: this.t }; this.zones.push(o); if (this.zones.length > 46) { const k = this.zones.findIndex(q => !q.perm); this.ev({ e: 'zfin', i: this.zones[k].id }); this.zones.splice(k, 1); }
    this.ev({ e: 'zone', i: o.id, el, x: +x.toFixed(2), z: +z.toFixed(2), r, d: ttl, eq: h.eq }); return o;
  }
  change(o, el, ttl, r, h) { if (o.perm) { if (!o.retour) o.vrai = o.el; o.retour = this.t + ttl; } else o.f = this.t + ttl; o.el = el; if (r && !o.perm) o.r = r; if (h) { o.eq = h.eq; o.s = h.id; } this.ev({ e: 'zmaj', i: o.id, el, r: o.r, d: ttl, eq: o.eq }); }
  combo(h, n, o, x, z, r) {
    const b = o && o.s && o.s !== h.id ? this.par(o.s) : null, duo = b && b.eq === h.eq && b.type === 'h' ? b : null, S = h.type === 'h' ? h : this.par(h.maitre);
    if (S?.st) { const cT = S.comboT ||= {}; if (this.t - (cT[n] ?? -9) > 3) { cT[n] = this.t; S.st.combos++; this.combosEq[S.eq]++; this.gagne(S, 12); this.paie(S, duo ? 12 : 5, { x, z }); this.folie(S, 4); if (duo) { this.paie(duo, 12, { x, z }); S.st.duos++; duo.st.duos++; this.gagne(duo, 16); this.folie(duo, 5); this.folie(S, 4); } this.ev({ e: 'combo', n, x: +x.toFixed(1), z: +z.toFixed(1), r: +r.toFixed(1), a: S.id, b: duo ? duo.id : 0 }); } }
    return (duo ? 1.35 : 1) * (S?.m ? 1 + S.m.combo : 1);
  }
  chaine(o) { const vus = new Set([o]), f = [o]; while (f.length) { const a = f.pop(); for (const b of this.zones) if (!vus.has(b) && b.el === a.el && hyp(a.x - b.x, a.z - b.z) < a.r + b.r - .3) { vus.add(b); f.push(b); } } return [...vus]; }
  dansZones(h, zs, f) { const eq = h.eq; for (const c of this.u) if (!c.mort && c.eq !== eq && !c.et.intouch && c.type !== 't' && c.type !== 'c' && zs.some(o => hyp(c.x - o.x, c.z - o.z) < o.r + c.r * .5)) f(c); }
  // Un élément arrive sur un disque : réactions avec ce qui s'y trouve
  reagit(el, x, z, r, h, tn) {
    for (const g of this.u) if (g.genre === 'golem' && !g.mort && g.eq === h.eq && g.el !== el && el !== 'terre' && hyp(g.x - x, g.z - z) < r + g.r + .3 && this.t > (g.elT || 0)) { g.el = el; g.elF = this.t + 12; g.elT = this.t + 2; if (el === 'eau' || el === 'lumiere') g.pv = Math.min(g.pvm, g.pv + g.pvm * .4); this.combo(h, 'golem', { s: g.maitre }, g.x, g.z, 2); this.ev({ e: 'golem', i: g.id, el }); }
    let pris = null; const faits = new Set();
    for (const o of [...this.zones]) {
      if (faits.has(o) || hyp(o.x - x, o.z - z) > o.r + r - .25) continue; const c = el + '+' + o.el; let k;
      if (c === 'glace+eau') { const g = this.chaine(o); g.forEach(q => faits.add(q)); k = this.combo(h, 'banquise', o, o.x, o.z, o.r); this.dansZones(h, g, u => { this.degats(h, u, 60 * k, 'glace'); if (this.t > (u.gelT || 0)) { u.gelT = this.t + 5; this.etat(u, 'gel', 1.25 * Math.min(1.3, k), 1, h); } }); g.forEach(q => this.change(q, 'glace', 6, 0, h)); }
      else if (c === 'foudre+eau') { const g = this.chaine(o); g.forEach(q => faits.add(q)); k = this.combo(h, 'courtcircuit', o, o.x, o.z, o.r); g.forEach(q => { q.elec = this.t + 2.4; q.elecS = h.id; q.elecK = k; this.ev({ e: 'elec', i: q.id, d: 2.4 }); }); this.dansZones(h, g, u => { this.degats(h, u, 55 * k, 'foudre'); this.etat(u, 'stun', .55, 1, h); }); }
      else if (c === 'feu+eau') { k = this.combo(h, 'vapeur', o, o.x, o.z, o.r); this.dansZones(h, [o], u => { this.degats(h, u, 60 * k, 'eau'); this.etat(u, 'aveugle', 1, 1, h); }); this.change(o, 'vapeur', 3.5, Math.min(o.r, 6), h); pris = 'pris'; }
      else if (c === 'eau+feu') { k = this.combo(h, 'vapeur', o, o.x, o.z, o.r); this.change(o, 'vapeur', 3.5, o.r * 1.2, h); }
      else if (c === 'terre+eau' || c === 'eau+boue') { if (el === 'terre') { this.combo(h, 'boue', o, o.x, o.z, o.r); this.change(o, 'boue', 5.5, 0, h); } }
      else if (c === 'feu+gomme' || c === 'gomme+feu') { k = this.combo(h, 'caramel', o, o.x, o.z, o.r); this.dansZones(h, [o], u => this.degats(h, u, 80 * k, 'feu', { brule: 30 })); this.change(o, 'caramel', 5, Math.max(o.r, r * .8), h); pris = 'pris'; }
      else if (c === 'vent+feu') { k = this.combo(h, 'fournaise', o, o.x, o.z, o.r); this.change(o, 'feu', 4.5, Math.min(6, o.r * 1.55), h); o.fort = k * 1.5; this.dansZones(h, [o], u => this.degats(h, u, 70 * k, 'feu', { brule: 30 })); }
      else if (c === 'feu+glace') { this.change(o, 'eau', 5, 0, h); this.combo(h, 'vapeur', null, o.x, o.z, .5); pris = 'pris'; }
      else if (c === 'foudre+glace' || c === 'terre+glace' || c === 'son+glace' || c === 'fer+glace') { const g = this.chaine(o); g.forEach(q => faits.add(q)); k = this.combo(h, 'eclats', o, o.x, o.z, o.r); this.ev({ e: 'fx', n: 'eclats', x: o.x, z: o.z, r: o.r }); this.dansZones(h, g, u => this.degats(h, u, 125 * k, 'glace')); g.forEach(q => q.perm ? (q.retour = this.t) : this.finZone(q)); }
      else if (c === 'vent+glace' || c === 'glace+vent') { k = this.combo(h, 'blizzard', o, o.x, o.z, o.r); this.change(o, 'blizzard', 4.5, Math.min(6.5, o.r * 1.45), h); o.fort = k; }
      else if (c === 'fer+eau') { k = this.combo(h, 'rouille', o, o.x, o.z, o.r); this.dansZones(h, [o], u => { this.degats(h, u, 60 * k, 'fer'); this.etat(u, 'rouille', 5, .15, h); }); }
      else if (c === 'fer+feu') { k = this.combo(h, 'forge', o, o.x, o.z, o.r); this.ev({ e: 'fx', n: 'forge', x: o.x, z: o.z, r: o.r }); for (const a of this.amis(h.eq, o.x, o.z, Math.max(5, o.r + 2), 'h')) this.bouclier(h, a, 110 * k, 4); }
      else if (c === 'son+eau') { k = this.combo(h, 'tsunami', o, o.x, o.z, o.r); this.ev({ e: 'fx', n: 'tsunami', x: o.x, z: o.z, r: o.r }); this.dansZones(h, [o], u => { this.degats(h, u, 75 * k, 'son'); this.recul(u, u.x - o.x, u.z - o.z, 3.5, .35); }); }
      else if (c === 'vent+vapeur') this.finZone(o);
      else if (c === 'lumiere+glace') { k = this.combo(h, 'prisme', o, o.x, o.z, 7); this.ev({ e: 'fx', n: 'prisme', x: o.x, z: o.z }); for (const u of this.ennemis(h.eq, o.x, o.z, 7.5)) this.degats(h, u, 95 * k, 'lumiere'); for (const a of this.amis(h.eq, o.x, o.z, 7.5, 'h')) this.soin(h, a, 60 * k); if (o.perm) o.retour = this.t; else this.finZone(o); }
      else if (c === 'lumiere+vapeur') { k = this.combo(h, 'arcenciel', o, o.x, o.z, 7); this.ev({ e: 'fx', n: 'arcenciel', x: o.x, z: o.z }); for (const a of this.amis(h.eq, o.x, o.z, 8, 'h')) { this.soin(h, a, 130 * k); this.etat(a, 'vite', 3, .25, h); } if (!o.perm) this.finZone(o); }
      else if (c === 'ombre+halo') { k = this.combo(h, 'eclipse', o, o.x, o.z, o.r); for (const u of this.ennemis(h.eq, o.x, o.z, o.r)) this.degats(h, u, 120 * k, 'ombre'); this.finZone(o); }
      else if (el === 'gravite' && o.el !== 'halo') { if (tn && !tn.el) { tn.el = { caramel: 'feu', vapeur: 'eau', blizzard: 'glace' }[o.el] || o.el; this.combo(h, 'singularite', o, x, z, r); } if (!o.perm) { if (tn) this.finZone(o); else { o.x += (x - o.x) * .7; o.z += (z - o.z) * .7; this.ev({ e: 'zbouge', i: o.id, x: +o.x.toFixed(2), z: +o.z.toFixed(2) }); } } }
    }
    return pris;
  }
  finZone(o) { const i = this.zones.indexOf(o); if (i >= 0) { this.zones.splice(i, 1); this.ev({ e: 'zfin', i: o.id }); } }

  // --- alertes, territoires, tirs
  alerte(h, x, z, r, d, n) { this.ev({ e: 'alerte', n, x: +x.toFixed(2), z: +z.toFixed(2), r, d, eq: h.eq, i: h.id }); this.dangers.push({ x, z, r, f: this.t + d + .1, eq: h.eq }); }
  domaine(h, el, x, z, r, d, suit) { this.ev({ e: 'domaine', el, x: +x.toFixed(2), z: +z.toFixed(2), r, d, eq: h.eq, i: h.id, suit: suit || 0 }); this.dangers.push({ x, z, r, f: this.t + d, eq: h.eq, dom: 1, suit }); this.casse(h, x, z, r * .8, 120); }
  tir(h, p) { const o = { id: this.nid++, x: h.x + p.dx * .7, z: h.z + p.dz * .7, eq: h.eq, s: h.id, vus: new Set(), d: 0, tr: 0, ...p }; this.tirs.push(o); this.ev({ e: 'tir', i: o.id, n: p.n, x: +o.x.toFixed(2), z: +o.z.toFixed(2), dx: +p.dx.toFixed(3), dz: +p.dz.toFixed(3), v: p.v, p: p.p, r: p.r, s: h.id, c: p.vers || 0, ret: p.retour ? 1 : 0, el: p.el }); return o; }
  souffle(h, dx, dz, l, w) { for (const o of [...this.tirs]) if (o.eq !== h.eq) { const a = (o.x - h.x) * dx + (o.z - h.z) * dz, b = Math.abs((o.x - h.x) * dz - (o.z - h.z) * dx); if (a > 0 && a < l && b < w) this.finTir(o, 'souffle'); } }
  finTir(o, k) { const i = this.tirs.indexOf(o); if (i < 0) return; this.tirs.splice(i, 1); this.ev({ e: 'tfin', i: o.id, x: +o.x.toFixed(2), z: +o.z.toFixed(2), k }); }
  // deux sorts qui se croisent : l'élément le plus fort traverse, à force égale les deux éclatent
  chocs() {
    const G = this.tirs.filter(o => POIDS[o.n] && !o.rev && !o.vers); for (let i = 0; i < G.length; i++) for (let j = i + 1; j < G.length; j++) { const a = G[i], b = G[j]; if (a.eq === b.eq || a.fini || b.fini || hyp(a.x - b.x, a.z - b.z) > a.r + b.r + .6) continue; const d = POIDS[a.n] + (bat(a.el, b.el) ? 2 : 0) - POIDS[b.n] - (bat(b.el, a.el) ? 2 : 0), x = (a.x + b.x) / 2, z = (a.z + b.z) / 2; this.ev({ e: 'choc', x: +x.toFixed(1), z: +z.toFixed(1), a: a.el, b: b.el, g: Math.sign(d) }); if (d <= 0) { a.fini = 1; this.finTir(a, 'choc'); } if (d >= 0) { b.fini = 1; this.finTir(b, 'choc'); } }
  }
  avanceTirs() {
    this.chocs();
    for (const o of [...this.tirs]) {
      const h = this.par(o.s); if (o.vers) { const c = this.par(o.vers); if (c && !c.mort && !c.et.cache) { const dx = c.x - o.x, dz = c.z - o.z, d = hyp(dx, dz) || 1; o.dx = dx / d; o.dz = dz / d; } else o.vers = 0; }
      if (o.guide) { const c = this.proche(this.ennemis(o.eq, o.x + o.dx * 4, o.z + o.dz * 4, 4.5, 'h'), o.x, o.z); if (c) { const dx = c.x - o.x, dz = c.z - o.z, d = hyp(dx, dz) || 1, g = o.guide * .35; o.dx += (dx / d - o.dx) * g; o.dz += (dz / d - o.dz) * g; const q = hyp(o.dx, o.dz) || 1; o.dx /= q; o.dz /= q; } }
      if (o.rev && h) { const dx = h.x - o.x, dz = h.z - o.z, d = hyp(dx, dz) || 1; o.dx = dx / d; o.dz = dz / d; if (d < 1.2) { this.finTir(o, 'retour'); continue; } }
      if (POIDS[o.n]) for (const c of this.heros) if (c.eq !== o.eq && !c.mort && c.elan?.dash && !(o.pf ||= new Set()).has(c.id) && hyp(c.x - o.x, c.z - o.z) < o.r + c.r + .8) { o.pf.add(c.id); this.parfait(c); }
      const pas = o.v * DT, n = Math.max(1, Math.ceil(pas / .6)); let fin = null;
      for (let k = 0; k < n && !fin; k++) {
        o.x += o.dx * pas / n; o.z += o.dz * pas / n; o.d += pas / n;
        const b = bloque(o.x, o.z, Math.min(.35, o.r), this.obst);
        if (b !== -2 && !o.vers) { if (b >= 0 && !(o.vusM ||= new Set()).has(b)) { o.vusM.add(b); this.degMaison(h, this.maisons[b], o.n === 'base' ? 14 : 105, o.el, o.x, o.z); } if (!o.fantome) { if (o.mur) o.mur(o.x, o.z); fin = 'mur'; break; } }
        if (!o.fantome && !o.vers) for (const m of this.ronds) if (!m.fixe && m.eq !== o.eq && hyp(m.x - o.x, m.z - o.z) < m.r + .2) { m.f = Math.min(m.f, this.t + (o.n === 'base' ? m.f - this.t - .3 : 0)); fin = 'mur'; break; }
        if (fin) break;
        if (o.n !== 'base') for (const q of this.objets) if (!q.mort && hyp(q.x - o.x, q.z - o.z) < o.r + .7) this.creve(h, q);
        const cs = o.vers ? [this.par(o.vers)].filter(c => c && !c.mort && hyp(c.x - o.x, c.z - o.z) < c.r + .45) : this.ennemis(o.eq, o.x, o.z, o.r);
        for (const c of cs) {
          if (o.vus.has(c.id)) continue; if (c.et.intouch) { if (o.vers) fin = 'rate'; continue; }
          if (c.et.renvoi) { this.ev({ e: 'renvoi', i: c.id }); o.eq = c.eq; o.s = c.id; o.vers = o.vers && h ? h.id : 0; o.dx = -o.dx; o.dz = -o.dz; o.d = 0; o.vus.clear(); this.ev({ e: 'tir', i: o.id, n: o.n, x: +o.x.toFixed(2), z: +o.z.toFixed(2), dx: +o.dx.toFixed(3), dz: +o.dz.toFixed(3), v: o.v, p: o.p, r: o.r, s: c.id, c: o.vers, el: o.el }); break; }
          o.vus.add(c.id); o.touche?.(c, o); this.ev({ e: 'coup', i: o.id, c: c.id, x: +o.x.toFixed(1), z: +o.z.toFixed(1) }); if (!o.perce) { fin = 'coup'; break; }
        }
      }
      if (o.aimant) for (const c of this.ennemis(o.eq, o.x, o.z, o.aimant)) if (c.type !== 'b') this.recul(c, o.x - c.x, o.z - c.z, .16, .06);
      if (o.absorbe && !o.pris) for (const q of this.zones) if (hyp(q.x - o.x, q.z - o.z) < q.r + .5 && ['feu', 'eau', 'glace', 'caramel', 'gomme'].includes(q.el)) { o.pris = q.el === 'caramel' ? 'feu' : q.el; if (h) this.combo(h, 'tornade', q, o.x, o.z, 2); this.ev({ e: 'tpris', i: o.id, el: o.pris }); break; }
      if (o.traine) { o.tr -= pas; if (o.tr <= 0) { o.tr = o.traine.pas; if (h) this.sol(h, o.traine.el, o.x, o.z, o.traine.r, o.traine.ttl); } }
      else if (o.n !== 'base' && o.el && h && (o.tz = (o.tz || 0) - pas) <= 0) { o.tz = 2.5; if (o.n !== 'tornade' && o.n !== 'orbe') this.reagit(o.el, o.x, o.z, o.r, h); }
      if (!fin && o.d >= o.p) { if (o.retour && !o.rev) { o.rev = 1; o.vus.clear(); o.fantome = true; o.d = 0; o.p = 40; this.ev({ e: 'tir', i: o.id, n: o.n, x: +o.x.toFixed(2), z: +o.z.toFixed(2), dx: -o.dx, dz: -o.dz, v: o.v, p: 40, r: o.r, s: o.s, c: o.s, el: o.el }); } else fin = 'loin'; }
      if (fin) { if (o.fin && fin !== 'souffle') o.fin(o.x, o.z); this.finTir(o, fin); }
    }
  }

  // --- invocations
  invoque(h, genre, x, z, p) {
    const mes = this.u.filter(g => g.genre === genre && g.maitre === h.id && !g.mort); while (mes.length >= p.max) { const g = mes.shift(); g.mort = this.t; this.ev({ e: 'mort', i: g.id, s: 0 }); }
    const q = pousse(x, z, .8, this.obst), n = 1 + .085 * (h.niv - 1), fixe = genre === 'bobine';
    const o = { golem: { r: .8, vit: 5, cad: 1.05, por: 2, res: .15 }, colosse: { r: 1.9, vit: 3.6, cad: 1.5, por: 4, res: .25 }, bobine: { r: .5, vit: 0, cad: .85, por: 6, res: 0 }, clone: { r: .5, vit: 5.5, cad: .6, por: 5, res: 0 } }[genre];
    const g = this.cree('g', h.eq, q[0], q[1], { genre, maitre: h.id, mage: h.mage, niv: h.niv, ...o, fixe, pv: p.pv * n, deg: p.deg * (1 + .06 * (h.niv - 1)), ttl: this.t + p.ttl, taille: p.taille || 1, tirT: this.t + .5 }); if (genre === 'golem') g.r *= g.taille; this.ev({ e: 'invoque', i: g.id, g: genre }); return g;
  }
  trajetDepuis(eq, rue, x) { const T = trajet(eq, rue), s = eq ? -1 : 1; let k = 0; while (k < T.length - 1 && (T[k][0] - x) * s < 2) k++; return { T, k }; }

  // --- commandes des joueurs
  lance(h, s, tx, tz) {
    if (h.mort || this.fini || h.prep || h.et.stun || h.et.gel || h.et.air || (h.et.muet && s !== 'E')) return false; if (h.rentre) this.annuleT(h);
    if (s === 'A' && h.proie && h.proie.t > this.t) { this.ev({ e: 'sort', i: h.id, s: 're', x: h.x, z: h.z, tx, tz }); MAGES[h.mage].A.re(this, h, 1); return true; }
    if (s === 'E') { if (h.dash < 1 || h.et.root) return false; h.dash--; if (h.dashT <= this.t) h.dashT = this.t + 7 / (1 + h.m.dash); let dx = tx - h.x, dz = tz - h.z, d = hyp(dx, dz) || 1; this.elan(h, dx / d, dz / d, 4.6 * (this.caprice?.n === 'apesanteur' ? 1.4 : 1), .22, { intouch: true, dash: true }); return true; }
    const M = s === 'D' ? h.mag2 && MAGES[h.mag2] : MAGES[h.mage]; if (!M) return false; const Q = s === 'D' ? M[SECOND[h.mag2]] : M[s];
    if (s === 'U' ? h.folie < 100 || h.niv < NIV_ULT : h.cds[s] > this.t) return false;
    if (s === 'U') { h.folie = 0; if (h.m.bis) for (const k of ['A', 'B', 'C']) h.cds[k] = Math.min(h.cds[k], this.t + .5); } else h.cds[s] = this.t + Q.cd * (s === 'D' ? 1.35 : 1) * Math.max(.45, 1 - h.m.cd);
    if (h.m.echo) h.echo = 1; if (h.m.prix) h.pv = Math.max(1, h.pv - h.pvm * h.m.prix); if (h.et.invis) delete h.et.invis; h.vuT = this.t + 1.6;
    if (Q.v !== 'soi') h.cap = Math.atan2(tx - h.x, tz - h.z); const k = s === 'D' ? .8 : 1;
    this.ev({ e: 'sort', i: h.id, s, m: s === 'D' ? h.mag2 : h.mage, q: s === 'D' ? SECOND[h.mag2] : s, x: +h.x.toFixed(2), z: +h.z.toFixed(2), tx: +tx.toFixed(2), tz: +tz.toFixed(2), w: Q.w });
    h.prep = { f: this.t + Q.w, go: () => { Q.f(this, h, tx, tz, k); if (h.mage === 'volta') h.statique = 1; if (h.mage === 'mistral') this.etat(h, 'vite', 2, .2, h); } }; return true;
  }
  frappe(h) { // attaque de base
    const M = MAGES[h.mage], P = M.por + (h.taille > 1 ? .8 : 0), cap = h.cmd.cap ?? h.cap; let c = null, best = 1e9; const vise = h.cmd.cible && this.par(h.cmd.cible);
    if (vise && !vise.mort && vise.eq !== h.eq && !vise.et.invis && !vise.et.intouch && hyp(vise.x - h.x, vise.z - h.z) < P + vise.r + .6) c = vise;
    else for (const e of this.ennemis(h.eq, h.x, h.z, P)) { if (e.et.invis || ((e.type === 't' || e.type === 'c') && !this.prenable(e))) continue; const d = hyp(e.x - h.x, e.z - h.z), a = Math.abs(((Math.atan2(e.x - h.x, e.z - h.z) - cap + 9.4248) % 6.2832) - 3.1416); if (a > 1.25 && d > 2.5) continue; const n = d + a * 5 - (e.type === 'h' ? 4 : 0) + (e.type === 't' ? 1 : 0); if (n < best) { best = n; c = e; } }
    h.tirT = this.t + h.cad; h.coups++; if (c) h.cap = Math.atan2(c.x - h.x, c.z - h.z); else h.cap = cap; delete h.et.invis; h.vuT = this.t + 1.6;
    const gros = h.coups % 3 === 0, dx = Math.sin(h.cap), dz = Math.cos(h.cap); let v = M.deg * (gros ? 1.3 : 1); if (h.fort) { v *= h.fort; h.fort = 0; } if (h.echo) { v *= 1.6; h.echo = 0; } if (h.et.bravoure) v *= 1.12;
    const touche = c => {
      this.degats(h, c, v, M.el, { base: 1 }); if (c.mort) return;
      if (M.el === 'glace') this.givre(h, c, 1); if (M.el === 'gomme') this.etat(c, 'lent', .9, .16, h);
      if (h.mage === 'aurore') { const a = this.amis(h.eq, h.x, h.z, 10, 'h').sort((p, q) => p.pv / p.pvm - q.pv / q.pvm)[0]; if (a) this.soin(h, a, 13); }
      if (h.statique) { h.statique = 0; const o = this.ennemis(h.eq, c.x, c.z, 5.5).filter(e => e !== c).slice(0, 2); if (o.length) { this.ev({ e: 'arc', p: [[c.x, c.z], ...o.map(e => [e.x, e.z])].map(q => q.map(v => +v.toFixed(1))) }); o.forEach(e => this.degats(h, e, 44, 'foudre')); } }
    };
    this.ev({ e: 'att', i: h.id, c: c?.id || 0, g: gros ? 1 : 0 });
    if (M.por < 6) { const cible = c; this.apres(.12, () => { if (h.mort) return; if (cible && !cible.mort && !cible.et.intouch && hyp(cible.x - h.x, cible.z - h.z) < P + cible.r + 1.6) touche(cible); if (gros) for (const e of this.ennemis(h.eq, h.x + dx * 2, h.z + dz * 2, 2.4)) if (e !== cible) this.degats(h, e, v * .5, M.el, {}); }); }
    else this.tir(h, { n: 'base', el: M.el, dx, dz, v: 24, r: .45, p: P + 1.5, vers: c?.id || 0, touche });
  }

  // --- pas de temps
  avance() {
    if (this.fini) { this.t += DT; return; }
    this.t += DT; const t = this.t;
    for (let i = 0; i < this.agenda.length; i++) if (this.agenda[i].t <= t) { const a = this.agenda.splice(i--, 1)[0]; a.f(); }
    this.monde();
    for (const h of this.heros) if (h.bot !== null) pense(this, h);
    for (const c of this.u) { if (c.mort) { if (c.type === 'h' && t >= c.mortT) this.revient(c); continue; } this.unite(c); }
    this.separe(); this.avanceTirs(); this.tickZones();
    if (this.u.length > 60 && (this.tour = (this.tour || 0) + 1) % 40 === 0) this.u = this.u.filter(c => { const g = !c.mort || c.type === 'h' || c.type === 't' || c.type === 'c' || t - c.mort < 3; if (!g) this.idx.delete(c.id); return g; });
  }
  revient(h) { const d = DEPART[h.eq]; h.mort = 0; h.pv = h.pvm; h.x = d.x; h.z = (h.place - 1) * 3; h.et = {}; h.cap = h.eq ? -Math.PI / 2 : Math.PI / 2; h.kt = 0; h.elan = null; h.prep = null; h.force = this.t + .2; h.dash = h.dashMax; h.et.intouch = { f: this.t + 1, v: 1 }; this.ev({ e: 'revient', i: h.id }); }
  monde() {
    const t = this.t; const a = t >= ACTES[2] ? 2 : t >= ACTES[1] ? 1 : 0; if (a !== this.acte) { this.acte = a; this.ev({ e: 'acte', n: a }); }
    if (t >= this.tVague) { this.tVague += 25; this.vague++; this.sbires(); }
    if (!this.boss && t >= this.tBoss && t < ECLIPSE) { this.tBoss = 1e9; this.boss = this.cree('b', 2, 0, 0, { r: 1.9, pv: 4300 + (t - 300) * 5, deg: 105 + t * .06, vit: 4.5, cad: 1.4, por: 3.4, res: .1, genre: 'tarasque' }); this.ev({ e: 'boss', k: 'sort', i: this.boss.id }); }
    if (t >= this.tCaprice && t < ECLIPSE) { const C = ['maree', 'apesanteur', 'etoiles', 'sang'].filter(c => c !== this.dernierCaprice), n = this.auHasard(C); this.dernierCaprice = n; this.caprice = { n, f: t + 26 }; this.tCaprice += 150; this.ev({ e: 'caprice', n, d: 26 }); if (n === 'maree') for (const r of [-1, 1]) for (let i = -3; i <= 3; i++) this.apres(1.5 + Math.abs(i) * .25, () => { const o = { id: this.nid++, el: 'eau', x: i * 9.5, z: r * RUE, r: 5.4, f: this.t + 24, eq: 2, s: 0 }; this.zones.push(o); this.ev({ e: 'zone', i: o.id, el: 'eau', x: o.x, z: o.z, r: o.r, d: 24, eq: 2 }); }); }
    if (this.caprice) { if (t > this.caprice.f) { this.ev({ e: 'capricefin', n: this.caprice.n }); this.caprice = null; } else if (this.caprice.n === 'etoiles' && t > (this.tEtoile || 0)) { this.tEtoile = t + .75; const c = this.al() < .55 ? this.auHasard(this.heros.filter(h => !h.mort)) : null, x = c ? c.x + (this.al() - .5) * 7 : (this.al() - .5) * 90, z = c ? c.z + (this.al() - .5) * 7 : (this.al() - .5) * 50; this.ev({ e: 'alerte', n: 'etoile', x: +x.toFixed(1), z: +z.toFixed(1), r: 2.3, d: 1.1, eq: 2 }); this.dangers.push({ x, z, r: 2.3, f: t + 1.2, eq: 2 }); this.apres(1.1, () => { for (const c of this.u) if (!c.mort && c.type !== 't' && c.type !== 'c' && hyp(c.x - x, c.z - z) < 2.3 + c.r) { this.degats(null, c, c.type === 'h' ? 60 + c.pvm * .06 : 120, 'lumiere'); this.air(c, .5); } this.bonbons.push({ i: 100 + this.nid++, x, z, t: 0, etoile: 1, f: this.t + 14 }); this.ev({ e: 'bonbon', i: this.bonbons.at(-1).i, x: +x.toFixed(1), z: +z.toFixed(1), k: 'etoile' }); }); } }
    if (this.acte === 2) {
      if (!this.tMorsure) this.tMorsure = t + 22;
      if (t >= this.tMorsure) { this.tMorsure = t + (t > ECLIPSE ? 14 : 34); const viv = this.heros.filter(h => !h.mort), av = this.score[0] - this.score[1]; let c = this.auHasard(viv.filter(h => (av > 0 ? h.eq === 0 : av < 0 ? h.eq === 1 : true))) || this.auHasard(viv); const x = Math.max(-40, Math.min(40, (c ? c.x : 0) + (this.al() - .5) * 6)), z = Math.max(-24, Math.min(24, (c ? c.z : 0) + (this.al() - .5) * 6)), r = 6.5; this.nMorsures++; this.ev({ e: 'morsure', x: +x.toFixed(1), z: +z.toFixed(1), r, d: 3.4 }); this.dangers.push({ x, z, r, f: t + 3.5, eq: 2, grave: 1 }); this.apres(3.4, () => { for (const m of this.maisons) if (!m.mort && dansBoite(x, z, r - 1, m.x, m.z, m.w / 2, m.d / 2)) this.ruine(null, m, x, z, 'gravite'); for (const c of this.u) if (!c.mort && c.type !== 't' && c.type !== 'c' && hyp(c.x - x, c.z - z) < r) { if (c.type === 'h') c.st.croque++; this.degats(null, c, c.type === 'h' ? c.pvm * .55 : c.type === 'b' ? 300 : 1200, 'gravite'); this.air(c, 1); } }); }
      if (t >= ECLIPSE) { if (!this.eclipse) { this.eclipse = 1; this.ev({ e: 'eclipse' }); } for (const c of this.coeurs) if (!c.mort) { const n = this.tours.filter(q => q.eq === c.eq && !q.mort).length, k = this.heros.filter(h => h.eq === c.eq).reduce((a, h) => a + h.st.k, 0); c.pv -= DT * c.pvm * (.013 - n * .0011 - Math.min(.003, k * .0001)); if (c.pv <= 0) { this.tue(c, null, null); break; } } }
    }
    for (const m of this.maisons) if (!m.mort && m.feu > t) { m.pv -= 26 * DT; if ((m.feuN = (m.feuN || 0) - DT) <= 0) { m.feuN = 1; for (const c of this.u) if (!c.mort && c.type !== 't' && c.type !== 'c' && dansBoite(c.x, c.z, .9 + c.r, m.x, m.z, m.w / 2, m.d / 2)) this.degats(this.par(m.feuS), c.eq === this.par(m.feuS)?.eq ? null : c, 22, 'feu'); this.ev({ e: 'maison', i: m.i, q: +(m.pv / m.pvm).toFixed(2), x: m.x, z: m.z, el: 'feu', v: 0 }); } if (m.pv <= 0) this.ruine(this.par(m.feuS), m, m.x, m.z, 'feu'); }
    for (const b of this.butins) if (!b.la && t >= b.t) { b.la = 1; this.ev({ e: 'butin+', i: b.i }); }
    if (this.or.length) this.or = this.or.filter(o => { if (t > o.f) { this.ev({ e: 'or-', i: o.i }); return false; } if (t < o.d) return true; for (const h of this.heros) if (!h.mort && hyp(h.x - o.x, h.z - o.z) < 1.4) { this.paie(h, o.v, o, 3); this.ev({ e: 'or-', i: o.i, h: h.id }); return false; } return true; });
    for (const o of this.objets) if (o.mort && t > o.mort) { o.mort = 0; this.ev({ e: 'objet+', i: o.i }); }
    for (const b of [...this.bonbons]) { if (b.etoile && t > b.f) { this.bonbons.splice(this.bonbons.indexOf(b), 1); this.ev({ e: 'bonbon-', i: b.i }); continue; } if (t < b.t) continue; if (!b.la && !b.etoile) { b.la = 1; this.ev({ e: 'bonbon', i: b.i, x: b.x, z: b.z, k: 'soin' }); } for (const h of this.heros) if (!h.mort && hyp(h.x - b.x, h.z - b.z) < 1.5 && (b.etoile || h.pv < h.pvm * .97)) { if (b.etoile) { this.gagne(h, 32); this.paie(h, 25, h); this.folie(h, 6); this.bonbons.splice(this.bonbons.indexOf(b), 1); } else { this.soin(null, h, h.pvm * .28); b.t = t + 45; b.la = 0; } this.ev({ e: 'bonbon-', i: b.i, h: h.id }); break; } }
    this.ronds.filter(r => r.f && r.f <= t).forEach(r => { this.ronds.splice(this.ronds.indexOf(r), 1); this.ev({ e: 'bloc-', i: r.id }); });
    if (this.dangers.length) this.dangers = this.dangers.filter(d => { if (d.f > t) return true; for (const h of this.heros) if (h.eq !== d.eq && !h.mort && h.elan?.dash && hyp(h.x - d.x, h.z - d.z) < d.r + 1.4) this.parfait(h); return false; });
  }
  sbires() {
    const n = this.vague, k = 1 + this.t / 420;
    for (const e of [0, 1]) for (const r of [-1, 1]) { const ouvert = this.tours.filter(q => q.eq !== e && q.rue === r && q.mort).length, V = (this.acte === 2 ? 1.25 : 1) * [1, 1.05, 1.18][ouvert]; const T = trajet(e, r), G = ['m', 'm', 'm', 'd', 'd']; if (n % 3 === 0 || (ouvert === 2 && this.acte === 2)) G.push('g'); G.forEach((g, i) => { const c = { m: { pv: 300, deg: 21, por: 1.7, vit: 4.6, r: .42 }, d: { pv: 190, deg: 25, por: 7, vit: 4.6, r: .42 }, g: { pv: 780, deg: 52, por: 8, vit: 4.2, r: .7 } }[g]; const s = this.cree('s', e, T[0][0] + (e ? 1 : -1) * i * .9, T[0][1] + (i % 2 ? .8 : -.8), { ...c, genre: g, pv: c.pv * k * V, deg: c.deg * k * V, cad: g === 'g' ? 1.7 : 1.15, tirT: 0 }); s.trajet = { T, k: 1 }; }); }
    this.ev({ e: 'vague', n });
  }
  unite(c) {
    const t = this.t, E = c.et; for (const k in E) if (E[k].f <= t) { if (k === 'air') this.ev({ e: 'sol', i: c.id }); delete E[k]; }
    if (c.type !== 'h' && c.type !== 't' && c.type !== 'c' && c.ttl && t > c.ttl) { c.mort = t; this.ev({ e: 'mort', i: c.id, s: 0 }); return; }
    if (E.brule && (c.brT = (c.brT || 0) + DT) >= .5) { c.brT = 0; const s = this.par(E.brule.s); this.degats(s, c, E.brule.v * .5, 'feu'); if (c.mort) { if (s?.mage === 'blaise') { this.ev({ e: 'fx', n: 'explose', x: c.x, z: c.z }); for (const o of this.ennemis(s.eq, c.x, c.z, 2.6)) this.degats(s, o, 55, 'feu', { brule: 16 }); } return; } }
    if (c.type === 't') return this.tour_(c); if (c.type === 'c') { if (t - (c.frappe || 0) > 8 && t < ECLIPSE) c.pv = Math.min(c.pvm, c.pv + 6 * DT); return; }
    const fige = E.stun || E.gel || E.air, x0 = c.x, z0 = c.z;
    if (c.type === 'h') { this.fouille(c, fige); this.heros1(c, fige); } else if (!fige) this.bete(c);
    if (c.kt > t) { c.x += c.kx * DT; c.z += c.kz * DT; }
    if (c.elan) { const e = c.elan; c.x += e.dx * e.v * DT; c.z += e.dz * e.v * DT; if (e.passe) for (const o of this.ennemis(c.eq, c.x, c.z, 1.3)) if (!e.vus.has(o.id)) { e.vus.add(o.id); e.passe(o); } if (e.traine && (e.pas -= e.v * DT) <= 0) { e.pas = 2.4; this.sol(c, e.traine, c.x, c.z, 1.5, 3); } if (t >= e.f) { c.elan = null; const p = pousse(c.x, c.z, c.r, this.obst); c.x = p[0]; c.z = p[1]; e.fin?.(); } }
    if (c.x !== x0 || c.z !== z0) { if (!(c.elan?.vol)) { const D = hyp(c.x - x0, c.z - z0); if (D > .42 && !(t < (c.force || 0))) { const n = Math.ceil(D / .36), dx = (c.x - x0) / n, dz = (c.z - z0) / n; let x = x0, z = z0; for (let i = 0; i < n; i++) { const q = pousse(x + dx, z + dz, c.r, this.obst); x = q[0]; z = q[1]; } c.x = x; c.z = z; } const p = c.type === 's' ? this.pousseSbire(c) : pousse(c.x, c.z, c.r, c.genre === 'tarasque' ? { maisons: this.obst.maisons, ronds: [], plein: 1 } : this.obst); c.x = p[0]; c.z = p[1]; } else { c.x = Math.max(-L, Math.min(L, c.x)); c.z = Math.max(-H, Math.min(H, c.z)); } }
    c.vx = (c.x - x0) / DT; c.vz = (c.z - z0) / DT;
  }
  pousseSbire(c) { return pousse(c.x, c.z, c.r, this.obst); }
  heros1(h, fige) {
    const t = this.t, C = h.cmd;
    if (h.dash < h.dashMax && t >= h.dashT) { h.dash++; h.dashT = t + 7 / (1 + h.m.dash); if (h.dash >= h.dashMax) h.dashT = 0; }
    if (h.niv >= NIV_ULT) this.folie(h, .62 * DT);
    const base = hyp(h.x - DEPART[h.eq].x, h.z) < 9; if (base) h.pv = Math.min(h.pvm, h.pv + h.pvm * .16 * DT); else if (t - (h.frappe || 0) > 6) h.pv = Math.min(h.pvm, h.pv + h.pvm * (h.m.regen ? .034 : .007) * DT);
    if (this.t > 60 || this.vague) this.gagneT(h);
    if (h.rentre) { if (fige || C.att || h.prep || h.elan || h.kt > t || (hyp(C.mx, C.mz) > .35 && t - h.rentre.t > .25)) this.annuleT(h); else if (t >= h.rentre.f) { const D = DEPART[h.eq], x = h.x, z = h.z; h.rentre = null; h.x = D.x; h.z = (h.place - 1) * 3; h.force = t + .3; this.ev({ e: 'trappe+', i: h.id, x: +x.toFixed(1), z: +z.toFixed(1), X: h.x, Z: h.z }); return; } else return; }
    if (fige) return; if (h.prep && t >= h.prep.f) { const g = h.prep.go; h.prep = null; g(); }
    if (h.elan) return;
    let v = h.vit; const E = h.et; if (E.root) v = 0; if (E.lent) v *= 1 - E.lent.v; if (E.vite) v *= 1 + E.vite.v; if (h.prep) v *= .45; if (h.ondeau && h.mage === 'ondine') v *= 1.25; if (t < (h.ralAtt || 0)) v *= .82; h.ve = v;
    const q = hyp(C.mx, C.mz); if (q > .08) { const k = Math.min(1, q) * v * DT / q; h.x += C.mx * k; h.z += C.mz * k; if (t > h.tirT && !h.prep) h.cap = Math.atan2(C.mx, C.mz); }
    if (C.pos && t > (h.force || 0) && h.kt < t) { const dx = C.pos[0] - h.x, dz = C.pos[1] - h.z, d = hyp(dx, dz); if (d < 3.2) { h.x += dx * .5; h.z += dz * .5; } }
    if (C.att && t >= h.tirT && !h.prep) { h.ralAtt = t + .3; this.frappe(h); }
  }
  gagneT(h) { h.xpt = (h.xpt || 0) + DT; if (h.xpt >= 1) { h.xpt = 0; this.gagne(h, 1.35); if (this.t > 15) this.paie(h, 1.75 * (1 + 4 * this.retard(h.eq))); const A = this.heros.filter(a => a.eq === h.eq && !a.mort && a.m.aura && hyp(a.x - h.x, a.z - h.z) < 11); h.auraV = A.reduce((v, a) => Math.max(v, a.m.aura), 0); if (h.auraV) h.pv = Math.min(h.pvm, h.pv + h.pvm * h.auraV * .06); } }
  bete(c) { // sbires, golems, Tarasque
    const t = this.t; let vit = c.vit; const E = c.et; if (E.root) vit = 0; if (E.lent) vit *= 1 - E.lent.v; if (c.elF && t > c.elF) { c.elF = 0; c.el = null; this.ev({ e: 'golem', i: c.id, el: null }); }
    if (c.type === 'b') { if (hyp(c.x, c.z) > 13 && t - (c.frappe || 0) > 1.5 || (hyp(c.x, c.z) > 1.5 && t - (c.frappe || -99) > 6)) { c.cible = 0; const d = hyp(c.x, c.z); if (d > 1) { c.x -= c.x / d * vit * 1.4 * DT; c.z -= c.z / d * vit * 1.4 * DT; c.cap = Math.atan2(-c.x, -c.z); } c.pv = Math.min(c.pvm, c.pv + c.pvm * .06 * DT); return; } if (t - (c.frappe || -99) > 6) return; }
    let C = c.cible && this.par(c.cible); const vue = c.type === 'b' ? 10 : c.genre === 'bobine' ? 6 : c.genre === 'colosse' ? 11 : 8;
    if (!C || C.mort || C.et.invis || C.et.intouch || hyp(C.x - c.x, C.z - c.z) > vue + 3 || t > (c.revoir || 0) && !(c.taunt > t)) {
      c.revoir = t + .6 + this.al() * .3; let best = 1e9; C = null;
      for (const e of this.ennemis(c.eq, c.x, c.z, vue)) { if (e.et.invis || e.type === 'b' && c.genre !== 'golem' && c.genre !== 'colosse' || ((e.type === 't' || e.type === 'c') && !this.prenable(e))) continue; const d = hyp(e.x - c.x, e.z - c.z) + (e.type === 'h' ? (c.type === 's' ? 3.5 : c.type === 'b' ? 0 : 1) : e.type === 't' ? (c.genre === 'tarasque' || c.genre === 'g' ? -5 : 1.5) : 0); if (d < best) { best = d; C = e; } }
      c.cible = C ? C.id : 0;
    }
    if (C) {
      const dx = C.x - c.x, dz = C.z - c.z, d = hyp(dx, dz) || 1; c.cap = Math.atan2(dx, dz);
      if (d < c.por + C.r + .1) { if (t >= (c.tirT || 0)) { c.tirT = t + c.cad; this.ev({ e: 'att', i: c.id, c: C.id, g: 0 }); this.apres(c.genre === 'bobine' ? .02 : c.genre === 'd' || c.genre === 'g' ? .1 : .28, () => { if (!c.mort) this.beteFrappe(c, C); }); } return; }
      if (vit) this.marche(c, C.x, C.z, vit); return;
    }
    if (c.trajet) { const T = c.trajet, p = T.T[Math.min(T.k, T.T.length - 1)]; if (hyp(p[0] - c.x, p[1] - c.z) < 2.6 && T.k < T.T.length - 1) T.k++; this.marche(c, p[0], p[1], vit, true); }
    else if (vit && c.maitre) { const h = this.par(c.maitre); if (h && !h.mort && hyp(h.x - c.x, h.z - c.z) > 4) this.marche(c, h.x, h.z, vit * 1.2); }
  }
  marche(c, x, z, v, direct) { let p = [x, z]; if (!direct) { if (t0(this, c)) c.via = (c.r > .9 ? this.grilleG : this.grille).vers(c.x, c.z, x, z); p = c.via || p; } const dx = p[0] - c.x, dz = p[1] - c.z, d = hyp(dx, dz) || 1; c.x += dx / d * Math.min(d, v * DT); c.z += dz / d * Math.min(d, v * DT); c.cap = Math.atan2(dx, dz); }
  beteFrappe(c, C) {
    if (C.mort || C.et.intouch) return; const el = c.el || (c.genre === 'bobine' ? 'foudre' : c.genre === 'clone' ? 'ombre' : 'terre'), S = c.maitre ? this.par(c.maitre) : c;
    if (c.genre === 'd' || c.genre === 'g') { this.tir(c, { n: c.genre === 'g' ? 'boulet' : 'fleche', el: 'terre', dx: 0, dz: 1, v: c.genre === 'g' ? 13 : 16, r: .3, p: 30, vers: C.id, touche: q => this.degats(c, q, c.deg * (q.type === 't' || q.type === 'c' ? (c.genre === 'g' ? 1.6 : .8) : q.type === 'h' ? .8 : 1), 'terre', { base: 1 }) }); return; }
    if (c.genre === 'bobine') { this.ev({ e: 'arc', p: [[c.x, c.z], [C.x, C.z]].map(q => q.map(v => +v.toFixed(1))) }); this.degats(c, C, c.deg, 'foudre'); this.reagit('foudre', C.x, C.z, .8, S); const b = this.u.find(g => g !== c && g.genre === 'bobine' && g.maitre === c.maitre && !g.mort); if (b && hyp(b.x - c.x, b.z - c.z) < 13) { const dx = b.x - c.x, dz = b.z - c.z, d = hyp(dx, dz) || 1; this.ev({ e: 'fil', a: c.id, b: b.id, d: .4, k: 'foudre' }); this.couloirA(S, c.x, c.z, dx / d, dz / d, d, .7, u => this.degats(c, u, c.deg * .7, 'foudre'), true); } return; }
    const zone = c.genre === 'colosse' ? 3.8 : c.type === 'b' || c.genre === 'tarasque' ? 3 : 0, v = c.genre === 'tarasque' && c.type === 'g' && (C.type === 't' || C.type === 'c') ? c.deg * 1.7 : c.deg;
    const coup = q => { this.degats(c, q, v * (c.type === 's' && q.type === 'h' ? .75 : 1), el, { base: 1, ...(el === 'feu' ? { brule: 22 } : {}) }); if (el === 'glace') this.givre(S, q, 1); if (el === 'gomme') this.recul(q, q.x - c.x, q.z - c.z, 2, .2); if (el === 'eau') this.etat(q, 'mouille', 4, 1, S); };
    if (zone) { this.ev({ e: 'fx', n: c.genre === 'colosse' ? 'colossecoup' : 'griffe', x: +C.x.toFixed(1), z: +C.z.toFixed(1), i: c.id }); for (const q of this.u) if (!q.mort && q.eq !== c.eq && !q.et.intouch && hyp(q.x - C.x, q.z - C.z) < zone + q.r) { if ((q.type === 't' || q.type === 'c') && !this.prenable(q)) continue; coup(q); if (c.type === 'b' && q.type === 'h') this.recul(q, q.x - c.x, q.z - c.z, 1.5, .2); } if (c.genre === 'colosse') this.casse(S, C.x, C.z, 4, 200); } else { coup(C); if (el === 'foudre') { const o = this.ennemis(c.eq, C.x, C.z, 5).find(e => e !== C); if (o) { this.ev({ e: 'arc', p: [[C.x, C.z], [o.x, o.z]] }); this.degats(c, o, c.deg * .6, 'foudre'); } } }
  }
  tour_(T) {
    const t = this.t; if (t < T.tir) return; const P = 10.5; let C = null, best = 1e9;
    for (const e of this.ennemis(T.eq, T.x, T.z, P)) { if (e.et.invis || e.type === 'b') continue; let n = hyp(e.x - T.x, e.z - T.z) + (e.type === 'h' ? 20 : e.type === 'g' ? 6 : 0); if (e.type === 'h' && t - (e.actif || -9) < 1.6 && this.heros.some(a => a.eq === T.eq && !a.mort && e.id in a.touches && t - a.touches[e.id] < 1.6 && hyp(a.x - T.x, a.z - T.z) < P + 2)) n = -10; if (e.id === T.cible) n -= 3; if (n < best) { best = n; C = e; } }
    if (!C) { T.cible = 0; T.chauffe = 0; T.tir = t + .15; return; } if (C.id !== T.cible) T.chauffe = 0; T.cible = C.id; T.tir = t + 1; const k = 1 + T.chauffe * .32; if (C.type === 'h') T.chauffe = Math.min(4, T.chauffe + 1);
    this.tir(T, { n: 'tour', el: 'lumiere', dx: 0, dz: 1, v: 21, r: .4, p: 40, vers: C.id, touche: c => this.degats(T, c, c.type === 'h' ? (108 + t * .055) * k : 150 + t * .2, 'lumiere', { base: 1 }) });
  }
  separe() { // les corps ne se superposent pas
    const u = this.u; for (let i = 0; i < u.length; i++) { const a = u[i]; if (a.mort || a.type === 't' || a.type === 'c' || a.type === 'h' && a.elan) continue; for (let j = i + 1; j < u.length; j++) { const b = u[j]; if (b.mort || b.type === 't' || b.type === 'c' || (a.type === 'h' && b.type === 'h') || (b.type === 'h' && b.elan)) continue; const dx = b.x - a.x, dz = b.z - a.z, R = (a.r + b.r) * .92; if (dx > R || dx < -R || dz > R || dz < -R) continue; const d2 = dx * dx + dz * dz; if (d2 >= R * R) continue; const d = Math.sqrt(d2) || .01, p = (R - d) * .5, wa = a.type === 'h' ? .15 : a.r > 1 ? .1 : 1, wb = b.type === 'h' ? .15 : b.r > 1 ? .1 : 1, s = wa + wb, nx = d2 ? dx / d : 1, nz = d2 ? dz / d : 0; if (!a.fixe) { a.x -= nx * p * wa / s * 2; a.z -= nz * p * wa / s * 2; } if (!b.fixe) { b.x += nx * p * wb / s * 2; b.z += nz * p * wb / s * 2; } } }
  }
  tickZones() {
    const t = this.t; for (const o of [...this.zones]) { if (o.perm) { if (o.retour && t >= o.retour) { o.retour = 0; o.el = o.vrai || 'eau'; o.eq = 2; o.s = 0; this.ev({ e: 'zmaj', i: o.id, el: o.el, r: o.r, d: 1e6, eq: 2 }); } } else if (t >= o.f) { this.finZone(o); continue; } }
    if ((this.zt = (this.zt || 0) + DT) < .25) return; this.zt = 0; for (const h of this.heros) h.ondeau = 0;
    for (const o of this.zones) {
      const s = this.par(o.s), S = s?.type === 'h' ? s : null; const elec = o.elec > t;
      for (const c of this.u) {
        if (c.mort || c.type === 't' || c.type === 'c') continue; const dx = c.x - o.x, dz = c.z - o.z; if (dx * dx + dz * dz > o.r * o.r) continue; const ami = c.eq === o.eq;
        if (o.el === 'eau') { this.etat(c, 'mouille', 3, 1); if (c.type === 'h') c.ondeau = 1; if (c.mage === 'ondine' && c.type === 'h') c.pv = Math.min(c.pvm, c.pv + c.pvm * .004); else if (!ami) this.etat(c, 'lent', .4, .14); if (elec && c.eq !== this.par(o.elecS)?.eq) { if (t > (c.elecT || 0)) { c.elecT = t + .5; this.degats(this.par(o.elecS), c, 36 * (o.elecK || 1), 'foudre'); } } }
        else if (ami) { if (o.el === 'glace') this.etat(c, 'vite', .4, .15); if (o.el === 'gomme') this.etat(c, 'vite', .4, .12); }
        else if (c.et.intouch) continue;
        else if (o.el === 'feu') this.degats(S, c, 9.5 * (o.fort || 1), 'feu', { brule: 14 });
        else if (o.el === 'glace') this.etat(c, 'lent', .4, .28); else if (o.el === 'boue') this.etat(c, 'lent', .4, .45); else if (o.el === 'gomme') this.etat(c, 'lent', .4, .5);
        else if (o.el === 'caramel') { this.degats(S, c, 17, 'feu', { brule: 22 }); this.etat(c, 'lent', .4, .35); }
        else if (o.el === 'vapeur') { this.degats(S, c, 7, 'eau'); this.etat(c, 'aveugle', .4, 1); }
        else if (o.el === 'blizzard') { this.degats(S, c, 11 * (o.fort || 1), 'glace'); this.etat(c, 'lent', .4, .4); if ((o.gt = (o.gt || 0) + 1) % 4 === 0 && S) this.givre(S, c, 1); }
      }
    }
  }
}
function t0(S, c) { if (S.t < (c.viaT || 0)) return false; c.viaT = S.t + .3 + S.al() * .2; return true; }
