# Plan de contrôles contre les erreurs

Écrit le 2026-12-29, avant l'étiquette `protocole-v1` et avant tout gain sur volumes réels. But : essayer de réfuter nos résultats. Un contrôle n'est jamais supprimé ni assoupli parce qu'il échoue. Aucun ne lit 2013-2014.

**Statuts :** réussi, échoué, non concluant (trop peu d'observations pour trancher).

**Blocage :** un échec aux contrôles 2, 3, 4 ou 8 arrête la suite. Un échec ailleurs est affiché à côté du résultat, avec son effet chiffré. Après l'étiquette, seule une erreur de code démontrée par un test se corrige, avec les résultats avant et après.

## A. Avant l'étiquette

| N° | Contrôle | Erreur recherchée | Attendu | Alerte | Si échec |
|---|---|---|---|---|---|
| 1a | Lignes, valeur et quantités avant et après chaque rattachement et chaque partage | Jointure qui duplique ou perd | Totaux identiques | Tout écart | Corriger |
| 1b | Un seul dosage, une seule forme et un seul conditionnement par produit | Prix d'unités différentes | Une seule combinaison | Tout écart | Corriger |
| 1c | Périmètre arbitrable sans les doublons possibles, puis sans les prix atypiques | Résultat porté par des anomalies | Peu d'effet | Plus de 1 % d'une année | Afficher l'effet |
| 2a | Données de N et après fortement modifiées | Fuite temporelle | Décision identique | Toute différence | **Bloquer** |
| 2b | Même test séparé : prix, éligibilité, seuils, capacités, scénarios | Fuite dans un seul élément | Élément identique | Toute différence | **Bloquer** |
| 3a | Scénarios tous égaux à la prévision | B et C calculés différemment | Même coût | Écart > écart du solveur | **Bloquer** |
| 3b | Ni remise ni capacité contraignante | Idem | Même coût espéré | Écart > écart du solveur | **Bloquer** |
| 3c | Remises augmentées, puis contraintes assouplies | Modèle mal posé | Coût optimal jamais plus élevé | Hausse > écart du solveur | **Bloquer** |
| 3d | Cas synthétique avec piège près d'un seuil | C n'apporte rien là où elle devrait | C moins chère que B sur nouveaux tirages | Gain ≤ 0 | **Bloquer** |
| 3e | Cas synthétique stable | C gagne sans raison | Gain de C proche de zéro | Plus de 0,1 % | **Bloquer** |
| 4a | Coût réécrit à part, sans le code principal | Erreur de calcul du coût | Même coût | Écart > 0,01 % | **Bloquer** |
| 4b | Solution du solveur recalculée | Contrainte violée, coût annoncé faux | Contraintes respectées, même coût | Écart > 0,01 % | **Bloquer** |
| 5 | Au moins 6 erreurs introduites une par une | Tests trop faibles | Chaque erreur fait échouer un test | Une erreur non détectée | Ajouter le test |
| 6a | Biais et erreur : total, produit, pays. Couverture P10-P90 : total et produit | Prévision ou scénarios faux | Biais faible, couverture proche de 80 % | Biais > 10 %, couverture hors 70-90 % | Afficher |
| 6b | Dépendance entre produits : historique contre scénarios | Risques communs sous-estimés | Corrélations moyennes proches | Écart > 0,2 | Afficher |
| 7a | Prix connus cachés puis estimés, 2009-2012 | Prix d'évaluation biaisés | Biais faible | Biais > 2 % | Afficher |
| 7b | Erreur de prix des fabricants choisis contre non choisis | Malédiction du gagnant | Erreurs semblables | Écart > 2 points | Afficher |

**Précisions :**
- 5 : les erreurs sont introduites dans une copie temporaire du code, jamais dans le dossier du projet. `git diff` confirme ensuite que rien n'a changé.
- 6a : les scénarios décrivent des volumes par produit, tous pays réunis. La couverture par pays n'est donc pas définie ; seuls le biais et l'erreur le sont.
- 6 : les observations couvrent quatre années de décision. Cela ne suffit pas pour valider finement un calibrage.

**Résultats obtenus avant l'étiquette (données jusqu'en 2012, aucun gain) :**

