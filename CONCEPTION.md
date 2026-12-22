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
- 18 h 01 et 18 h 06 : une économie, des objets spécialisés par sort et par mage, dont certains changent le fonctionnement des sorts ; des sorts plus percutants ; des tanks et des supports ; des touches réglables ; des comptes et des niveaux ; un jeu un peu plus complexe.
- 18 h 55 : pouvoir entrer dans les bâtiments pour y trouver des objets, des composants ou de l'argent ; que les bâtiments aient une utilité.

## L'idée
Un quartier de Paris 1900 construit comme un décor de théâtre, sous une lune géante qui a un visage.
La Lune regarde la partie, réagit, puis devient folle : elle descend et elle mord.
Art : affiche lithographique de 1900, encre et papier, avec des sorts très lumineux.

## Une partie
- 2 équipes de 3 mages, 2 rues, 4 tourelles + 1 gardienne par camp, un Cœur à détruire.
- Acte I (0 à 5 min) crépuscule. Acte II (5 à 11 min) pleine lune, la Tarasque sort du bassin : le camp qui la bat la gagne comme alliée.
- Acte III (11 min et +) lune folle : elle mord le sol, les tourelles s'affaiblissent. Éclipse à 19 min : les Cœurs se vident.
- Caprices de la Lune toutes les 2 min 30 : grande marée, apesanteur, pluie d'étoiles, lune de sang.
- La Lune offre 1 pouvoir au choix parmi 3 aux niveaux 3, 7, 9, 11 et une seconde magie au niveau 5.

## L'économie
- Les sous viennent des soldats, des éliminations, des tourelles, des maisons. Le camp en retard gagne un peu plus.
- La loge (à la base, ou K.-O.) : 14 accessoires en deux tailles, quatre places. Une partition par match réécrit un sort (2 au choix par mage).
- Chaque élément en bat deux autres : +18 % de dégâts. La flèche verte ou rouge près du nom le dit.

## Les maisons
Huit maisons ouvertes sur la rue et sur la place. Le toit se lève quand on entre. Dedans, les ennemis ne te voient plus, sauf de tout près ou si tu attaques.
- La banque : 4 secondes pour ouvrir le coffre. Des sous pour toi et pour l'équipe, mais l'alarme prévient tout le monde.
- La quincaillerie : des pièces. Chacune retire 180 sous à l'un de deux accessoires. Trois au plus en poche.
- La pharmacie : un bocal rend un tiers de la vie et enlève les effets.
- Le cabaret : une trappe mène à l'autre cabaret, de l'autre côté du quartier.
- Des tiroirs partout : quelques sous, parfois une lettre de la Lune (folie).
- Si la maison s'écroule, ceux qui sont dedans prennent le toit et ce qui restait roule dans la rue.

## Éléments et combos
eau+glace BANQUISE · eau+foudre COURT-CIRCUIT · eau+feu VAPEUR · eau+terre BOUE · gomme+feu CARAMEL ·
feu+vent FOURNAISE · glace+foudre ou terre ÉCLATS · glace+vent BLIZZARD · glace+lumière PRISME ·
vapeur+lumière ARC-EN-CIEL · gravité + n'importe quoi SINGULARITÉ · golem + élément = golem élémentaire.
À deux joueurs, le combo est plus fort (DUO).

## Les douze mages
Blaise (feu), Ondine (eau), Nivôse (glace), Pierrot (terre), Volta (foudre), Mistral (vent),
Arlequin (gomme), Kage (ombre), Aurore (lumière), Vertige (gravité), Gustave (fer, tank), Mélodie (son, soutien).

## Technique
- `web/js/regles/` : simulation pure, la même dans le téléphone (solo) et sur le serveur (en ligne).
- Rendu three.js, une passe scène + profondeur, une passe effets, une passe d'impression (encre, papier).
- Personnages et décor : modelés par programme dans Blender ; squelette et animations Quaternius (CC0).
- Intérieurs : une coupe d'architecte dans la matière (le toit et le mur côté caméra s'effacent), sols peints dans le shader du sol pour que l'eau, le feu et la glace y vivent aussi.
- Comptes : D1. Le mot de passe est transformé dans le navigateur (PBKDF2) puis haché avec un sel sur le serveur.
