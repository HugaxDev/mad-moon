// La carte : murs, maisons, rues, points d'intérêt. Symétrie par point (x,z) -> (-x,-z). Unités : mètres.
export const L = 66, H = 30; // demi-longueur, demi-largeur jouables
export const RUE = 22;       // rue nord z=-22, rue sud z=+22

// Moitié droite (équipe 1), le reste par symétrie.
const demi = [
  { x: 20, z: -10, w: 10, d: 9, h: 3, t: 'maison', u: 'banque' }, { x: 20, z: 10, w: 10, d: 9, h: 2, t: 'maison', u: 'quinc' },
  { x: 34, z: -10, w: 9, d: 9, h: 2, t: 'maison', u: 'pharma' }, { x: 34, z: 10, w: 9, d: 9, h: 3, t: 'maison', u: 'cabaret' },
  { x: 5.5, z: -14, w: 7, d: 4.5, h: 1, t: 'arcade' },
];
export const MAISONS = [];
for (const m of demi) { MAISONS.push({ ...m, s: 1 }); MAISONS.push({ ...m, x: -m.x, z: -m.z, s: -1 }); }
// Une maison est creuse : deux entrées face à face (côté rue, côté place), des meubles contre les murs de côté.
export const PORTE = 1.9, EPM = .8, EPF = .3; // demi-ouverture, épaisseur des murs meublés, des murs de façade
MAISONS.forEach((m, i) => {
  m.i = i; m.pv = m.h === 1 ? 700 : 1500 + m.h * 560; const hw = m.w / 2, hd = m.d / 2; if (!m.u) { m.murs = [[m.x, m.z, hw, hd]]; return; } const o = PORTE * m.w / 10, l = (hw - o) / 2;
  m.murs = [[m.x - hw + EPM / 2, m.z, EPM / 2, hd], [m.x + hw - EPM / 2, m.z, EPM / 2, hd]]; for (const a of [-1, 1]) for (const b of [-1, 1]) m.murs.push([m.x + a * (o + l), m.z + b * (hd - EPF / 2), l, EPF / 2]);
});
// Ce qu'on trouve dedans. x, z : l'objet ; X, Z : où se tenir pour le fouiller
export const BUTINS = []; const DANS = { banque: [['coffre', 1, 0], ['tiroir', -1, -2.5], ['tiroir', -1, 2.5]], quinc: [['caisse', 1, -2.3], ['caisse', -1, 2.3], ['tiroir', 1, 2.5]], pharma: [['bocal', 1, -2], ['bocal', -1, 2], ['tiroir', -1, -2.4]], cabaret: [['trappe', .5, 0], ['tiroir', -1, -2.4], ['tiroir', -1, 2.4]] };
for (const m of MAISONS) if (m.u) for (const [k, a, z] of DANS[m.u]) { const c = m.w / 2, x = k === 'trappe' ? c - 2.2 : a * (c - .5), X = k === 'trappe' ? x : a * (c - 1.7); BUTINS.push({ i: BUTINS.length, m: m.i, k, x: m.x + x * m.s, z: m.z + z * m.s, X: m.x + X * m.s, Z: m.z + z * m.s, s: m.s }); }
export const dedans = (x, z, etat) => { for (const m of MAISONS) if (m.u && etat.maisons[m.i] && Math.abs(x - m.x) < m.w / 2 - .1 && Math.abs(z - m.z) < m.d / 2 - .15) return m.i; return -1; };

// Petits objets qui réagissent : citernes (eau) et becs de gaz (feu)
const objDemi = [
  { x: 27, z: -4.6, t: 'citerne' }, { x: 27, z: 4.6, t: 'gaz' }, { x: 12, z: 15.6, t: 'gaz' }, { x: 13, z: -16, t: 'citerne' },
  { x: 41, z: -15.4, t: 'gaz' }, { x: 41, z: 15.4, t: 'citerne' },
];
export const OBJETS = [];
for (const o of objDemi) { OBJETS.push({ ...o }); OBJETS.push({ ...o, x: -o.x, z: -o.z }); }

export const COEUR = [{ x: -51, z: 0 }, { x: 51, z: 0 }];
export const DEPART = [{ x: -62, z: 0 }, { x: 62, z: 0 }];
export const BASSIN = { x: 0, z: 0, r: 6.5 };
// Soins au sol
export const BONBONS = [{ x: -27, z: -15.2 }, { x: 27, z: 15.2 }, { x: -27, z: 15.2 }, { x: 27, z: -15.2 }];

