# Journal des décisions

Statuts : **retenue** (option prudente choisie par défaut, modifiable) ou **à valider** (attend une réponse).

| N° | Date | Sujet | Décision | Raison | Statut |
|---|---|---|---|---|---|
| 1 | 2026-12-29 | Python | Version 3.12 dans `.venv` | Déjà installée. La commande `python` par défaut du poste est une 3.9, trop ancienne : le `.venv` sera créé avec `py -3.12`. | Retenue |
| 2 | 2026-12-29 | Année d'un achat | Année de `Delivered to Client Date` | Champ toujours rempli, alors que les dates de commande contiennent du texte. | Retenue |
| 3 | 2026-12-29 | Produit comparable | Même `Item Description`, `Dosage`, `Dosage Form` et `Unit of Measure (Per Pack)` | Évite de comparer des conditionnements différents. L'incoterm est signalé à part. | Retenue |
| 4 | 2026-12-29 | Données réelles | `data/` et `outputs/` hors de Git, ainsi que tout CSV, Excel, Parquet ou PBIX. Seule exception : `demo/*.csv`, synthétique. | Licence à confirmer. | Retenue |
| 5 | 2026-12-29 | Identité des fournisseurs | Regrouper les noms d'un même groupe par une table de correspondance explicite et relue | Plusieurs noms semblent désigner le même groupe (Abbott et AbbVie, Aurobindo). Sans regroupement, le cumul annuel et la concurrence sont faussés. | À valider |
| 6 | 2026-12-29 | Produits de marque | Ne pas ouvrir à l'arbitrage les produits à fabricant unique. Leur volume compte quand même dans le cumul du fournisseur. | Plusieurs vendeurs d'un même produit de marque ne sont pas forcément des concurrents : ce sont parfois des distributeurs. | À valider |
| 7 | 2026-12-29 | Définition d'un contrat | Un contrat = un fournisseur × une année, avec une ligne de volume engagé par produit | Le fichier ne contient pas de contrats. Cette maille suit celle de la remise. | À valider |

## Transparence sur la période de test

Le 2026-12-29, pendant le cadrage, des statistiques descriptives ont été calculées sur toutes les années, **2013 et 2014 comprises** : nombre de lignes, valeur, nombre de fournisseurs, de produits et de pays, et part de la valeur dont le produit avait déjà un ou plusieurs fournisseurs. Aucune stratégie, prévision ou remise n'a été évaluée. L'examen des noms de fournisseurs et des prix par produit s'est limité aux années jusqu'à 2012.

Ces chiffres ne doivent pas servir à régler le protocole de la phase 2.
