# Proposition révisée pour les phases 3 à 5

**Phase 3 construite le 2026-12-29 : [simulateur_renouvellement.xlsx](../demo/simulateur_renouvellement.xlsx). Phase 4A construite le même jour : modèle, mesures et tests. [Trois pages](pages_powerbi.md) construites ensuite (phase 4B). Phase 5, étape 1 : [5 slides](../slides/rebateguard.pptx), README et fiche d'entretien écrits, à relire.** L'exemple de ce plan utilise la fourchette mesurée sur les vraies livraisons ; le classeur public utilise ± 20 %, SIMULÉ. Trois écarts entre ce plan et le classeur : `INDEX` et `EQUIV` au lieu de `RECHERCHEX`, « prix ferme » au lieu de « prix observé », et une règle de réponse plus stricte, écrite dans l'onglet Décision. Le projet ne vend plus un optimiseur. Il montre comment estimer, avant d'investir, ce qu'un outil de renouvellement pourrait rapporter. Le verdict de 0,63 % reste affiché partout et 2013-2014 restent fermées.

## Règles communes à Excel, Power BI et aux slides

### Provenance de chaque chiffre

Chaque chiffre affiché porte une étiquette, dans une colonne « Origine » ou juste à côté. Un résultat qui mélange plusieurs origines prend la plus fragile.

| Rang | Étiquette | Sens | Exemples |
|---|---|---|---|
| 1, la plus fragile | **SIMULÉ** | Dépend d'une remise, d'un contrat, d'une capacité ou d'une probabilité supposés | Le gain de 0,63 %, tout l'exemple Alpha/Bêta |
| 2 | **PRÉDIT** | Estimé pour une valeur non observée | Volume prévu, prix estimé |
| 3 | **EXTERNE** | Vient d'une autre source | Autorisations FDA |
| 4 | **CALCULÉ** | Tiré seulement de valeurs observées | Retard médian, achats annuels |
| 5 | **OBSERVÉ** | Lu tel quel dans les données | Prix et date d'une ligne livrée |

- **Une seule table, `provenance`,** liste chaque chiffre, son étiquette et les chiffres dont il dépend. Les trois livrables la lisent.
- **Dans Excel :** l'acheteur choisit l'origine de chaque saisie dans une liste. L'origine d'un résultat est le rang le plus petit de ses entrées : `=INDEX(Étiquettes;MIN(Rangs_des_entrées))`.
- **Test 1 :** recalculer chaque étiquette à partir des dépendances. Tout écart échoue.
- **Test 2 :** tout chiffre qui dépend, même de loin, d'une valeur simulée doit être SIMULÉ, jamais OBSERVÉ.
- **Test 3 :** relire les fichiers finis. Un chiffre sans étiquette, ou absent de la table, échoue.
- **Test 4 :** mettre exprès OBSERVÉ sur un chiffre simulé. Les tests doivent le détecter.

### Prix estimés : une fourchette, pas un seul chiffre

Affichage : « entre 7,97 $ et 11,58 $ (PRÉDIT, 145 observations) ».

- **Calcul :** le prix estimé est multiplié par 0,821 puis par 1,194. Ces bornes couvrent 90 % des erreurs du contrôle 7, où 145 prix connus ont été cachés puis estimés. *Source : `methode_bornes.csv`, ligne P5-P95.*
- **Portée :** les 145 observations viennent de 21 produits et 7 fabricants, elles ne sont donc pas indépendantes. Ce n'est pas une garantie de 90 % pour un nouveau prix.
- **Angle mort :** pour un fabricant qui n'a jamais livré le produit, l'erreur réelle est inconnue.
- **Biais connu :** l'estimation est trop basse de 2,3 % pour le fabricant qui paraît le moins cher, trop haute de 4,2 % pour les autres. La fourchette n'est pas corrigée, et ce sera écrit à côté.

## Phase 3 : Excel, « ce palier vaut-il la peine d'être visé ? »

