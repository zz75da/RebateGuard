# Les 3 pages Power BI

Captures faites avec la démonstration : tous les chiffres y sont **inventés (SIMULÉ)**. Projet : [RebateGuard.pbip](../powerbi/RebateGuard.pbip).

## Règles communes

- **Titre :** une conclusion écrite par une mesure. Elle change avec les filtres et la source. « (sélection filtrée) » s'ajoute quand un filtre est actif.
- **Provenance :** en haut à droite, puis entre crochets dans le titre de chaque visuel.
- **Année :** « Dernière année » par défaut, soit 2024 avec la démonstration et 2012 avec les données réelles.
- **Couleurs :** bleu pour une hausse, orange pour une baisse, gris pour un total. Ces teintes viennent d'une palette conçue pour les daltoniens (Okabe-Ito). Les valeurs sont toujours écrites.
- **Nombre de visuels de données :** 4, 3 et 4. Titres, filtres et notes ne sont pas comptés.

## 1. Synthèse

![Page Synthèse, démonstration](images/powerbi_synthese.png)

**Question :** combien achète-t-on, à qui, et pourquoi le montant a-t-il changé ?

Le titre cite le plus grand effet dans le sens de la variation. « Malgré » cite le plus grand effet contraire, s'il atteint 10 % du premier.

### Une seule définition du prix-volume-mix

Celle de la phase 2A (décision 11), dans Python, Power BI, les documents et les futures slides. Le classeur Excel n'en contient pas.

| Effet | Calcul, pour les produits livrés les deux années |
|---|---|
| Prix | Quantité de l'année × écart de prix moyen du même conditionnement |
| Volume | Valeur précédente × variation du nombre total de boîtes, par sous-classe |
| Mix | Répartition des boîtes entre produits, aux prix précédents. Positif : la demande va vers des produits plus chers |
| Nouveaux, arrêtés, prix symboliques | À part |

**Changement signalé :** une première version des maquettes (décision 47, annulée) découpait autrement. Année 2012, données réelles, en M$ :

| Effet | Phase 2A, valable | Maquette, annulée |
|---|---|---|
| Prix | -35,2 | -30,3 |
| Changement de fabricant | compris dans le prix | -4,8 |
| Volume | -8,5 | +47,0, mix compris |
| Mix | +55,5 | |
| Nouveaux | +3,8 | +3,8 |
| Arrêtés | -4,7 | -4,7 |
| **Total** | **+10,9** | **+10,9** |

- **Prix :** acheter le même produit à un fabricant moins cher fait partie de l'effet prix. La page l'indique en note, sans l'ajouter.
- **Volume et mix :** deux effets de sens opposé en 2012. Les réunir faisait croire à une hausse des volumes.

## 2. Contrats et paliers

![Page Contrats et paliers, démonstration](images/powerbi_contrats.png)

**Question :** quels contrats sont proches d'un seuil, et quel fabricant livre en retard ?

- **« Proche » est une hypothèse,** réglable sur la page de 5 à 30 % ; 15 % par défaut.
- **Aucun contrat proche :** le titre l'écrit, et le tableau montre quand même tous les contrats.
- **Retards :** toutes les années chargées, même si une année est choisie. Le nombre de lignes et la médiane sont à côté de la part en retard. Pas de rang ni de conclusion sous 30 lignes.

## 3. Risque

![Page Risque, démonstration](images/powerbi_risque.png)

**Question :** de qui dépend-on, que font les prix, et que vaut vraiment l'optimisation ?

- **Démonstration :** résultats d'étude inventés, avec la phrase « Résultat réel : voir le README ».
- **Données réelles :** 0,63 % et ses limites, jamais dans les fichiers publics du rapport.

## Limites

- **Noms visibles :** un utilisateur limité à un pays voit les noms de tous les produits et fabricants, sans montant. Accepté.
- **Pour un seul pays :** le tableau des contrats et celui de l'étude sont vides. Leur titre explique pourquoi.
- **Paliers supposés :** les données ne contiennent aucun contrat.
- **Un effet décrit la variation,** il n'en donne pas la cause.
- **Vue par pays :** les chiffres ont été testés avec le vrai rôle. L'affichage a été contrôlé avec des fichiers réduits à un pays, pas avec le bouton « Afficher comme ».
