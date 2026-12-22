// Serveur de MAD MOON : sert les fichiers, crée les salles, et fait tourner chaque partie (3 contre 3) dans son propre objet durable.
// Rien n'est enregistré : quand tout le monde est parti, la salle disparaît.
import { Partie, DT } from '../web/js/regles/partie.js'; import { Photographe, bilan } from '../web/js/regles/photo.js'; import { MAGES, ORDRE } from '../web/js/regles/mages.js';
const DEPOT = 'https://raw.githubusercontent.com/HugaxDev/mad-moon/', AL = 'ABCDEFGHJKLMNPQRSTUVWXYZ';
const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', css: 'text/css; charset=utf-8', json: 'application/json; charset=utf-8', webmanifest: 'application/manifest+json', glb: 'model/gltf-binary', bin: 'application/octet-stream', mp3: 'audio/mpeg', jpg: 'image/jpeg', png: 'image/png', webp: 'image/webp', woff2: 'font/woff2', txt: 'text/plain; charset=utf-8' };
const introuvable = () => new Response('Introuvable', { status: 404 }), json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'Content-Type': TYPES.json, 'Cache-Control': 'no-store' } });
export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url), sal = url.pathname.match(/^\/api\/salle\/([A-Z]{4})$/); if (sal) { if (req.headers.get('Upgrade') !== 'websocket') return new Response('WebSocket attendu', { status: 426 }); return env.SALLES.get(env.SALLES.idFromName(sal[1])).fetch(req); }
    if (url.pathname === '/api/creer') { if (req.method !== 'POST') return new Response('POST attendu', { status: 405 }); const code = Array.from(crypto.getRandomValues(new Uint8Array(4)), v => AL[v % AL.length]).join(''); return json({ code }); }
    if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('Méthode refusée', { status: 405 }); if (/^\/[A-Za-z]{4}$/.test(url.pathname)) url.pathname = '/'; if (env.ASSETS) return env.ASSETS.fetch(new Request(url, req)); // en local
    let sha = env.VERSION, p = decodeURIComponent(url.pathname); const v = p.match(/^\/v\/([0-9a-f]{40})(\/.*)$/); if (v) { sha = v[1]; p = v[2]; } if (p === '/') p = '/index.html'; if (!sha || p.includes('..') || !/^\/[\w\-./]+$/.test(p) || p.endsWith('/')) return introuvable();
    const cle = sha + p, garde = new Request('https://mad.interne/' + cle); let r = await caches.default.match(garde);
    if (!r) { let corps = null; try { corps = await env.FICHIERS.get(cle, 'arrayBuffer'); } catch { } if (!corps) { const g = await fetch(DEPOT + sha + '/web' + p); if (g.status === 404) return introuvable(); if (!g.ok) return new Response('Réessaie dans un instant', { status: 503, headers: { 'Retry-After': '5' } }); corps = await g.arrayBuffer(); ctx.waitUntil(env.FICHIERS.put(cle, corps, { expirationTtl: 60 * 60 * 24 * 180 }).catch(() => { })); }
      r = new Response(corps, { headers: { 'Content-Type': TYPES[p.split('.').pop()] || 'application/octet-stream', 'Cache-Control': 'public, max-age=31536000, immutable', 'X-Content-Type-Options': 'nosniff', 'Access-Control-Allow-Origin': '*' } }); ctx.waitUntil(caches.default.put(garde, r.clone())); }
    if (p !== '/index.html') return v ? r : new Response(r.body, { headers: { ...Object.fromEntries(r.headers), 'Cache-Control': 'public, max-age=3600' } });
    const html = (await r.text()).replace('<meta charset="utf-8">', `<meta charset="utf-8"><base href="/v/${sha}/">`).replace('content="/assets/affiches/partage.jpg"', `content="${url.origin}/v/${sha}/assets/affiches/partage.jpg"`); return new Response(html, { headers: { 'Content-Type': TYPES.html, 'Cache-Control': 'no-cache', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'same-origin' } });
  },
};

