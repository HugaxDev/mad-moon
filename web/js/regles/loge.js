// La Loge : les sous, les accessoires de scène, et qui craint qui. Lu par les règles, les robots et l'interface.
import { MAGES } from './mages.js';
export { PARTITIONS, PRIX_PARTITION } from './mages.js';
// Chaque élément a deux proies et deux bourreaux. Un sort qui touche une proie fait FORT en plus.
export const PROIES = { feu: ['glace', 'gomme'], eau: ['feu', 'fer'], glace: ['eau', 'vent'], terre: ['foudre', 'feu'], foudre: ['eau', 'fer'], vent: ['son', 'terre'], gomme: ['foudre', 'gravite'], ombre: ['lumiere', 'son'], lumiere: ['ombre', 'glace'], gravite: ['lumiere', 'gomme'], fer: ['terre', 'vent'], son: ['ombre', 'gravite'] };
export const FORT = .18, CASES = 4, DEPART_SOUS = 450, REVENTE = .6, TRAPPE = 4;
export const POURQUOI = { feu: 'fait fondre la glace et brûle la guimauve', eau: 'éteint le feu et rouille le fer', glace: 'fige l’eau et engourdit le vent', terre: 'absorbe la foudre et étouffe le feu', foudre: 'traverse l’eau et le fer', vent: 'emporte le son et use la pierre', gomme: 'isole de la foudre et rebondit sur la gravité', ombre: 'avale la lumière et étouffe le son', lumiere: 'perce l’ombre et fait fondre la glace', gravite: 'courbe la lumière et écrase la guimauve', fer: 'fend la pierre et tranche le vent', son: 'trouve l’ombre et se moque de la gravité' };
export const craint = el => Object.keys(PROIES).filter(k => PROIES[k].includes(el));
export const bat = (a, b) => PROIES[a]?.includes(b);

