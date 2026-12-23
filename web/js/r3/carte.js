// La ville : des sols et des murs à toutes les hauteurs, la navigation à étages, la vue.
export const DT = .05, RUE = 0, VILLE = 7, PONT = 15, X = 92, Z0 = -36, Z1 = 44, PAS = .7, HE = 3; // HE : hauteur d'un étage de maison
const mir = L => L.flatMap(o => [{ ...o, eq: 0 }, { ...o, eq: 1, x: -o.x }]); // on décrit le côté bleu (x < 0), l'autre est son miroir
export const hyp = Math.hypot, camp = eq => eq ? 1 : -1;

// ---------- les sols : rectangles, plats ou en pente (h → h2 le long de `ax`)
export const SOLS = []; const sol = (x0, x1, z0, z1, h, o = {}) => { SOLS.push({ x0, x1, z0, z1, h, e: .9, ...o }); }, sol2 = (x0, x1, z0, z1, h, o = {}) => { sol(x0, x1, z0, z1, h, o); sol(-x1, -x0, z0, z1, o.h2 !== undefined && o.ax === 'x' ? o.h2 : h, { ...o, ...(o.h2 !== undefined && o.ax === 'x' ? { h2: h } : {}) }); };
// ---------- les murs : boîtes avec un bas et un haut. bas : 1 = parapet, on l'enjambe en esquivant
export const MURS = []; const mur = (x0, x1, z0, z1, y0, y1, o = {}) => { MURS.push({ x0, x1, z0, z1, y0, y1, ...o }); }, mur2 = (x0, x1, z0, z1, y0, y1, o = {}) => { mur(x0, x1, z0, z1, y0, y1, o); mur(-x1, -x0, z0, z1, y0, y1, o); };
const PB = { bas: 1, t: 'parapet' }, PO = { bas: 1, t: 'portillon' };

// la rue, au pied de la colline
sol(-84, 84, 30, 43, RUE, { t: 'rue' }); sol2(-84, -62, 22, 30, RUE, { t: 'parvis' }); sol2(-90, -84, 36, 43, RUE, { t: 'parvis' });
sol2(-26, -22, 26, 30, RUE, { t: 'rue' }); // pied des escaliers
sol2(-40, -26, 26, 30, VILLE, { h2: RUE, ax: 'x', t: 'escalier' }); // rue → ville, on remonte vers chez soi
sol2(-90, -84, 22, 36, VILLE, { h2: RUE, ax: 'z', t: 'escalier' }); // base → rue
// la ville
sol(-22, 22, -34, 30, VILLE, { t: 'ville' }); sol2(-40, -22, -34, 26, VILLE, { t: 'ville' }); sol2(-60, -40, -34, 30, VILLE, { t: 'ville' }); sol2(-90, -60, -34, 22, VILLE, { t: 'base' });
// le pont, ses balcons, ses galeries
sol(-62, 62, 7.5, 16.5, PONT, { t: 'pont' }); sol2(-69.5, -62, 3, 22, PONT, { t: 'galerie' });
sol2(-23.5, -16.5, 16.5, 25.5, PONT, { t: 'balcon' }); sol2(-41.5, -34.5, -3, 7.5, PONT, { t: 'balcon' }); sol(-4.5, 4.5, -1.5, 7.5, PONT, { t: 'balcon' });
sol2(-28, -23.5, 16.5, 20.5, PONT, { t: 'balcon' }); sol2(-44, -28, 16.9, 20.5, VILLE, { h2: PONT, ax: 'x', t: 'escalier' }); // ville → pont
sol2(-86, -69.5, 3, 7, VILLE, { h2: PONT, ax: 'x', t: 'escalier' }); // base → pont

