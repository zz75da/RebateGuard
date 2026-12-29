# Maquettes des 3 pages Power BI (phase 4B)

**À valider avant construction.** Les chiffres montrés viennent de la démonstration : ils sont **inventés (SIMULÉ)**. Le modèle et ses mesures existent déjà, sauf ce qui est marqué « à créer ».

## Règles communes

- **Titre :** une conclusion, écrite par une mesure de texte. Elle change avec les filtres et avec la source.
- **Bandeau en haut à droite :** `Source chargée` et l'étiquette de provenance.
- **Filtres :** Année (un seul choix, la dernière par défaut). Chaque page a aussi les siens.
- **Couleurs :** une seule couleur d'accent, pour l'élément cité dans le titre. Tout le reste est gris.
- **Jamais affiché :** un total de prix, un prix moyen entre conditionnements différents, un retard qui mélange les deux circuits.

## Page 1 : Synthèse

**Question :** combien achète-t-on, à qui, et pourquoi le montant a-t-il changé ?

**Titre (démonstration, 2024) :** « 10,0 M$ d'achats, en baisse de 5,8 % : la baisse des prix pèse plus que la hausse des volumes »

```text
+------------------------------------------------------------------+
| TITRE                                       [Source] [SIMULÉ]    |
| Filtres : Année | Pays | Famille                                 |
+----------------+----------------+----------------+---------------+
| Achats         | Variation      | Variation %    | 1er fabricant |
| 9 962 371 $    | -617 074 $     | -5,8 %         | 46,3 %        |
+----------------+----------------+----------------+---------------+
| POURQUOI LE MONTANT A CHANGÉ       | À QUI ON ACHÈTE             |
| Cascade 2023 -> 2024               | Barres, par fabricant       |
|  Volume             +446 877       |  Epsilon ########## 46,3 %  |
|  Prix               -610 758       |  Delta   ####       16,8 %  |
|  Changement de fab.   +1 477       |  Alpha   ###        15,1 %  |
|  Produits entrants         0       |  Bêta    ###        14,2 %  |
|  Produits sortants  -454 630       |  Gamma   ##          7,6 %  |
|  Prix symboliques        -40       |                             |
+------------------------------------+-----------------------------+
| COMBIEN ON ACHÈTE : colonnes par année, 2021 à 2024              |
+------------------------------------------------------------------+
```

| Visuel | Champs | Mesures |
|---|---|---|
| 4 cartes | aucun | `Achats`, `Variation`, `Variation %`, `Part du premier fabricant` |
| Cascade | Effet (table `Effets`, **à créer** : une ligne par effet) | `Montant de l'effet` (**à créer** : choisit l'une des six mesures d'effet) |
| Barres | `Fabricants[Fabricant]` | `Part du fabricant`, `Achats` en infobulle |
| Colonnes, sans le filtre Année | `Dates[Année]` | `Achats` |

**Filtres :** Année, Pays, Famille.

**Note sous la cascade :** « Changement de fabricant » mesure le même produit acheté à quelqu'un d'autre. Un effet décrit la variation, il n'en donne pas la cause.

## Page 2 : Contrats et paliers

**Question :** quels contrats sont proches d'un seuil, et quel fabricant livre en retard ?

**Titre (démonstration, 2024) :** « Epsilon et Bêta sont à moins de 15 % du palier suivant ; en livraison directe, Bêta est le plus souvent en retard (82 % des lignes) »

```text
+------------------------------------------------------------------+
| TITRE                                       [Source] [SIMULÉ]    |
| Filtres : Année | Fabricant                                      |
+------------------------------------------------------------------+
| CONTRATS ET PALIERS SUPPOSÉS                       [SIMULÉ]      |
| Fabricant  Achats     Seuil suiv.  Manque    En %   Situation    |
| Epsilon    4 614 571  4 816 080    201 509    4,4 %  Proche      |
| Bêta       1 416 341  1 564 380    148 039   10,5 %  Proche      |
| Gamma        755 139    946 740    191 602   25,4 %  Loin        |
| Alpha      1 499 845  1 885 882    386 037   25,7 %  Loin        |
| Delta      1 676 404  2 429 661    753 257   44,9 %  Loin        |
+--------------------------------+---------------------------------+
| LIVRAISON DIRECTE              | DÉLAIS DE L'ENTREPÔT, à ne pas  |
| toutes les années  [Origine]   | attribuer au fabricant [Origine]|
| Fab.   Lignes Méd. Retard Rang | Fab.    Lignes  Méd.  Retard    |
| Bêta    160   7,5  81,9 %   1  | Epsilon  114    4,5   68,4 %    |
| Delta   167   2,0  58,7 %   2  |                                 |
| Gamma    86  -1,0  41,9 %   3  |                                 |
| Alpha   176  -1,0  38,6 %   4  |                                 |
+--------------------------------+---------------------------------+
```

