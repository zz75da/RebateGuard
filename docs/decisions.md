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
| 11 | 2026-12-29 | Prix-volume-mix | Calcul par sous-classe puis somme. Produits nouveaux, arrêtés et prix symboliques à part. | Un pack de 100 tests et un flacon de 60 comprimés ne s'additionnent pas. | Retenue |
| 12 | 2026-12-29 | Standard Diagnostics | Séparé d'Inverness, qui en détient la majorité depuis février 2010 | Doute signalé dans la table. | À valider |
| 13 | 2026-12-29 | Tables de correspondance | `data/reference/`, hors Git | Elles contiennent des noms issus des données réelles. Conséquence : un clone ne peut pas rejouer la phase 1. | À valider |
| 14 | 2026-12-29 | Périmètre de la phase 2 | Proposition : ajouter `From RDC` au niveau du fabricant | `Direct Drop` seul mélange la demande et le choix du circuit. | À valider |
| 15 | 2026-12-29 | Données externes | Proposition : garder FDA et OMS, écarter les budgets. Voir [l'étude](donnees_externes.md). | Dates de publication des budgets introuvables. | À valider |

## Transparence sur la période 2013-2014

Cette période est **« non utilisée pour les réglages »**. Ce n'est **pas un test à l'aveugle** :

- des statistiques descriptives de 2013 et 2014 ont été vues lors du choix du jeu de données, avant ce projet ;
- le 2026-12-29, pendant le cadrage, l'assistant a calculé sur toutes les années, 2013 et 2014 comprises, le nombre de lignes, la valeur, le nombre de fournisseurs, de produits et de pays, et la part de la valeur dont le produit avait déjà un ou plusieurs fournisseurs ;
- pendant la phase 1, les contrôles de qualité ont porté sur toutes les années. Ils ont affiché quelques lignes de 2013 et 2014 : doublons, prix nuls ou atypiques, noms des fournisseurs et des sites.

Aucune stratégie, prévision ou remise n'a été évaluée sur ces années. Les analyses métier s'arrêtent à 2012 : le code refuse toute donnée postérieure, et un test le vérifie.