// murs de soutènement et parapets
mur(-22, 22, 29.4, 30, 0, 7, { t: 'soutien' }); mur2(-62, -40, 29.4, 30, 0, 7, { t: 'soutien' }); mur2(-40, -22, 25.4, 26, 0, 7, { t: 'soutien' }); mur2(-22.6, -22, 26, 30, 0, 7, { t: 'soutien' }); mur2(-62.6, -62, 22, 30, 0, 7, { t: 'soutien' });
mur2(-22, -1.25, 29.5, 30, 7, 8, PB); mur(-1.25, 1.25, 29.5, 30, 7, 8, PO); mur2(-62, -40, 29.5, 30, 7, 8, PB); mur2(-40, -22, 25.5, 26, 7, 8, PB); mur2(-22.5, -22, 26, 30, 7, 8, PB); mur2(-62.5, -62, 22, 30, 7, 8, PB); mur2(-39.4, -26, 29.6, 30, 0, 7.2, { t: 'rampe' });
mur2(-84, -62, 21.4, 22, 0, 7, { t: 'soutien' }); mur2(-80, -62, 21.5, 22, 7, 8, PB); mur2(-84.3, -84, 22, 36, 0, 7.5, { t: 'rampe' });
const parapont = (z0, z1, L) => { for (const [a, b] of L) mur(a, b, z0, z1, PONT, PONT + 1, PB); };
parapont(7.3, 7.7, [[-62, -41.5], [-34.5, -13.75], [-11.25, -4.5], [4.5, 11.25], [13.75, 34.5], [41.5, 62]]); parapont(16.3, 16.7, [[-62, -28], [-16.5, -15.25], [-12.75, 12.75], [15.25, 16.5], [28, 62]]); for (const s of [-1, 1]) { mur(s * 12.5 - 1.25, s * 12.5 + 1.25, 7.3, 7.7, PONT, PONT + 1, PO); mur(s * 14 - 1.25, s * 14 + 1.25, 16.3, 16.7, PONT, PONT + 1, PO); }
for (const s of [-1, 1]) { const m = (a, b, z0, z1, y = PONT) => mur(s < 0 ? a : -b, s < 0 ? b : -a, z0, z1, y, y + 1, PB);
  m(-23.7, -23.3, 20.5, 25.5); m(-16.7, -16.3, 16.5, 25.5); m(-23.5, -16.5, 25.3, 25.7); // balcon sud
  m(-41.7, -41.3, -3, 7.5); m(-34.7, -34.3, -3, 7.5); m(-41.5, -34.5, -3.2, -2.8); // balcon nord
  m(-28, -23.5, 20.3, 20.7); m(-62.2, -61.8, 3, 7.5); m(-62.2, -61.8, 16.5, 22); m(-69.5, -62, 21.8, 22.2); m(-69.5, -62, 2.8, 3.2); m(-69.7, -69.3, 7, 17);
  mur(s < 0 ? -43 : 28, s < 0 ? -28 : 43, 20.4, 20.8, VILLE, PONT + .6, { t: 'rampe' }); mur(s < 0 ? -43 : 28, s < 0 ? -28 : 43, 16.6, 16.9, VILLE, PONT - 1, { t: 'rampe' });
  mur(s < 0 ? -85 : 69.7, s < 0 ? -69.7 : 85, 2.6, 3, VILLE, PONT + .6, { t: 'rampe' }); mur(s < 0 ? -85 : 69.7, s < 0 ? -69.7 : 85, 7, 7.4, VILLE, PONT + .6, { t: 'rampe' });
}
mur(-4.7, -4.3, -1.5, 7.5, PONT, PONT + 1, PB); mur(4.3, 4.7, -1.5, 7.5, PONT, PONT + 1, PB); mur(-4.5, 4.5, -1.7, -1.3, PONT, PONT + 1, PB);
export const PILES = []; for (const x of [10, 30, 48]) for (const s of [-1, 1]) for (const z of [8.6, 15.4]) { PILES.push([s * x, z]); mur(s * x - .9, s * x + .9, z - .9, z + .9, VILLE, PONT - .9, { t: 'pile' }); }
// remparts des bases : deux portes sur la ville
mur2(-60.6, -59.4, -34, -26, VILLE, VILLE + 4, { t: 'rempart' }); mur2(-60.6, -59.4, -19, -1, VILLE, VILLE + 4, { t: 'rempart' }); mur2(-60.6, -59.4, 6, 30, VILLE, VILLE + 4, { t: 'rempart' });
// bords du monde
mur(-X, X, -36, -34, -1, 40, { t: 'bord' }); mur(-X, X, 43, 45, -1, 40, { t: 'bord' }); mur2(-93, -90, -36, 45, -1, 40, { t: 'bord' });

