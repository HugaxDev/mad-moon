// Le compte du joueur, ou sa carrière d'invité gardée sur l'appareil. Le mot de passe est étiré ici et ne part jamais tel quel.
import { neuve, joue, niveauDe, titreDe, costumesDe, resume } from '../regles/carriere.js';
const hote = () => window.MM_SERVEUR || location.origin, lis = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } }, met = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch { } }, hexa = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
async function etire(pseudo, mdp) { const T = new TextEncoder(), k = await crypto.subtle.importKey('raw', T.encode(mdp.normalize('NFKC')), 'PBKDF2', false, ['deriveBits']); return hexa(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: T.encode('mad-moon|' + pseudo.normalize('NFKC').trim().toLowerCase()), iterations: 210000 }, k, 256)); }
export class Compte {
  constructor(R, garde) { this.R = R; this.garde = garde; this.jeton = lis('mm-compte', null); this.pseudo = null; this.C = { ...neuve(), ...lis('mm-carriere', {}) }; this.att = lis('mm-attente', []); if (this.jeton) { const c = lis('mm-cache', null); if (c) { this.pseudo = c.pseudo; this.C = { ...neuve(), ...c.carriere }; } } }
  get niveau() { return niveauDe(this.C.xp); } get titre() { return titreDe(this.niveau.n); }
  costume(m) { const k = this.C.cos[m] | 0; return costumesDe(this.C.mages[m]?.xp).includes(k) ? k : 0; }
  async demande(act, corps, methode = 'POST') { const r = await fetch(hote() + '/api/compte' + (act ? '/' + act : ''), { method: methode, headers: { ...(corps ? { 'Content-Type': 'application/json' } : {}), ...(this.jeton ? { Authorization: 'Bearer ' + this.jeton } : {}) }, body: corps ? JSON.stringify(corps) : undefined }); let d = {}; try { d = await r.json(); } catch { } if (!r.ok) { const e = new Error(d.non || 'Le serveur ne répond pas'); e.code = r.status; throw e; } return d; }
  recoit(d, regl = true) { if (d.jeton) { this.jeton = d.jeton; met('mm-compte', d.jeton); } if (d.pseudo) { this.pseudo = d.pseudo; this.R.nom = d.pseudo; } if (d.carriere) this.C = { ...neuve(), ...d.carriere }; if (regl && d.reglages) for (const k in d.reglages) this.R[k] = d.reglages[k]; met('mm-cache', { pseudo: this.pseudo, carriere: this.C }); this.garde(true); this.sur?.(); }
  async ouvre() { if (!this.jeton) return; try { this.recoit(await this.demande('', null, 'GET')); await this.vide(); } catch (e) { if (e.code === 401) this.oublie(); } }
  oublie() { this.jeton = null; this.pseudo = null; met('mm-compte', null); met('mm-cache', null); this.C = { ...neuve(), ...lis('mm-carriere', {}) }; this.sur?.(); }
  async creer(pseudo, mdp) { const d = await this.demande('creer', { pseudo, cle: await etire(pseudo, mdp), carriere: this.C, reglages: this.R }); met('mm-carriere', null); this.recoit(d, false); return d.secours; }
  async entrer(pseudo, mdp) { this.recoit(await this.demande('entrer', { pseudo, cle: await etire(pseudo, mdp) })); }
  async secours(pseudo, code, mdp) { this.recoit(await this.demande('secours', { pseudo, code, cle: await etire(pseudo, mdp) })); }
  async sortir() { try { await this.demande('sortir', {}); } catch { } this.oublie(); }
  async supprimer(mdp) { await this.demande('supprimer', { cle: await etire(this.pseudo, mdp) }); this.oublie(); }
  habille(m, k) { this.C.cos[m] = k; this.note(); if (this.jeton) this.regle({ [m]: k }); else met('mm-carriere', this.C); this.sur?.(); }
  note() { if (this.jeton) met('mm-cache', { pseudo: this.pseudo, carriere: this.C }); }
  regle(cos) { if (!this.jeton) return; this.cosA = { ...(this.cosA || {}), ...(cos || {}) }; clearTimeout(this.rt); this.rt = setTimeout(() => { const c = this.cosA; this.cosA = null; this.demande('regle', { cos: c || undefined, reglages: this.R }).catch(() => { }); }, 1500); }
  // fin d'une partie en solo : le compte la reçoit, sinon la carrière d'invité avance ici
  async partie(b, i, solo) { const p = resume(b, i, solo); if (!p) return null; if (!this.jeton) { const g = joue(this.C, p); met('mm-carriere', this.C); this.sur?.(); return { gain: g, carriere: this.C }; } try { const d = await this.demande('partie', { p }); this.recoit(d, false); return d; } catch (e) { if (!e.code || e.code >= 500) { this.att.push(p); this.att = this.att.slice(-5); met('mm-attente', this.att); } return null; } }
  async vide() { while (this.att.length) { const p = this.att[0]; try { this.recoit(await this.demande('partie', { p }), false); } catch (e) { if (!e.code || e.code >= 500) return; } this.att.shift(); met('mm-attente', this.att); } }
}
