# Protocole du test

**Version 1, 2026-12-29. Statut : validé avec ajustements. Écrit avant tout calcul de stratégie.**

Question : une optimisation qui tient compte de l'incertitude des volumes fait-elle mieux qu'une règle simple, une fois les volumes réels connus ?

## 1. Ce qui est réel, ce qui est supposé

| Réel | Supposé |
|---|---|
| Livraisons, volumes, prix, fabricants, pays | Contrats annuels, paliers, taux de remise, capacités |

- **Contrat (hypothèse de modélisation) :** acheteur central × groupe fabricant × année civile.
- **Limite à afficher avec chaque résultat :** on observe des livraisons depuis l'entrepôt, pas des achats au fabricant. Ces lignes n'ont pas de date de commande.
- **Tout gain est conditionnel aux paliers simulés.**

## 2. Périmètre et périodes

| Élément | Règle |
|---|---|
| Cas principal | `Direct Drop` + `From RDC`, au niveau du fabricant réel (`Manufacturing Site`) |
| Produit arbitrable en N | Au moins deux fabricants l'ont livré avant N. Hors Determine, marques, accessoires et prix ≤ 0,01 $ |
| Contrats de l'année N | Fabricants ayant déjà livré au moins un produit arbitrable avant N |
| Cumul annuel | Toute la valeur du fabricant, produits non arbitrables compris |
| Historique | Volumes et prix depuis 2007. 2006, incomplète, sert seulement à prouver une livraison passée |
| Réglages | Décisions 2009, 2010, 2011 et 2012 |
| Test final | Décisions 2013 et 2014, **une seule exécution** |

**Pourquoi 2009 :** sur le périmètre élargi, 54 % de la valeur de 2009 est déjà arbitrable, contre 50 à 66 % selon les années de 2008 à 2012. Sa faiblesse : une seule transition passée (2007 à 2008) pour estimer l'incertitude.

2013-2014 est une période « non utilisée pour les réglages », pas un test à l'aveugle : voir [decisions.md](decisions.md).

## 3. Décision et contraintes

La décision est une **part par produit et par fabricant**, comprise entre 0 et 70 %. Pour un produit, les parts totalisent 100 %. Le volume engagé vaut part × volume prévu, et le volume prévu est la moyenne des scénarios. Il n'y a pas de pénalité pour volume non atteint, en dehors de la remise perdue.

| Contrainte | Valeur | Justification |
|---|---|---|
| Part maximale par fabricant et par produit | 70 % | Proche de la part médiane observée du premier fabricant (68 %) |
| Capacité : hausse annuelle maximale du cumul d'un fabricant | × 1,6 | Proche du troisième quartile des hausses observées (× 1,57 ; 27 cas, 2008-2012) |
| Plancher de capacité pour un petit fabricant | 5 % de la dépense arbitrable prévue | Permet à un nouvel entrant d'exister |

- La capacité se mesure en valeur à prix constant (prix de décision), car des packs différents ne s'additionnent pas. Une hausse passée reflète la demande reçue, pas la capacité réelle : c'est une approximation.
- La capacité porte sur le cumul prévu, produits non arbitrables compris. Si ces derniers la dépassent déjà, le fabricant ne reçoit aucun volume arbitrable.

**Mêmes règles pour A, B, C et D :**

| Situation | Règle |
|---|---|
| La demande réelle s'écarte du prévu | Les parts décidées s'appliquent au volume réel. Pas de nouvelle décision en cours d'année |
| Au volume réel, un fabricant dépasse sa capacité | L'excédent est retiré de ses produits arbitrables au prorata, puis confié aux autres fabricants admissibles, du moins cher au plus cher au prix de décision, dans la limite de leur capacité. La part de 70 % peut alors être dépassée |
| Personne ne peut prendre l'excédent | Il reste chez le fabricant d'origine, et le montant est publié |
| Aucune décision ne respecte les contraintes | Toutes les capacités sont relevées par pas de 10 %, jusqu'à ce que A et l'optimisation aient une solution. Le relèvement est commun aux quatre stratégies et publié |

## 4. Stratégies

Toutes reçoivent les mêmes prix, les mêmes fabricants admissibles et les mêmes contraintes.

| | Stratégie | Règle |
|---|---|---|
| **A** | Règle simple | Produit par produit, du plus gros au plus petit : 70 % au meilleur prix remisé affiché, le reste au suivant. Le prix affiché suppose le palier le plus haut. Si la capacité est atteinte, on passe au suivant. |
| **B** | Volume moyen | Minimise le coût net pour la moyenne des scénarios |
| **C** | Scénarios | Minimise le coût net moyen sur tous les scénarios |
| **D** | Scénarios prudents | Minimise 50 % du coût moyen + 50 % de la CVaR 90 % (moyenne des 10 % pires scénarios) |

