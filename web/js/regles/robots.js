// Les bots : même manette que les joueurs (h.cmd + S.lance), avec un temps de réaction et une précision qui dépendent du niveau 0, 1, 2.
import { MAGES, SECOND, POUVOIRS } from './mages.js';
import { DEPART, trajet, RUE, BASSIN } from './carte.js'; import { conseil, prixDe, bat, PRIX_PARTITION } from './loge.js';
const hyp = Math.hypot;
export const NIVEAUX = [{ nom: 'Tranquille', react: .75, err: 2.1, esq: .12, combo: .15, agr: .75 }, { nom: 'Normal', react: .42, err: 1.1, esq: .45, combo: .55, agr: 1 }, { nom: 'Enragé', react: .2, err: .4, esq: .85, combo: 1, agr: 1.12 }];
const BON = { 'glace+eau': 3, 'foudre+eau': 3, 'feu+eau': 1, 'terre+eau': 1, 'feu+gomme': 3, 'gomme+feu': 2, 'vent+feu': 3, 'foudre+glace': 3, 'terre+glace': 3, 'vent+glace': 2.5, 'lumiere+glace': 2.5, 'lumiere+vapeur': 2, 'gravite+eau': 1.5, 'gravite+feu': 2, 'gravite+glace': 2, 'son+glace': 3, 'fer+glace': 2.5, 'son+eau': 2, 'fer+eau': 2, 'fer+feu': 1.5 };
const VITT = { vague: 13, bulle: 15, lance: 26, tornade: 8.5, poing: 23, elastique: 27, loup: 17, shuriken: 21, orbe: 9 };

export function pense(S, h) {
  h.cmd.pos = null; const N = NIVEAUX[h.bot] || NIVEAUX[1], C = h.cmd, I = h.ia, t = S.t; if (t > (I.achT || 0)) { I.achT = t + .8 + S.al(); if (S.loge(h)) courses(S, h); } if (h.mort) { C.att = 0; C.mx = C.mz = 0; return; }
  if (h.rentre) { C.att = 0; C.mx = C.mz = 0; if (S.ennemis(h.eq, h.x, h.z, 9, 'h').length) S.annuleT(h); return; }
  if (h.offre && t > h.offre.t + 1.5) { const o = h.offre; let k = Math.floor(S.al() * 3), best = -1; o.c.forEach((c, i) => { let n = S.al() * .8; if (o.type === 'magie') { const e = MAGES[c].el, m = MAGES[h.mage].el; for (const q of S.heros) if (q.eq !== h.eq && bat(e, MAGES[q.mage].el)) n += .45; n += Math.max(BON[m + '+' + e] || 0, BON[e + '+' + m] || 0) * .5; } else { const p = POUVOIRS[c]; n += p.noir ? .25 : .5; if (h.mage === 'pierrot' && p.m.pv > 0) n += .5; if (h.mage === 'volta' && p.m.cd) n += .4; } if (n > best) { best = n; k = i; } }); S.choisit(h, k); }
  if (t >= (I.p || 0)) { I.p = t + N.react * (.7 + S.al() * .6); decide(S, h, N); }
  esquive(S, h, N);
  // marche
  const g = I.but; if (!g) { C.mx = C.mz = 0; return; }
  let dx, dz; if (I.fuit && t < I.fuit.f) { dx = I.fuit.dx; dz = I.fuit.dz; } else { const d = hyp(g[0] - h.x, g[1] - h.z); if (d < (I.marge || .7)) { dx = dz = 0; } else { if (t > (I.vt || 0)) { I.vt = t + .3 + S.al() * .15; I.via = S.grille.vers(h.x, h.z, g[0], g[1]); } const v = I.via || g; dx = v[0] - h.x; dz = v[1] - h.z; if (hyp(dx, dz) < .5) { I.vt = 0; dx = g[0] - h.x; dz = g[1] - h.z; } } }
  const d = hyp(dx, dz); C.mx = d > .01 ? dx / d : 0; C.mz = d > .01 ? dz / d : 0;
  // coincé
  if (d > .01 && !h.et.root && !h.prep && hyp(h.vx, h.vz) < .6) { I.bloc = (I.bloc || 0) + .05; if (I.bloc > .8) { I.bloc = 0; I.vt = 0; I.fuit = { f: t + .5, dx: S.al() - .5, dz: S.al() - .5 }; } } else I.bloc = 0;
}

