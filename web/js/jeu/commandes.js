// Doigts, souris, trackpad, clavier : tout devient { déplacement, regard, attaque, sorts }.
const hyp = Math.hypot;
export const TACTILE = matchMedia('(pointer: coarse)').matches || 'ontouchstart' in window && navigator.maxTouchPoints > 0;
const TOUCHES = { KeyQ: 'A', KeyE: 'B', KeyR: 'C', KeyF: 'D', KeyC: 'U', Space: 'E' };
export class Commandes {
  constructor(zone, J) { // J : { bouton(nom, phase, dx, dy), regard(dx, dy), pt(e) }
    this.z = zone; this.J = J; this.mx = this.my = 0; this.att = 0; this.doigts = new Map(); this.touches = {}; this.actif = false; this.der = 0; this.verrou = false; const o = { passive: false };
    this.L = [[zone, 'pointerdown', e => this.bas(e), o], [window, 'pointermove', e => this.bouge(e), o], [window, 'pointerup', e => this.haut(e), o], [window, 'pointercancel', e => this.haut(e, 1), o], [zone, 'contextmenu', e => e.preventDefault()], [window, 'keydown', e => this.touche(e, 1)], [window, 'keyup', e => this.touche(e, 0)], [window, 'blur', () => this.lache()], [document, 'pointerlockchange', () => { this.verrou = document.pointerLockElement === zone; this.J.verrou?.(this.verrou); if (!this.verrou) this.lache(); }], [zone, 'wheel', e => { e.preventDefault(); this.J.molette?.(e.deltaY); }, o]]; for (const [t, n, f, p] of this.L) t.addEventListener(n, f, p);
  }
  detruit() { for (const [t, n, f, p] of this.L) t.removeEventListener(n, f, p); if (document.pointerLockElement) document.exitPointerLock(); }
  lache() { this.touches = {}; this.clavier(); this.att = 0; this.mx = this.my = 0; this.doigts.clear(); this.J.manche?.(null); }
  capture() { if (!TACTILE && document.pointerLockElement !== this.z) { const p = this.z.requestPointerLock?.({ unadjustedMovement: false }); p?.catch?.(() => { this.J.verrou?.(true); }); if (!this.z.requestPointerLock) this.J.verrou?.(true); } }
  bas(e) {
    if (!this.actif) return; if (e.pointerType === 'mouse') { if (!this.verrou && this.J.souris) { this.capture(); this.J.souris(e); } if (e.button === 0) this.att = 1; else if (e.button === 2) { this.J.bouton('A', 'bas', 0, 0); this.drt = 1; } return; }
    e.preventDefault(); const [x, y, W] = this.J.pt(e), b = this.J.touche(x, y), d = { x0: x, y0: y, x, y, t: performance.now() }; this.doigts.set(e.pointerId, d); if (b) { d.b = b; if (b === 'att') this.att = 1; else this.J.bouton(b, 'bas', 0, 0); } else if (x < W * .45 && ![...this.doigts.values()].some(q => q !== d && q.man)) { d.man = 1; this.J.manche([x, y], 0, 0); } else d.cam = 1;
  }
  bouge(e) {
    if (!this.actif) return; if (e.pointerType === 'mouse') { if (this.verrou) this.J.regard(e.movementX, e.movementY, 1); else this.J.survol?.(e); return; } const d = this.doigts.get(e.pointerId); if (!d) return; e.preventDefault(); const [x, y] = this.J.pt(e), px = d.x, py = d.y; d.x = x; d.y = y;
    if (d.man) { let dx = x - d.x0, dy = y - d.y0; const l = hyp(dx, dy), R = 52; if (l > R * 1.35) { d.x0 += dx * (1 - R * 1.35 / l); d.y0 += dy * (1 - R * 1.35 / l); dx = x - d.x0; dy = y - d.y0; } const q = hyp(dx, dy), k = q < 7 ? 0 : Math.min(1, (q - 3) / (R - 10)); this.mx = q ? dx / q * k : 0; this.my = q ? dy / q * k : 0; this.J.manche([d.x0, d.y0], dx, dy); }
    else if (d.cam) this.J.regard((x - px) * 1.5, (y - py) * 1.5, 0); else if (d.b && d.b !== 'att') this.J.bouton(d.b, 'vise', x - d.x0, y - d.y0); else if (d.b === 'att') this.J.regard((x - px) * 1.1, (y - py) * .8, 0);
  }
  haut(e, annule) { if (e.pointerType === 'mouse') { if (e.button === 0) this.att = 0; if (e.button === 2 && this.drt) { this.drt = 0; this.J.bouton('A', 'haut', 0, 0); } return; } const d = this.doigts.get(e.pointerId); if (!d) return; this.doigts.delete(e.pointerId); if (d.man) { this.mx = this.my = 0; this.J.manche(null); } else if (d.b === 'att') this.att = 0; else if (d.b) this.J.bouton(d.b, annule ? 'annule' : 'haut', d.x - d.x0, d.y - d.y0); }
  clavier() { const t = this.touches, x = (t.KeyD || t.ArrowRight ? 1 : 0) - (t.KeyA || t.ArrowLeft ? 1 : 0), y = (t.KeyS || t.ArrowDown ? 1 : 0) - (t.KeyW || t.ArrowUp ? 1 : 0), l = hyp(x, y) || 1; this.mx = x / l; this.my = y / l; }
  touche(e, bas) { if (!this.actif || e.metaKey || e.ctrlKey || /INPUT|TEXTAREA/.test(e.target.tagName)) return; const s = TOUCHES[e.code]; if (e.code === 'Escape') return; if (s || /^(Key[WASD]|Arrow|Digit[1-4])/.test(e.code)) e.preventDefault(); if (bas && e.repeat) return; this.der = performance.now(); if (/^Digit[123]$/.test(e.code)) { if (bas) this.J.choix?.(+e.code[5] - 1); return; } if (s) { this.J.bouton(s, bas ? 'bas' : 'haut', 0, 0); return; } if (e.code === 'Tab' || e.code === 'KeyM') { if (bas) this.J.menu?.(); return; } this.touches[e.code] = bas; this.clavier(); }
}
export async function lettres() { // la vraie lettre gravée sur le clavier de la personne
  const o = { A: 'A', B: 'E', C: 'R', D: 'F', U: 'C', E: 'Espace' }; try { const m = await navigator.keyboard?.getLayoutMap?.(); if (m) for (const k in TOUCHES) if (TOUCHES[k] !== 'E') o[TOUCHES[k]] = (m.get(k) || '').toUpperCase() || o[TOUCHES[k]]; else if (!/^fr/i.test(navigator.language)) o.A = 'Q'; } catch { } return o;
}