// m[0] : taille simple, m[1] : grand modèle (remplace la première)
export const ACCESSOIRES = {
  baguette: { nom: 'Baguette du maestro', cat: 'att', prix: [550, 800], m: [{ deg: .08 }, { deg: .18, maestro: 1 }], txt: ['+8 % de dégâts', '+18 % de dégâts. Chaque sort qui touche un mage ajoute 3 % de plus, jusqu’à 15 %'] },
  metronome: { nom: 'Métronome', cat: 'att', prix: [500, 750], m: [{ cd: .1 }, { cd: .2, echo: 1 }], txt: ['Sorts 10 % plus rapides', 'Sorts 20 % plus rapides. Après un sort, ta prochaine attaque fait 60 % de plus'] },
  masque: { nom: 'Masque du bourreau', cat: 'att', prix: [600, 800], m: [{ deg: .05, execute: .15 }, { deg: .1, execute: .3 }], txt: ['+5 % de dégâts, et 15 % de plus sur les mages presque morts', '+10 % de dégâts, et 30 % de plus sur les mages sous 35 % de vie'] },
  epingle: { nom: 'Épingle à chapeau', cat: 'att', prix: [500, 700], contre: 'Contre les costauds et les boucliers', m: [{ deg: .04, perce: .22 }, { deg: .08, perce: .5 }], txt: ['+4 % de dégâts, perce 22 % des protections', '+8 % de dégâts, perce la moitié des protections et déchire les boucliers'] },
  cigue: { nom: 'Fiole de ciguë', cat: 'att', prix: [450, 650], contre: 'Contre les soigneurs et les vampires', m: [{ deg: .05, anti: .35 }, { deg: .1, anti: .6 }], txt: ['+5 % de dégâts. Tes coups réduisent les soins de 35 %', '+10 % de dégâts. Tes coups réduisent les soins de 60 %'] },
  rose: { nom: 'Rose rouge', cat: 'att', prix: [500, 700], m: [{ deg: .03, vol: .06 }, { deg: .06, vol: .13 }], txt: ['+3 % de dégâts, tu récupères 6 % des dégâts en vie', '+6 % de dégâts, tu récupères 13 % des dégâts en vie'] },
  plastron: { nom: 'Plastron de scène', cat: 'def', prix: [500, 750], m: [{ pv: .12 }, { pv: .25, bouee: .24 }], txt: ['+12 % de vie', '+25 % de vie. Sous 30 % de vie, un bouclier te couvre (toutes les 45 s)'] },
  corset: { nom: 'Corset d’acier', cat: 'def', prix: [450, 650], contre: 'Contre les attaquants : Kage, Mistral', m: [{ pv: .05, armB: .16 }, { pv: .1, armB: .32, epine: .08 }], txt: ['+5 % de vie, attaques simples réduites de 16 %', '+10 % de vie, attaques simples réduites de 32 % et en partie renvoyées'] },
  talisman: { nom: 'Talisman d’ouvreuse', cat: 'def', prix: [500, 750], contre: 'Contre les lanceurs de sorts', m: [{ pv: .05, armS: .1 }, { pv: .1, armS: .22 }], txt: ['+5 % de vie, sorts réduits de 10 %', '+10 % de vie, sorts réduits de 22 %'] },
  sels: { nom: 'Flacon de sels', cat: 'def', prix: [450, 650], contre: 'Contre le gel, la colle et les envols', m: [{ pv: .04, tenace: .22 }, { pv: .08, tenace: .4, sels: 1 }], txt: ['+4 % de vie, tu restes immobilisé 22 % moins longtemps', '+8 % de vie, 40 % moins longtemps, et le premier sort qui t’immobilise est annulé (toutes les 30 s)'] },
  bottines: { nom: 'Bottines à ressort', cat: 'aide', prix: [400, 600], m: [{ vit: .07, dash: .2 }, { vit: .13, dash: .5 }], txt: ['+7 % de vitesse, esquive rechargée plus vite', '+13 % de vitesse, esquive rechargée 50 % plus vite'] },
  grelot: { nom: 'Grelot du fou', cat: 'aide', prix: [500, 700], m: [{ folie: .22, cd: .04 }, { folie: .45, cd: .08, bis: 1 }], txt: ['Ton ultime se charge 22 % plus vite', 'Ton ultime se charge 45 % plus vite, et le lancer recharge tes trois sorts'] },
  boite: { nom: 'Boîte à musique', cat: 'aide', prix: [450, 650], m: [{ pv: .04, aura: .05 }, { pv: .08, aura: .1 }], txt: ['+4 % de vie. Toi et tes alliés proches : +5 % de dégâts et un peu de soin', '+8 % de vie. Toi et tes alliés proches : +10 % de dégâts et un peu de soin'] },
  marteau: { nom: 'Marteau de régisseur', cat: 'aide', prix: [400, 600], contre: 'Contre les tourelles et les murs', m: [{ mur: .3, deg: .02 }, { mur: .65, deg: .05 }], txt: ['+30 % de dégâts aux tourelles et aux maisons', '+65 % de dégâts aux tourelles et aux maisons, +5 % de dégâts'] },
};
export const CLES = Object.keys(ACCESSOIRES);
// Les composants se trouvent dans les quincailleries. Chacun fait baisser le prix de deux accessoires.
export const COMPOSANTS = { ressort: { nom: 'Ressort', pour: ['bottines', 'metronome'] }, engrenage: { nom: 'Engrenage', pour: ['marteau', 'boite'] }, velours: { nom: 'Velours', pour: ['plastron', 'corset'] }, cristal: { nom: 'Cristal', pour: ['baguette', 'talisman'] }, aiguille: { nom: 'Aiguille', pour: ['epingle', 'masque'] }, fiole: { nom: 'Alambic', pour: ['cigue', 'sels'] }, ruban: { nom: 'Ruban', pour: ['rose', 'grelot'] } };
export const RABAIS = 180, POCHE = 3; for (const c in COMPOSANTS) for (const k of COMPOSANTS[c].pour) ACCESSOIRES[k].comp = c;
const GOUTS = { blaise: { baguette: 5, metronome: 4, masque: 3.4, grelot: 2.6 }, ondine: { metronome: 5, plastron: 3, grelot: 3, baguette: 3.4 }, nivose: { baguette: 4.6, metronome: 4, masque: 3, rose: 2.6 }, pierrot: { plastron: 5, boite: 3.2, talisman: 2.8, corset: 2.6, metronome: 2.6 }, volta: { baguette: 5, metronome: 4.6, masque: 3.6, plastron: 2.2 }, mistral: { bottines: 3.6, baguette: 4.4, rose: 3.2, masque: 3 }, arlequin: { metronome: 4.8, grelot: 3.6, plastron: 3, baguette: 3 }, kage: { masque: 5, rose: 4.2, baguette: 3.6, bottines: 2.8 }, aurore: { boite: 5, metronome: 4, grelot: 3.4, plastron: 2.8 }, vertige: { metronome: 4.6, baguette: 4.2, grelot: 3.4, plastron: 2.4 }, gustave: { plastron: 5, corset: 3, talisman: 3, boite: 2.8, sels: 2.4 }, melodie: { boite: 5, metronome: 4.2, grelot: 3.4, bottines: 2.6, plastron: 2.4 } };
const SOIN = { aurore: 1, ondine: .3, melodie: .8 }, DUR = { pierrot: 1, gustave: 1.1 }, BASE = { kage: 1, mistral: .7, nivose: .4 }, SORTS = { blaise: 1, volta: 1, vertige: .8, ondine: .6, nivose: .5 }, CTRL = { nivose: 1, arlequin: 1, ondine: .6, kage: .6, vertige: .5, pierrot: .4, gustave: .9, melodie: .8 };
// Le conseil : ce qu'un bon joueur achèterait maintenant. moi, ennemis : { mage, objets: {cle: 1|2}, poids }
export function conseil(moi, ennemis) {
  const O = moi.objets, pleins = Object.keys(O).length >= CASES, G = GOUTS[moi.mage] || {}, cogne = !(moi.mage === 'pierrot' || moi.mage === 'aurore' || moi.mage === 'gustave' || moi.mage === 'melodie'); let b = null, best = 0; const total = ennemis.reduce((a, e) => a + (e.poids || 1), 0) || 1;
  for (const k of CLES) {
    const n = O[k] || 0; if (n >= 2 || (!n && pleins)) continue; let v = G[k] || .8, pq = '';
    for (const e of ennemis) { const p = (e.poids || 1) / total * 3, o = e.objets || {}; if (k === 'cigue') v += p * ((SOIN[e.mage] || 0) * 2 + (o.rose || 0) * .7) * (cogne ? 1 : .6); if (k === 'epingle') v += p * ((DUR[e.mage] || 0) * 1.6 + (o.plastron || 0) * .35 + (o.corset || 0) * .4 + (o.talisman || 0) * .5) * (cogne ? 1 : .5); if (k === 'corset') v += p * ((BASE[e.mage] || 0) * 1.1); if (k === 'talisman') v += p * (SORTS[e.mage] || 0) * .75; if (k === 'sels') v += p * (CTRL[e.mage] || 0) * .8; }
    if (n) v += 3.2; if (moi.poche?.includes(ACCESSOIRES[k].comp)) v += 1.6; if (v > best) { best = v; b = k; }
  }
  return b;
}
export const conseilPart = (mage, n) => (n * 7 + mage.length) % 2 ? 1 : 2;
export const prixPlein = (O, k) => ACCESSOIRES[k]?.prix[O[k] || 0] ?? Infinity; export const prixDe = (O, k, poche) => prixPlein(O, k) - (poche?.includes(ACCESSOIRES[k]?.comp) ? RABAIS : 0);
export const avantage = (a, b) => bat(MAGES[a].el, MAGES[b].el) ? 1 : bat(MAGES[b].el, MAGES[a].el) ? -1 : 0;
