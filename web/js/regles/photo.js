// Photographie de la partie : ce que l'image a besoin de savoir, à chaque pas. Même format en solo et en ligne.
export const FL = {}; const NOMS = ['stun', 'gel', 'air', 'root', 'lent', 'vite', 'brule', 'mouille', 'aveugle', 'invis', 'intouch', 'carapace', 'renvoi', 'bouclier', 'marque', 'cache', 'bravoure', 'dernier', 'elan', 'prep', 'bulle', 'givre1', 'givre2', 'lien', 'force', 'anti', 'trappe', 'muet', 'tempo', 'abri']; NOMS.forEach((n, i) => FL[n] = 1 << i);
const ET = NOMS.slice(0, 18);
const R = Math.round;
export function drapeaux(c, t) {
  let f = 0; const E = c.et; for (let i = 0; i < 18; i++) if (E[ET[i]]) f |= 1 << i; if (c.elan) f |= FL.elan; if (c.prep) f |= FL.prep; if (E.air?.style === 'bulle') f |= FL.bulle; if (E.givre) f |= (Math.min(3, E.givre.v) & 1 ? FL.givre1 : 0) | (E.givre.v >= 2 ? FL.givre2 : 0); if (c.lien && c.lien.f > t) f |= FL.lien; if (c.kt > t || (c.force || 0) > t) f |= FL.force; if (E.anti) f |= FL.anti; if (E.muet) f |= FL.muet; if (E.tempo) f |= FL.tempo; if (E.invis?.abri) f |= FL.abri; if (c.rentre) f |= FL.trappe; return f;
}
export const fiche = c => [c.id, c.type, c.eq, c.genre || 0, c.mage || 0, +c.r.toFixed(2), R(c.pvm), +(c.taille || 1).toFixed(2), c.rue || 0, c.rang ?? 0, c.place ?? 0, c.nom || '', c.maitre || 0, c.cos || 0, c.titre || 0];
const dep = x => Math.max(0, R(x * 10));
export const ficheHeros = (S, h) => { const t = S.t; return [h.id, h.niv, R(h.folie), h.niv >= 12 ? 100 : R(h.xp / (140 + 78 * (h.niv - 1)) * 100), h.mort ? dep(h.mortT - t) : 0, R(h.et.bouclier?.v || 0), dep(h.cds.A - t), dep(h.cds.B - t), dep(h.cds.C - t), dep(h.cds.D - t), h.dash, h.dash < h.dashMax ? dep(h.dashT - t) : 0, h.mag2 || 0, R(h.pvm), R((h.ve ?? h.vit) * 100), R(h.taille * 100), h.proie && h.proie.t > t ? 1 : 0, h.st.k, h.st.d, h.st.a, h.pouvoirs.join('.'), h.dashMax, h.bot === null ? 0 : 1, h.offre ? 1 : 0, Math.floor(h.sous), Object.entries(h.objets).map(([k, n]) => k + ':' + n).join('.'), h.rentre ? dep(h.rentre.f - t) : 0, h.serie, h.part, h.poche.join('.'), h.fo ? R(h.fo.t / h.fo.d * 100) : -1, h.ab + 1]; };
export class Photographe {
  constructor() { this.vus = new Set(); }
  photo(S, heros = true) {
    const u = [], n = []; for (const c of S.u) { if (c.mort && c.type !== 'h') continue; if (!this.vus.has(c.id)) { this.vus.add(c.id); n.push(fiche(c)); } let a = c.cap % 6.28319; if (a < 0) a += 6.28319; u.push(c.id, R(c.x * 100), R(c.z * 100), R(a * 100), R(Math.max(0, c.pv)), drapeaux(c, S.t)); }
    const p = { t: +S.t.toFixed(3), u }; if (n.length) p.n = n; if (heros) { p.h = S.heros.map(h => ficheHeros(S, h)); p.s = [S.score[0], S.score[1]]; } return p;
  }
  complet(S) { // pour celui qui arrive en route
    return { t: +S.t.toFixed(3), n: S.u.filter(c => !c.mort || c.type === 'h').map(fiche), acte: S.acte, caprice: S.caprice ? [S.caprice.n, +(S.caprice.f - S.t).toFixed(1)] : null, eclipse: S.eclipse ? 1 : 0, score: S.score, maisons: S.maisons.map(m => [m.i, +(Math.max(0, m.pv) / m.pvm).toFixed(2), m.mort ? 1 : 0, m.feu > S.t ? 1 : 0]), objets: S.objets.filter(o => o.mort).map(o => o.i),
      zones: S.zones.map(o => ({ i: o.id, el: o.el, x: +o.x.toFixed(2), z: +o.z.toFixed(2), r: o.r, d: o.perm ? 1e6 : +(o.f - S.t).toFixed(1), eq: o.eq })), ronds: S.ronds.filter(r => !r.fixe).map(r => ({ i: r.id, x: r.x, z: r.z, r: r.r, d: r.f - S.t, el: r.el })), bonbons: S.bonbons.filter(b => b.la || b.etoile).map(b => ({ i: b.i, x: b.x, z: b.z, k: b.etoile ? 'etoile' : 'soin' })), butins: S.butins.map(b => b.la).join(''), or: S.or.map(o => [o.i, o.x, o.z]), offres: S.heros.filter(h => h.offre).map(h => ({ i: h.id, type: h.offre.type, c: h.offre.c })), fini: S.fini };
  }
}
// Bilan de fin : tout ce qu'il faut au journal
export const bilan = S => ({ t: S.t, eq: S.fini?.eq ?? 0, score: S.score, morsures: S.nMorsures, maisons: S.maisons.filter(m => m.mort).length, combos: S.combosEq, h: S.heros.map(h => ({ i: h.id, nom: h.nom, mage: h.mage, mag2: h.mag2, eq: h.eq, bot: h.bot, niv: h.niv, p: h.pouvoirs, st: Object.fromEntries(Object.entries(h.st).map(([k, v]) => [k, Math.round(v)])) })) });