**Repère hors verdict : répartition historique.** Les parts réellement observées, avec les mêmes prix et les mêmes paliers simulés. Elle répondait à des contraintes que nous ne voyons pas (urgences, enregistrements locaux, appels d'offres) : un écart avec elle ne prouve pas une erreur des acheteurs.

- **C est la stratégie candidate.** B et D servent à comprendre le résultat. On ne choisira pas la meilleure des trois après coup.
- **Solveur :** HiGHS via `scipy.optimize.milp`, écart d'optimalité de 0,1 % au plus. L'écart atteint est publié pour chaque calcul. Un calcul qui n'y parvient pas est signalé, jamais accepté en silence.
- **Stabilité :** C est refaite avec 3 graines. Si le gain cumulé 2009-2012 en grille centrale varie de plus de 0,2 point, le nombre de scénarios est doublé, puis revérifié. Cela se fait avant le test final, jamais après.

## 5. Prix

**Pour décider :** dernier prix moyen connu fin N-1 pour chaque couple produit-fabricant, pondéré par les quantités.
- Les ventes par un distributeur sont écartées si une autre vente existe la même année. Sinon, le prix est gardé et signalé.
- Un prix plus ancien que N-1 est ramené à N-1 avec l'évolution médiane du produit chez les autres fabricants. Sans comparaison possible, il reste inchangé.

**Pour évaluer :** une seule table, identique pour toutes les stratégies.
- Prix réellement observé en N, s'il existe pour ce couple.
- Sinon, prix de décision corrigé de l'évolution médiane du produit entre N-1 et N chez les fabricants observés. Sans comparaison possible, il reste inchangé.

**Seconde lecture obligatoire :** le même résultat au prix de décision, pour isoler l'effet des volumes. La part du coût évaluée avec un prix estimé est publiée pour chaque stratégie.

**Biais connu :** on observe surtout les prix des fabricants choisis à l'époque. Les prix des autres sont estimés. Les incoterms ne sont pas corrigés.

## 6. Paliers simulés

- La remise s'applique à toute la valeur annuelle du fabricant dès qu'un seuil est atteint.
- **Référence :** cumul **historique observé** du fabricant en N-1, avec un plancher de 1 % de la valeur totale de N-1. Elle est identique pour toutes les stratégies. Ce n'est jamais le cumul qu'une stratégie aurait produit l'année précédente.
- **Seuils :** 1,0, 1,2 et 1,5 fois cette référence. Ils sont proches des quartiles des hausses observées (1,04, 1,21 et 1,57). Le palier du milieu est donc réellement incertain.

| Grille | Sous le 1er seuil | Seuil 1 | Seuil 2 | Seuil 3 |
|---|---|---|---|---|
| Prudente | 0 % | 1 % | 2 % | 3 % |
| **Centrale** | 0 % | 2 % | 3 % | 5 % |
| Forte | 0 % | 4 % | 7 % | 10 % |
| Témoin | 0 % | 0 % | 0 % | 0 % |

**D'où viennent ces taux :** ce sont des hypothèses. Ils s'inspirent d'exemples pédagogiques d'autres secteurs, pas d'une enquête ni du marché des antirétroviraux. **Le projet teste une méthode de décision. Il ne prétend pas que ces remises existaient.**

Deux constats vont même contre leur existence sur ce marché :
- dans nos données, à produit, fabricant et année identiques, doubler la taille d'une ligne ne change le prix que de -0,1 % ;
- [Waning et al., 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2704041/) ne détectent pas d'association entre volume et prix pour 19 formes d'antirétroviraux sur 24 (juillet 2002 à octobre 2007). Pour les 5 autres, les gros achats coûtaient 4 à 21 % de moins. L'étude porte sur des achats individuels, pas sur un cumul annuel.

Les taux sont les mêmes pour tous les fabricants. Les seuils varient, car ils dépendent du cumul de chacun.

## 7. Prévision et scénarios

**Références de prévision, par produit :**
1. dernière année ;
2. moyenne des deux dernières années ;
3. dernière année × croissance passée de l'ensemble des produits arbitrables, bornée entre 0,8 et 1,5.

La référence 1 est gardée par défaut. Une autre la remplace seulement si son erreur absolue pondérée (WAPE) est plus basse d'au moins 5 % en moyenne sur 2009-2012, et plus basse dans au moins 3 années sur 4. Aucun autre modèle ne sera essayé. Les volumes non arbitrables suivent la même méthode.

**Scénarios : 100 par décision, graine fixe.** Pour chaque scénario :
1. tirer une transition passée (par exemple 2009 à 2010), connue fin N-1 ;
2. tirer les pays avec remise, et garder ensemble tous les produits d'un même pays ;
3. calculer pour chaque produit le rapport entre volume réel et volume prévu sur ces pays ;
4. appliquer ce rapport à la prévision de l'année N.

Le rapport est borné entre 0,2 et 5 avant la correction de largeur. Si un produit a moins de trois pays dans la transition tirée, on utilise le rapport de l'ensemble des médicaments. Tirer des pays entiers conserve le lien entre produits et pays.

**D'où vient l'incertitude :**
- surtout des différences **entre pays et produits**, nombreuses ;
- très peu des chocs **entre années** : 1 transition pour 2009, 4 pour 2012, 5 ou 6 pour le test. Un choc commun jamais vu ne sera pas représenté.
- Elle est très large : de 2009 à 2012, la moitié des volumes par produit a évolué hors de l'intervalle × 0,73 à × 2,38.

**Correction de largeur :** le rapport devient 1 + largeur × (rapport - 1), sans descendre sous zéro, avec une largeur de 1, 1,5 ou 2. On retient la plus petite valeur pour laquelle l'intervalle à 80 % contient au moins 70 % des volumes réels de 2009-2012. Si aucune n'y parvient, on garde 2 et on l'écrit.

**Seuls réglages permis :** la référence de prévision et la largeur. Aucun ne regarde le gain des stratégies.

## 8. Produits particuliers

| Cas | Traitement |
|---|---|
| Produit nouveau en N, ou non arbitrable fin N-1 | Pas de décision. Achat réel repris à l'identique pour toutes les stratégies, et compté dans le cumul du fabricant réel |
| Produit arbitrable dont la prévision est nulle | Pas de décision, comme un produit nouveau |
| Produit arrêté (volume réel nul en N) | La décision reste ; le volume est nul et le palier peut être manqué |
| Fabricant inconnu | Hors arbitrage et hors cumul ; valeur publiée |
| Nouveau fabricant en N sur un produit arbitrable | Non admissible en N ; son volume est réparti selon les stratégies |
| Prix ≤ 0,01 $ | Hors calcul ; quantité publiée |

## 9. Mesures

**Mesure principale : gain obtenu de C face à A**, en % du coût net de A et en M$, sur 2013 et 2014 cumulées, grille centrale. Le coût porte sur tous les contrats, volumes non arbitrables compris.

| Mesure | Définition |
|---|---|
| Gain promis | Gain face à A calculé au moment de décider, avec les volumes et prix prévus |
| Gain obtenu | Le même gain avec les volumes réels et la table de prix d'évaluation |
| **Écart de promesse** | Gain promis - gain obtenu, en points et en M$ |
| Paliers visés et atteints | Palier au volume prévu contre palier au volume réel, par contrat |
| Pires cas | Coût moyen des 10 % pires scénarios, et pire année réelle |
| Couverture | Part de la valeur totale soumise à décision |

Tout est publié par année et par grille.

**Mesures d'explication, désignées à l'avance :**

| Mesure | Ce qu'elle montre |
|---|---|
| C face à B | Valeur de la prise en compte de l'incertitude |
| Décomposition du gain | Gain = écart de coût avant remise + écart de remise obtenue |
| Cas témoin sans remise | Toutes les stratégies refaites avec des taux nuls. Ce qui reste vient des prix et des contraintes, pas des paliers |
| Petits fabricants | Part de l'écart de remise venant des fabricants dont le cumul N-1 est inférieur à 5 M$ |
| Prix estimés | Part du coût évaluée avec un prix estimé |

**Règle de langage :** on ne parle de réussite des paliers que si l'écart de remise est positif et si le gain dépasse celui du cas témoin. On ne parle de réussite des scénarios que si C bat B.

**Plafond :** gain face à A d'une décision qui connaît les vrais volumes de N, mais décide avec les prix connus fin N-1. Un second plafond, à titre d'information, connaît aussi les prix d'évaluation. Le premier sert de critère d'arrêt.

## 10. Sensibilités

Une seule modification à la fois, sur la grille centrale, avec les quatre stratégies.

| Sensibilité | Règle |
|---|---|
| Direct Drop seul | Volumes, cumuls et historique limités à `Direct Drop` |
| Même pays | Un fabricant ne sert un pays que s'il y a déjà livré ce produit. Les volumes des pays ayant moins de deux fabricants admissibles sont repris à l'identique |
| Seuils en dollars | Mêmes seuils pour tous : quartiles (25, 50 et 75 %) des cumuls N-1 des fabricants sous contrat |
| Prix estimés ± 5 % | Les prix d'évaluation estimés, et eux seuls, sont augmentés puis baissés de 5 %. Les décisions ne changent pas |
| FDA | Admissible si l'autorisation, provisoire ou complète, date d'au moins 30 jours avant le 31 décembre N-1. Un fabricant autorisé, déjà présent dans les données mais jamais vu sur ce produit, reçoit le prix connu le plus élevé du produit |
| Achat d'entrepôt 6 mois avant la livraison | Les lignes `From RDC` sont datées 6 mois plus tôt. Le cas principal vaut 0 mois |
| Sans limite de capacité | La contrainte × 1,6 est retirée |
| Substitution OMS | 15 % puis 30 % du volume **prévu** passe des traitements remplacés aux traitements recommandés, un pack pour un pack, au prorata des volumes prévus des seconds. Produits pour adultes seulement |

**FDA :** le délai de 30 jours est une marge de prudence, car la date exacte de mise en ligne n'est pas connue.

**Achat décalé de 6 mois :**
- une livraison du premier semestre de l'année suivante compte comme un achat de l'année ;
- en réglage, 2012 est donc exclue, car il faudrait lire 2013 ;
- au test final, il faut lire les lignes `From RDC` de janvier à juin 2015, pour cette sensibilité seulement ;
- l'acheteur connaît ses commandes passées fin N-1, même si nous ne les observons qu'à la livraison. Lire ces lignes n'est donc pas une fuite, sous cette hypothèse.

**OMS :**
- la recommandation de novembre 2009 sert à partir de la décision 2010 : de la stavudine vers le ténofovir ou la zidovudine ;
- celle de juin 2013 sert à partir de la décision 2014 : vers la combinaison ténofovir + lamivudine + éfavirenz ;
- les taux de 15 % et 30 % sont des **hypothèses**, pas des mesures ;
- **seul un résumé du document de 2009 a été lu**, l'original étant inaccessible.

## 11. Contrôle des fuites

- La fonction de décision reçoit une table déjà coupée au 31 décembre N-1. Elle n'a pas accès à la suite.
- **Test de perturbation :** modifier toutes les données à partir de N ne doit changer aucune décision de l'année N.
- Toute donnée externe porte une `date_disponibilite`. Une ligne sans date, ou publiée après le 31 décembre N-1, provoque une erreur.
- Le chargement s'arrête à 2012 par défaut.
- **Limite :** les constantes de ce protocole (70 %, × 1,6, seuils) ont été choisies en regardant 2007-2012. Les résultats de 2009-2012 sont donc optimistes et seront présentés comme des réglages, jamais comme une preuve.

## 12. Lecture du résultat, fixée à l'avance

Sur 2013-2014 cumulées, stratégie C face à A :

| Verdict | Conditions |
|---|---|
| **Gain utile** | Gain obtenu d'au moins 1 % en grille centrale, **et** positif chacune des deux années, **et** positif avec les grilles prudente et forte |
| **Échec** | Perte d'au moins 1 % en grille centrale, **ou** perte les deux années |
| **Résultat nul** | Tous les autres cas |

- **Fiabilité de la promesse,** jugée à part : bonne si l'écart de promesse de C est d'au plus 1 point, mauvaise au-delà. On compare aussi l'écart de B et celui de C.
- **Fragilité :** si une sensibilité inverse le signe du gain, le verdict est suivi de « fragile », avec le nom de la sensibilité.
- **Pourquoi 1 % :** c'est un seuil d'utilité pratique. En dessous, le gain ne justifierait pas l'effort de mise en place, et il serait noyé dans l'incertitude sur les prix. Ce n'est pas un seuil statistique.
- Un résultat nul ou un échec sera publié comme tel, au même endroit et avec la même visibilité.
- Deux années ne permettent ni test statistique ni conclusion générale. Aucun intervalle de confiance ne sera affiché sur le gain.

## 13. Contrôle avant le test final

- Plafond cumulé 2009-2012 **inférieur à 1 %** en grille centrale : le test final n'est pas lancé et une suite est proposée.
- Plafond **d'au moins 1 %** : les résultats 2009-2012 sont présentés comme optimistes, car ces années ont servi aux choix.
- Aucune hypothèse ne change après la lecture de ces gains. Une erreur de code corrigée est consignée avec le résultat avant et après.

## 14. Exécution unique

1. À la fin de 2B, le code, les paramètres et ce protocole sont figés par l'étiquette Git locale `protocole-v1`.
2. Le test final demande une option explicite. Il écrit le numéro du commit et l'empreinte des données, puis refuse de se relancer.
3. **Si une erreur de code est découverte après coup :** les deux résultats, avant et après correction, sont publiés avec l'explication. Un changement de paramètre n'est pas une correction.
4. D'ici là, aucun calcul sur 2013-2014, même descriptif.