const vue = q => ({ mage: q.mage, objets: q.objets, poche: q.poche, poids: 500 + q.st.sous });
export const voeu = (S, h) => conseil(vue(h), S.heros.filter(q => q.eq !== h.eq).map(vue));
function courses(S, h) { for (let i = 0; i < 4; i++) { if (!h.part && Object.keys(h.objets).length >= 2) { if (h.sous < PRIX_PARTITION) return; S.partition(h, 1 + Math.floor(S.al() * 2)); } const k = voeu(S, h); if (!k || !S.achete(h, k)) return; } }

function esquive(S, h, N) {
  const I = h.ia, t = S.t; if (I.esqT > t) return;
  for (const z of S.dangers) { if (z.eq === h.eq) continue; const cx = z.suit ? S.par(z.suit)?.x ?? z.x : z.x, cz = z.suit ? S.par(z.suit)?.z ?? z.z : z.z, dx = h.x - cx, dz = h.z - cz, d = hyp(dx, dz); if (d > z.r + .6) continue; if (!z.vu) z.vu = new Map(); if (!z.vu.has(h.id)) z.vu.set(h.id, S.al() < (z.grave ? .55 + N.esq * .5 : N.esq) ? t + N.react * .6 : 1e9); if (t < z.vu.get(h.id)) continue; const q = d > .2 ? [dx / d, dz / d] : [S.al() - .5, S.al() - .5]; I.fuit = { f: t + .35, dx: q[0], dz: q[1] }; I.esqT = t + .2; const sortie = z.r + .6 - d, reste = z.f - t; if (sortie > h.vit * reste * .9 && h.dash >= 1 && S.al() < N.esq + .2 && !h.prep) S.lance(h, 'E', h.x + q[0] * 5, h.z + q[1] * 5); return; }
  if (S.al() < N.esq * .3) for (const o of S.tirs) { if (o.eq === h.eq || o.n === 'base' || o.vers || !o.touche) continue; const dx = h.x - o.x, dz = h.z - o.z, a = dx * o.dx + dz * o.dz, b = dx * o.dz - dz * o.dx; if (a < 0 || a > o.v * .55 || Math.abs(b) > o.r + h.r + .3) continue; const s = b > 0 ? 1 : -1; I.fuit = { f: t + .3, dx: o.dz * s, dz: -o.dx * s }; I.esqT = t + .5; if (h.dash >= 1 && S.al() < .3 * N.esq) S.lance(h, 'E', h.x + o.dz * s * 5, h.z - o.dx * s * 5); return; }
}

function front(S, eq, r) { // où en est la rue r pour l'équipe eq : abscisse vers l'ennemi (0..1 le long du trajet) des sbires alliés
  const s = eq ? -1 : 1; let a = -1e9, n = 0, e = 1e9, m = 0;
  for (const c of S.u) { if (c.mort || (c.type !== 's' && c.genre !== 'tarasque')) continue; const rue = c.trajet && (Array.isArray(c.trajet.T[2]) ? Math.sign(c.trajet.T[2][1]) : 0); if (rue !== r) continue; if (c.eq === eq) { a = Math.max(a, c.x * s); n++; } else if (c.eq === 1 - eq) { e = Math.min(e, c.x * s); m++; } }
  return { a, n, e, m };
}
const surTrajet = (eq, r, u) => { // point de la rue à l'avancée u (repère de l'équipe)
  const T = trajet(eq, r), s = eq ? -1 : 1; if (u <= T[0][0] * s) return T[0]; for (let i = 0; i < T.length - 1; i++) { const a = T[i][0] * s, b = T[i + 1][0] * s; if (u >= a && u <= b) { const k = (u - a) / (b - a || 1); return [T[i][0] + (T[i + 1][0] - T[i][0]) * k, T[i][1] + (T[i + 1][1] - T[i][1]) * k]; } } return T.at(-1);
};