Un acheteur remplit les cellules bleues d'un seul onglet et lit la réponse dans l'onglet Décision. Le classeur fonctionne sans Python et l'exemple rempli est synthétique.

**Idée centrale :** viser un palier coûte quelque chose, car il faut déplacer des volumes d'un concurrent moins cher. Le classeur compare ce surcoût à la remise gagnée, dans 9 situations de volume et de prix.

### Onglets et colonnes

| Onglet | Colonnes ou cellules |
|---|---|
| **Paramètres** (saisie) | Fournisseur ; prix ; prix du concurrent ; **pour chaque prix : observé ou estimé, bas, haut, nombre d'observations** ; volume prévu sans effort ; volume déplacé pour viser le palier ; tableau des paliers (seuil, taux, premier seuil à 0) ; palier visé ; volume bas, central, haut et probabilités ; variation de prix basse, stable, haute et probabilités ; **origine de chaque saisie** |
| **Contrats** (saisie et calcul) | Fournisseur ; année ; achats passés ; seuil suivant ; montant manquant ; montant manquant en % ; taux actuel ; taux suivant ; situation (loin, proche, atteint) ; **origine** |
| **Scénarios** (calcul, 9 lignes) | Volume ; prix ; probabilité ; achats sans effort ; taux ; coût net sans effort ; achats avec effort ; taux ; coût net avec effort ; gain ; palier atteint (0 ou 1) ; **origine** |
| **Décision** (résultat) | Coût net moyen avec et sans effort ; gain moyen ; probabilité d'atteindre le palier ; pire cas ; remise minimale rentable ; **gain moyen au prix bas et au prix haut** ; **origine de chaque résultat** ; réponse en une phrase |
| **Contrôles** | Valeur Excel ; valeur Python ; écart ; statut. Et aussi : probabilités égales à 100 %, seuils croissants, aucune cellule en erreur, **aucun chiffre sans origine** |

### Formules clés

Noms de cellules en clair. Excel en français ; `RECHERCHEX` s'appelle `XLOOKUP` en anglais.

| Calcul | Formule |
|---|---|
| Achats sans effort | `=Volume_prévu*(coef_volume)*Prix*(1+var_prix)` |
| Achats avec effort | `=(Volume_prévu*(coef_volume)+Volume_déplacé)*Prix*(1+var_prix)` |
| Taux obtenu | `=RECHERCHEX(Achats;Seuils;Taux;0;-1)` |
| Coût net sans effort | `=Achats_sans*(1-Taux_sans)+Volume_déplacé*Prix_concurrent*(1+var_prix)` |
| Coût net avec effort | `=Achats_avec*(1-Taux_avec)` |
| Gain de la ligne | `=Coût_sans-Coût_avec` |
| Probabilité de la ligne | `=Proba_volume*Proba_prix` |
| Gain moyen | `=SOMMEPROD(Probabilité;Gain)` |
| Prix estimé, bas et haut | `=Prix_estimé*0,821` et `=Prix_estimé*1,194` (coefficients lus dans une cellule, non arrondis) |
| Réponse | Si le gain moyen est positif au prix bas et au prix haut : « oui ». S'il est négatif aux deux : « non ». Sinon : « on ne peut pas conclure, demander un devis » |
| Origine d'un résultat | `=INDEX(Étiquettes;MIN(Rangs_des_entrées))` |
| Probabilité d'atteindre le palier | `=SOMMEPROD(Probabilité;--(Achats_avec>=Seuil_visé))` |
| Remise minimale rentable | `=Taux_visé-Gain_moyen/(SOMMEPROD(Probabilité;Achats_avec;--(Achats_avec>=Seuil_visé))-SOMMEPROD(Probabilité;Achats_sans;--(Achats_sans>=Seuil_visé)))` |

La dernière formule vaut quand le palier visé est le plus haut. Sinon, elle se limite aux lignes qui tombent dans ce palier. Le classeur l'affichera seulement si le résultat reste au-dessus du taux du palier inférieur.

