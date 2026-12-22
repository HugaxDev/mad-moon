# MAD MOON

Trois mages contre trois, dans un Paris de théâtre qui casse pour de vrai, sous une Lune qui finit par mordre.

**Jouer : https://madmoon.hugax.fr** (téléphone, tablette ou ordinateur, sans installation, tout le monde dans la même partie)

## Comment c'est fait

- `web/js/regles/` : les règles, à 20 pas par seconde. Le même code tourne dans le navigateur (seul contre des robots) et sur le serveur (entre amis).
- `web/js/vue/` : le rendu three.js, le trait d'encre, les sorts, la destruction, la Lune.
- `web/js/jeu/` : commandes tactiles, clavier et souris, interface, sons, salle entre amis, journal de fin.
- `serveur/worker.js` : un Worker Cloudflare et un Durable Object par salle (6 joueurs, les places vides sont tenues par des robots).
- `serveur/comptes.js` : les comptes et la carrière (base D1).
- `tools/` : modèles 3D (Blender), animations, affiches, bruitages, et les tests (`equilibre.mjs`, `endurance.py`, `marathon.py`, `duo.py`).
- `kaggle/` : musiques et voix.
- `CONCEPTION.md` : le concept et les règles. `CREDITS.md` : tout ce qui vient d'ailleurs.

## Développer

```
npm install
npx wrangler dev --port 8799
```

## Publier

`npm run serveur && cp build/worker.js web/serveur.js`, pousser, puis donner le nouveau commit à la variable `VERSION` du Worker `mad-moon`.
