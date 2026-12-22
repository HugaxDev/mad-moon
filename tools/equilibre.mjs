// Parties entre bots, en parallèle : node tools/equilibre.mjs <parties> <niveau des bots> <graine>
import { fork } from 'node:child_process';
import { Partie } from '../web/js/regles/partie.js';
import { ORDRE } from '../web/js/regles/mages.js';
const n = +process.argv[2] || 20, niv = +(process.argv[3] ?? 2), g0 = +process.argv[4] || 1;
if (process.send) {
  let g = g0; const al = () => { g = (g * 1103515245 + 12345) & 0x7fffffff; return g / 0x7fffffff; }; const R = [];
  for (let i = 0; i < n; i++) { const p = [...ORDRE]; for (let k = p.length - 1; k > 0; k--) { const j = Math.floor(al() * (k + 1));[p[k], p[j]] = [p[j], p[k]]; } const A = p.slice(0, 3), B = p.slice(3, 6);
    for (const eq of [[A, B], [B, A]]) { const S = new Partie({ graine: i * 7919 + g, equipes: eq.map(q => q.map(m => ({ mage: m, bot: niv }))) }), cb = {}; let rui = 0, boss = 0, mors = 0, t1 = 0; const niv5 = {}; while (!S.fini && S.t < 1500) { S.avance(); for (const e of S.evs) { if (e.e === 'combo') cb[e.n] = (cb[e.n] || 0) + 1; if (e.e === 'ruine') rui++; if (e.e === 'boss' && e.k === 'mort') boss++; if (e.e === 'morsure') mors++; if (e.e === 'tour' && !t1) t1 = S.t; if (e.e === 'niv' && !niv5[e.n]) niv5[e.n] = S.t; } S.evs.length = 0; }
      R.push({ t: S.t, eq: S.fini?.eq ?? -1, cb, rui, boss, mors, t1, niv5, tours: S.tours.filter(t => t.mort).length, sc: S.score, H: S.heros.map(h => ({ m: h.mage, e: h.eq, n: h.niv, ...h.st })) }); } }
  process.send(R, () => process.exit());
} else {
  const R = (await Promise.all([1, 2].map(k => new Promise(ok => fork(process.argv[1], [Math.ceil(n / 4), niv, g0 * 1000 + k * 77]).on('message', ok))))).flat();
  const W = {}; ORDRE.forEach(m => W[m] = { n: 0, v: 0, k: 0, d: 0, a: 0, deg: 0, soin: 0, ctrl: 0 }); const T = R.map(r => r.t / 60).sort((a, b) => a - b), moy = f => R.reduce((a, r) => a + f(r), 0) / R.length, q = p => T[Math.floor(T.length * p)].toFixed(1);
  for (const r of R) for (const h of r.H) { const w = W[h.m]; w.n++; if (r.eq === h.e) w.v++; for (const k of ['k', 'd', 'a', 'deg', 'soin', 'ctrl']) w[k] += h[k]; }
  console.log(`${R.length} parties | durée 5/25/50/75/95 % : ${q(.05)} ${q(.25)} ${q(.5)} ${q(.75)} ${q(.95)} min | côtés ${R.filter(r => r.eq === 0).length}-${R.filter(r => r.eq === 1).length} | 1re tour ${(moy(r => r.t1) / 60).toFixed(1)} min | tours ${moy(r => r.tours).toFixed(1)} | élim ${moy(r => r.sc[0] + r.sc[1]).toFixed(0)} | ruines ${moy(r => r.rui).toFixed(1)} | boss ${moy(r => r.boss).toFixed(1)} | morsures ${moy(r => r.mors).toFixed(1)}`);
  console.log('niveaux à (min)', [2, 3, 4, 5, 7, 9, 12].map(k => k + ':' + (R.filter(r => r.niv5[k]).reduce((a, r) => a + r.niv5[k], 0) / Math.max(1, R.filter(r => r.niv5[k]).length) / 60).toFixed(1)).join(' '));
  const cb = {}; R.forEach(r => Object.entries(r.cb).forEach(([k, v]) => cb[k] = (cb[k] || 0) + v)); console.log('combos', Object.entries(cb).sort((a, b) => b[1] - a[1]).map(([k, v]) => k + ' ' + (v / R.length).toFixed(1)).join(', '));
  for (const m of [...ORDRE].sort((a, b) => W[b].v / W[b].n - W[a].v / W[a].n)) { const w = W[m]; console.log(m.padEnd(9), (w.v / w.n * 100).toFixed(0).padStart(3) + '%', 'n' + w.n, 'K/D/A', (w.k / w.n).toFixed(1), (w.d / w.n).toFixed(1), (w.a / w.n).toFixed(1), 'dég', (w.deg / w.n / 1000).toFixed(1) + 'k', 'soin', (w.soin / w.n / 1000).toFixed(1) + 'k', 'ctrl', (w.ctrl / w.n).toFixed(0) + 's'); }
}
