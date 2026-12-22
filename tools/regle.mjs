// Règle l'équilibre tout seul : joue des lots, corrige BAL vers 50 % de victoires, réécrit mages.js
import { fork } from 'node:child_process'; import fs from 'node:fs';
const F = new URL('../web/js/regles/mages.js', import.meta.url).pathname, tours = +process.argv[2] || 5, n = +process.argv[3] || 96, niv = +(process.argv[4] ?? 2); let hist = {};
for (let i = 0; i < tours; i++) {
  const R = (await Promise.all([1, 2].map(k => new Promise(ok => fork(new URL('./equilibre.mjs', import.meta.url).pathname, [Math.ceil(n / 4), niv, Date.now() % 1e6 + k * 777]).on('message', ok))))).flat();
  const s = fs.readFileSync(F, 'utf8'), m = s.match(/export const BAL = (\{.*?\});/), B = eval('(' + m[1] + ')'), W = {}; for (const r of R) for (const h of r.H) { const w = W[h.m] ||= [0, 0]; w[1]++; if (r.eq === h.e) w[0]++; }
  const pas = .16 / (1 + i * .35); for (const k in B) { const w = W[k] ? W[k][0] / W[k][1] : .5; B[k] = +Math.max(.75, Math.min(1.35, B[k] * (1 - pas * (w - .5) * 2 * .5))).toFixed(3); hist[k] = w; }
  const c = Object.values(B).reduce((a, b) => a + b, 0) / Object.keys(B).length; for (const k in B) B[k] = +(B[k] / c).toFixed(3);
  fs.writeFileSync(F, s.replace(m[0], 'export const BAL = ' + JSON.stringify(B).replace(/"/g, '').replace(/:/g, ': ').replace(/,/g, ', ').replace('{', '{ ').replace('}', ' }') + ';'));
  const T = R.map(r => r.t / 60).sort((a, b) => a - b); console.log(`tour ${i + 1} : ${R.length} parties, médiane ${T[T.length >> 1].toFixed(1)} min (${T[Math.floor(T.length * .1)].toFixed(1)}-${T[Math.floor(T.length * .9)].toFixed(1)}) | ` + Object.entries(hist).sort((a, b) => b[1] - a[1]).map(([k, v]) => k + ' ' + Math.round(v * 100)).join(' ') + ' | ' + JSON.stringify(B));
}