const BOTS = ['Gaston', 'Lulu', 'Marcel', 'Fifi', 'Anatole', 'Zélie', 'Octave', 'Rosalie', 'Achille', 'Berthe'], net = s => String(s ?? '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 12) || 'Artiste', nb = (x, a, b) => { x = +x; return Number.isFinite(x) ? Math.max(a, Math.min(b, x)) : 0; };
export class Salle { // une salle d'attente, puis une partie à 20 pas par seconde
  constructor() { this.j = []; this.niv = 1; this.hote = 0; this.nid = 1; this.S = null; this.t = null; }
  async fetch() { const [client, ws] = Object.values(new WebSocketPair()); ws.accept(); const c = { ws, j: null, n: 0, t: Date.now() }; ws.addEventListener('message', m => { try { this.recu(c, m.data); } catch (e) { console.error(e?.stack || e); } }); const fin = () => this.parti(c); ws.addEventListener('close', fin); ws.addEventListener('error', fin); return new Response(null, { status: 101, webSocket: client }); }
  dis(c, o) { try { c.ws.send(typeof o === 'string' ? o : JSON.stringify(o)); } catch { } }
  tous(o) { const s = typeof o === 'string' ? o : JSON.stringify(o); for (const j of this.j) if (j.c) this.dis(j.c, s); }
  etat() { const j = this.j.map(q => ({ i: q.i, nom: q.nom, mage: q.mage, eq: q.eq, p: q.p, la: q.c ? 1 : 0 })); for (const q of this.j) if (q.c) this.dis(q.c, { k: 'salon', j, moi: q.i, hote: this.hote, niv: this.niv, enJeu: this.S && !this.S.fini ? 1 : 0 }); }
  libre(m, eq, sauf) { return MAGES[m] && !this.j.some(q => q !== sauf && q.eq === eq && q.mage === m); }
  recu(c, d) {
    if (typeof d !== 'string' || d.length > 400) return; const t = Date.now(); if (t - c.t > 1000) { c.t = t; c.n = 0; } if (++c.n > 80) return; const a = JSON.parse(d); if (!Array.isArray(a)) return; if (a[0] === 'p') { this.dis(c, { k: 'pong', t: +a[1] || 0 }); return; }
    if (a[0] === 'entre') return this.entre(c, a); const j = c.j; if (!j) return; const S = this.S, h = S && !S.fini && j.h ? j.h : null;
    switch (a[0]) {
      case 'c': if (h) { const C = h.cmd; let x = nb(a[1], -1, 1), z = nb(a[2], -1, 1); const l = Math.hypot(x, z); if (l > 1) { x /= l; z /= l; } C.mx = x; C.mz = z; C.att = a[3] ? 1 : 0; C.cap = a[4] === null ? null : nb(a[4], -10, 10); C.cible = a[5] | 0; C.pos = Array.isArray(a[6]) ? [nb(a[6][0], -70, 70), nb(a[6][1], -34, 34)] : null; } break;
      case 'l': if (h && /^[ABCDUE]$/.test(a[1])) S.lance(h, a[1], nb(a[2], -90, 90), nb(a[3], -60, 60)); break; case 'o': if (h) S.choisit(h, a[1] | 0); break; case 'b': if (h) S.achete(h, String(a[1])); break; case 'n': if (h) S.partition(h, a[1] | 0); break; case 'v': if (h) S.vend(h, String(a[1])); break; case 'r': if (h) S.rentre(h); break;
      case 'nom': j.nom = net(a[1]); this.etat(); break; case 'mage': if (this.libre(a[1], j.eq, j)) j.mage = a[1]; this.etat(); break;
      case 'place': { const e = a[1] ? 1 : 0, p = Math.max(0, Math.min(2, a[2] | 0)); if (!this.j.some(q => q !== j && q.eq === e && q.p === p)) { j.eq = e; j.p = p; if (!this.libre(j.mage, e, j)) j.mage = ORDRE.find(m => this.libre(m, e, j)); } this.etat(); break; }
      case 'niv': if (j.i === this.hote) { this.niv = Math.max(0, Math.min(2, a[1] | 0)); this.etat(); } break; case 'go': if (j.i === this.hote && (!S || S.fini)) this.lance(); break; case 'sort': j.parti = 1; this.parti(c); break;
    }
  }
  entre(c, a) {
    const jeton = String(a[3] || '').slice(0, 40); let j = this.j.find(q => q.jeton === jeton && jeton); if (j) { if (j.c && j.c !== c) { const v = j.c; v.j = null; try { v.ws.close(4000, 'remplacé'); } catch { } } j.c = c; j.parti = 0; } else { this.j = this.j.filter(q => q.c || (this.S && !this.S.fini && q.h)); if (this.j.length >= 6) { this.dis(c, { k: 'non', m: 'plein' }); return; } const n = [0, 1].map(e => this.j.filter(q => q.eq === e).length), e = n[0] < 3 ? 0 : 1, p = [0, 1, 2].find(k => !this.j.some(q => q.eq === e && q.p === k)); j = { i: this.nid++, jeton, nom: net(a[1]), mage: this.libre(a[2], e) ? a[2] : ORDRE.find(m => this.libre(m, e)), eq: e, p, c, h: null }; this.j.push(j); }
    c.j = j; if (!this.j.some(q => q.i === this.hote && q.c)) this.hote = j.i; this.etat(); const S = this.S; if (S && !S.fini) { if (!j.h) j.h = S.heros.find(h => h.eq === j.eq && h.bot !== null && !this.j.some(q => q.h === h)) || S.heros.find(h => h.bot !== null && !this.j.some(q => q.h === h)); if (j.h) { j.h.bot = null; j.h.cmd = { mx: 0, mz: 0, att: 0, cap: null }; j.h.nom = j.nom; this.go(j, 1); } }
  }
  go(j, reprise) { this.dis(j.c, { k: 'go', moi: j.h.id, reprise, bots: this.S.heros.filter(h => h.bot !== null).map(h => h.id), d: 0, p: this.P.complet(this.S) }); }
  parti(c) { const j = c.j; if (!j || j.c !== c) return; j.c = null; c.j = null; if (j.h && this.S && !this.S.fini) { j.h.bot = this.niv; j.h.ia = {}; j.h.cmd = { mx: 0, mz: 0, att: 0, cap: null }; } else if (j.parti || !this.S) this.j = this.j.filter(q => q !== j); if (j.parti) { this.j = this.j.filter(q => q !== j); } if (j.i === this.hote) this.hote = this.j.find(q => q.c)?.i || 0; if (!this.j.some(q => q.c)) { this.videT = Date.now(); if (!this.S || this.S.fini) this.arrete(); } this.etat(); }
  lance() {
    const noms = [...BOTS].sort(() => Math.random() - .5), eq = [0, 1].map(e => { const L = [0, 1, 2].map(p => this.j.find(q => q.eq === e && q.p === p && q.c)), pris = new Set(L.filter(Boolean).map(q => q.mage)), reste = ORDRE.filter(m => !pris.has(m)).sort(() => Math.random() - .5); return L.map(q => q ? { mage: q.mage, nom: q.nom === 'Artiste' ? MAGES[q.mage].nom : q.nom, bot: null } : { mage: reste.pop(), nom: noms.pop(), bot: this.niv }); });
    this.S = new Partie({ graine: Math.random() * 1e9 | 0, equipes: eq }); this.P = new Photographe(); this.P.photo(this.S); for (const j of this.j) { j.h = j.c ? this.S.heros.find(h => h.eq === j.eq && h.place === j.p) : null; if (j.h) this.go(j, 0); } this.n = 0; this.evs = []; this.t0 = Date.now() + 3400; this.pas = 0; this.arrete(); this.t = setInterval(() => this.tour(), 50); this.finT = 0;
  }
  arrete() { if (this.t) clearInterval(this.t); this.t = null; }
  tour() { // rattrape l'horloge, puis envoie une photo sur deux pas
    const S = this.S, but = Math.floor((Date.now() - this.t0) / 1000 / DT); if (but <= 0) return; if (this.videT && !this.j.some(q => q.c) && Date.now() - this.videT > 45000) { this.arrete(); this.S = null; this.j = []; return; } if (this.j.some(q => q.c)) this.videT = 0; let k = Math.min(6, but - this.pas); if (but - this.pas > 40) this.t0 += (but - this.pas - 6) * 1000 * DT; while (k-- > 0) { S.avance(); this.pas++; for (const e of S.evs) this.evs.push(e); S.evs.length = 0; if (++this.n % 2 === 0) { const p = this.P.photo(S, this.n % 4 === 0), o = { k: 'p', p }; if (this.evs.length) o.e = this.evs; this.tous(o); this.evs = []; } }
    if (S.fini && !this.finT) { this.finT = 1; this.tous({ k: 'fin', b: bilan(S) }); this.finA = Date.now() + 9000; for (const j of this.j) j.h = null; this.j = this.j.filter(q => q.c); } if (this.finT && Date.now() > this.finA) { this.arrete(); this.etat(); }
  }
}
