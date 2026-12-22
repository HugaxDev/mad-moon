// La connexion à une salle : on entre par un lien, on garde sa place même si le réseau coupe.
const hote = () => window.MM_SERVEUR || location.origin;
export async function creer() { const r = await fetch(hote() + '/api/creer', { method: 'POST' }); if (!r.ok) throw new Error('serveur ' + r.status); return (await r.json()).code; }
export class Salon {
  constructor(code, moi) { this.code = code; this.moi = moi; this.etat = null; this.ping = 0; this.essais = 0; try { this.jeton = localStorage.getItem('mm-jeton'); } catch { } if (!this.jeton) { this.jeton = Math.random().toString(36).slice(2) + Date.now().toString(36); try { localStorage.setItem('mm-jeton', this.jeton); } catch { } } this.ouvre(); this.pt = setInterval(() => this.envoie(['p', performance.now() | 0]), 2500); }
  ouvre() {
    if (this.fini) return; const w = this.ws = new WebSocket(hote().replace(/^http/, 'ws') + '/api/salle/' + this.code); w.onopen = () => { this.essais = 0; this.envoie(['entre', this.moi.nom, this.moi.mage, this.jeton, this.moi.compte || 0]); this.surLien?.(true); };
    w.onmessage = m => { let d; try { d = JSON.parse(m.data); } catch { return; } if (d.k === 'p') { if (d.m) d.p.m = d.m; this.surPhoto?.(d.p, d.e || []); } else if (d.k === 'pong') { const p = performance.now() - d.t; this.ping = this.ping ? this.ping * .7 + p * .3 : p; } else if (d.k === 'salon') { this.etat = d; this.surEtat?.(d); } else if (d.k === 'go') this.surGo?.(d); else if (d.k === 'fin') this.surFin?.(d.b); else if (d.k === 'carriere') this.surCarriere?.(d); else if (d.k === 'non') { this.fini = 1; this.surNon?.(d.m); } };
    w.onclose = () => { if (this.fini) return; this.surLien?.(false); this.essais++; setTimeout(() => this.ouvre(), Math.min(4000, 300 * this.essais)); };
  }
  envoie(a) { if (this.ws?.readyState === 1) this.ws.send(JSON.stringify(a)); }
  quitte() { this.fini = 1; clearInterval(this.pt); try { this.envoie(['sort']); this.ws.close(); } catch { } }
}
