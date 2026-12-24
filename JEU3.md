# MAD MOON 3 — la refonte

Décidé avec Hugo en vocal le 22 décembre 2026. Ce document fait foi pendant la construction.
Marques : **[V]** validé par Hugo · **[P]** proposé par Claude, à juger en jouant.

## 23 décembre : ce que Hugo a dit après ses premières parties, et ce qui a changé
Ses retours : images d'objets jamais dans le bon sens ; dans le sol avec l'ascenseur et l'échelle ; assez brouillon, on ne comprend pas ce qu'on doit faire ; les deux jungles s'ennuient (lanternes allumées puis plus rien, fouille sans effet pour l'équipe) ; pas assez de jeu de vision, surtout sous le pont ; zones à capturer jamais vues ; la partie gauche est morte.
- [V] **Tout s'use.** Une lampe brûle 80 s, 150 s avec de l'huile. Un atelier tourne 2 min, il faut revenir dans le cercle pour le remonter.
- [V] **Les deux jungles dépendent l'une de l'autre.** Le fouilleur trouve l'huile des lampes du grimpeur ; le grimpeur éclaire le terrain du fouilleur.
- [V] **Un vrai jeu de vision.** La ville est sombre (15 m). Cinq lampes de plus, dont trois sous le pont. Les petites lanternes reviennent toutes seules (45 s pour les grimpeurs et les supports, 80 s pour les autres) ; l'ennemi peut les trouver et les casser. Celui qui éclaire est prévenu et payé quand un ennemi passe dans sa lumière.
- [V] **Objectifs à heure fixe, un coup à gauche, un coup à droite** : le rouage tombe toutes les 3 minutes, annoncé 30 s avant.
- [V] **Première partie guidée** : visite de la ville une seule fois, puis les leçons de chaque rôle une fois par rôle. « Comment jouer » sur l'accueil pour la refaire.
- [V] **Tout se voit** : ateliers et lampes sur le plan, bonus de l'équipe en haut à gauche, prochain rendez-vous avec son compte à rebours.
- [P] **Pièces** : fouiller et battre des automates donne des pièces. On les dépose dans un atelier : 4 pièces = 1 niveau (5 au plus), un bonus pour les cinq jusqu'à la fin.
- [P] **Automates** dans la ville haute : huit petits groupes, retour après 75 à 95 s.
- [P] **Embuscade** : un grimpeur ou un fouilleur qui surgit du noir fait plus mal et ralentit, toutes les 10 s.
- [P] **« À faire »** : une seule consigne à la fois, selon le rôle, avec un repère dans la ville. Grande carte en touchant le plan (touche M).
- [P] **Tyroliennes** : pont ↔ toits, et du pont vers la ville haute.
- Ascenseurs et échelles : le perso suit un vrai chemin, dans la cabine ou contre la façade, dehors. Un garde-fou le ressort d'un mur ou du sol.
- Images d'objets : ce qui est long pointe en haut à droite, ce qui a un avant regarde à droite, lumière en haut à gauche, un fond par famille (`tools/objets.py`).

## Ce qui change et pourquoi
Son retour : partie trop longue et répétitive, objets pas intéressants, n'importe quel perso va n'importe où, animations sans logique.
- [V] 5 contre 5, vrais rôles, carte en hauteur, brouillard de guerre, objets à étages, objectifs qui rythment, aucune fin automatique.
- [V] L'histoire de l'univers viendra après, quand le jeu sera bon.

## Ce que font les autres (recherche du 22/12/2026)
- League 2026 : dragons vers 5 min, larves à 8, Héraut à 15, Baron à 20. Riot a retiré Atakhan parce qu'il y avait trop d'objectifs. Donc : peu d'objectifs, bien espacés.
- League 2026 : sbires à 30 s au lieu de 65. Donc : pas de temps mort au début.
- League 2026 : une quête par rôle. Donc : chaque rôle a son métier et sa récompense.
- League, partie rapide : Baron à 12 min. C'est notre horaire pour une partie de 20 min.
- Dota en mode turbo : 24,7 min de moyenne.
- Deadlock (Valve) : MOBA à la troisième personne, ville, toits, ponts, tyroliennes, urne à porter. C'est le plus proche de nous. Ce qui nous distingue : la rue + le pont + la ville habitée par deux rôles, les maisons qui s'écroulent, les matières, les sorts copiés, l'horloge et la Lune.