// ---------- les immeubles pleins, dont on n'atteint que le toit
export const BLOCS = mir([{ x: -36, z: -13, w: 8, d: 9, h: 3 }, { x: -36, z: -31, w: 9, d: 6, h: 2 }, { x: -16.5, z: -13.5, w: 3.4, d: 3.4, h: 3.4, t: 'tour' }, { x: -50.5, z: 24, w: 8, d: 6, h: 1.3 }, { x: -11.5, z: 23, w: 4, d: 4, h: 1.1, t: 'kiosque' }]);
BLOCS.push({ x: 0, z: -31.5, w: 5, d: 5, h: 5, t: 'clocher', eq: -1 });
for (const b of BLOCS) { b.y = VILLE; b.top = VILLE + b.h * HE; mur(b.x - b.w / 2, b.x + b.w / 2, b.z - b.d / 2, b.z + b.d / 2, VILLE, b.top, { t: 'bloc', grimpe: 1 }); sol(b.x - b.w / 2, b.x + b.w / 2, b.z - b.d / 2, b.z + b.d / 2, b.top, { t: 'toit', e: .1 }); }
// ---------- les maisons : creuses au rez-de-chaussée, cassables, avec un toit
export const PORTE = 1.9, EPM = .8, EPF = .3;
export const MAISONS = mir([{ x: -22, z: -26.5, w: 10, d: 9, h: 3, u: 'banque' }, { x: -23, z: -.8, w: 10, d: 9, h: 2, u: 'quinc' }, { x: -51, z: -8.5, w: 9, d: 9, h: 2, u: 'pharma' }, { x: -50.5, z: -28, w: 9, d: 9, h: 3, u: 'cabaret' }]);
MAISONS.forEach((m, i) => {
  m.i = i; m.s = m.eq ? 1 : -1; m.y = VILLE; m.top = VILLE + m.h * HE; m.pv = 1700 + m.h * 600; const hw = m.w / 2, hd = m.d / 2, o = PORTE * m.w / 10, l = (hw - o) / 2, B = (cx, cz, a, b, y0 = VILLE, y1 = VILLE + HE) => ({ x0: cx - a, x1: cx + a, z0: cz - b, z1: cz + b, y0, y1, t: 'maison', m: i, grimpe: 1 });
  m.murs = [B(m.x - hw + EPM / 2, m.z, EPM / 2, hd), B(m.x + hw - EPM / 2, m.z, EPM / 2, hd)]; for (const a of [-1, 1]) for (const b of [-1, 1]) m.murs.push(B(m.x + a * (o + l), m.z + b * (hd - EPF / 2), l, EPF / 2)); m.murs.push(B(m.x, m.z, hw, hd, VILLE + HE - .2, m.top)); // les étages : pleins
  m.toit = { x0: m.x - hw, x1: m.x + hw, z0: m.z - hd, z1: m.z + hd, h: m.top, e: .1, t: 'toit', m: i };
});
// ce qu'on trouve dedans. x, z : l'objet ; X, Z : où se tenir
export const BUTINS = []; const DANS = { banque: [['coffre', 1, 0], ['tiroir', -1, -2.5], ['tiroir', -1, 2.5]], quinc: [['caisse', 1, -2.3], ['caisse', -1, 2.3], ['tiroir', 1, 2.5]], pharma: [['bocal', 1, -2], ['bocal', -1, 2], ['tiroir', -1, -2.4]], cabaret: [['trappe', .5, 0], ['tiroir', -1, -2.4], ['tiroir', -1, 2.4]] };
for (const m of MAISONS) for (const [k, a, z] of DANS[m.u]) { const c = m.w / 2, x = k === 'trappe' ? c - 2.2 : a * (c - .5), X_ = k === 'trappe' ? x : a * (c - 1.7); BUTINS.push({ i: BUTINS.length, m: m.i, eq: m.eq, k, y: VILLE, x: m.x + x * m.s, z: m.z + z * m.s, X: m.x + X_ * m.s, Z: m.z + z * m.s, s: m.s }); }

