# Méthodes publiées utilisées pour vérifier la conclusion

**Exploratoire, après verdict.** Ces tests cherchent à contredire « moins de 1 % ». Aucun ne change le verdict, qui vient de la règle écrite avant le calcul.

**Limite de lecture :** seuls les résumés et notices de ces articles ont été consultés, pas les textes complets. Les méthodes sont adaptées à notre cas, pas reproduites à l'identique.

| Référence | Idée reprise | Notre adaptation |
|---|---|---|
| [Goossens et al., 2007](https://ideas.repec.org/a/eee/ejores/v178y2007i2p603-626.html), *Eur. J. of Operational Research* | Achats avec remise sur la quantité totale : problème difficile, résolu par séparation et évaluation | Même famille de problème et d'algorithme que notre solveur |
| [Mak, Morton et Wood, 1999](https://calhoun.nps.edu/bitstream/10945/38421/1/MakMortonWood.pdf), *Operations Research Letters* | Mesurer l'écart entre une décision et la meilleure possible, sur de nouveaux tirages | 8 lots de 50 scénarios par année |
| [Birge, 1982](https://doi.org/10.1007/bf01585113), *Mathematical Programming* | Séparer la valeur du calcul par scénarios et la valeur de l'information parfaite | B moins C, puis C moins une décision qui connaît le scénario |
| [Smith et Winkler, 2006](https://ideas.repec.org/a/inm/ormnsc/v52y2006i3p311-322.html), *Management Science* | Choisir l'option qui paraît la meilleure expose à une déception | Les prix choisis car bas remontent-ils plus que les autres ? |
| [Canay, Romano et Shaikh, 2017](https://www.econometricsociety.org/doi/10.3982/ECTA13081), *Econometrica* | Test par changements de signe avec un nombre fixe de groupes | Écart au seuil de 1 %, par pays et par année |
| [Molinari, d'après Manski](https://cae.economics.cornell.edu/05-11.pdf) | Donner des bornes au lieu de supposer les données manquantes | Prix estimés placés au plus bas ou au plus haut des erreurs mesurées |
| [Shorrocks, 2013](https://link.springer.com/doi/10.1007/s10888-011-9214-z), *J. of Economic Inequality* | Répartir un total entre plusieurs causes, sans dépendre de l'ordre | Moyenne sur tous les ordres |
| [Steegen et al., 2016](https://doi.org/10.1177/1745691616658637), *Perspectives on Psychological Science* | Refaire l'analyse avec tous les choix raisonnables | 27 combinaisons × 2 versions × 3 lectures des prix |

## Résultats, grille centrale, 2009-2012

| Test | Résultat | Lecture |
|---|---|---|
| Pays tirés au hasard : **plafond officiel face à A**, décisions refaites à chaque tirage (400 tirages). Mesure différente du contrôle 9b | 90 % des gains entre -0,23 et 2,32 %. 75 % sont sous 1 % | **Non concluant** au-delà de nos données |
| Retrait d'un pays (39 essais) | De -0,16 % (sans le Rwanda) à 0,91 % (sans l'Afrique du Sud) | Sous 1 % dans tous les cas |
| Retrait d'une année | De 0,52 à 0,87 % | Sous 1 % dans tous les cas |
| Signes, 26 pays | Écart de -2,2 M$ au seuil ; moins de 0,1 % du hasard fait aussi bas. Variante (b) : 8 % | Va dans le sens de « sous 1 % ». Les paliers y sont fixes, ce qui sous-estime l'incertitude |
| Signes, 4 années | 19 % du hasard fait aussi bas. Variante (b) : 25 % | **Non concluant** : trop peu d'années |
| Prix estimés, erreurs tirées au hasard (2 000 tirages) | 90 % des gains entre -0,08 et 1,11 % | Sous 1 % dans 92 à 95 % des cas |
| Prix estimés, bornes P5-P95 | De -0,11 à 1,27 % | **Non concluant** dans le cas extrême |
| Prix estimés, bornes extrêmes | De -3,4 à 3,7 % | **Non concluant** |
| Constantes modifiées, aux prix d'achat | 26 combinaisons sur 27 sous 1 % ; variante (b) : 27 sur 27 | Tient aux prix payés |
| Constantes modifiées, aux prix de décision | 13 combinaisons sur 27 sous 1 % ; variante (b) : 2 sur 27 | **Ne tient pas** : l'arrêt dépend des prix qui changent |
| Déception sur les prix choisis | Plafond +0,3 %, A -0,4 % ; le hasard fait autant ou plus dans 35 et 48 % des cas | Explication **non confirmée** |
| Biais des prix estimés | 2,0 % (entre 0,8 et 3,6 %) ; écart de 6,6 points (entre 1,8 et 14,1) | Biais présent, ampleur incertaine |
| Retrait d'un produit ou d'un fabricant, gain de B (0,59 %) | Négatif sans l'éfavirenz, la névirapine, Hetero ou Strides | **Instable** |
| Valeur du calcul par scénarios (C au lieu de B), dans le modèle | De -0,02 à +0,06 % selon l'année | Presque rien à gagner, même en théorie |
| Valeur de l'information parfaite sur les volumes, face à C, dans le modèle | De 0,66 à 0,94 % selon l'année (± 0,08 à 0,12) | Sous 1 % chaque année, face à C et non face à A |
| Écart entre C et la meilleure décision possible | En moyenne de 0,21 à 0,29 % du coût selon l'année ; au plus 0,31 % à 95 % | **C est « fragile »** : 0,31 % dépasse la limite de 0,25 % du protocole. Cette borne ajoute à l'écart du solveur l'incertitude des tirages. Dans le modèle, un meilleur calcul de C ne gagnerait qu'environ 0,3 % de plus, au maximum. Cela ne dit rien des volumes et prix réels |

## Ce que ces tests permettent d'écrire

- **Oui :** « sur les livraisons observées de 2009 à 2012, aux prix payés et avec ces remises supposées, le gain est resté sous 1 % ».
- **Non :** « le gain serait sous 1 % pour d'autres pays, d'autres années ou d'autres contrats ».
- **À dire aussi :** le résultat dépend des prix qui changent entre la décision et l'achat, et de quelques pays.

*Code : `robustesse.py` et `methodes.py`. Résultats : `outputs/phase2b/exploratoire/robustesse_*.csv` et `methode_*.csv`.*
