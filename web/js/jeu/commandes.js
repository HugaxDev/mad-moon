// Doigts, souris, trackpad, clavier : tout devient { déplacement, regard, attaque, sorts }. Chaque touche se règle.
const hyp = Math.hypot;
export const TACTILE = matchMedia('(pointer: coarse)').matches || 'ontouchstart' in window && navigator.maxTouchPoints > 0;
// action → [nom, touches par défaut] : codes physiques, donc ZQSD sur un clavier français et WASD sur un anglais
export const ACTIONS = { haut: ['Avancer', 'KeyW', 'ArrowUp'], bas: ['Reculer', 'KeyS', 'ArrowDown'], gauche: ['Aller à gauche', 'KeyA', 'ArrowLeft'], droite: ['Aller à droite', 'KeyD', 'ArrowRight'], att: ['Attaquer', 'Mouse0', ''], A: ['Premier sort', 'KeyQ', 'Mouse2'], B: ['Deuxième sort', 'KeyE', ''], U: ['Sort ultime', 'KeyR', ''], V: ['Sort copié', 'KeyC', ''], E: ['Esquiver', 'Space', ''], X: ['Agir : ouvrir, monter, prendre', 'KeyF', ''], O: ['Objet actif', 'KeyX', ''], potion: ['Boire une potion', 'Digit1', ''], balise: ['Poser une lanterne', 'Digit2', ''], loge: ['Ouvrir la boutique', 'KeyB', ''], trappe: ['Rentrer à la base', 'KeyT', ''], score: ['Voir les scores', 'Tab', ''], carte: ['Grande carte', 'Semicolon', 'KeyM'], plus: ['Améliorer un sort', 'ShiftLeft', ''], menu: ['Menu', 'KeyP', ''] };
export const defaut = () => Object.fromEntries(Object.entries(ACTIONS).map(([k, v]) => [k, [v[1], v[2]]]));
let carte = null; const FIXES = { Space: 'Espace', Tab: 'Tab', ArrowUp: '↑', ArrowDown: '↓', ArrowLeft: '←', ArrowRight: '→', ShiftLeft: 'Maj', ShiftRight: 'Maj D', ControlLeft: 'Ctrl', ControlRight: 'Ctrl D', AltLeft: 'Alt', AltRight: 'Alt D', MetaLeft: 'Cmd', Enter: 'Entrée', Backspace: 'Retour', CapsLock: 'Verr.', Mouse0: 'Clic', Mouse1: 'Molette', Mouse2: 'Clic droit', Mouse3: 'Souris 4', Mouse4: 'Souris 5' }, AZ = { KeyQ: 'A', KeyA: 'Q', KeyW: 'Z', KeyZ: 'W', Semicolon: 'M', KeyM: ',' };
export const nomTouche = c => { if (!c) return '—'; if (FIXES[c]) return FIXES[c]; const m = carte?.get(c); if (m) return m.toUpperCase(); if (/^fr/i.test(navigator.language) && AZ[c]) return AZ[c]; return c.replace(/^Key|^Digit/, '').replace(/^Numpad/, 'Pavé '); };
export const lisCarte = (async () => { try { carte = await navigator.keyboard?.getLayoutMap?.() || null; } catch { } })();
export async function lettres(T) { await lisCarte; const o = {}; for (const k in ACTIONS) o[k] = nomTouche((T || defaut())[k]?.[0] || (T || defaut())[k]?.[1]); return o; }
const SORTS = new Set(['A', 'B', 'U', 'V', 'E']), GESTES = new Set(['X', 'O', 'potion', 'balise', 'loge', 'trappe', 'menu', 'carte']);
export class Commandes {
  constructor(zone, J, reg = {}) { // J : { bouton(nom, phase, dx, dy), regard(dx, dy), pt(e) }
    this.z = zone; this.J = J; this.reg = reg; this.mx = this.my = 0; this.att = 0; this.doigts = new Map(); this.tenu = {}; this.actif = false; this.der = 0; this.verrou = false; this.relie(); const o = { passive: false };
    this.L = [[zone, 'pointerdown', e => this.bas(e), o], [window, 'pointermove', e => this.bouge(e), o], [window, 'pointerup', e => this.haut(e), o], [window, 'pointercancel', e => this.haut(e, 1), o], [zone, 'mousedown', e => this.clic(e, 1), o], [window, 'mouseup', e => this.clic(e, 0), o], [zone, 'contextmenu', e => e.preventDefault()], [window, 'keydown', e => this.touche(e, 1)], [window, 'keyup', e => this.touche(e, 0)], [window, 'blur', () => this.lache()], [document, 'pointerlockchange', () => { this.verrou = document.pointerLockElement === zone; this.J.verrou?.(this.verrou); if (!this.verrou) this.lache(); }], [zone, 'wheel', e => { e.preventDefault(); this.J.molette?.(e.deltaY); }, o]]; for (const [t, n, f, p] of this.L) t.addEventListener(n, f, p);
  }
  relie() { const T = { ...defaut(), ...(this.reg.touches || {}) }; this.par = {}; for (const k in T) if (ACTIONS[k]) for (const c of T[k]) if (c) this.par[c] = k; }
  detruit() { for (const [t, n, f, p] of this.L) t.removeEventListener(n, f, p); if (document.pointerLockElement) document.exitPointerLock(); }
  lache() { for (const k in this.tenu) if (this.tenu[k] && SORTS.has(k)) this.J.bouton(k, 'annule', 0, 0); if (this.tenu.score) this.J.score?.(0); this.tenu = {}; this.clavier(); this.att = 0; this.mx = this.my = 0; this.doigts.clear(); this.J.manche?.(null); }
  capture() { if (!TACTILE && document.pointerLockElement !== this.z) { const p = this.z.requestPointerLock?.({ unadjustedMovement: false }); p?.catch?.(() => { this.J.verrou?.(true); }); if (!this.z.requestPointerLock) this.J.verrou?.(true); } }
  action(k, bas) {
    if (k === 'att') { this.att = bas; return; } if (k === 'plus') { this.tenu.plus = bas; this.J.plus?.(bas); return; } if (SORTS.has(k) && this.tenu.plus) { if (bas) this.J.monte?.(k === 'E' ? 'P' : k); return; } if (SORTS.has(k)) { if (bas === !!this.tenu[k]) return; this.tenu[k] = !!bas; this.J.bouton(k, bas ? 'bas' : 'haut', 0, 0); if (bas && this.reg.direct) { this.J.bouton(k, 'haut', 0, 0); this.tenu[k] = false; } return; } if (k === 'score') { this.tenu.score = bas; this.J.score?.(bas); return; } if (GESTES.has(k)) { if (bas) this.J[k]?.(); return; }
    this.tenu[k] = bas; this.clavier();
  }
  clic(e, bas) { if (!this.actif || TACTILE && e.sourceCapabilities?.firesTouchEvents) return; const k = this.par['Mouse' + e.button]; if (bas && !this.verrou) { this.capture(); if (e.button) return; } if (e.button) e.preventDefault(); if (!bas && e.button === 0) this.att = 0; if (k) this.action(k, bas); }
  bas(e) {
    if (!this.actif || e.pointerType === 'mouse') return;
    e.preventDefault(); const [x, y, W] = this.J.pt(e), b = this.J.touche(x, y), d = { x0: x, y0: y, x, y, t: performance.now() }, g = this.reg.gaucher ? W - x : x; this.doigts.set(e.pointerId, d); if (b) { d.b = b; if (b === 'att') this.att = 1; else if (GESTES.has(b)) { this.J[b]?.(); d.b = 'rien'; } else { this.J.bouton(b, 'bas', 0, 0); if (this.reg.direct) { this.J.bouton(b, 'haut', 0, 0); d.b = 'rien'; } } } else if (g < W * .45 && ![...this.doigts.values()].some(q => q !== d && q.man)) { d.man = 1; this.J.manche([x, y], 0, 0); } else d.cam = 1;
  }
  bouge(e) {
    if (!this.actif) return; if (e.pointerType === 'mouse') { if (this.verrou) this.J.regard(e.movementX, e.movementY, 1); else this.J.survol?.(e); return; } const d = this.doigts.get(e.pointerId); if (!d) return; e.preventDefault(); const [x, y] = this.J.pt(e), px = d.x, py = d.y; d.x = x; d.y = y;
    if (d.man) { let dx = x - d.x0, dy = y - d.y0; const l = hyp(dx, dy), R = 52; if (l > R * 1.35) { d.x0 += dx * (1 - R * 1.35 / l); d.y0 += dy * (1 - R * 1.35 / l); dx = x - d.x0; dy = y - d.y0; } const q = hyp(dx, dy), k = q < 7 ? 0 : Math.min(1, (q - 3) / (R - 10)); this.mx = q ? dx / q * k : 0; this.my = q ? dy / q * k : 0; this.J.manche([d.x0, d.y0], dx, dy); }
    else if (d.cam) this.J.regard((x - px) * 1.5, (y - py) * 1.5, 0); else if (d.b === 'att') this.J.regard((x - px) * 1.1, (y - py) * .8, 0); else if (d.b && d.b !== 'rien') this.J.bouton(d.b, 'vise', x - d.x0, y - d.y0);
  }
  haut(e, annule) { if (e.pointerType === 'mouse') return; const d = this.doigts.get(e.pointerId); if (!d) return; this.doigts.delete(e.pointerId); if (d.man) { this.mx = this.my = 0; this.J.manche(null); } else if (d.b === 'att') this.att = 0; else if (d.b && d.b !== 'rien') this.J.bouton(d.b, annule ? 'annule' : 'haut', d.x - d.x0, d.y - d.y0); }
  clavier() { const t = this.tenu, x = (t.droite ? 1 : 0) - (t.gauche ? 1 : 0), y = (t.bas ? 1 : 0) - (t.haut ? 1 : 0), l = hyp(x, y) || 1; this.mx = x / l; this.my = y / l; }
  touche(e, bas) {
    if (!this.actif || /INPUT|TEXTAREA/.test(e.target.tagName) || e.code === 'Escape') { if (e.code === 'Escape' && bas) this.J.echap?.(); return; } if (e.metaKey && !this.par[e.code]?.startsWith?.('Meta')) return; const k = this.par[e.code]; if (k || /^Digit[1-4]$/.test(e.code)) e.preventDefault(); if (bas && e.repeat) return; this.der = performance.now(); if (/^Digit[123]$/.test(e.code) && this.J.choix?.(+e.code[5] - 1, bas)) return; if (k) this.action(k, bas ? 1 : 0);
  }
}
