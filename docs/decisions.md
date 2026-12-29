# Journal des décisions

Statuts : **validée** (accord explicite), **retenue** (option prudente choisie par défaut, modifiable) ou **à valider**.

| N° | Date | Sujet | Décision | Raison | Statut |
|---|---|---|---|---|---|
| 1 | 2026-12-29 | Python | Version 3.12 dans `.venv` | La commande `python` par défaut du poste est trop ancienne. | Validée |
| 2 | 2026-12-29 | Année d'un achat | Année de `Delivered to Client Date` | Champ toujours rempli. | Validée |
| 3 | 2026-12-29 | Produit comparable | Même description, dosage, forme et conditionnement | L'incoterm est signalé à part. | Validée |
| 4 | 2026-12-29 | Données réelles | `data/` et `outputs/` hors de Git, ainsi que tout CSV, Excel, Parquet ou PBIX, sauf `demo/*.csv` | Licence à confirmer. | Validée |
| 5 | 2026-12-29 | Identité des fournisseurs | Table de correspondance relue. Jamais de fusion entre distributeur et fabricant. Abbott (diagnostic) et AbbVie (médicaments) séparés. Aucun rachat postérieur à la décision. Dans le doute, séparé et signalé. | Un mauvais regroupement fausse le cumul annuel. | Validée ; table à relire |
| 6 | 2026-12-29 | Concurrence | Jugée sur le fabricant réel. Arbitrable en année N si au moins deux fabricants ont déjà livré le produit avant N. Determine toujours exclu. Le volume exclu compte dans le cumul du fournisseur qui facture. Sensibilité : même pays. | Plusieurs vendeurs ne font pas plusieurs fabricants. | Validée |
| 7 | 2026-12-29 | Contrat | Un groupe fournisseur × une année civile, volume engagé par produit, palier sur la valeur annuelle totale du fournisseur, tous produits directs confondus. **C'est une hypothèse de modélisation : le fichier ne contient aucun contrat.** | Maille de la remise annuelle. | Validée |
| 8 | 2026-12-29 | Produits de marque | Exclus de l'arbitrage même si deux sites les fabriquent. La marque sert seulement à exclure, jamais à prouver une concurrence. | Viread chez Gilead et Aspen, ou Clearview chez Chembio et Inverness : même marque, pas deux offres concurrentes. | Retenue |
| 9 | 2026-12-29 | Prix symboliques | Prix du pack ≤ 0,01 $ : ligne gardée, mais exclue des comparaisons de prix et de l'arbitrage | Dons ou prix nominaux. | Retenue |
| 10 | 2026-12-29 | Étape « produits comparables » | Hors accessoires et prix symboliques, fabricant identifié, produit déjà livré en direct avant N | Sans historique, ni prix ni volume de référence. 2006 vaut donc zéro par construction. | Retenue |
| 11 | 2026-12-29 | Prix-volume-mix | Calcul par sous-classe puis somme. Produits nouveaux, arrêtés et prix symboliques à part. | Un pack de 100 tests et un flacon de 60 comprimés ne s'additionnent pas. | Validée, seule définition du projet |
| 12 | 2026-12-29 | Standard Diagnostics | Séparé d'Inverness, qui en détient la majorité depuis février 2010 | Sans effet sur l'arbitrage : aucun test n'est arbitrable. | Validée |
| 13 | 2026-12-29 | Tables de correspondance | Hors de Git jusqu'à la phase 5. Les données de démonstration auront leur propre table synthétique. | Un clone doit fonctionner sans données réelles. | Validée |
| 14 | 2026-12-29 | Périmètre principal | `Direct Drop` + `From RDC`, au niveau du fabricant. `Direct Drop` seul en comparaison. **Décidé avant tout test, sur des données jusqu'en 2012.** Remplace le périmètre initial. | `Direct Drop` seul mélange la demande et le choix du circuit. | Validée |
| 15 | 2026-12-29 | Contrat (remplace le n° 7) | Acheteur central × groupe fabricant × année civile, limité aux fabricants ayant au moins un produit arbitrable. Le non-arbitrable compte dans le cumul. **Hypothèse de modélisation.** | Suit le nouveau périmètre. | Validée |
| 16 | 2026-12-29 | Données externes | FDA en sensibilité, OMS en scénarios hypothétiques, budgets PEPFAR écartés. Voir [l'étude](donnees_externes.md). | Dates de publication des budgets introuvables. | Validée |
| 17 | 2026-12-29 | Abbott (diagnostic) | Revendeur de Determine, confiance moyenne | Determine a été cédé à Inverness en juin 2005. | Validée |
| 18 | 2026-12-29 | Aspen | Fabricant réel lu ligne par ligne dans `Manufacturing Site` | Aspen revend aussi Janssen et GSK. | Validée |
| 19 | 2026-12-29 | Années de réglage | Décisions 2009 à 2012, historique depuis 2007 | 2009 est assez couverte sur le périmètre élargi. | Retenue, selon la règle fixée |
| 20 | 2026-12-29 | Fermeture de 2013-2014 | Le chargement s'arrête à 2012 par défaut. Le contrôle des repères, qui lit toutes les années, est désactivé jusqu'à la phase 2C. | Aucun calcul, même descriptif, avant le test unique. | Retenue |
| 21 | 2026-12-29 | Protocole | [protocole_test.md](protocole_test.md), version 1 | Écrit avant tout calcul de stratégie. Ajustements demandés intégrés avant le code. | Validée |
| 22 | 2026-12-29 | Taux de remise | Grilles 1/2/3, 2/3/5 et 4/7/10 %, identiques pour tous les fabricants | Exemples pédagogiques d'autres secteurs. On teste une méthode, pas l'existence de ces remises. | Validée |
| 23 | 2026-12-29 | Mesures agrégées du protocole | Gardées dans Git en local, à lister avant toute publication | Licence à confirmer. | Validée |
| 24 | 2026-12-29 | Arrêt de la phase 2B | Trois points du protocole corrigés (n° 25 à 27). **Constatés et décidés sans avoir vu aucun gain** : seuls ont été regardés les volumes, les capacités, les temps et les écarts du solveur, jusqu'en 2012. | Ils étaient inapplicables en pratique. | Validée |
| 25 | 2026-12-29 | Scénarios recentrés | Rapports divisés par leur moyenne, avec contrôle de la médiane et plafonnement si besoin | La moyenne des scénarios valait 2,3 à 2,7 fois la dernière année. | Validée |
| 26 | 2026-12-29 | Règle A | Produits ayant le moins de fabricants admissibles d'abord, puis les plus gros. Relèvement commun à A, B, C et D. | Dans l'ordre précédent, A se bloquait. | Validée |
| 27 | 2026-12-29 | Nombre de scénarios | 50 au départ. Stabilité mesurée sur 2 000 nouveaux scénarios, écart de coût d'au plus 0,2 %. | À 100, l'écart de 0,1 % n'était pas atteint en 5 à 6 minutes. | Validée |
| 28 | 2026-12-29 | Largeur | Couverture la plus proche de 80 %, au lieu de la plus petite largeur atteignant 70 % | Demande de se rapprocher de 80 %. Des couvertures provisoires avaient été vues, aucun gain. | Retenue |
| 29 | 2026-12-29 | Contrôles contre les erreurs | [plan_controles.md](plan_controles.md) | Chercher à réfuter nos propres résultats. | Validée |
| 30 | 2026-12-29 | Prévision | « Dernière année » gardée. WAPE moyen par produit : 0,46, contre 0,49 (moyenne de deux ans) et 0,59 (tendance). Biais de -4 % à -41 % selon l'année. | Aucune autre référence ne remplit la règle écrite. | Appliquée |
| 31 | 2026-12-29 | Largeur | 2, la plus grande permise. Couverture P10-P90 : 72 %, sous la cible de 80 %. | La plus proche de 80 % parmi 1 ; 1,5 et 2. Les scénarios restent trop étroits. | Appliquée |
| 32 | 2026-12-29 | Plafonnement des rapports | Déclenché par 2010 (médiane 0,73) et 2012 (0,89), appliqué une fois à toutes les années. **Presque sans effet** : les médianes restent à 0,73 et 0,89. | Le percentile 95 de l'historique vaut 5, soit la borne déjà en place. La règle ne prévoit qu'une application : aucune autre correction ajoutée. Limite à afficher. | Appliquée |
| 33 | 2026-12-29 | Nombre de scénarios | 50 confirmé. Écart de coût entre 3 graines : au plus 0,11 % (2012), pour 0,2 % permis. Écart prouvé du solveur : au plus 0,20 %. | Fixé avant tout gain sur volumes réels. | Appliquée |
| 34 | 2026-12-29 | Prix estimés | Les contrôles 7a et 7b ont échoué. Méthode et seuils inchangés, effet affiché à côté des résultats. | Le plan demande d'afficher, pas d'ajuster après coup. | Appliquée |
| 35 | 2026-12-29 | **Critère d'arrêt atteint** | Plafond 2009-2012 en grille centrale : **0,63 %** (3,75 M$ sur 593,6 M$), sous le seuil de 1 %. Le test final n'est pas lancé. Les gains de B, C et D sur volumes réels n'ont pas été calculés. | Règle écrite avant le calcul (§ 13 du protocole). Coût vérifié par le calcul indépendant. | Validée, verdict définitif |
| 36 | 2026-12-29 | Fin de 2B à titre descriptif | Gains, contrôles, sensibilités et tests ajoutés, tous marqués « exploratoire, après verdict » | Comprendre le résultat sans le modifier | Validée |
| 37 | 2026-12-29 | Sensibilité « même pays » | B seule. C et D non calculées. | Jusqu'à 94 décisions au lieu de 20 : le solveur dépasse sa limite de temps. | Retenue |
| 38 | 2026-12-29 | Méthodes publiées | [Huit références](methodes.md) appliquées au résultat | Demande de vérifier la méthode, les tests et la conclusion | Validée |
| 39 | 2026-12-29 | Périmètre | Excel, Power BI, 5 slides, dépôt propre. Plateforme, API et jumeau numérique refusés. | Faire simple. | Validée |
| 40 | 2026-12-29 | Provenance | Cinq étiquettes sur chaque chiffre affiché ; un mélange prend la plus fragile : simulé, prédit, externe, calculé, observé | Ne jamais montrer un chiffre simulé comme observé. | Validée |
| 41 | 2026-12-29 | Affichage des prix estimés | Une fourchette et le nombre d'observations. Bornes P5-P95 du contrôle 7 proposées. | Un seul chiffre cacherait l'erreur mesurée. | Validée |
| 42 | 2026-12-29 | Délais de livraison | Phase 4, jusqu'en 2012, `Direct Drop` et `From RDC` séparés, pas de rang sous 30 lignes, descriptif seulement | Un retard d'entrepôt n'est pas un retard du fabricant. | Validée |
| 43 | 2026-12-29 | Version 2 | GPRM et préqualification OMS [notés](v2.md), non développés | Hors du périmètre. | Validée |
| 44 | 2026-12-29 | Conseil sur les prix | Clause de révision et nouvelle demande de prix, pas de prix figé | Les prix baissaient de 4,5 % par an en médiane, à produit et fabricant identiques (2009-2012). | Validée |
| 45 | 2026-12-29 | Règle de réponse du simulateur | « Oui » si, pour tous les prix testés, le gain moyen est positif et l'effort augmente les chances d'atteindre le palier. « Non » si ce n'est vrai pour aucun. Sinon, demander un devis. | Sans la seconde condition, un concurrent plus cher donnerait « Oui » même si le palier est hors d'atteinte. | Validée |
| 46 | 2026-12-29 | Classeur public | Seul fichier Excel suivi par Git. Exemple inventé, fourchette de ± 20 % SIMULÉ comprise. | Les coefficients réels et le nombre 145 sont retirés : aucun chiffre réel dans `demo/`, un test le vérifie. | Validée |
| 47 | 2026-12-29 | Mix dans Power BI | **Annulée.** Elle sortait les changements de fabricant de l'effet prix et réunissait volume et mix. Retour à la décision 11 partout. | Deux définitions donnaient deux récits de 2012. Voir [le détail](pages_powerbi.md). | Annulée |
| 48 | 2026-12-29 | Sécurité par pays | Paliers et résultats de l'étude masqués au rôle `Pays` | Un seuil ou un total de contrat porte sur tous les pays et révélerait leurs achats. | Validée |
| 49 | 2026-12-29 | Source Power BI | Un paramètre choisit la démonstration ou les données réelles. Une année après 2012 bloque l'actualisation. | 2013-2014 restent fermées. | Validée |
| 50 | 2026-12-29 | Contrat « proche » | Il manque au plus 15 % des achats de l'année. Paramètre visible sur la page, étiqueté comme hypothèse. | Même règle que le classeur. | Validée |
| 51 | 2026-12-29 | Page Risque publique | Résultats d'étude inventés, SIMULÉ, avec « Résultat réel : voir le README » | Aucun chiffre réel dans `demo/`. | Validée |
| 52 | 2026-12-29 | Noms du catalogue | Produits et fabricants visibles par tous les pays, sans montant | Limite acceptée. | Validée |

**Limite à afficher partout :** on observe des livraisons depuis l'entrepôt, pas des achats au fabricant, et ces lignes n'ont pas de date de commande.

## Transparence sur la période 2013-2014

Cette période est **« non utilisée pour les réglages »**. Ce n'est **pas un test à l'aveugle** :

- des statistiques descriptives de 2013 et 2014 ont été vues lors du choix du jeu de données, avant ce projet ;
- le 2026-12-29, pendant le cadrage, l'assistant a calculé sur toutes les années, 2013 et 2014 comprises, le nombre de lignes, la valeur, le nombre de fournisseurs, de produits et de pays, et la part de la valeur dont le produit avait déjà un ou plusieurs fournisseurs ;
- pendant la phase 1, les contrôles de qualité ont porté sur toutes les années. Ils ont affiché quelques lignes de 2013 et 2014 : doublons, prix nuls ou atypiques, noms des fournisseurs et des sites.

Aucune stratégie, prévision ou remise n'a été évaluée sur ces années. Les analyses métier s'arrêtent à 2012 : le code refuse toute donnée postérieure, et un test le vérifie.