// ---------- les lieux
export const FONTAINE = mir([{ x: -81, z: -17, y: VILLE }]), HORLOGE = mir([{ x: -75, z: 22, r: 5.2, y: 0, haut: 34 }]);
for (const h of HORLOGE) mur(h.x - 5, h.x + 5, 17, 27, 0, 34, { t: 'horloge', eq: h.eq });
export const TOURS = mir([{ l: 'rue', n: 0, x: -27, z: 40.6, y: RUE }, { l: 'rue', n: 1, x: -53, z: 40.6, y: RUE }, { l: 'pont', n: 0, x: -31, z: 9.1, y: PONT }, { l: 'pont', n: 1, x: -54, z: 9.1, y: PONT }]);
export const ACCES = mir([{ l: 'rue', n: 2, x: -75, z: 28.6, y: RUE, t: 'porte' }, { l: 'pont', n: 2, x: -68.4, z: 19, y: PONT, t: 'cadran' }]);
export const LANTERNES = mir([{ x: -36, z: -13, y: VILLE + 9 }, { x: -36, z: -31, y: VILLE + 6 }, { x: -16.5, z: -13.5, y: VILLE + 10.2 }]).map(l => ({ ...l, k: 'toit', r: 18 })).concat([[0, 12, VILLE], [-21, 12, VILLE], [21, 12, VILLE], [-20, 32, RUE], [20, 32, RUE]].map(([x, z, y]) => ({ x, z, y, eq: -1, k: 'bas', r: 14 }))).map((l, i) => ({ ...l, i }));
export const CLOCHER = { x: 0, z: -31.5, y: VILLE + 15 };
export const ATELIERS = mir([{ x: -36, z: -22.8, k: 'forge' }, { x: -48.5, z: 1.4, k: 'distillerie' }]).map((a, i) => ({ ...a, i, y: VILLE, r: 4, k: ['forge', 'distillerie', 'blindage', 'horlogerie'][[0, 2, 1, 3][i]] }));
export const ARENE = { x: 0, z: -13, y: VILLE, r: 11.5 }, REPAIRES = [[0, -13], [-27.5, -20], [27.5, -20]], LARME = { x: 0, z: 12, y: PONT }, ROUAGES = [[0, -24.5], [0, 21]];
// les automates détraqués : de petits groupes à battre, surtout dans la ville haute. n : combien ; k : auto (petit) ou gros
export const CAMPS = mir([{ x: -13.5, z: -26, k: 'auto', n: 3 }, { x: -31.5, z: -3.5, k: 'gros', n: 1 }, { x: -43.4, z: -25.5, k: 'auto', n: 3 }, { x: -38, z: 12, k: 'gros', n: 1 }]).map((c, i) => ({ ...c, i, y: VILLE }));
// ascenseurs, échelles et tyroliennes : un appui sur le bouton d'action, puis on suit un vrai chemin (p) qui ne traverse jamais ni mur ni plancher.
// asc : on entre dans la cabine, elle monte tout droit, on sort en haut. c : l'axe de la cage. echelle : contre la façade, dehors. tyro : on glisse sous le câble
const asc = (x, z, y0, y1, s) => ({ k: 'asc', c: [x, z], v: 9, p: [[x, z + s * 2, y0], [x, z, y0], [x, z, y1], [x, z - s * 3.3, y1]] });
export const LIENS = [asc(0, 31.45, RUE, VILLE, 1), ...[-12.5, 12.5].map(x => asc(x, 5.95, VILLE, PONT, -1)), ...[-14, 14].map(x => asc(x, 18.05, VILLE, PONT, 1)),
  ...MAISONS.map(m => { const x = m.x - m.s * 3.65, z = m.z + m.d / 2; return { k: 'echelle', m: m.i, c: [x, z], v: 7.5, p: [[x, z + 1.05, VILLE], [x, z + .62, VILLE], [x, z + .62, m.top + .3], [x, z - 1.1, m.top]] }; }),
  ...[-1, 1].flatMap(s => [{ k: 'tyro', p: [[s * 38, -1.6, PONT], [s * 38, -1.6, PONT + 1.35], [s * 35.2, -9.9, VILLE + 9.5], [s * 35.2, -10.2, VILLE + 9]] }, { k: 'tyro', p: [[s * 17.3, -13.5, VILLE + 10.2], [s * 17.3, -13.5, VILLE + 10.7], [s * 32.9, -13.2, VILLE + 9.5], [s * 33.3, -13.2, VILLE + 9]] }, { k: 'tyro', un: 1, p: [[s * 3.1, -.7, PONT], [s * 3.1, -.7, PONT + 1.35], [s * 12.4, -18.8, VILLE + .5], [s * 12.6, -19.2, VILLE]] }]).map(l => ({ v: 14, ...l }))
].map((l, i) => ({ ...l, i, a: l.p[0], b: l.p.at(-1), d: l.p.slice(1).reduce((d, q, k) => d + hyp(q[0] - l.p[k][0], q[1] - l.p[k][1], q[2] - l.p[k][2]), 0) / l.v }));
for (const l of LIENS) if (l.k === 'asc') mur(l.c[0] - 1, l.c[0] + 1, l.c[1] - 1, l.c[1] + 1, l.a[2], l.b[2] + 3, { t: 'cage' }); // la cage est pleine pour les pieds, vide pour les yeux et les tirs
// ce que la ville laisse sous la main : bornes à eau, braseros, bonbonnes de froid. Un sort les casse, la matière coule
export const BORNES = []; for (const [k, x, z, y] of [['eau', 14, 41.8, RUE], ['feu', 33, 31.4, RUE], ['eau', 46, 41.8, RUE], ['froid', 58, 31.4, RUE], ['feu', 5.5, 31.2, RUE], ['eau', 9.5, -21, VILLE], ['feu', 9, -4.6, VILLE], ['froid', 30, -23.5, VILLE], ['eau', 30, -8.5, VILLE], ['feu', 43, -18, VILLE], ['eau', 20, 9.2, PONT], ['feu', 6, 15, PONT], ['froid', 38, 14.8, PONT], ['eau', 57, 14.8, PONT]]) for (const s of [-1, 1]) BORNES.push({ i: BORNES.length, k, x: x * s, z, y });
export const VOIES = { rue: { y: RUE, p: [[-71, 34], [-62, 36.4], [62, 36.4], [71, 34]] }, pont: { y: PONT, p: [[-65, 12], [64, 12], [68, 17.5]] } };

