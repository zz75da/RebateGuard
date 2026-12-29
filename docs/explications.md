# Registre des explications

**Règle :** une explication est « prouvée » si un calcul reproductible la montre sur nos données. Sinon, c'est une « hypothèse » ou un point « non expliqué ». « Prouvé » qualifie ici un calcul, jamais une loi générale.

**Verdict, définitif :** critère d'arrêt atteint, 0,63 %. Le test final 2013-2014 n'est pas lancé. Sauf le plafond officiel, tout ce qui suit est **exploratoire, après verdict**. Aucune analyse n'a lu 2013-2014.

Les résultats sont dans `outputs/phase2b/` (dossier `exploratoire/` pour le reste), hors de Git. Montants en millions de dollars (M$).

## 1. Ce qui n'est pas expliqué, ou seulement supposé

| Point | Ce que l'on sait | Statut |
|---|---|---|
| Pourquoi C finit derrière B en grille centrale (0,42 %, fragile, contre 0,59 %, ce dernier changeant de signe sans certains produits ou fabricants) | Dans le modèle, C n'avait presque rien à gagner sur B : de -0,02 à +0,06 % selon l'année (prouvé, `methode_information.csv`). L'écart observé, 1,0 M$, est proche de la précision du solveur. Piste : le hasard des volumes et des prix réels | **Hypothèse** pour le signe de l'écart |
| Effet, sur C et D, des dépassements de capacité ignorés dans leurs scénarios | Signalé par le relecteur | **Non expliqué** |
| Pourquoi les prix baissent entre la décision et l'achat | On mesure la baisse, pas sa cause : -4,5 % par an en médiane à produit et fabricant identiques, -11,4 % en pondérant par les achats, 2009-2012 (`evolution_prix.csv`) | **Non expliqué** |
| Pourquoi retirer le Rwanda ou Haïti annule le gain | On constate -0,16 % et -0,07 % | **Non expliqué** |
| Prix réels des fabricants jamais choisis | Aucune observation. On ne peut que donner des bornes | **Non expliqué** |
| Existence de telles remises sur ce marché | Aucun contrat dans les données | **Hypothèse** de départ |

## 2. Le résultat officiel et ses deux variantes

**Ce que mesure le 0,63 % :** surtout l'effet d'optimiser au lieu d'appliquer la règle simple. B, une optimisation qui ne connaît rien d'avance, gagne déjà 0,59 %. Connaître les volumes n'ajoute que **0,04 point**.

**Ce 0,59 % n'est pas stable.** Sans l'éfavirenz, la névirapine, Hetero ou Strides, il devient négatif (de -0,07 à -0,60 %). Aucun des 39 pays, retiré seul, ne change le signe. *Contrôle 9a appliqué à B : `controle_9a_B.csv`.*

**Hypothèse de départ :** décider avec des scénarios de volume devait faire mieux. Elle n'est **pas confirmée** sur ces données et avec ces remises : C gagne 0,42 % (fragile), moins que B. Cela ne dit pas qu'elle est fausse en général.

| Comparaison, grille centrale, 2009-2012 | Gain face à A | |
|---|---|---|
| **Officiel** | **0,63 %** | 3,75 M$ |
| (a) A respecte les mêmes capacités que le plafond | 0,46 % | 2,71 M$ |
| (b) Le plafond a droit au même dépassement que A | 0,75 % | 4,43 M$ |

Les trois sont sous 1 %. Le verdict vient de la première ligne et ne dépend pas des deux autres.

**Vérification :** à prix, volumes et contraintes identiques, le plafond ne coûte jamais plus que A, dans les 16 cas (4 années × 4 grilles) et pour trois versions du test. *Prouvé : `exploratoire.py`, fonction `equite`, fichier `equite.csv`.*

**Attention au mot « plafond » :** ce n'est pas un maximum. Cette décision connaît les volumes, mais pas les prix. B, qui ne connaît ni les uns ni les autres, fait mieux en 2009 et en 2012. Le contrôle 8, tel qu'il s'appliquait au plafond, est donc noté **échoué**.

### La variante (b) en deux étapes

