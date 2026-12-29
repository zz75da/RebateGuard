# Données externes

**Décision du 2026-12-29 :** FDA en sensibilité, OMS en scénarios hypothétiques, budgets PEPFAR écartés. La page FDA et son archive de 2009 ont ensuite été téléchargées dans `data/external/` (hors Git) ; elles ne sont pas encore extraites. **Pour l'OMS 2009, seul un résumé a été lu**, pas le document original.

Étude du 2026-12-29. À cette étape, seules des pages web ont été consultées.

## Règle commune

Toute variable externe porte une `date_disponibilite`, distincte de la date du fait décrit. Une décision pour l'année N n'utilise que ce qui était publié au plus tard le 31 décembre N-1. Une ligne sans date de disponibilité est refusée. Un test automatique le vérifiera en phase 2.

## Synthèse

| Source | Recommandation | Usage | Raison principale |
|---|---|---|---|
| a. Autorisations FDA PEPFAR | **Garder** | Test de sensibilité sur l'éligibilité des fournisseurs | Dates précises, bon raccordement, réutilisation libre |
| b. Recommandations OMS 2009 et 2013 | **Garder** | Scénarios de substitution fixés dans le protocole | Deux dates et quelques règles à saisir à la main |
| c. Budgets PEPFAR (amfAR) | **Écarter** | Aucun | Date de publication inconnue, donc risque de fuite temporelle |

## a. Autorisations FDA PEPFAR