// ---------- l'espace : où l'on marche, où l'on cogne, ce qu'on voit
const C = 8, NX = Math.ceil(2 * X / C) + 1, NZ = Math.ceil((Z1 - Z0) / C) + 2, cel = (x, z) => Math.max(0, Math.min(NX - 1, (x + X) / C | 0)) + NX * Math.max(0, Math.min(NZ - 1, (z - Z0) / C | 0));
export class Espace {
  constructor() { this.bouts = []; this.maisons = MAISONS.map(() => true); this.dyn = new Map(); this.nid = 1; this.v = 0; this.refait(); }
  refait() { this.S = Array.from({ length: NX * NZ }, () => []); this.M = Array.from({ length: NX * NZ }, () => []); for (const s of SOLS) this.range(this.S, s); for (const m of MURS) this.range(this.M, m); MAISONS.forEach((m, i) => { if (this.maisons[i]) { this.range(this.S, m.toit); for (const b of m.murs) this.range(this.M, b); } }); for (const d of this.dyn.values()) this.range(d.sol ? this.S : this.M, d); this.v++; }
  range(G, b) { for (let i = Math.max(0, (b.x0 - .8 + X) / C | 0); i <= Math.min(NX - 1, (b.x1 + .8 + X) / C | 0); i++) for (let j = Math.max(0, (b.z0 - .8 - Z0) / C | 0); j <= Math.min(NZ - 1, (b.z1 + .8 - Z0) / C | 0); j++) G[i + NX * j].push(b); }
  // objets posés par les sorts : boîtes (x0..y1) ou sols orientés { sol: 1, cx, cz, ux, uz, L, W, h, h2 }
  pose(d) { d.id ??= this.nid++; this.dyn.set(d.id, d); if (d.bouts) this.bouts.push(...d.bouts); if (d.sol) { const a = Math.abs(d.ux) * d.L + Math.abs(d.uz) * d.W, b = Math.abs(d.uz) * d.L + Math.abs(d.ux) * d.W; d.x0 = d.cx - a; d.x1 = d.cx + a; d.z0 = d.cz - b; d.z1 = d.cz + b; } this.range(d.sol ? this.S : this.M, d); return d; }
  ote(d) { if (!d || !this.dyn.delete(d.id)) return; if (d.bouts) this.bouts = this.bouts.filter(b => !d.bouts.includes(b)); for (const G of [this.S, this.M]) for (const l of G) { const i = l.indexOf(d); if (i >= 0) l.splice(i, 1); } }
  tombe(i) { this.maisons[i] = false; this.refait(); }
  hauteur(s, x, z) { // hauteur du sol s en x, z ; null si on est dehors
    if (s.sol) { const dx = x - s.cx, dz = z - s.cz, u = dx * s.ux + dz * s.uz, w = -dx * s.uz + dz * s.ux; return Math.abs(u) > s.L || Math.abs(w) > s.W ? null : s.h + (s.h2 - s.h) * (u / s.L + 1) / 2; }
    if (x < s.x0 || x > s.x1 || z < s.z0 || z > s.z1) return null; return s.h2 === undefined ? s.h : s.ax === 'x' ? s.h + (s.h2 - s.h) * (x - s.x0) / (s.x1 - s.x0) : s.h + (s.h2 - s.h) * (z - s.z0) / (s.z1 - s.z0);
  }
  sol(x, z, y, pas = PAS) { let b = -99; for (const s of this.S[cel(x, z)]) { const h = this.hauteur(s, x, z); if (h !== null && h <= y + pas && h > b) b = h; } return b; }
  plafond(x, z, y) { let b = 99; for (const s of this.S[cel(x, z)]) { const h = this.hauteur(s, x, z); if (h !== null && h - s.e > y && h - s.e < b) b = h - s.e; } return b; }
  // repousse un disque hors des murs de sa hauteur. Rend [x, z, mur touché]
  pousse(x, z, r, y, saute, sauf) {
    let t = null; for (let k = 0; k < 2; k++) for (const b of this.M[cel(x, z)]) { if (b.y1 <= y + .5 || b.y0 >= y + 1.5 || (saute && b.bas) || (sauf && sauf(b)) || (b.bas && this.bouts.length && this.bouts.some(q => hyp(q[0] - x, q[1] - z) < 2.4))) continue; const qx = Math.max(b.x0, Math.min(b.x1, x)), qz = Math.max(b.z0, Math.min(b.z1, z)), dx = x - qx, dz = z - qz, d2 = dx * dx + dz * dz; if (d2 >= r * r) continue; t = b; if (d2 > 1e-6) { const d = Math.sqrt(d2); x = qx + dx / d * r; z = qz + dz / d * r; } else { const g = x - b.x0, D = b.x1 - x, h = z - b.z0, B = b.z1 - z, m = Math.min(g, D, h, B); if (m === g) x = b.x0 - r; else if (m === D) x = b.x1 + r; else if (m === h) z = b.z0 - r; else z = b.z1 + r; } }
    return [Math.max(-X + 1, Math.min(X - 1, x)), Math.max(Z0 + 1, Math.min(Z1 - 1, z)), t];
  }
  // garde-fou : sommes-nous dans un mur, ou sous le plancher ?
  coince(x, z, y) { if (this.sol(x, z, y + .15) < -50) return true; for (const b of this.M[cel(x, z)]) if (!b.bas && !b.dyn && x > b.x0 + .08 && x < b.x1 - .08 && z > b.z0 + .08 && z < b.z1 - .08 && b.y0 < y + 1.3 && b.y1 > y + .7) return true; return false; }
  // la place libre la plus proche, au même étage si possible. Rend [x, z, y] ou null
  libre(x, z, y, r = .5) { let b = null, m = 1e9; for (let R = 0; R <= 5; R += .5) { const n = R ? Math.ceil(R * 5) : 1; for (let i = 0; i < n; i++) { const a = i / n * 6.283, X_ = x + Math.cos(a) * R, W = z + Math.sin(a) * R, f = this.sol(X_, W, y + 1.4); if (f < -50 || f < y - 3 || this.coince(X_, W, f) || this.plafond(X_, W, f + .3) < f + 1.7) continue; const p = this.pousse(X_, W, r, f); if (hyp(p[0] - X_, p[1] - W) > .05) continue; const c = R + Math.abs(f - y) * .9; if (c < m) { m = c; b = [X_, W, f]; } } if (b && R > m) break; } return b; }
  dedans(x, z, y) { for (const m of MAISONS) if (this.maisons[m.i] && y < m.y + 2 && y > m.y - 1 && Math.abs(x - m.x) < m.w / 2 - .1 && Math.abs(z - m.z) < m.d / 2 - .1) return m.i; return -1; }
  // premier obstacle sur un segment 3D : { t, b } ou null. sols : les dalles comptent aussi
  rayon(x0, y0, z0, x1, y1, z1, r = 0, sauf) {
    const dx = x1 - x0, dy = y1 - y0, dz = z1 - z0, L = Math.hypot(dx, dz), n = Math.max(1, Math.ceil(L / (C * .5))); let best = 1.0001, hit = null, vu = -1;
    const essai = (b, bx0, bx1, by0, by1, bz0, bz1) => { let a = 0, c = 1; for (const [o, d, m, M] of [[x0, dx, bx0 - r, bx1 + r], [y0, dy, by0 - r, by1 + r], [z0, dz, bz0 - r, bz1 + r]]) { if (Math.abs(d) < 1e-9) { if (o < m || o > M) return; } else { let t0 = (m - o) / d, t1 = (M - o) / d; if (t0 > t1) { const q = t0; t0 = t1; t1 = q; } if (t0 > a) a = t0; if (t1 < c) c = t1; if (a > c) return; } } if (a < best) { best = a; hit = b; } };
    for (let i = 0; i <= n; i++) { const k = cel(x0 + dx * i / n, z0 + dz * i / n); if (k === vu) continue; vu = k; for (const b of this.M[k]) if (b.t !== 'cage' && !(sauf && sauf(b))) essai(b, b.x0, b.x1, b.y0, b.y1, b.z0, b.z1); for (const s of this.S[k]) { if (s.sol || s.h2 !== undefined) { const N = Math.max(1, Math.ceil(L)); for (let q = 1; q <= N; q++) { const t = q / N; if (t > best) break; const x = x0 + dx * t, z = z0 + dz * t, h = this.hauteur(s, x, z); if (h !== null) { const y = y0 + dy * t; if (y < h - .05 && y > h - 1.2) { best = t; hit = s; break; } } } } else essai(s, s.x0, s.x1, s.h - s.e, s.h - .02, s.z0, s.z1); } if (hit && best < (i - 1) / n) break; }
    return hit ? { t: Math.max(0, best), b: hit } : null;
  }
  voit(a, b, ya = 1.7, yb = 1.2) { return !this.rayon(a.x, a.y + ya, a.z, b.x, b.y + yb, b.z); }
}