## La carte
Une ville à flanc de colline, rétro-futuriste, Belle Époque. On croit être au rez-de-chaussée, on est au quinzième étage. Symétrie gauche / droite.
Repère : x de gauche (Bleus) à droite (Rouges), z vers le sud, y la hauteur.
- [V] **La rue** (y = 0, au sud) : une seule lane en bas. Tank et carry.
- [V] **La ville** (y = 7) : grand étage au milieu, ruelles, maisons, ateliers. Terrain du fouilleur et du grimpeur.
- [V] **Le pont** (y = 15) : traverse toute la carte au-dessus de la ville. Mage, assassin ou support.
- [V] **Balcons** : des terrasses du pont qui voient la ville et la rue. On tire d'en haut, mais on est exposé.
- [V] **Toits et clocher** : le territoire des grimpeurs.
- [V] Escaliers et ascenseurs pour descendre. Sauter d'en haut fait des dégâts de chute, sauf quelques persos. Sauter = esquiver par-dessus un parapet.
- [V] Un seul bouton d'action pour tout : grimoire, lanterne, ascenseur, coffre, portail.

## La victoire : l'horloge
- [V] Chaque base est une tour d'horloge. Rue : la porte. Pont : le cadran.
- [V] Deux tourelles par lane et par camp, puis l'accès (porte ou cadran).
- [V] Chaque tourelle ou accès cassé fait avancer les aiguilles de l'horloge adverse. À minuit, la Lune descend et dévore la base.
- [V] Un accès cassé : sbires plus forts sur cette lane, et on peut taper l'horloge par là. Une seule lane suffit pour gagner. Les deux accès cassés : l'horloge encaisse beaucoup plus.
- [V] Le fouilleur peut faire reculer les aiguilles : il rapporte un rouage à son horloge.
- [V] Jamais de fin automatique.

## Les rôles
| Rôle | Où | Métier |
|---|---|---|
| Tank | la rue | encaisse, protège, ouvre les combats |
| Carry | la rue | attaque de base, faible au début, énorme à la fin |
| Pont | le pont | tire d'en haut ou saute sur les autres : mage, assassin, support |
| Grimpeur | les toits | vision (lanternes) et embuscades |
| Fouilleur | la ville | argent, ateliers, prépare le terrain et les objectifs |
- [V] C'est le terrain qui empêche les mauvais placements : le mage du pont gagne portée et dégâts en tirant vers le bas, les grimpeurs passent par les murs, le fouilleur ouvre et capture deux fois plus vite, le carry gagne plus sur les sbires de la rue.
- [V] Rôle et classe se mélangent (grimpeur assassin, fouilleur mage).
- [P] Une quête par rôle, avec une récompense nette vers 10 minutes.

## Les objectifs
- [V] **Onze lampes** : six sur les toits, trois sous le pont, deux dans la rue. Allumées, elles chassent le brouillard, puis s'éteignent. On peut voler celle d'un toit d'en face : le porteur brille et doit la ramener chez lui.
- [V] **Ateliers** : zones à capturer en restant dedans. Forge +8 % de dégâts, blindage +14 d'armures, distillerie +150 de vie, horlogerie +12 de hâte, pour les cinq, tant qu'ils tournent. On peut aller prendre ceux d'en face.
- [V] **Le Bibliothécaire** (dès 4 min, puis toutes les 3 min 30) : le tuer lâche un grimoire. On copie un sort d'un ennemi qu'on a tué ou aidé à tuer. Un sort copié par joueur et par partie. Il apparaît un peu plus près de l'équipe en retard.
- [V] **Le Colosse d'horlogerie** (12 min) : débloque le quatrième étage d'objets. Les clés trouvées par le fouilleur aident son équipe à le tuer.
- [V] **La Larme de Lune** (18 min) : encore plus fort, elle permet de finir.
- [V] **Le rouage** (3 min, puis toutes les 3 min) : un colis à porter jusqu'à son horloge. Recule les aiguilles de 26 minutes, donne des sous. Une fois à gauche, une fois à droite.