function decide(S, h, N) {
  const t = S.t, C = h.cmd, I = h.ia, M = MAGES[h.mage], q = h.pv / h.pvm, s = h.eq ? -1 : 1, D = DEPART[h.eq];
  const E = S.ennemis(h.eq, h.x, h.z, 15, 'h').filter(e => !e.et.invis), A = S.amis(h.eq, h.x, h.z, 14, 'h').filter(a => a !== h);
  const force = c => c.pv / 1000 * c.mDeg * (c.folie >= 100 ? 1.25 : 1); const nous = force(h) + A.reduce((a, c) => a + force(c), 0), eux = E.reduce((a, c) => a + force(c), 0);
  const tour = S.tours.find(T => !T.mort && T.eq !== h.eq && hyp(T.x - h.x, T.z - h.z) < 12.3), couvert = tour && S.u.some(c => !c.mort && c.eq === h.eq && c !== h && c.type !== 'h' && hyp(c.x - tour.x, c.z - tour.z) < 10.3);
  C.att = 0; C.cible = 0; I.marge = .7;
  // la trappe : rentrer se soigner ou faire ses courses quand personne ne regarde
  if (!E.length && !(tour && !couvert) && hyp(h.x - D.x, h.z) > 26 && t - (h.frappe || -9) > 2.5 && t > (I.trT || 0)) { const k = voeu(S, h), p = !h.part && Object.keys(h.objets).length >= 2 ? PRIX_PARTITION : k ? prixDe(h.objets, k, h.poche) : 1e9, vagues = S.ennemis(h.eq, h.x, h.z, 9).length; if (q < .42 || (h.sous >= p + 60 && !vagues && S.al() < .12 + .1 * h.bot) || h.sous > p * 2.2 && S.al() < .3) { if (S.rentre(h)) { I.trT = t + 20; C.att = 0; C.mx = C.mz = 0; I.but = null; return; } } }
  // retraite
  const seuil = I.soin ? .82 : .27 + (E.length && eux > nous * 1.2 ? .14 : 0); I.soin = q < seuil && !(h.et.dernier);
  if (I.soin) {
    const b = S.bonbons.filter(b => t >= b.t && (b.la || b.etoile) && !b.etoile && b.x * s < h.x * s + 6 && hyp(b.x - h.x, b.z - h.z) < 26).sort((a, c) => hyp(a.x - h.x, a.z - h.z) - hyp(c.x - h.x, c.z - h.z))[0];
    const ph = !b && S.butins.filter(b => b.k === 'bocal' && b.la && hyp(b.X - h.x, b.Z - h.z) < 20 && !E.some(e => hyp(e.x - b.X, e.z - b.Z) < 6)).sort((a, c) => hyp(a.X - h.x, a.Z - h.z) - hyp(c.X - h.x, c.Z - h.z))[0]; if (ph && !E.some(e => hyp(e.x - h.x, e.z - h.z) < 7)) { I.but = [ph.X, ph.Z]; I.marge = .5; return; }
    if (t > (h.caveT || 0) && h.x * s > 6 && E.length) { const T = S.butins.filter(q => q.k === 'trappe'), a = T.find(q => q.X * s > 0), z = T.find(q => q.X * s < 0); if (a && S.obst.maisons[a.m] && S.obst.maisons[z.m] && hyp(a.X - h.x, a.Z - h.z) < 13 && !E.some(e => hyp(e.x - a.X, e.z - a.Z) < 4)) { I.but = [a.X, a.Z]; I.marge = .4; const e = S.proche(E, h.x, h.z); if (e && hyp(e.x - h.x, e.z - h.z) < 8 && h.ab < 0) sorts(S, h, N, e, true); return; } } // la trappe du cabaret : la sortie des artistes
    I.but = b && !E.some(e => hyp(e.x - b.x, e.z - b.z) < 7) ? [b.x, b.z] : [D.x, D.z]; if (hyp(h.x - D.x, h.z - D.z) < 7) I.but = [h.x, h.z];
    if (E.length) { const e = S.proche(E, h.x, h.z), d = hyp(e.x - h.x, e.z - h.z); if (d < 9) { sorts(S, h, N, e, true); if (d < 6 && h.dash >= 1 && S.al() < .5) S.lance(h, 'E', h.x + (D.x - h.x), h.z + (D.z - h.z) * .3); } if (d < M.por && q > .15) { C.att = 1; C.cible = e.id; } } return;
  }
  // sous une tourelle sans couvert : on recule
  if (tour && !couvert && !(E.some(e => e.pv / e.pvm < .2)) && S.prenable(tour) !== null) { const d = hyp(tour.x - h.x, tour.z - h.z) || 1; if (d < 11.6) { I.but = [h.x - (tour.x - h.x) / d * 5, h.z - (tour.z - h.z) / d * 5]; const e = S.proche(E, h.x, h.z); if (e && hyp(e.x - h.x, e.z - h.z) < 11) sorts(S, h, N, e); return; } }
  // étoile ou soin à portée
  const et = S.bonbons.find(b => (b.etoile || q < .75) && t >= b.t && (b.la || b.etoile) && hyp(b.x - h.x, b.z - h.z) < 9);
  // combat
  let c = null, best = 1e9; for (const e of E) { const d = hyp(e.x - h.x, e.z - h.z), n = d + e.pv / e.pvm * 7 - (e.et.gel || e.et.stun || e.et.air ? 4 : 0); if (n < best) { best = n; c = e; } }
  const veut = c && (nous * N.agr >= eux * .82 || c.pv / c.pvm < .25 || hyp(h.x - D.x, h.z - D.z) < 16);
  if (c && veut) {
    const d = hyp(c.x - h.x, c.z - h.z), P = M.por * (h.mage === 'kage' ? .6 : .82); if (!I.cote || S.al() < .15) I.cote = S.al() < .5 ? 1 : -1;
    const a = Math.atan2(h.x - c.x, h.z - c.z) + I.cote * .45; I.but = d > P + 6 && !A.length && nous < eux * 1.3 ? [h.x, h.z] : [c.x + Math.sin(a) * P, c.z + Math.cos(a) * P]; I.marge = .4;
    if (et && !d < 5) I.but = [et.x, et.z]; if (d < M.por + 1) { C.att = 1; C.cible = c.id; C.cap = Math.atan2(c.x - h.x, c.z - h.z); } sorts(S, h, N, c); return;
  }
  if (c && !veut) { const d = hyp(c.x - h.x, c.z - h.z) || 1; if (d < 10) { sorts(S, h, N, c); I.but = [h.x - (c.x - h.x) / d * 5 - s * 2, h.z - (c.z - h.z) / d * 5]; if (d < M.por) { C.att = 1; C.cible = c.id; } return; } }
  if (et) { I.but = [et.x, et.z]; return; }
  // fouiller : or répandu, tiroirs, caisses, et le coffre quand la voie est libre
  const po = S.or.find(o => t > o.d && hyp(o.x - h.x, o.z - h.z) < 11); if (po && !E.length) { I.but = [po.x, po.z]; I.marge = .3; return; }
  if (I.fo && (!S.butins[I.fo.i].la || t > I.fo.f || E.length)) I.fo = null;
  if (!I.fo && !E.length && t > (I.foT || 0) && q > .5) { I.foT = t + 2.5 + S.al() * 3; const L = S.butins.filter(b => b.la && b.k !== 'trappe' && b.k !== 'bocal' && !S.heros.some(a => a !== h && a.eq === h.eq && a.ia?.fo?.i === b.i)).map(b => [b, hyp(b.X - h.x, b.Z - h.z) - (b.k === 'coffre' ? 13 : b.k === 'caisse' ? (h.poche.length < 3 ? 5 : 0) : 0)]).filter(b => b[1] < 12 + 2 * h.bot).sort((a, b) => a[1] - b[1])[0]; if (L && S.al() < .45 + .15 * h.bot) I.fo = { i: L[0].i, f: t + 14 }; }
  if (I.fo) { const b = S.butins[I.fo.i]; I.but = [b.X, b.Z]; I.marge = .5; return; }
  // Tarasque
  if (S.boss) { const viv = [0, 1].map(e => S.heros.filter(a => a.eq === e && !a.mort)), nA = viv[h.eq].length, nE = viv[1 - h.eq].length, b = S.boss, pres = viv[h.eq].filter(a => hyp(a.x, a.z) < 20).length; if ((nA >= 2 && (nE < nA || b.pv < b.pvm * .6 || S.t - 300 > 25)) && q > .55 && (h.niv >= 6 || pres > 1)) { const a = h.place * 2.1 + h.eq, P = Math.min(M.por * .8, 8); I.but = pres < 2 && !(b.frappe > t - 5) ? [-s * 11, (h.place - 1) * 3] : [b.x + Math.sin(a) * P, b.z + Math.cos(a) * P]; const d = hyp(b.x - h.x, b.z - h.z); if (d < M.por + 2 && (pres > 1 || b.frappe > t - 5)) { C.att = 1; C.cible = b.id; sorts(S, h, N, b); } return; } }
  // rues
  if (t > (I.rueT || 0)) {
    I.rueT = t + 5 + S.al() * 3; const F = [front(S, h.eq, -1), front(S, h.eq, 1)], note = [0, 1].map(k => { const r = k ? 1 : -1, f = F[k]; const pris = S.heros.filter(a => a !== h && !a.mort && a.eq === h.eq && Math.sign(a.z) === r && Math.abs(a.z) > 10).length, menace = f.m && f.e < 0 ? 1.4 + Math.min(1.5, -f.e / 30) : 0, enn = S.heros.filter(a => a.eq !== h.eq && !a.mort && Math.sign(a.z) === r && Math.abs(a.z) > 10).length; const base = h.place === 0 ? (r < 0 ? 1.1 : 0) : h.place === 2 ? (r > 0 ? 1.1 : 0) : (h.eq ? .3 : .2) * (r < 0 ? 1 : 0); const perdue = S.tours.filter(T => T.eq !== h.eq && T.rue === r && !T.mort).length ? 0 : .5; return base + menace - pris * (.75 - .25 * S.acte) + enn * .35 + perdue + S.al() * .5; }); I.rue = note[1] > note[0] ? 1 : -1;
  }
  const r = I.rue || 1, f = front(S, h.eq, r); const cible = S.tours.find(T => !T.mort && T.eq !== h.eq && T.rue === r && S.prenable(T)) || (S.prenable(S.tours.find(T => T.eq !== h.eq && T.rang === 2)) && S.tours.find(T => !T.mort && T.eq !== h.eq && T.rang === 2)) || (S.prenable(S.coeurs[1 - h.eq]) && S.coeurs[1 - h.eq]);
  const m = S.proche(S.ennemis(h.eq, h.x, h.z, M.por + 1).filter(e => e.type === 's' || e.type === 'g'), h.x, h.z);
  if (cible && hyp(cible.x - h.x, cible.z - h.z) < 16 && (S.sbirePres(cible) || (cible.type === 'c' && t > 1100))) { const d = hyp(cible.x - h.x, cible.z - h.z), P = M.por * .85 + cible.r; const a = Math.atan2(h.x - cible.x, h.z - cible.z); I.but = [cible.x + Math.sin(a) * P, cible.z + Math.cos(a) * P]; if (d < M.por + cible.r) { C.att = 1; C.cible = m && m.pv < 90 ? m.id : cible.id; if (S.al() < .25) sorts(S, h, N, cible, false, true); } return; }
  const recul = M.por * .7; const av = f.n ? f.a - recul + (f.m ? 0 : 3) : -36; let P = surTrajet(h.eq, r, Math.max(-44, av)); if (f.n && !f.m && cible && f.a > cible.x * s - 14) P = surTrajet(h.eq, r, f.a - recul);
  I.but = [P[0], P[1] + ((h.place - 1) * 1.4)]; if (m) { C.att = 1; C.cible = m.id; const g = S.ennemis(h.eq, m.x, m.z, 3.2).length; if (g >= 3 && S.al() < .3) sorts(S, h, N, m, false, true); }
}