| M$ | 2009 | 2010 | 2011 | 2012 | Cumul |
|---|---|---|---|---|---|
| Avantage du plafond, aux prix de décision | 1,49 | 2,21 | 2,22 | 3,19 | **9,11** |
| Effet des prix qui changent | -0,43 | -0,11 | -1,78 | -2,35 | **-4,68** |
| **Gain obtenu** | 1,06 | 2,10 | 0,44 | 0,84 | **4,43** |
| Avantage aux prix de décision, en % | 1,69 | 1,53 | 1,18 | 1,45 | **1,42** |
| Gain obtenu, en % | 1,32 | 1,63 | 0,24 | 0,41 | **0,75** |

Aux prix de décision, l'avantage est de 1,42 % du coût de A à ces mêmes prix (1,5 % si on le rapporte aux 593,6 M$). Il dépasse 1 %, **mais ce n'est pas un gain obtenu** : les achats se paient aux prix de l'année. *Prouvé : `robustesse.py`, `effet_prix`, `effet_prix_etapes.csv`.*

**D'où viennent les -4,68 M$ ?** Des achats (-5,16) et des remises (+0,48).
- **Trois produits font 5,1 des 5,2 M$ perdus sur les achats :** éfavirenz 600 mg (-2,56), lamivudine/ténofovir 300/300 mg (-1,58), lamivudine/névirapine/zidovudine (-0,98).
- **Côté fabricants,** les pertes sont chez Aurobindo (-16,9) et Hetero (-4,6), les gains chez Mylan (+13,5) et Strides (+2,1). Ces montants se compensent, car un volume retiré à l'un va à l'autre.
- **Prix estimés :** ils ne causent pas la perte. Ils la réduisent de 2,07 M$, dont 1,65 M$ en 2009. Ils font 4 % des mouvements d'achats dus aux prix (7 % pour le plafond officiel), et 96 % viennent de prix observés. La conclusion « les prix qui changent réduisent le gain » ne repose donc pas surtout sur des estimations. Avec les seuls prix observés, la perte sur les achats serait plus forte : -7,23 M$. *`part_prix_estimes.csv`.* Ils pèsent 27,9 M$ sur 468,5 M$ d'achats arbitrés du plafond (b), soit 6 %, et 7 % pour l'officiel.

### Pourquoi A coûte moins cher en 2010 quand on lui impose ses capacités

A choisit les prix les plus bas. **Elle ne vise pas les paliers.** Lui imposer ses capacités déplace 20,6 M$ d'achats, presque sans changer la facture avant remise (134,25 contre 134,23 M$). Ce déplacement fait franchir **deux** paliers par hasard, à Aurobindo (de 3 à 5 %) et à Strides (de 2 à 3 %). Les remises montent de 5,31 à 6,37 M$. *Prouvé : `exploratoire.py`, `ramener` et `facture`.*

## 3. Passage de A au plafond officiel, grille centrale

| M$ | 2009 | 2010 | 2011 | 2012 | Cumul |
|---|---|---|---|---|---|
| **Coût de A** | 79,873 | 128,937 | 182,579 | 202,177 | **593,566** |
| Prix de base (+ = économie) | -0,285 | 1,974 | 0,319 | 1,433 | 3,440 |
| Remises | 1,774 | 0,236 | 1,905 | 1,755 | 5,669 |
| Capacités et part maximale | 0,000 | -2,061 | -0,274 | -0,487 | -2,822 |
| Prix qui changent | -0,431 | 1,101 | -1,779 | -1,429 | -2,538 |
| **Coût du plafond** | 78,815 | 127,687 | 182,409 | 200,906 | **589,817** |
| Résidu | 0,000 | 0,000 | 0,000 | 0,000 | 0,000 |

**Limite :** la part de chaque effet dépend de l'ordre de calcul. En faisant la moyenne de tous les ordres (méthode de Shorrocks), on obtient : prix de base +4,14, remises +4,98, prix qui changent -3,56, capacités -1,81, soit 3,75. Le total et les signes cumulés ne changent pas. *`methodes.py`, `shapley`.*

## 4. Points expliqués

### Le dénominateur : 593,6 M$ ou 475,7 M$

