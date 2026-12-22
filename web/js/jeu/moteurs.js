// Deux moteurs, même interface : la partie calculée ici (solo) ou reçue du serveur (à plusieurs).
import { Partie, DT } from '../regles/partie.js'; import { Photographe, bilan } from '../regles/photo.js';
export class Local {
  constructor({ equipes, graine, moi = 0 }) { this.S = new Partie({ equipes, graine }); this.P = new Photographe(); this.h = this.S.heros[moi]; this.acc = 0; this.local = true; this.ping = 0; this.vitesse = 1; }
  depart() { return { p: this.P.complet(this.S), moi: this.h.id }; }
  pas(dt, V) { if (this.pause) return this.S.t - DT; this.acc += Math.min(.1, dt) * this.vitesse; while (this.acc >= DT) { this.acc -= DT; this.S.avance(); const e = this.S.evs.splice(0); V.recoit(this.P.photo(this.S), e); if (this.S.fini && !this.bil) { this.bil = bilan(this.S); this.fin?.(this.bil); } } return this.S.t - DT + this.acc; }
  get recent() { return this.S.t - DT + this.acc + DT; }
  cmd(c) { Object.assign(this.h.cmd, c); }
  lance(s, x, z) { this.S.lance(this.h, s, x, z); }
  choisit(k) { this.S.choisit(this.h, k); }
  achete(k) { this.S.achete(this.h, k); }
  partition(n) { this.S.partition(this.h, n); }
  vend(k) { this.S.vend(this.h, k); }
  rentre() { this.S.rentre(this.h); }
  quitte() { }
}
export class EnLigne { // même chose par le réseau ; `salon` tient la connexion
  constructor(salon, d) { this.so = salon; this.d = d; this.file = []; this.off = null; this.local = false; this.vitesse = 1; this.dern = 0; this.env = 0; this.etal = .11; salon.surPhoto = (p, ev) => this.arrive(p, ev); }
  depart() { return { p: this.d.p, moi: this.d.moi }; }
  arrive(p, ev) { const t = performance.now() / 1000, o = p.t - t; if (this.off === null) this.off = o; else { const e = o - this.off; this.off += e > 0 ? e * .25 : e * .012; this.gigue = (this.gigue || .02) * .96 + Math.abs(Math.min(0, e)) * .04 * 4; this.etal += (Math.max(.09, Math.min(.3, .075 + this.gigue * 1.6)) - this.etal) * .03; } this.dern = p.t; this.file.push([p, ev]); }
  pas(dt, V) { for (const [p, ev] of this.file) V.recoit(p, ev); this.file.length = 0; if (this.off === null) return this.d.p.t; const v = performance.now() / 1000 + this.off - this.etal; this.tr = Math.max(this.tr ?? v, Math.min(v, this.dern + .25)); return this.tr; }
  get recent() { return Math.min(this.dern + .1, performance.now() / 1000 + (this.off || 0)); }
  get ping() { return this.so.ping || 0; }
  cmd(c) { this.c = c; const t = performance.now(), k = `${c.mx.toFixed(2)},${c.mz.toFixed(2)},${c.att},${c.cible || 0}`; if (t - this.env < (k !== this.ck ? 45 : 110)) return; this.env = t; this.ck = k; this.so.envoie(['c', +c.mx.toFixed(2), +c.mz.toFixed(2), c.att, c.cap === null ? null : +c.cap.toFixed(2), c.cible || 0, c.pos ? [+c.pos[0].toFixed(2), +c.pos[1].toFixed(2)] : null]); }
  lance(s, x, z) { this.so.envoie(['l', s, +x.toFixed(2), +z.toFixed(2)]); }
  choisit(k) { this.so.envoie(['o', k]); }
  achete(k) { this.so.envoie(['b', k]); }
  partition(n) { this.so.envoie(['n', n]); }
  vend(k) { this.so.envoie(['v', k]); }
  rentre() { this.so.envoie(['r']); }
  quitte() { this.so.quitte(); }
}
