# MAD MOON — conception

## Demande de Hugo (22 décembre 2026)
- Jeu mobile à l'horizontale, troisième personne, 3 contre 3, façon Dota / League of Legends, 15 à 20 minutes.
- Des mages différents avec chacun un thème, dont le feu et la terre avec golems ; pourquoi pas un ninja.
- Des sorts très animés. Références : Small Magic, Nocturne, Eldermere (Blendi) et le remix Naruto d'Andy Shwetzer.
- « casser les bâtiments et ça les casse vraiment », brûler, inonder puis geler : de vrais combos « avec une vraie logique ».
- Peut-être débloquer deux magies.
- Jouable seul avec des bots, ou jusqu'à 6 ; en deux clics avec son pote de Nice.
- Équilibré, surprenant, propre. Un nom « vraiment cool ».
- Inspirations : Jujutsu Kaisen (territoires), Hunter x Hunter (élastique de Hisoka).

## L'idée
Un quartier de Paris 1900 construit comme un décor de théâtre, sous une lune géante qui a un visage.
La Lune regarde la partie, réagit, puis devient folle : elle descend et elle mord.
Art : affiche lithographique de 1900, encre et papier, avec des sorts très lumineux.

## Une partie
- 2 équipes de 3 mages, 2 rues, 4 tourelles + 1 gardienne par camp, un Cœur à détruire.
- Acte I (0 à 5 min) crépuscule. Acte II (5 à 11 min) pleine lune, la Tarasque sort du bassin : le camp qui la bat la gagne comme alliée.
- Acte III (11 min et +) lune folle : elle mord le sol, les tourelles s'affaiblissent. Éclipse à 19 min : les Cœurs se vident.
- Caprices de la Lune toutes les 2 min 30 : grande marée, apesanteur, pluie d'étoiles, lune de sang.
- Pas de boutique. La Lune offre 1 pouvoir au choix parmi 3 aux niveaux 3, 7, 9, 11 et une seconde magie au niveau 5.

## Éléments et combos
eau+glace BANQUISE · eau+foudre COURT-CIRCUIT · eau+feu VAPEUR · eau+terre BOUE · gomme+feu CARAMEL ·
feu+vent FOURNAISE · glace+foudre ou terre ÉCLATS · glace+vent BLIZZARD · glace+lumière PRISME ·
vapeur+lumière ARC-EN-CIEL · gravité + n'importe quoi SINGULARITÉ · golem + élément = golem élémentaire.
À deux joueurs, le combo est plus fort (DUO).

## Les dix mages
Blaise (feu), Ondine (eau), Nivôse (glace), Pierrot (terre), Volta (foudre), Mistral (vent),
Arlequin (gomme), Kage (ombre), Aurore (lumière), Vertige (gravité).

## Technique
- `web/js/regles/` : simulation pure, la même dans le téléphone (solo) et sur le serveur (en ligne).
- Rendu three.js, une passe scène + profondeur, une passe effets, une passe d'impression (encre, papier).
- Personnages : image → 3D libre, squelette et animations Quaternius (CC0).