| N° | Obtenu | Statut |
|---|---|---|
| 1a | Aucun écart sur 12 totaux | Réussi |
| 1b | Une seule combinaison par produit | Réussi |
| 1c | Au plus 0,72 % d'une année : un doublon possible de 1,12 M$ en 2012 | Réussi |
| 2a, 2b | Décision A et B identiques, ainsi que chaque entrée du calcul, de 2009 à 2012 | Réussi |
| 3a à 3e | Tous les cas connus sont retrouvés | Réussi |
| 4a, 4b | Écart inférieur à 0,0001 % de 2009 à 2012 | Réussi |
| 5 | 11 erreurs sur 11 détectées. Au premier passage, deux ne l'étaient pas (jointure dupliquée, mauvais conditionnement) : un test a été ajouté | Réussi après ajout |
| 6a | Biais total de -4 à -41 % selon l'année, couverture de 72 % | Échoué sur le biais, dans la zone 70-90 % pour la couverture |
| 6b | Écart de corrélation d'au plus 0,07 | Réussi |
| 7a | Biais pondéré de +2,05 % sur 145 prix cachés | **Échoué** de peu |
| 7b | -2,3 % pour le fabricant le moins cher, +4,2 % pour les autres, soit 6,6 points | **Échoué** |

**Conséquence de 7 :** un fabricant qui paraît le moins cher l'est en réalité un peu moins que prévu. Une stratégie qui cherche les bas prix peut donc sembler meilleure qu'elle n'est. La part du coût évaluée avec un prix estimé et la sensibilité à ± 5 % seront lues avec ce constat.

**2a, 2b :** pour C et D, le solveur reçoit exactement les mêmes entrées dans les deux cas. La décision n'a pas été recalculée, faute de temps, car elle ne dépend que de ces entrées.

## B. Après l'étiquette, avec les gains 2009-2012

| N° | Contrôle | Erreur recherchée | Attendu | Alerte | Si échec |
|---|---|---|---|---|---|
| 8a | Décision parfaite contre A, B, C, D et le repère historique | Erreur d'optimisation ou d'évaluation | La parfaite n'est jamais plus chère | Plus chère au-delà de l'écart du solveur | **Bloquer** |
| 8b | Somme des gains par produit (prix de base) et par fabricant (remise) | Décomposition fausse | Égale au gain total | Écart > 0,01 % du coût | **Bloquer** |
| 9a | Retrait d'un pays, d'un fabricant, de chacun des 10 plus gros produits | Résultat porté par un seul cas | Signe stable | Signe changé ou moitié du gain perdue | Afficher |
| 9b | Rééchantillonnage des pays, 2 000 tirages, intervalle à 90 % | Résultat dépendant de quelques pays | Intervalle du même signe | Intervalle contenant zéro | Afficher |
| 10 | Trop beau pour être vrai | Erreur cachée | Aucun déclencheur | Gain > 5 %, gain > remise maximale, C gagnante partout, ou plus de la moitié du gain portée par un produit, un fabricant ou des prix estimés | Enquête à la main |
| 11 | Compte de toutes les comparaisons | Choix après coup | Toutes publiées | Une comparaison absente | Compléter |

**Précisions :**
- 8a : la comparaison se fait aux mêmes prix d'évaluation et aux mêmes paliers. Une fois exécutée au volume réel, une stratégie peut dépasser 70 % ou sa capacité (§ 3 du protocole). La décision parfaite reçoit alors, pour ce contrôle seulement, les mêmes tolérances. Le repère historique ne respecte aucune de ces contraintes et peut utiliser un fabricant non admissible : il est comparé à titre indicatif et ne bloque pas.
- 9a : pour un pays ou un produit, les parts décidées sont gardées ; volumes, cumuls et seuils sont recalculés sans lui. Pour un fabricant, les décisions sont refaites sans lui, car ses volumes doivent aller ailleurs.
- 9b : décisions fixées, mêmes tirages pour toutes les stratégies, seuils et paliers recalculés à chaque tirage. Un pays tiré l'est pour les quatre années. **Cet intervalle décrit la variation entre pays, pas entre années.** Aucun résultat ne sera dit « statistiquement significatif ».
- 11 : seule la mesure principale décide du verdict.

## C. Relecture indépendante

Un sous-agent qui n'a pas écrit le code reçoit le protocole, le code et les données jusqu'en 2012, sans nos conclusions. Sa mission est de trouver des erreurs. Ses critiques sont rapportées telles quelles, avec une réponse à chacune.