// Choix et visée des sorts
function sorts(S, h, N, c, fuite, sbires) {
  if (h.prep || h.et.stun || h.et.gel || h.et.air) return; const t = S.t, d = hyp(c.x - h.x, c.z - h.z), I = h.ia; if (t < (I.sT || 0)) return;
  if (h.proie && h.proie.t > t && !fuite && !sbires && h.pv > h.pvm * .35) { S.lance(h, 'A', c.x, c.z); return; }
  const slots = ['U', 'D', 'B', 'A', 'C']; if (S.al() < .5) slots.splice(1, 3, 'A', 'B', 'D');
  for (const s of slots) {
    const M = s === 'D' ? h.mag2 && MAGES[h.mag2] : MAGES[h.mage]; if (!M) continue; const Q = s === 'D' ? M[SECOND[h.mag2]] : M[s]; if (s === 'U' ? h.folie < 100 || h.niv < 4 : h.cds[s] > t) continue;
    const P = Q.p || Q.r, el = M.el; let tx = c.x, tz = c.z, ok = false; const v = VITT[Object.keys(VITT).find(k => Q.f.toString().includes(`'${k}'`))] || 0, dt = Q.w + (Q.delai || 0) + (v ? d / v : 0); const e = N.err * (.4 + S.al() * .6), a = S.al() * 6.28; tx += c.vx * dt * (.35 + .5 * N.combo) + Math.cos(a) * e; tz += c.vz * dt * (.35 + .5 * N.combo) + Math.sin(a) * e;
    const dd = hyp(tx - h.x, tz - h.z), heros = c.type === 'h', tenu = c.et.stun || c.et.gel || c.et.root || c.et.air;
    let combo = 0; if (S.al() < N.combo) for (const o of S.zones) if (hyp(o.x - c.x, o.z - c.z) < o.r && !(o.eq === h.eq && o.el === 'feu' && el !== 'vent')) combo = Math.max(combo, BON[el + '+' + o.el] || 0);
    switch (Q.ia) {
      case 'poke': ok = dd < P * .92 && (!fuite || d < 7); break;
      case 'capture': ok = dd < P * .85 && (heros || S.al() < .15) && (!sbires || c.type === 'b'); break;
      case 'zone': ok = dd < P + 1 && (tenu || combo || S.al() < .5 + N.combo * .2); break;
      case 'mur': ok = heros && (fuite ? d < 8 : dd < P && (combo || c.pv < c.pvm * .4 || S.al() < .25)); if (ok && !fuite) { tx += (c.x - h.x) / d * 1.5; tz += (c.z - h.z) / d * 1.5; } else if (ok) { tx = h.x + (c.x - h.x) * .5; tz = h.z + (c.z - h.z) * .5; } break;
      case 'repousse': ok = d < 7 && (fuite || combo || S.al() < .5); break;
      case 'invoc': ok = d < P + 5; if (d > P) { tx = h.x + (c.x - h.x) / d * P * .8; tz = h.z + (c.z - h.z) / d * P * .8; } break;
      case 'elan': if (fuite) { ok = d < 8 && h.pv < h.pvm * .3; const D = DEPART[h.eq]; tx = h.x + (D.x - h.x) / 6; tz = h.z + (S.al() - .5) * 4; } else ok = heros && d > 3 && d < P + 2 && h.pv > h.pvm * .45 && (c.pv < c.pvm * .55 || tenu || S.al() < .12); break;
      case 'fuite': if (fuite) { ok = d < 9; const D = DEPART[h.eq]; tx = h.x + (D.x - h.x) * .3; tz = h.z + (D.z - h.z) * .3; } else ok = heros && d < 7 && h.pv < h.pvm * .5; if (ok && !fuite) { tx = 2 * h.x - c.x; tz = 2 * h.z - c.z; } break;
      case 'defense': ok = (heros && d < 9 && (h.pv < h.pvm * .7 || S.tirs.some(o => o.eq !== h.eq && hyp(o.x - h.x, o.z - h.z) < 6)) && S.al() < .6) || (fuite && d < 8); if (ok && h.mage === 'aurore') { const b = S.amis(h.eq, h.x, h.z, 13, 'h').sort((p, q) => p.pv / p.pvm - q.pv / q.pvm)[0]; if (b && b !== h) { tx = b.x; tz = b.z; } } break;
      case 'soin': { const b = S.amis(h.eq, h.x, h.z, 12, 'h').filter(a => a.pv < a.pvm * .75).sort((p, q) => p.pv / p.pvm - q.pv / q.pvm)[0]; if (b) { ok = true; tx = b.x; tz = b.z; } else ok = heros && dd < P && S.al() < .2; break; }
      case 'ultzone': { const g = S.ennemis(h.eq, tx, tz, Q.r, 'h').length; ok = heros && dd < P + 2 && (g >= 2 || c.pv > c.pvm * .3 && (c.pv < c.pvm * .8 || S.al() < .15)); break; }
      case 'aimant': { const g = S.ennemis(h.eq, h.x, h.z, Q.r * .85, 'h').length, al = S.amis(h.eq, h.x, h.z, 9, 'h').length; ok = g >= 1 && h.pv > h.pvm * .35 && (al >= 2 || g >= 2 || c.pv < c.pvm * .6 || S.al() < .25); break; }
      case 'ultsoi': { const g = S.ennemis(h.eq, h.x, h.z, Q.r * .8, 'h').length; ok = g >= 2 || (g === 1 && c.pv < c.pvm * .75 && d < Q.r * .7); break; }
      case 'ultsoin': { const b = S.amis(h.eq, h.x, h.z, Q.r, 'h'), g = b.filter(a => a.pv < a.pvm * .5).length; ok = heros && (g >= 1 && b.length >= 1 && (g >= 2 || S.al() < .4)) && d < 13; break; }
    }
    if (sbires && s === 'U') ok = false; if (combo >= 2 && Q.v !== 'soi' && dd < P) ok = true;
    if (ok) { if (S.lance(h, s, tx, tz)) { I.sT = t + N.react * (1 + S.al()); return; } }
  }
}
