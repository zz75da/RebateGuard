# RebateGuard : simulateur de renouvellement de contrats fournisseurs

**Question :** quels contrats renouveler, avec quels volumes engagés, sans compter sur des remises qu'on n'obtiendra pas ?

**État :** phase 2B terminée, critère d'arrêt atteint. Avec des remises **supposées** de 2 à 5 %, une optimisation qui connaît parfaitement les volumes n'aurait rapporté que 0,63 % de plus que la règle simple sur 2009-2012, sous le seuil de 1 % fixé à l'avance. Ces 0,63 % mesurent surtout l'effet d'optimiser au lieu d'appliquer la règle simple : connaître les volumes n'y ajoute que 0,04 point. L'intérêt de décider avec des scénarios, hypothèse de départ du projet, n'est pas confirmé sur ces données et avec ces remises. Le test final sur 2013-2014 n'est pas lancé. Pour comprendre : [page pour un directeur des achats](docs/explique_directeur_achats.md).

## Données

- **Réelles :** achats issus de l'USAID SCMS Delivery History ([source](https://www.kaggle.com/datasets/apoorvwatsky/supply-chain-shipment-pricing-data)). Elles ne sont pas incluses dans ce dépôt. Pour les utiliser, placer `SCMS_Delivery_History_Dataset_20150929.csv` dans `data/raw/`.
- **Simulées :** les paliers de remise, les contrats et les capacités. Le jeu de données n'en contient pas. Tout gain calculé dépendra donc de ces hypothèses.
- **Limite :** on observe des livraisons depuis l'entrepôt, pas des achats au fabricant, et ces lignes n'ont pas de date de commande.

## Exécution

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt -e .
.venv\Scripts\python -m rebateguard.phase2a
.venv\Scripts\python -m pytest
```

L'analyse porte sur les années jusqu'à 2012 : 2013 et 2014 restent fermées. Elle demande aussi les tables de correspondance `data/reference/fournisseurs.csv` et `sites.csv`, pour l'instant hors du dépôt. Les résultats vont dans `outputs/phase2a/`.

## Simulateur Excel

[demo/simulateur_renouvellement.xlsx](demo/simulateur_renouvellement.xlsx) répond à une question : faut-il déplacer des volumes pour atteindre un palier de remise ? L'exemple est **entièrement inventé**, y compris la fourchette de ± 20 % sur les prix estimés.

1. Ouvrez l'onglet Paramètres et remplissez les cellules jaunes : fournisseurs, prix, volumes, paliers.
2. Pour chaque prix, choisissez « Ferme » si vous avez un devis, sinon « Estimé ».
3. Choisissez le palier visé, puis vos probabilités. Chaque total doit valoir 100 %.
4. Lisez l'onglet Décision : la réponse, la raison, le gain moyen et la remise minimale à négocier.
5. Si la réponse est « On ne peut pas conclure », demandez un devis, saisissez-le comme prix ferme et relisez.

Pour reconstruire et vérifier le fichier (Excel et PowerShell 7 nécessaires) :

```powershell
.venv\Scripts\python -m rebateguard.classeur
.venv\Scripts\python -m pytest tests/test_classeur.py
```

Un classeur rempli avec de vrais chiffres ne doit pas être ajouté au dépôt : tous les autres fichiers Excel sont ignorés par Git.

## Modèle Power BI

[powerbi/RebateGuard.pbip](powerbi/RebateGuard.pbip) contient le modèle et [trois pages](docs/pages_powerbi.md) : Synthèse, Contrats et paliers, Risque.

![Page Synthèse, chiffres inventés](docs/images/powerbi_synthese.png)

1. Ouvrez le fichier dans Power BI Desktop, puis Transformer les données > Modifier les paramètres.
2. `DossierProjet` : le dossier de ce dépôt. Pour ne pas enregistrer un chemin personnel, créez plutôt un raccourci, puis gardez la valeur `C:\RebateGuard` :

   ```powershell
   New-Item -ItemType Junction -Path C:\RebateGuard -Target (Get-Location)
   ```

3. `SourceDonnees` : « Démonstration » (données inventées, dans [demo/powerbi](demo/powerbi)) ou « Réel » (jusqu'en 2012, hors du dépôt).
4. Cliquez sur Actualiser.

| Table | Une ligne représente |
|---|---|
| Livraisons | une ligne de livraison |
| Produits | un conditionnement |
| Fabricants, Pays, Circuits | un fabricant réel, un pays, un circuit |
| Dates | un jour |
| Paliers (SIMULÉ) | un palier d'un fabricant pour une année |
| Resultats | un résultat de l'étude |

**Sécurité :** le rôle `Pays` ne montre que les achats de son pays. Les paliers et l'étude, qui portent sur tous les pays, lui sont masqués. Les noms du catalogue (produits, fabricants) restent visibles, sans montant.

Pour reconstruire les données et vérifier le modèle. Le test ouvre sa propre fenêtre Power BI Desktop, sur une copie, puis la referme :

```powershell
.venv\Scripts\python -m rebateguard.powerbi demo reel
.venv\Scripts\python -m pytest tests/test_powerbi.py
```

Sans les données réelles, utilisez `demo` seul.

## Documentation

- [Journal des décisions](docs/decisions.md)
- [Protocole du test](docs/protocole_test.md)
- [Registre des explications](docs/explications.md)
- [Plan de contrôles et résultats](docs/plan_controles.md)
- [Méthodes publiées utilisées](docs/methodes.md)
- [Relecture indépendante](docs/relecture_independante.md)
- [Dictionnaire de données](docs/dictionnaire_donnees.md)
- [Étude des données externes](docs/donnees_externes.md)
- [Plan des phases 3 à 5](docs/phases_3_a_5.md)
- [Les trois pages Power BI](docs/pages_powerbi.md)
- [Idées pour une version 2](docs/v2.md)