| Critère | Constat |
|---|---|
| Lien | [Base PEPFAR](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=pepfar.page), [guide](https://www.fda.gov/international-programs/presidents-emergency-plan-aids-relief-pepfar/quick-reference-guide-pepfar-database), [liste archivée en mai 2009](https://webarchive.library.unt.edu/eot2008/20090511173005mp_/http:/www.fda.gov/oia/pepfar.htm) |
| Licence | Le contenu de www.fda.gov n'est pas protégé par le droit d'auteur, sauf mention contraire ([politique](https://www.fda.gov/about-fda/about-website/website-policies)). Aucune condition propre à la base n'a été vue. |
| Période | Du 3 décembre 2004 à 2025. L'archive de 2009 contient 91 lignes, jusqu'au 7 mai 2009. |
| Granularité | Une demande d'autorisation : société, fabricant, site, principe actif, dosage, forme, conditionnement (texte libre), historique du statut |
| Clé de jointure | Fabricant + principe actif + dosage + forme. Table de passage à écrire à la main (Matrix = Mylan, par exemple). |
| Correspondance attendue | Forte pour les médicaments génériques, nulle pour les tests de dépistage, que la base ne couvre pas. |
| Date de publication | Date d'autorisation ou d'autorisation provisoire. L'archive de 2009 prouve que ces dates étaient publiques à l'époque. Le délai exact de mise en ligne n'est pas connu. |

**Vérification manuelle :** 20 couples produit-fabricant (6 produits, première livraison directe avant 2010) ont été cherchés dans l'archive de 2009. Les 20 y figurent, et aucune première livraison ne précède l'autorisation. Cet échantillon porte sur les produits principaux : il ne garantit pas le même taux pour les autres.

**Précautions :**
- Retenir la date d'autorisation **provisoire** quand elle existe : elle suffit pour les achats PEPFAR. La date d'approbation complète est souvent bien plus tardive.
- Les demandes retirées restent dans la base, ce qui limite le biais de survie.
- « Autorisé » ne veut pas dire « disponible » ni « enregistré dans le pays ».
- Une partie de la page n'a été lue qu'à travers un extrait automatique. Les dates postérieures à mai 2009 seront à contrôler ligne à ligne.

## b. Recommandations OMS

| Critère | Novembre 2009 (Rapid Advice) | Juin 2013 (lignes directrices consolidées) |
|---|---|---|
| Lien | [Notice IRIS](https://iris.who.int/items/e10af3f9-8e56-416e-a966-b9155f49bfef) (accès refusé), [résumé i-Base](https://i-base.info/htb/7828) | [Notice OMS](https://www.who.int/publications/i/item/9789241505727), [copie du texte](https://docs.bvsalud.org/biblioref/2022/02/1354954/9789241505727_eng.pdf) (non ouverte, vue dans les résultats de recherche) |
| Date de disponibilité | Fin novembre 2009 selon i-Base, communiqué cité au 1er décembre 2009 | 30 juin 2013 selon la notice OMS |
| Utilisable à partir de | Décision 2010 | **Décision 2014, pas 2013** |
| Contenu utile | Passage de la stavudine (d4T) à d'autres traitements ; première ligne à base de zidovudine ou de ténofovir ; seconde ligne lopinavir/r ou atazanavir/r | Combinaison fixe ténofovir + lamivudine (ou emtricitabine) + éfavirenz préférée ; arrêt de la stavudine en première ligne |
| Licence | Non vérifiée | « All rights reserved » sur la notice, alors que la [politique générale](https://www.who.int/about/policies/publishing/copyright) annonce CC BY-NC-SA 3.0 IGO. Nous citerons les faits et le lien, sans reproduire le texte. |

- **Granularité :** mondiale, par traitement. Aucune donnée par pays.
- **Clé de jointure :** principes actifs de la colonne `Molecule/Test Type`. Correspondance attendue forte pour les antirétroviraux, nulle pour les tests.
- **Limite principale :** le délai d'adoption par pays n'est pas connu. Les taux de substitution seront donc des **hypothèses**, pas des mesures. Ils devront être fixés dans le protocole avant le test.
- **À vérifier :** les règles de 2009 viennent d'une source secondaire. Il faudra relire le document original avant de les coder.

## c. Budgets PEPFAR par pays

| Critère | Constat |
|---|---|
| Lien | [Base amfAR](https://copsdata.amfar.org/), [présentation](https://copsdata.amfar.org/about) |
| Licence | Aucune condition d'utilisation trouvée |
| Période | 2005 à 2023 selon l'accueil, 2005 à 2015 selon la présentation |
| Granularité | Pays, année du plan, partenaire, code budgétaire. « Partnership for Supply Chain Management » y figure sous deux libellés. |
| Clé de jointure | Pays + année. L'année budgétaire américaine (octobre à septembre) ne suit pas l'année civile de nos contrats. |
| Correspondance attendue | Probablement bonne sur les pays, non mesurée. Une ligne « Not Available » porte 13,89 % des montants sans partenaire. |
| Date de publication | **Non trouvée.** L'[archive de pepfar.gov](https://webarchive.library.unt.edu/web/20130213203655/http://www.pepfar.gov/about/c19388.htm) montre un plan 2010 mis à jour en avril 2011 et un plan 2011 mis à jour en février 2012. |

**Pourquoi l'écarter :**
- Les montants publiés peuvent dater d'après la décision. Le plan 2011, dans sa version de février 2012, n'était pas connu le 31 décembre 2011.
- Ce sont des budgets **prévus**, pas des dépenses réelles.
- Aucun export n'a été trouvé, et la base se dit encore en version bêta.
- Trop peu d'années de réglage pour prouver un gain face à une référence simple.

**Condition pour rouvrir le sujet :** retrouver une version datée de chaque plan, publiée avant la décision.

## Sources de contexte

Les prix GPRM (OMS) et les données ONUSIDA n'ont pas été étudiés ici. Ils pourront servir de contexte, jamais à la prévision ni à l'optimisation. Aucune épidémie ponctuelle (H1N1, Ebola) ne sera utilisée comme variable.

## Pages inaccessibles

Notice IRIS de 2009 (erreur 403), article PMC3699697 (contrôle anti-robot), ancienne page amfAR (certificat invalide), chapitre des National Academies (contrôle anti-robot), une page KFF (erreur 404).