### Exemple à la main, entièrement synthétique

- **Fournisseur Alpha :** prix 10,00 $, 90 000 unités prévues. Remise de 2 % dès 800 000 $ et de 3 % dès 1 000 000 $, sur tous les achats de l'année.
- **Effort :** déplacer 15 000 unités depuis Bêta, qui les vend 9,70 $. Le surcoût est de 0,30 $ par unité.

**Cas central :**

| | Sans effort | Avec effort |
|---|---|---|
| Achats chez Alpha | 90 000 × 10 = 900 000 $ | 105 000 × 10 = 1 050 000 $ |
| Remise | 2 % = 18 000 $ | 3 % = 31 500 $ |
| Achats chez Bêta | 15 000 × 9,70 = 145 500 $ | 0 $ |
| **Coût net** | **1 027 500 $** | **1 018 500 $** |

L'effort rapporte **9 000 $** : 13 500 $ de remise en plus, moins 4 500 $ de surcoût.

**Les 9 situations** (Bêta suit la même variation de prix, par hypothèse) :

| Gain en $ | Prix -3 % (30 %) | Prix stable (50 %) | Prix +2 % (20 %) |
|---|---|---|---|
| Volume -10 % (25 %) | 14 259 | **-1 500** | **-1 530** |
| Volume prévu (50 %) | 8 730 | 9 000 | 9 180 |
| Volume +10 % (25 %) | 9 603 | 9 900 | 0 |

**Lecture :**
- **Gain moyen : 7 241 $.** Probabilité d'atteindre le palier : 75 %. Pire cas : -1 530 $.
- **Remise minimale rentable : 2,04 %**, contre 3 % proposés. Calcul : 3 % - 7 240,65 / (805 950 - 50 490).
- **Réponse affichée :** « Oui, viser ce palier : 7 241 $ de gain moyen, 3 chances sur 4 de l'atteindre, perte limitée à 1 530 $. »
- **Cas en haut à gauche :** le palier visé n'est pas atteint, mais l'effort sauve la remise de 2 %, que la baisse de prix aurait fait perdre.

**Limite à afficher dans le classeur :** les probabilités sont saisies par l'acheteur. Le résultat ne vaut que ce qu'elles valent.

**Même exemple, si le prix de Bêta est seulement estimé :**

| Prix de Bêta | Gain central | Gain moyen |
|---|---|---|
| Bas : 7,97 $ | -16 995 $ | -18 625 $ |
| Estimé : 9,70 $ | 9 000 $ | 7 241 $ |
| Haut : 11,58 $ | 37 167 $ | 35 267 $ |

- **À la main, prix bas :** 13 500 $ de remise en plus, moins 15 000 × (10 - 7,967) = 30 495 $ de surcoût, soit -16 995 $.
- **Réponse affichée :** « On ne peut pas conclure : demander un devis à Bêta. » Le « oui » ci-dessus ne vaut que si le prix de 9,70 $ est ferme.
- **Origine :** SIMULÉ dans les deux cas, car les remises et les probabilités sont inventées.

### Contrôles prévus

- Les 9 lignes, les résultats et les gains aux prix bas et haut recalculés par Python, écart maximal de 0,01 $.
- Les quatre tests de provenance ci-dessus.
- Un cas juste sous le seuil, un au seuil exact et un juste au-dessus.
- Ouverture et recalcul réels dans Excel, sans erreur. Si ce n'est pas possible, ce sera dit.

## Phase 4 : Power BI, 3 pages

**Remplacé par les [pages construites](pages_powerbi.md).** Le texte ci-dessous est gardé pour mémoire, sauf les règles sur les délais, toujours valables.