// ---------- la navigation : une grille d'un mètre, plusieurs étages par case
const GX = 2 * X, GZ = Z1 - Z0, NE = 4, VX = [1, -1, 0, 0, 1, 1, -1, -1], VZ = [0, 0, 1, -1, 1, -1, 1, -1];
export class Nav {
  constructor(E) { this.E = E; const n = GX * GZ * NE; this.h = new Float32Array(n).fill(-99); this.g = new Float32Array(n); this.de = new Int32Array(n); this.fait = new Int32Array(n); this.tour = 0; this.liens = new Map(); this.bati(); }
  bati(x0 = -X, x1 = X, z0 = Z0, z1 = Z1) {
    const E = this.E; for (let i = Math.max(0, Math.floor(x0 + X)); i < Math.min(GX, Math.ceil(x1 + X)); i++) for (let j = Math.max(0, Math.floor(z0 - Z0)); j < Math.min(GZ, Math.ceil(z1 - Z0)); j++) { const x = i + .5 - X, z = j + .5 + Z0, L = []; for (const s of E.S[cel(x, z)]) { const h = E.hauteur(s, x, z); if (h === null || L.some(q => Math.abs(q - h) < .4)) continue; const p = E.pousse(x, z, .5, h, false, b => b.dyn); if (hyp(p[0] - x, p[1] - z) > .12) continue; if (E.plafond(x, z, h + .3) < h + 1.7) continue; L.push(h); } L.sort((a, b) => a - b); const c = (i * GZ + j) * NE; for (let k = 0; k < NE; k++) this.h[c + k] = L[k] ?? -99; }
    this.liens.clear(); for (const l of LIENS) { if (l.m !== undefined && !E.maisons[l.m]) continue; const a = this.pres(...l.a), b = this.pres(...l.b); if (a < 0 || b < 0) continue; const c = l.k === 'tyro' ? 6 : 9; this.lie(a, b, c, l, 0); if (!l.un) this.lie(b, a, c, l, 0); }
    // les murs que seuls les grimpeurs montent, et les chutes
    const B = [...BLOCS.map(b => ({ x0: b.x - b.w / 2, x1: b.x + b.w / 2, z0: b.z - b.d / 2, z1: b.z + b.d / 2, h: b.top })), ...MAISONS.filter(m => E.maisons[m.i]).map(m => ({ ...m.toit }))]; for (const b of B) for (const [ax, az, nx, nz] of [[b.x0, (b.z0 + b.z1) / 2, -1, 0], [b.x1, (b.z0 + b.z1) / 2, 1, 0], [(b.x0 + b.x1) / 2, b.z0, 0, -1], [(b.x0 + b.x1) / 2, b.z1, 0, 1]]) { const t = this.pres(ax - nx, az - nz, b.h), s = this.pres(ax + nx * 1.3, az + nz * 1.3, VILLE); if (t < 0 || s < 0) continue; this.lie(s, t, 4 + (b.h - VILLE) * .45, { k: 'grimpe', nx: -nx, nz: -nz, y: b.h }, 1); this.lie(t, s, 3, { k: 'chute' }, 2); }
    for (const s of [-1, 1]) for (const [x, z, tx, tz, Y] of [[20, 24.6, 20, 27, VILLE], [38, -2, 38, -5, VILLE], [2, 8.4, 2, 5, VILLE], [30, 8.4, 28, 2, VILLE + 6], [50, 8.4, 50, 5.5, VILLE], [0, 28.6, 1, 32, RUE], [48, 28.6, 48, 32, RUE], [12, 28.6, 12, 32, RUE]]) { const a = this.pres(x * s, z, x === 0 || z > 25 ? VILLE : PONT), b = this.pres(tx * s, tz, Y); if (a >= 0 && b >= 0) this.lie(a, b, 4, { k: 'chute' }, 2); }
  }
  lie(a, b, c, l, q) { if (!this.liens.has(a)) this.liens.set(a, []); this.liens.get(a).push({ b, c, l, q }); }
  id(x, z, y) { const i = Math.floor(x + X), j = Math.floor(z - Z0); if (i < 0 || j < 0 || i >= GX || j >= GZ) return -1; const c = (i * GZ + j) * NE; let b = -1, m = 1.6; for (let k = 0; k < NE; k++) { const h = this.h[c + k]; if (h > -90) { const d = Math.abs(h - y); if (d < m) { m = d; b = c + k; } } } return b; }
  pres(x, z, y) { let r = this.id(x, z, y); if (r >= 0) return r; for (let R = 1; R < 4; R++) { let m = 99; for (let i = -R; i <= R; i++) for (let j = -R; j <= R; j++) if (Math.max(Math.abs(i), Math.abs(j)) === R) { const q = this.id(x + i, z + j, y); if (q >= 0 && hyp(i, j) < m) { m = hyp(i, j); r = q; } } if (r >= 0) return r; } return -1; }
  pos(n) { const c = n / NE | 0; return [(c / GZ | 0) + .5 - X, c % GZ + .5 + Z0, this.h[n]]; }
  droit(a, b) { const d = hyp(b[0] - a[0], b[1] - a[1]), n = Math.ceil(d * 1.6); let y = a[2]; for (let i = 1; i <= n; i++) { const q = this.id(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, y); if (q < 0 || Math.abs(this.h[q] - y) > .8) return false; y = this.h[q]; } return Math.abs(y - b[2]) < 1.2; }
  // chemin de a vers b ([x, z, y]). q : 1 grimpe, 2 saute sans mal. Rend des étapes { x, z, y, l } simplifiées
  chemin(a, b, q = 0) {
    const s = this.pres(...a), f = this.pres(...b); if (s < 0 || f < 0) return null; if (s === f) return [{ x: b[0], z: b[1], y: b[2] }]; const T = ++this.tour, H = this.h, F = this.fait, g = this.g, [fx, fz, fy] = this.pos(f), tas = [], cle = []; const met = (n, c) => { let i = tas.length; tas.push(n); cle.push(c); while (i) { const p = i - 1 >> 1; if (cle[p] <= c) break; tas[i] = tas[p]; cle[i] = cle[p]; i = p; } tas[i] = n; cle[i] = c; }, prend = () => { const n = tas[0], N = tas.pop(), c = cle.pop(), l = tas.length; if (l) { let i = 0; for (;;) { let k = 2 * i + 1; if (k >= l) break; if (k + 1 < l && cle[k + 1] < cle[k]) k++; if (cle[k] >= c) break; tas[i] = tas[k]; cle[i] = cle[k]; i = k; } tas[i] = N; cle[i] = c; } return n; };
    const est = n => { const c = n / NE | 0; return hyp((c / GZ | 0) + .5 - X - fx, c % GZ + .5 + Z0 - fz) + Math.abs(H[n] - fy) * .5; }; g[s] = 0; this.de[s] = -1; F[s] = T; met(s, est(s)); let ok = false, tours = 0; const ferme = this.ferme ||= new Int32Array(F.length);
    while (tas.length && tours++ < 9000) { const n = prend(); if (ferme[n] === T) continue; ferme[n] = T; if (n === f) { ok = true; break; } const c = n / NE | 0, i = c / GZ | 0, j = c % GZ, y = H[n]; for (let k = 0; k < 8; k++) { const I = i + VX[k], J = j + VZ[k]; if (I < 0 || J < 0 || I >= GX || J >= GZ) continue; const C2 = (I * GZ + J) * NE; for (let e = 0; e < NE; e++) { const h = H[C2 + e]; if (h < -90 || Math.abs(h - y) > .8) continue; if (k > 3) { const u = this.id(I + .5 - X, j + .5 + Z0, y), v = this.id(i + .5 - X, J + .5 + Z0, y); if (u < 0 || v < 0) break; } const m = C2 + e, w = g[n] + (k > 3 ? 1.414 : 1); if (F[m] !== T || w < g[m]) { F[m] = T; g[m] = w; this.de[m] = n; met(m, w + est(m)); } break; } } const L = this.liens.get(n); if (L) for (const o of L) { if (o.q === 1 && !(q & 1)) continue; const w = g[n] + o.c + (o.q === 2 && !(q & 2) ? 25 : 0); if (F[o.b] !== T || w < g[o.b]) { F[o.b] = T; g[o.b] = w; this.de[o.b] = n; met(o.b, w + est(o.b)); } } }
    if (!ok) return null; const P = []; for (let n = f; n >= 0; n = this.de[n]) P.push(n); P.reverse(); const R = []; let ref = a; for (let i = 1; i < P.length; i++) { const p = this.pos(P[i]), av = this.pos(P[i - 1]), d = hyp(p[0] - av[0], p[1] - av[1]); if (d > 1.5 || Math.abs(p[2] - av[2]) > .85) { const l = (this.liens.get(P[i - 1]) || []).find(o => o.b === P[i])?.l; R.push({ x: av[0], z: av[1], y: av[2] }); R.push({ x: p[0], z: p[1], y: p[2], l }); ref = p; } else if (i === P.length - 1) R.push({ x: b[0], z: b[1], y: p[2] }); else if (!this.droit(ref, this.pos(P[i + 1]))) { R.push({ x: p[0], z: p[1], y: p[2] }); ref = p; } } return R;
  }
}