export function tourelles() {
  const T = [];
  for (const e of [0, 1]) {
    const s = e ? 1 : -1;
    for (const r of [-1, 1]) { T.push({ e, rue: r, rang: 0, x: s * 15, z: r * (RUE + 3.6) }); T.push({ e, rue: r, rang: 1, x: s * 35, z: r * (RUE + 3.6) }); }
    T.push({ e, rue: 0, rang: 2, x: s * 43.5, z: 0 });
  }
  return T;
}

// Trajet des sbires pour une équipe et une rue
export function trajet(e, r) {
  const g = [[-50, 5 * r], [-45, 14 * r], [-38, RUE * r], [38, RUE * r], [45, 14 * r], [50, 3 * r]];
  return e ? g.map(([x, z]) => [-x, z]) : g;
}

// Murs fixes : boîtes [x,z,demi-largeur,demi-profondeur]
export const MURS = [];
const murDemi = [[47, -21, 1.2, 3.2], [47, 21, 1.2, 3.2], [57, -13, 1, 7], [57, 13, 1, 7]];
for (const [x, z, a, b] of murDemi) { MURS.push([x, z, a, b]); MURS.push([-x, -z, a, b]); }

// Repousse un cercle hors d'une boîte ; rend [x,z] ou null
export function horsBoite(x, z, r, bx, bz, hw, hd) {
  const dx = x - bx, dz = z - bz, px = Math.max(-hw, Math.min(hw, dx)), pz = Math.max(-hd, Math.min(hd, dz));
  let ex = dx - px, ez = dz - pz; const d2 = ex * ex + ez * ez;
  if (d2 > r * r) return null;
  if (d2 > 1e-9) { const d = Math.sqrt(d2), k = r / d; return [bx + px + ex * k, bz + pz + ez * k]; }
  const a = hw - Math.abs(dx), b = hd - Math.abs(dz); // centre dans la boîte : sortie la plus courte
  return a < b ? [bx + (dx < 0 ? -1 : 1) * (hw + r), z] : [x, bz + (dz < 0 ? -1 : 1) * (hd + r)];
}
export function dansBoite(x, z, r, bx, bz, hw, hd) {
  const ex = Math.max(0, Math.abs(x - bx) - hw), ez = Math.max(0, Math.abs(z - bz) - hd); return ex * ex + ez * ez < r * r;
}

// Obstacles vivants : `etat.maisons[i]` (vrai = debout), `etat.murs` (murs de glace, piliers : cercles)
export function pousse(x, z, r, etat) {
  for (let k = 0; k < 2; k++) {
    for (const m of MAISONS) if (etat.maisons[m.i] && Math.abs(x - m.x) < m.w / 2 + r && Math.abs(z - m.z) < m.d / 2 + r) for (const b of etat.plein ? [[m.x, m.z, m.w / 2, m.d / 2]] : m.murs) { const p = horsBoite(x, z, r, b[0], b[1], b[2], b[3]); if (p) { x = p[0]; z = p[1]; } }
    for (const m of MURS) { const p = horsBoite(x, z, r, m[0], m[1], m[2], m[3]); if (p) { x = p[0]; z = p[1]; } }
    for (const c of etat.ronds) {
      const dx = x - c.x, dz = z - c.z, R = r + c.r, d2 = dx * dx + dz * dz;
      if (d2 < R * R) { const d = Math.sqrt(d2) || 1e-3; x = c.x + dx / d * R; z = c.z + dz / d * R; }
    }
  }
  return [Math.max(-L + r, Math.min(L - r, x)), Math.max(-H + r, Math.min(H - r, z))];
}
export function bloque(x, z, r, etat) { // un tir touche-t-il un mur ? rend l'indice de maison, -1 si mur fixe, -2 si rien
  for (const m of MAISONS) if (etat.maisons[m.i] && dansBoite(x, z, r, m.x, m.z, m.w / 2, m.d / 2)) for (const b of m.murs) if (dansBoite(x, z, r, b[0], b[1], b[2], b[3])) return m.i;
  for (const m of MURS) if (dansBoite(x, z, r, m[0], m[1], m[2], m[3])) return -1;
  return Math.abs(x) > L || Math.abs(z) > H ? -1 : -2;
}