## Les objets
- [V] Six places. Trois étages : composants, assemblages avec un petit passif, objets finaux avec passif ou actif. Quatrième étage après le Colosse.
- [V] Consommables : potions, petites lanternes de vision.
- [V] Des objets classiques, et quelques-uns qui changent les sorts et les matières.
- [V] Les stats collent aux rôles.

## Les sorts
- [V] Trois sorts dont l'ultime, plus un passif. Un quatrième sort copié en cours de partie. Chaque sort a des niveaux.
- [V] Chaque sort doit être bon tout seul. Le combo est un bonus.
- [V] Les gros sorts se préparent à la vue de tous, pour qu'on puisse réagir. Les contres ont un long temps de recharge.
- [V] Les projectiles sont de vraies choses : ils s'arrêtent sur un golem, un pilier, un mur ; ils passent dans un portail ; on peut les renvoyer.
- [V] Animations soignées, avec une vraie logique : le chapeau est lancé, l'homme en ressort ; les piliers jaillissent, se fissurent, s'écroulent, rentrent dans le sol.

## Les matières
Les sorts laissent des choses dans le monde, les autres sorts y réagissent. Durée de vie et plafond par zone.
| Matière | Durée | Seule | Réagit |
|---|---|---|---|
| eau | 6 s | ralentit un peu | froid → glace ; feu → vapeur ; foudre → électrise |
| feu | 5 s | brûle | vent → tornade de feu ; eau → vapeur |
| glace | 8 s | glisse, ralentit | choc → éclats ; feu → eau |
| vapeur | 4 s | brûle un peu, cache la vue | vent → se disperse |
| fumée | 4 s | cache la vue | vent → se disperse |
| gravats, éclats | 25 s | rien | Oriax les lance ; choc → projetés |

## Les quinze persos
Touches : A et E les deux sorts, R l'ultime. Chacun a été validé en vocal, sauf mention.

**Tanks**
1. **Drovak**, le docker à vapeur (ex-Gustave, nom [P]). Passif : les coups reçus remplissent sa réserve de vapeur. Ancre : étourdit un ennemi ou se plante ; rappuyer le tracte vers l'ancre, coup de poing à l'arrivée ; on peut le stopper en route ; il peut lancer ses autres sorts pendant le trajet. Chaudière, 3 s : traînée brûlante s'il bouge, gros nuage s'il reste. Ultime : planté au sol, son bouclier arrête tous les projectiles.
2. **Morhune**, le tailleur de pierre. Passif : immobile, il durcit. Piliers : une ligne jaillit, soulève, reste comme un mur aux points de vie cachés, puis s'écroule en gravats. Golem : bloque avec son corps ; une fois par golem, rappuyer aspire les projectiles un court instant ; recharge à sa mort. Ultime : roule dans une carapace qui éclate en gravats.
3. **Tharnak**, le sonneur. Passif : au troisième coup reçu, la cloche sonne et repousse. Cloche : enferme un ennemi une seconde, les alliés tapent dessus. Réponse : une onde renvoie les projectiles. Ultime : le glas, ralentit et allonge la préparation des sorts ennemis.

