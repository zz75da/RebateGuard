# RebateGuard : simulateur de renouvellement de contrats fournisseurs

**Question :** quels contrats renouveler, avec quels volumes engagés, sans compter sur des remises qu'on n'obtiendra pas ?

**État :** phase 2B terminée, critère d'arrêt atteint. Avec des remises **supposées** de 2 à 5 %, connaître parfaitement les volumes n'aurait rapporté que 0,63 % sur 2009-2012, sous le seuil de 1 % fixé à l'avance. Le test final sur 2013-2014 n'est pas lancé. Pour comprendre : [page pour un directeur des achats](docs/explique_directeur_achats.md).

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

## Documentation

- [Journal des décisions](docs/decisions.md)
- [Protocole du test](docs/protocole_test.md)
- [Registre des explications](docs/explications.md)
- [Plan de contrôles et résultats](docs/plan_controles.md)
- [Méthodes publiées utilisées](docs/methodes.md)
- [Relecture indépendante](docs/relecture_independante.md)
- [Dictionnaire de données](docs/dictionnaire_donnees.md)
- [Étude des données externes](docs/donnees_externes.md)