// Chemins : grille de 1 m, A* borné, recalculée quand une maison tombe
const GW = L * 2, GH = H * 2;
export class Grille {
  constructor() { this.m = new Uint8Array(GW * GH); this.g = new Float32Array(GW * GH); this.v = new Uint32Array(GW * GH); this.p = new Int32Array(GW * GH); this.tour = 0; }
  maj(etat, plein) { // plein : pour les gros, une maison reste un bloc
    const vide = { maisons: etat.maisons, ronds: etat.ronds.filter(r => r.fixe) };
    for (let j = 0; j < GH; j++) for (let i = 0; i < GW; i++) {
      const x = i - L + .5, z = j - H + .5; let b = 0;
      for (const m of MAISONS) if (vide.maisons[m.i] && dansBoite(x, z, .75, m.x, m.z, m.w / 2, m.d / 2) && (plein || m.murs.some(q => dansBoite(x, z, .75, q[0], q[1], q[2], q[3])))) { b = 1; break; }
      if (!b) for (const m of MURS) if (dansBoite(x, z, .75, m[0], m[1], m[2], m[3])) { b = 1; break; }
      if (!b) for (const c of vide.ronds) if ((x - c.x) ** 2 + (z - c.z) ** 2 < (c.r + .7) ** 2) { b = 1; break; }
      this.m[j * GW + i] = b;
    }
  }
  libre(x, z) { const i = Math.floor(x + L), j = Math.floor(z + H); return i >= 0 && j >= 0 && i < GW && j < GH && !this.m[j * GW + i]; }
  voit(x0, z0, x1, z1) { const d = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(d / .7); for (let k = 1; k < n; k++) if (!this.libre(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n)) return false; return true; }
  // rend le prochain point visible à viser vers (x1,z1)
  vers(x0, z0, x1, z1) {
    if (this.voit(x0, z0, x1, z1)) return [x1, z1];
    const c = (x, z) => Math.max(0, Math.min(GH - 1, Math.floor(z + H))) * GW + Math.max(0, Math.min(GW - 1, Math.floor(x + L)));
    let but = c(x1, z1), dep = c(x0, z0); const T = ++this.tour, bx = but % GW, bz = (but / GW) | 0;
    if (this.m[but]) { let best = 1e9, bb = but; for (let dj = -7; dj <= 7; dj++) for (let di = -7; di <= 7; di++) { const i = bx + di, j = bz + dj; if (i < 0 || j < 0 || i >= GW || j >= GH) continue; const q = j * GW + i, d = di * di + dj * dj; if (!this.m[q] && d < best) { best = d; bb = q; } } but = bb; }
    const h = q => { const a = Math.abs(q % GW - but % GW), b = Math.abs(((q / GW) | 0) - ((but / GW) | 0)); return Math.max(a, b) + .41 * Math.min(a, b); };
    const tas = [[h(dep), dep]]; this.g[dep] = 0; this.v[dep] = T; this.p[dep] = -1; let it = 0, fin = -1;
    const pousseT = e => { let i = tas.push(e) - 1; while (i) { const p = (i - 1) >> 1; if (tas[p][0] <= tas[i][0]) break; [tas[p], tas[i]] = [tas[i], tas[p]]; i = p; } };
    const tire = () => { const r = tas[0], d = tas.pop(); if (tas.length) { tas[0] = d; let i = 0; for (; ;) { let a = 2 * i + 1, m = i; if (a < tas.length && tas[a][0] < tas[m][0]) m = a; if (a + 1 < tas.length && tas[a + 1][0] < tas[m][0]) m = a + 1; if (m === i) break;[tas[m], tas[i]] = [tas[i], tas[m]]; i = m; } } return r; };
    while (tas.length && it++ < 5000) {
      const q = tire()[1]; if (q === but) { fin = q; break; }
      const i = q % GW, j = (q / GW) | 0;
      for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) {
        if (!di && !dj) continue; const a = i + di, b = j + dj; if (a < 0 || b < 0 || a >= GW || b >= GH) continue;
        const n = b * GW + a; if (this.m[n] || (di && dj && (this.m[j * GW + a] || this.m[b * GW + i]))) continue;
        const g = this.g[q] + (di && dj ? 1.414 : 1);
        if (this.v[n] !== T || g < this.g[n] - 1e-4) { this.v[n] = T; this.g[n] = g; this.p[n] = q; pousseT([g + h(n), n]); }
      }
    }
    if (fin < 0) return [x1, z1];
    const ch = []; for (let q = fin; q >= 0; q = this.p[q]) ch.push(q);
    let vx = x1, vz = z1; for (const q of ch) { vx = q % GW - L + .5; vz = ((q / GW) | 0) - H + .5; if (this.voit(x0, z0, vx, vz)) break; }
    return [vx, vz];
  }
}