| Étape | M$ |
|---|---|
| Valeur arbitrable de la cascade, 2009-2012 | 475,77 |
| Deux produits sans décision : un seul fabricant hors prix symboliques en 2009 (ténofovir, 7,44), aucune livraison l'année précédente (co-blister, 0,91) | -8,35 |
| Valeur réelle des produits soumis à décision | 467,42 |
| Mêmes volumes, répartis par A | 466,76 |
| Autres achats aux fabricants sous contrat | +144,89 |
| Remises obtenues par A | -18,08 |
| **Coût net de A** | **593,57** |

Le protocole (§ 9) prévoyait bien ce dénominateur : « le coût porte sur tous les contrats, volumes non arbitrables compris », car la remise porte sur tout le cumul. **Gain : 0,63 % de ce coût, ou 0,80 % des seuls achats arbitrés par A** (0,79 % des 475,8 M$). Aucun n'atteint 1 %. *Prouvé : `exploratoire.py`, `_reperes`, `denominateurs.csv`.*

### Le témoin sans remise, négatif chaque année

Sans remise, le plafond cherche seulement les prix les plus bas.

| M$ | 2009 | 2010 | 2011 | 2012 | Cumul |
|---|---|---|---|---|---|
| Meilleurs prix, à limites égales | +0,124 | +2,013 | +0,439 | +1,567 | +4,143 |
| Part due aux capacités | 0,000 | **-2,208** | -0,277 | -0,532 | -3,017 |
| Part due aux prix qui changent | **-0,218** | +0,038 | **-0,810** | **-1,302** | -2,292 |
| **Résultat** | -0,093 | -0,157 | -0,648 | -0,266 | -1,165 |

En 2010, la cause est la capacité, que A dépasse et pas le plafond. Les trois autres années, ce sont surtout les prix. *Prouvé : `equite.csv`.*

### Les plafonds négatifs de 2011

Le plafond se place **exactement** sur le seuil de certains fabricants. Les prix baissent ensuite de 1,5 à 3,8 %, le montant passe sous le seuil, et la remise baisse sur tous les achats de l'année.

| Quatre fabricants, 2011 [names and amounts removed before publication] | Prudente et forte | Centrale |
|---|---|---|
| Visé au ras du seuil, palier perdu | 4 | 1 |
| Visé au-delà du seuil, marge suffisante | 0 | 2 |
| Palier non visé | 0 | 1 |

Quatre paliers perdus en prudente et en forte, un seul en centrale : c'est pourquoi seule la centrale reste positive. L'effet des prix sur les remises est de -5,14 M$ en forte, -1,72 en prudente et -1,52 en centrale. *Prouvé : `contrats.csv`.*

**Une perte de palier n'est pas une facture plus chère :** en centrale, la facture du seul fabricant qui perd son palier [names and amounts removed before publication] baisse quand même de 0,3 M$, car les prix ont baissé. Avec le palier, elle aurait encore baissé de 1,5 M$.

### Pourquoi C dépasse le plafond en grille forte (1,38 % contre 1,10 %)

L'avance de C est de 1,6 M$ sur quatre ans. Elle vient de 2011 seule, où C coûte 4,0 M$ de moins. Cette année-là, C se trouve au-delà de ses paliers avec une marge, et n'en perd aucun. Le plafond, calé au dollar près, en perd quatre. Les trois autres années réunies, C fait moins bien que le plafond. *Prouvé : `exploratoire.py`, `_suivi`, `suivi_paliers.csv`.* **Limite :** une seule année, donc pas une preuve que C soit meilleure.

### D'où viennent les remises gagnées par C

Le contrôle 10 s'est déclenché : 3,82 M$ de remises supplémentaires viennent d'un seul fabricant, Cipla, soit plus que le gain total de C (2,48 M$). Enquête : C regroupe assez d'achats chez Cipla pour atteindre un palier élevé chaque année. A n'en atteint un qu'en 2010. **Réserve :** en 2009 et 2010, 43 et 58 % de ces achats arbitrés sont évalués avec un prix estimé. *Calcul fait à partir de `etude.evaluer` ; remises par fabricant dans `decomposition.csv`.*

### Le dépassement de 21,4 M$ de A en 2010

