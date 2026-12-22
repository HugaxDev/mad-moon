// La carrière d'un joueur : expérience, niveaux, titres, maîtrise de chaque mage, costumes. Même calcul dans la page et sur le serveur.
export const TITRES = [[1, 'Noctambule'], [3, 'Veilleur'], [5, 'Allumeur'], [8, 'Coureur de toits'], [12, 'Horloger'], [16, 'Maître du quartier'], [20, 'Avaleur de nuit'], [30, 'Légende de la Lune']];
export const COSTUMES = [[0, 'Tenue d’origine'], [2, 'Tenue de nuit'], [4, 'Tenue de braise'], [7, 'Tenue de Lune']]; // rang de maîtrise → costume
export const besoin = n => 220 + 65 * (n - 1); // pour passer du niveau n au suivant
export const besoinM = r => 260 + 140 * r; // pour passer du rang r au suivant (0 à 10)
export const niveauDe = xp => { let n = 1; while (xp >= besoin(n) && n < 99) { xp -= besoin(n); n++; } return { n, xp, but: besoin(n) }; };
export const rangDe = xp => { let r = 0; while (r < 10 && xp >= besoinM(r)) { xp -= besoinM(r); r++; } return { r, xp: r >= 10 ? 1 : xp, but: r >= 10 ? 1 : besoinM(r) }; };
export const titreDe = n => TITRES.filter(t => t[0] <= n).at(-1)[1];
export const costumesDe = xp => { const { r } = rangDe(xp || 0); return COSTUMES.map((c, i) => i).filter(i => COSTUMES[i][0] <= r); };
const N = (x, m) => { x = +x; return Number.isFinite(x) ? Math.max(0, Math.min(m, x)) : 0; };
// ce que rapporte une partie. p : { g gagné, d durée s, k, m chutes, a aides, t objectifs, c combos, solo niveau des robots ou null, jour première victoire du jour }
export function gain(p) {
  const d = N(p.d, 2700); if (d < 240) return { xp: 0, l: [] }; const l = [[p.g ? 'Victoire' : 'Défaite', p.g ? 120 : 70], ['Durée', Math.round(Math.min(80, d / 60 * 4.5))], ['Éliminations et aides', Math.round(Math.min(80, N(p.k, 40) * 5 + N(p.a, 60) * 3))], ['Objectifs et combos', Math.round(Math.min(60, N(p.c, 60) * 2 + N(p.t, 12) * 7))]]; let xp = l.reduce((a, b) => a + b[1], 0);
  if (p.solo !== null && p.solo !== undefined) { const k = [.4, .6, .8][N(p.solo, 2) | 0]; const q = Math.round(xp * k); l.push(['Contre des robots', q - xp]); xp = q; } if (p.g && p.jour) { l.push(['Première victoire du jour', 100]); xp += 100; } return { xp, l: l.filter(q => q[1]) };
}
export const neuve = () => ({ xp: 0, parties: 0, victoires: 0, k: 0, m: 0, a: 0, mages: {}, cos: {}, jour: '', histo: [] });
// ajoute une partie à une carrière et rend ce qui a changé
export function joue(C, p, quand = Date.now()) {
  const jour = new Date(quand).toISOString().slice(0, 10), G = gain({ ...p, jour: C.jour !== jour }), n0 = niveauDe(C.xp).n, M = C.mages[p.mage] ||= { xp: 0, p: 0, v: 0 }, r0 = rangDe(M.xp).r; if (!G.xp) return { ...G, n0, n1: n0, r0, r1: r0 };
  C.xp += G.xp; C.parties++; C.k += N(p.k, 60); C.m += N(p.m, 60); C.a += N(p.a, 80); if (p.g) { C.victoires++; C.jour = jour; } M.xp += G.xp; M.p++; if (p.g) M.v++; C.histo.unshift([Math.floor(quand / 1000), p.mage, p.g ? 1 : 0, N(p.k, 60), N(p.m, 60), N(p.a, 80), Math.round(N(p.d, 2700)), p.solo ?? -1, G.xp]); C.histo.length = Math.min(C.histo.length, 20); return { ...G, n0, n1: niveauDe(C.xp).n, r0, r1: rangDe(M.xp).r };
}
export const resume = (b, i, solo) => { const h = b.h.find(q => q.i === i); return h && { mage: h.mage, g: h.eq === b.eq, d: b.t, k: h.st.k, m: h.st.m, a: h.st.a, t: h.st.obj, c: h.st.combos, solo }; };