| Visuel | Champs | Mesures |
|---|---|---|
| Tableau des contrats, trié par manque en % | `Fabricants[Fabricant]` | `Achats du contrat`, `Prochain seuil`, `Montant manquant`, `Manque en %`, `Remise actuelle`, `Remise au prochain seuil`, `Situation` |
| Tableau « Livraison directe » | `Fabricants[Fabricant]`, filtre `Circuits[Circuit]` = Direct Drop | `Lignes livrées`, `Retard médian (jours)`, `Part en retard`, `Rang de retard` |
| Tableau « Délais de l'entrepôt » | Même champ, circuit = From RDC | Les mêmes, sans le rang |

**Filtres :** Année, Fabricant. Les tableaux de retard ignorent l'année, pour garder assez de lignes. **Pas de filtre Pays :** le palier porte sur tous les pays.

**Notes sur la page :**
- Les seuils et les remises sont **supposés**. Les données ne contiennent aucun contrat.
- L'année affichée est terminée : le manque montre ce qui a manqué, pas ce qu'il reste à acheter.
- La date prévue a pu être révisée. Un retard direct peut aussi venir du transport, de la douane ou du client.
- Les livraisons reçues après la dernière année chargée manquent, ce qui sous-estime les retards récents.
- Pas de rang sous 30 lignes.

**Un utilisateur limité à un pays** voit le tableau des contrats vide, avec la phrase « Les paliers portent sur tous les pays ». Ses retards sont ceux de son pays.

## Page 3 : Risque

**Question :** de qui dépend-on, que font les prix, et que vaut vraiment l'optimisation ?

**Titre (démonstration, 2024) :** « Un fabricant fait 46 % des achats et 46 % viennent de produits livrés par un seul fabricant »

**Avec les données réelles**, le titre du bloc d'étude est : « Optimiser n'aurait rapporté que 0,63 %, sous le seuil de 1 % fixé à l'avance ».

```text
+------------------------------------------------------------------+
| TITRE                                       [Source] [SIMULÉ]    |
| Filtres : Année | Pays | Famille                                 |
+--------------------------------+---------------------------------+
| DÉPENDANCE                     | EFFET DES PRIX                  |
| 1er fabricant         46,3 %   | Colonnes par année              |
| Fabricants équivalents   3,4   |  2022  -387 298 $               |
| Part à fab. unique    46,3 %   |  2023  -481 202 $               |
| Courbe par année               |  2024  -610 758 $               |
+--------------------------------+---------------------------------+
| RÉSULTAT DE L'ÉTUDE, remises supposées               [SIMULÉ]    |
| Résultat                        Valeur    Limite                 |
| (lignes de la table Resultats, dans l'ordre)                     |
+------------------------------------------------------------------+
```

| Visuel | Champs | Mesures |
|---|---|---|
| 3 cartes | aucun | `Part du premier fabricant`, `Fabricants équivalents`, `Part à fabricant unique` |
| Courbe, sans le filtre Année | `Dates[Année]` | `Part du premier fabricant`, `Part à fabricant unique` |
| Colonnes, sans le filtre Année | `Dates[Année]` | `Effet prix` |
| Tableau de l'étude | `Resultats[Résultat]`, `Resultats[Limite]`, tri par `Resultats[Ordre]` | `Valeur du résultat` |

**Filtres :** Année, Pays, Famille. Aucun n'agit sur le tableau de l'étude.

**Contenu du tableau avec les données réelles :**

| Résultat | Valeur | Limite affichée |
|---|---|---|
| Gain d'une décision qui connaît les volumes | 0,63 % | Remises supposées de 2 à 5 %, 2009-2012. Sous le seuil de 1 % |
| Variante, règle simple tenue aux mêmes capacités | 0,46 % | Exploratoire, après verdict |
| Variante, mêmes dépassements permis | 0,75 % | Exploratoire, après verdict |
| Optimiser sans connaître les volumes | 0,59 % | **Signe instable** : négatif sans certains produits ou fabricants |
| Seuil d'arrêt fixé à l'avance | 1 % | Choix du projet, pas un seuil statistique |

**Notes sur la page :**
- « Fabricant unique » veut dire : un seul fabricant a livré ce produit dans la sélection. D'autres peuvent exister.
- Conseil si les prix baissent : prévoir une clause de révision et redemander des prix avant d'engager les volumes.
- Avec la démonstration, le tableau de l'étude montre des chiffres inventés, et le dit sur chaque ligne.

## À créer en 4B

- Table `Effets` et mesure `Montant de l'effet`, pour la cascade.
- Trois mesures de titre. Elles doivent rester justes dans tous les cas : aucun contrat proche, première année sans comparaison, plusieurs fabricants à égalité.
- Tests : chaque titre comparé aux chiffres de sa page, et l'étiquette de provenance présente sur chaque bloc.