La demande réelle, aux prix de décision, atteint 151,7 M$. La capacité supposée de tous les fabricants réunis n'est que de 136,3 M$. Personne ne pouvait donc tout placer. Le protocole laisse l'excédent chez le fabricant d'origine, sans pénalité. Presque tout est chez Mylan [amounts removed before publication] : la demande y dépasse de loin la capacité supposée, calculée sur l'année précédente. Une grande partie de ces achats était hors arbitrage : A ne pouvait donc pas les déplacer. *Prouvé : `contrats.csv`.* **Limite :** la capacité est notre hypothèse, pas une donnée.

### Le biais de prévision, de -4 à -41 %

La prévision est « la même chose que l'année dernière ». Son biais est donc la croissance des volumes, au signe près.

| M$ | 2009 | 2010 | 2011 | 2012 |
|---|---|---|---|---|
| Prévu | 78,4 | 73,6 | 116,5 | 179,4 |
| Réel | 81,9 | 124,6 | 165,5 | 190,9 |
| **Biais** | **-4 %** | **-41 %** | **-30 %** | **-6 %** |
| Pays et produits nouveaux ou repris | -4,3 | -4,1 | -6,2 | -35,1 |
| Pays et produits arrêtés | +20,2 | +1,3 | +7,5 | +45,3 |
| Pays et produits poursuivis | -19,4 | -48,1 | -50,4 | -21,7 |

En 2010 et 2011, l'erreur vient d'achats existants qui grandissent. En 2009 et 2012, de gros écarts se compensent : le biais total est faible, l'erreur par produit ne l'est pas. *Prouvé : `biais_prevision.csv`.*

### Les 6,6 points d'écart sur les prix estimés

**Définition :** nous avons caché 145 prix connus, puis nous les avons estimés comme le fait le code. Pour le fabricant qui paraissait le moins cher, l'estimation est trop basse de 2,3 %. Pour les autres, elle est trop haute de 4,2 %. L'écart est de 6,6 points.

| Gain en M$, grille centrale | Protocole | Biais moyen de 2,05 % corrigé | Écart de 6,6 points corrigé |
|---|---|---|---|
| Plafond | 3,75 (0,63 %) | 4,13 (0,70 %) | 4,54 (0,76 %) |
| B, signe instable | 3,50 (0,59 %) | 4,10 (0,69 %) | 4,67 (0,79 %) |
| C, fragile | 2,48 (0,42 %) | 3,07 (0,52 %) | 3,61 (0,61 %) |
| D | 2,18 (0,37 %) | 2,44 (0,41 %) | 2,61 (0,44 %) |

Corriger augmente un peu les gains, sans atteindre 1 %. **Correction d'une crainte écrite plus tôt :** nous pensions que ce biais flattait les optimisations. Le calcul montre l'inverse. *Prouvé : `biais_prix.csv`.* **Limite :** l'erreur sur les prix jamais observés peut être différente.

## 5. Sensibilités : le signe des gains n'est pas stable

Gain cumulé face à A, grille centrale, 2009-2012, une modification à la fois. *Source : `sensibilites.csv`.*

| Modification | B | C | D |
|---|---|---|---|
| **Aucune (cas central)** | 0,59 %, négatif sans certains produits ou fabricants | 0,42 % (fragile) | 0,37 % (fragile) |
| Direct Drop seul | **-0,29 %** | **-0,16 %** | 0,14 % |
| FDA | **-0,15 %** | 0,30 % (fragile) | 0,08 % (fragile) |
| Achat d'entrepôt 6 mois avant (2009-2011) | 0,24 % | 0,54 % | **-1,18 %** |
| Seuils en dollars | 0,26 % | 0,21 % | 0,11 % |
| Prix estimés +5 % | 0,34 % | 0,17 % | 0,30 % (fragile) |
| Prix estimés -5 % | 0,84 % | 0,67 % | 0,47 % (fragile) |
| Sans limite de capacité | 0,70 % | 0,67 % | 0,71 % |
| OMS 15 % | 0,50 % | 0,38 % (fragile) | 0,13 % (fragile) |
| OMS 30 % | 0,47 % | 0,44 % | 0,03 % (fragile) |
| Même pays | 1,02 % | non calculé | non calculé |