1. **Synthèse :** le verdict, les trois lectures (0,63 %, 0,46 %, 0,75 %) et le passage de A au plafond.
2. **Contrats :** seuils visés, obtenus et perdus, par fabricant et par année (SIMULÉ) ; délais de livraison (CALCULÉ), dans un bloc séparé.
3. **Fragilité :** courbe selon le niveau de remise, effet des prix, retrait d'un pays.

### Délais de livraison, page Contrats

Descriptif seulement, sans nouvelle optimisation. Données jusqu'en 2012.

- **Écart :** date de livraison réelle moins date prévue, en jours. Positif = en retard.
- **Colonnes :** circuit ; fabricant ; nombre de lignes ; écart médian ; part des lignes en retard ; origine.
- **Deux tableaux séparés :** `Direct Drop` et `From RDC`. Le second porte le titre « Délais de l'entrepôt, à ne pas attribuer au fabricant ».
- **Moins de 30 lignes** dans un circuit : chiffres et nombre de lignes affichés, mais pas de rang.
- **À écrire sous les tableaux :**
  - la date prévue a pu être révisée en cours de route, et les données ne disent pas quand ;
  - même en `Direct Drop`, un retard peut venir du transport, de la douane ou du client ;
  - les livraisons prévues fin 2012 mais reçues en 2013 manquent, ce qui sous-estime les retards récents ;
  - plusieurs lignes peuvent appartenir à la même expédition.
- **Test :** médiane, part en retard et nombre de lignes recalculés à part, et aucun rang sous 30 lignes.

### Choix généraux

- **Retiré :** la table des scénarios et la page Risque fondée sur C et D.
- **Gardé :** sécurité par pays avec un test, totaux rapprochés de Python, format PBIP.

## Phase 5 : présentation et dépôt

- **Conseil sur les prix dans les slides :** clause de révision et nouvelle demande de prix avant d'engager les volumes. Ne pas conseiller un prix figé, car les prix baissaient.
- **5 slides en anglais**, provenance affichée sur chacune : la recommandation ; le problème et les données ; la preuve ; les risques et limites ; les prochaines étapes et le simulateur.
- **README en anglais, résumé en français,** avec données de démonstration synthétiques.
- **Fiche d'entretien :** chiffres comparés aux fichiers de résultats par `tests/test_presentation.py`.
- **Avant toute publication :** licence des données, liste des mesures agrégées visibles dans `docs/`, votre accord explicite.

### Ajouts à la phase 5, non développés

1. **`docs/qualite.md`, 2 pages au plus.** Colonnes : exigence, risque, test, preuve, statut. Les contrôles échoués y figurent (par exemple 7a et 7b sur les prix estimés). Formule autorisée : « Inspiré d'ISO/IEC 25012 ». Jamais « conforme » ni « certifié ».
2. **Un extrait d'environ 20 lignes de la démonstration,** avec des résultats attendus vérifiables à la main.
3. **Tests de propriétés (Hypothesis) sur les paliers :**
   - prix et seuils multipliés par le même facteur : le coût est multiplié par ce facteur ;
   - des taux plus élevés n'augmentent jamais le coût ;
   - à ne pas écrire : « prix +10 % donc coût +10 % » ni « plus de volume donc coût plus élevé ». Les deux sont faux quand la remise porte sur tout le volume.
4. **GitHub Actions, sur la démonstration seulement :** ruff, pytest avec couverture affichée, pip-audit, recherche de secrets. Les tests qui exigent Power BI ou Excel restent locaux, et le README le précisera.

**Prix-volume-mix dans les slides :** la définition de la décision 11, volume et mix toujours séparés.

## Non prévu

Pas de plateforme, d'API, de base de données, de dbt, de MLflow, de Streamlit, de tableau de bord de qualité ni de jumeau numérique. Le périmètre reste : Excel, Power BI, 5 slides, dépôt propre. Les idées écartées pour l'instant sont dans [v2.md](v2.md).

Pas de nouvelle stratégie, pas de nouveau réglage, pas de test final. Une suite avec de vrais contrats serait un autre projet, avec son propre protocole.
