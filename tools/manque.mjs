// manque.mjs : compare les images appelées par le jeu avec celles de l'atlas (ou de la liste à dessiner). Une seule absente = le test échoue.
import fs from 'fs'; import { OBJETS, CONSOS } from '../web/js/r3/objets.js'; import { HEROS } from '../web/js/r3/heros.js';
const V = new Set([...Object.keys(OBJETS), ...Object.keys(CONSOS), ...Object.keys(HEROS).flatMap(m => ['A', 'B', 'U', 'P'].map(k => m + k)), 'biblio', 'colosse', 'larme']);
const A = process.argv[2] === 'liste' ? new Set([...fs.readFileSync('kaggle/icones.py', 'utf8').matchAll(/(\w+)="/g)].map(m => m[1])) : new Set((await import('../web/js/jeu/atlas.js')).ATLAS.k);
const m = [...V].filter(k => !A.has(k)); console.log(V.size, 'images appelées,', A.size, 'dessinées, il manque :', m.join(' ') || 'rien'); process.exit(m.length ? 1 : 0);