- **Signe inversé :** pour B avec Direct Drop seul et FDA, pour C avec Direct Drop seul, pour D avec l'achat décalé de 6 mois. Les trois gains sont donc à lire comme **fragiles**.
- **« Fragile » dans le tableau :** la précision du calcul dépasse 0,25 % au moins une année. Pour C au cas central, c'est la borne à 95 % de `methode_solution.csv` (0,31 % en 2012). Pour les autres, c'est l'écart du solveur.
- **Même pays :** le seul cas au-dessus de 1 %. Il vient de 2011 (4,28 %), alors que 2009 perd 3,65 %. C et D dépassent le temps de calcul permis.
- **Non calculé :** ces modifications n'ont pas été appliquées au plafond de 0,63 %. Le verdict ne change pas.

## 6. Deux analyses pour le métier

### À partir de quelles remises le plafond atteint-il 1 % ?

| Grille centrale multipliée par | 0,5 | **1** | 1,2 | 1,3 | 1,4 | 1,5 | 2 | 3 |
|---|---|---|---|---|---|---|---|---|
| Remises | 1/1,5/2,5 | **2/3/5** | 2,4/3,6/6 | 2,6/3,9/6,5 | 2,8/4,2/7 | 3/4,5/7,5 | 4/6/10 | 6/9/15 |
| Gain du plafond | 0,30 % | **0,63 %** | 0,87 % | 0,98 % | 1,10 % | 1,21 % | 1,80 % | 3,12 % |

Le seuil de 1 % est atteint entre 1,3 et 1,4 fois la grille centrale. **C'est une courbe, pas un nouveau verdict.** 2011 reste sous 1 % même à × 3 (0,68 %). *`exploratoire.py`, `_rentabilite`, `rentabilite.csv`.*

### Vaut-il mieux connaître les volumes ou les prix ?

| Ce que la décision connaît d'avance | Gain face à A | Face à une optimisation qui ne connaît rien (B) |
|---|---|---|
| Rien (B) | 0,59 % (3,50 M$), signe instable | |
| Les volumes (plafond officiel) | 0,63 % (3,75 M$) | +0,25 M$ |
| Les prix | 1,02 % (6,05 M$) | +2,55 M$ |
| Les volumes et les prix | 2,64 % (15,67 M$) | +12,17 M$ |

**Personne ne connaît les prix futurs : c'est un potentiel, pas un gain réalisable.** Connaître les deux ensemble vaut bien plus que la somme des deux, car viser juste un palier demande le volume et le prix.

**Part évaluée avec des prix estimés :** 6 % des achats de la décision qui connaît les prix, 8 % quand elle connaît aussi les volumes, contre 2 % pour A. *`part_prix_information.csv`.* *Prouvé : `_information`, `information.csv`.*

## 7. Les constantes

| Constante | Origine | Arbitraire ? |
|---|---|---|
| Part maximale 70 % | Part médiane du premier fabricant, 68 %, pour les produits livrés par au moins deux fabricants (73 % sans ce filtre) | Choix proche d'une observation |
| Capacité × 1,6 | Troisième quartile des hausses, 1,57, sur 27 cas où le fabricant vendait plus de 1 M$ (1,58 sur 30 cas sans ce filtre) | Choix proche d'une observation ; mesure la demande passée, pas la capacité |
| Seuils 1,0 / 1,2 / 1,5 | Quartiles des mêmes hausses : 1,04 / 1,21 / 1,57 | Choix proche d'une observation |
| Remises 2 / 3 / 5 % | Exemples pédagogiques d'autres secteurs | **Arbitraire** |
| Largeur 2 | Couverture de 72 %, la plus proche de 80 % parmi 1, 1,5 et 2 | Règle écrite avant ; la liste des trois valeurs est **arbitraire** |
| 50 scénarios | À 100, le solveur n'atteignait pas sa précision. Écart entre graines : 0,11 % au plus | Compromis de calcul |
| Seuil de 1 % | Utilité pratique, sans coût d'outil chiffré | **Arbitraire**, fixé avant le calcul |

Avec 36 combinaisons de part maximale, de capacité et de seuils, le gain va de -0,07 à 1,00 %. 35 sont sous 1 %. *`robustesse_constantes.csv`.*

## 8. Trois décisions, à refaire à la main

[section removed before publication: it showed average prices and volumes by manufacturer, product and year]