**Carrys**
4. **Vesperine**, la chasseuse au long fusil. Passif : le cinquième tir sur la même cible fait plus mal et traverse. Balle chargée : prend l'effet de la matière qu'elle traverse. Roulade arrière et fumigène. Ultime : trépied, portée double, tirs qui traversent tout, immobile.
5. **Kazuro**, le ninja à lame courte. Passif : cadence qui monte. Clone d'ombre qui répète ses attaques, rappuyer échange les places. Parade. Ultime : la danse des lames.
6. **Saïko**, l'arbalétrière. Passif : carreaux qui rebondissent sur les murs. Volée en éventail. Crochet pour se percher. Ultime : carreau de foudre, huit rebonds.

**Pont**
7. **Elendrae**, l'alchimiste (mage). Trois fioles : feu, eau, vent. Jet de la fiole active. Changer de fiole : le prochain jet mélange les deux (vapeur, tornade de feu, bourrasque de pluie). Ultime : les trois fioles d'un coup. Elle glisse sur ses flaques. Plus tard : un objet donne une quatrième fiole, la foudre.
8. **Maestro Lux**, l'illusionniste (assassin). Passif : saute sans bruit et sans dégâts, premiers coups plus forts. Chapeau : lancé droit, rappuyer pour en ressortir, sinon il en sort au bout ; s'il touche un ennemi, il ressort dans son dos. Disparition avec leurre. Ultime : la boîte aux épées.
9. **Kaïren**, le passeur (support). Deux portails qu'il place où il veut ; tout y passe, amis et ennemis ; ils ne blessent pas. Sphère bleue, plus forte si elle passe par un portail. Ultime : un portail près de chaque allié, sortie autour de lui, deux secondes ; un ennemi peut s'y glisser ; tout se ferme s'il meurt.

**Grimpeurs**
10. **Kobaru**, le singe automate (assassin). Passif : grimpe partout, tombe sans mal, atterrissage d'autant plus fort que la chute est haute. Luciole mécanique qui éclaire (trois). Bond. Ultime : emporte un ennemi sur le mur et le lâche du toit.
11. **Zerio**, le funambule élastique (utilitaire). Passif : se balance de toit en toit. Fil de gomme : le seul qui ramène vers lui. Fil d'alarme tendu. Ultime : la fronde, catapulte un allié.
12. **Nimaë**, la chamane des toits (support). Passif : ce qu'elle révèle est marqué, l'équipe le blesse plus. Corbeau-esprit. Forme d'esprit, traverse les murs. Ultime : la traque.

**Fouilleurs**
13. **Oriax**, le télékinésiste (mage). Passif : fouille à distance. Projection de ce qui traîne, ou d'un pavé. Rempart de débris. Ultime : tempête de débris.
14. **Veyl**, l'ombre des ruelles (assassin). Passif : invisible dans les ruelles et les maisons, capture sans prévenir. Shuriken, balise de vision dans un mur (trois). Se téléporte à une balise. Ultime : l'exécution.
15. **Orsk**, l'architecte (utilitaire). Passif : ses ateliers se fortifient. Échafaudage qui bloque et sur lequel les alliés montent. Passerelle. Ultime : fait s'écrouler un bâtiment.

## Technique (décidé par Claude)
- Une position = x, z, y. Le monde = des sols (rectangles orientés, plats ou en pente) et des murs (boîtes avec bas et haut). Le sol sous les pieds est le plus haut sol à portée de pas. Bots : A* sur une grille à plusieurs étages.
- Simulation partagée à 20 pas/s, serveur autoritaire. Chaque équipe reçoit seulement ce qu'elle voit.
- Matières : zones circulaires avec hauteur, dessinées par trois couches de texture (rue, ville, pont).
- Personnages : TRELLIS.2 sur Kaggle (`mm-persos`), repli sur les modèles maison.
- Version en ligne pendant les travaux : commit 4947e184.
- [P] Caméra : les murs restent pleins, la caméra les contourne. Seul le mobilier (kiosque, colonne, arbre) s'ouvre d'une découpe nette quand il cache le perso. Plus de trame de points : le trait d'encre la rendait noire (corrigé le 24/12).
