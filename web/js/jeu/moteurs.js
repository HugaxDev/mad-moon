// Deux moteurs, même interface : la partie calculée ici (seul) ou reçue du serveur (à plusieurs).
import { Partie, DT } from '../r3/partie.js'; import { Photographe, bilan, intime } from '../r3/photo.js';
const capV = c => Math.PI / 2 - c; // l'écran compte les angles depuis +z, les règles depuis +x
export class Local {
  constructor({ equipes, graine, moi = 0 }) { this.S = new Partie({ equipes, graine }); this.h = this.S.heros[moi]; this.P = new Photographe(this.h.eq); this.acc = 0; this.n = 0; this.local = true; this.ping = 0; this.vitesse = 1; }
  depart() { return { p: this.P.complet(this.S), moi: this.h.id }; }
  pas(dt, V) { if (this.pause && this.n > 6) return this.S.t - DT + this.acc; this.acc += Math.min(.1, dt) * this.vitesse; while (this.acc >= DT) { this.acc -= DT; this.n++; this.S.avance(); const E = this.S.evs.splice(0), p = this.P.photo(this.S); p.m = intime(this.S, this.h); V.recoit(p, [...this.P.filtre(this.S, E), ...this.P.prives(E, this.h.id)]); this.surIntime?.(p.m); if (this.S.fini && !this.bil) { this.bil = bilan(this.S); this.fin?.(this.bil); } } return this.S.t - DT + this.acc; }
  get recent() { return this.S.t + this.acc; }
  cmd(c) { Object.assign(this.h.cmd, { ...c, cap: c.cap === null ? null : capV(c.cap) }); }
  lance(s, x, z, y) { this.S.lance(this.h, s, x, z, y); }
  agit() { this.S.agit(this.h); }
  monte(k) { this.S.monteSort(this.h, k); }
  choisit(i) { this.S.choisit(this.h, i); }
  achete(k) { return this.S.achete(this.h, k); }
  vend(i) { this.S.vends(this.h, i); }
  annule() { this.S.annule(this.h); }
  eveille(i) { this.S.eveille(this.h, i); }
  consomme(k) { this.S.consomme(this.h, k); }
  rappel() { this.S.rappel(this.h); }
  quitte() { }
}
export class EnLigne { // même chose par le réseau ; `salon` tient la connexion
  constructor(salon, d) { this.so = salon; this.d = d; this.file = []; this.off = null; this.local = false; this.vitesse = 1; this.dern = 0; this.env = 0; this.etal = .11; salon.surPhoto = (p, ev) => this.arrive(p, ev); }
  depart() { return { p: this.d.p, moi: this.d.moi }; }
  arrive(p, ev) { const t = performance.now() / 1000, o = p.t - t; if (this.off === null) this.off = o; else { const e = o - this.off; this.off += e > 0 ? e * .25 : e * .012; this.gigue = (this.gigue || .02) * .96 + Math.abs(Math.min(0, e)) * .04 * 4; this.etal += (Math.max(.09, Math.min(.3, .075 + this.gigue * 1.6)) - this.etal) * .03; } this.dern = p.t; this.file.push([p, ev]); if (p.m) this.surIntime?.(p.m); }
  pas(dt, V) { for (const [p, ev] of this.file) V.recoit(p, ev); this.file.length = 0; if (this.off === null) return this.d.p.t; const v = performance.now() / 1000 + this.off - this.etal; this.tr = Math.max(this.tr ?? v, Math.min(v, this.dern + .25)); return this.tr; }
  get recent() { return Math.min(this.dern + .1, performance.now() / 1000 + (this.off || 0)); }
  get ping() { return this.so.ping || 0; }
  cmd(c) { this.c = c; const t = performance.now(), k = `${c.mx.toFixed(2)},${c.mz.toFixed(2)},${c.att},${c.cible || 0}`; if (t - this.env < (k !== this.ck ? 45 : 110)) return; this.env = t; this.ck = k; this.so.envoie(['c', +c.mx.toFixed(2), +c.mz.toFixed(2), c.att, c.cap === null ? null : +capV(c.cap).toFixed(2), c.cible || 0, c.pos ? [+c.pos[0].toFixed(2), +c.pos[1].toFixed(2)] : null]); }
  lance(s, x, z, y) { this.so.envoie(['l', s, +x.toFixed(2), +z.toFixed(2), +y.toFixed(2)]); }
  agit() { this.so.envoie(['x']); } monte(k) { this.so.envoie(['m', k]); } choisit(i) { this.so.envoie(['o', i]); } achete(k) { this.so.envoie(['b', k]); return true; } vend(i) { this.so.envoie(['v', i]); } annule() { this.so.envoie(['z']); } eveille(i) { this.so.envoie(['e', i]); } consomme(k) { this.so.envoie(['k', k]); } rappel() { this.so.envoie(['r']); } quitte() { this.so.quitte(); }
}
