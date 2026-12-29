# Proposition révisée pour les phases 3 à 5

**À valider. Rien n'est commencé.** Le projet ne vend plus un optimiseur. Il montre comment estimer, avant d'investir, ce qu'un outil de renouvellement pourrait rapporter. Le verdict de 0,63 % reste affiché partout et 2013-2014 restent fermées.

## Phase 3 : Excel, « ce palier vaut-il la peine d'être visé ? »

Un acheteur remplit les cellules bleues d'un seul onglet et lit la réponse dans l'onglet Décision. Le classeur fonctionne sans Python et l'exemple rempli est synthétique.

**Idée centrale :** viser un palier coûte quelque chose, car il faut déplacer des volumes d'un concurrent moins cher. Le classeur compare ce surcoût à la remise gagnée, dans 9 situations de volume et de prix.

### Onglets et colonnes

| Onglet | Colonnes ou cellules |
|---|---|
| **Paramètres** (saisie) | Fournisseur ; prix ; prix du concurrent ; volume prévu sans effort ; volume déplacé pour viser le palier ; tableau des paliers (seuil, taux, premier seuil à 0) ; palier visé ; volume bas, central, haut et probabilités ; prix bas, stable, haut et probabilités |
| **Contrats** (saisie et calcul) | Fournisseur ; année ; achats passés ; seuil suivant ; montant manquant ; montant manquant en % ; taux actuel ; taux suivant ; situation (loin, proche, atteint) |
| **Scénarios** (calcul, 9 lignes) | Volume ; prix ; probabilité ; achats sans effort ; taux ; coût net sans effort ; achats avec effort ; taux ; coût net avec effort ; gain ; palier atteint (0 ou 1) |
| **Décision** (résultat) | Coût net moyen avec et sans effort ; gain moyen ; probabilité d'atteindre le palier ; pire cas ; remise minimale rentable ; réponse en une phrase |
| **Contrôles** | Valeur Excel ; valeur Python ; écart ; statut. Et aussi : probabilités égales à 100 %, seuils croissants, aucune cellule en erreur |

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

### Contrôles prévus

- Les 9 lignes et les 4 résultats recalculés par Python, écart maximal de 0,01 $.
- Un cas juste sous le seuil, un au seuil exact et un juste au-dessus.
- Ouverture et recalcul réels dans Excel, sans erreur. Si ce n'est pas possible, ce sera dit.

## Phase 4 : Power BI, 3 pages

1. **Synthèse :** le verdict, les trois lectures (0,63 %, 0,46 %, 0,75 %) et le passage de A au plafond.
2. **Contrats et paliers :** seuils visés, obtenus et perdus, par fabricant et par année.
3. **Fragilité :** courbe selon le niveau de remise, effet des prix, retrait d'un pays.

- **Retiré :** la table des scénarios et la page Risque fondée sur C et D.
- **Gardé :** sécurité par pays avec un test, totaux rapprochés de Python, format PBIP.

## Phase 5 : présentation et dépôt

- **5 slides en anglais :** la question ; la règle d'arrêt fixée avant ; le résultat ; pourquoi le gain disparaît ; ce qu'un acheteur peut faire.
- **README en anglais, résumé en français,** avec données de démonstration synthétiques.
- **Fiche d'entretien :** déjà écrite, à relire.
- **Avant toute publication :** licence des données, liste des mesures agrégées visibles dans `docs/`, votre accord explicite.

## Non prévu

Pas de nouvelle stratégie, pas de nouveau réglage, pas de test final. Une suite avec de vrais contrats serait un autre projet, avec son propre protocole.
