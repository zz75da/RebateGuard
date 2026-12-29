# Dictionnaire de données

Table propre : `outputs/phase1/achats_propres.csv`, une ligne par ligne de livraison du fichier source. Aucune ligne n'est supprimée. Toutes ces données sont **réelles**, sauf les colonnes dites calculées.

## Colonnes d'origine

| Colonne | Nom source | Type | Remarque |
|---|---|---|---|
| id | ID | entier | Identifiant unique |
| projet, pq, commande, expedition | Project Code, PQ #, PO / SO #, ASN/DN # | texte | Références internes |
| pays | Country | texte | Le « membre » du groupement |
| gestionnaire | Managed By | texte | |
| circuit | Fulfill Via | texte | `Direct Drop` ou `From RDC` |
| incoterm | Vendor INCO Term | texte | Non renseigné pour `From RDC` |
| transport | Shipment Mode | texte | Valeurs manquantes |
| date_devis, date_commande | PQ First Sent to Client Date, PO Sent to Vendor Date | date | Vides si le fichier contient du texte ; le texte est gardé dans `*_brut` |
| date_prevue, date_livraison, date_enregistrement | Scheduled Delivery, Delivered to Client, Delivery Recorded Date | date | Toujours remplies |
| groupe_produit, sous_classe | Product Group, Sub Classification | texte | ARV, tests, paludisme |
| fournisseur | Vendor | texte | « SCMS from RDC » masque le vrai fournisseur. Noms rétroactifs (AbbVie dès 2006) |
| description, molecule, marque, dosage, forme | Item Description, Molecule/Test Type, Brand, Dosage, Dosage Form | texte | `Generic` est commun à plusieurs fabricants |
| unites_par_pack | Unit of Measure (Per Pack) | entier | |
| quantite | Line Item Quantity | entier | En packs |
| valeur | Line Item Value | décimal | USD, hors fret |
| prix_pack, prix_unitaire | Pack Price, Unit Price | décimal | USD. Le prix unitaire est arrondi : ne pas l'utiliser |
| site | Manufacturing Site | texte | Renseigné aussi pour `From RDC` |
| premiere_ligne | First Line Designation | texte | |
| poids, fret | Weight (Kilograms), Freight Cost (USD) | décimal | Vides si texte ; texte gardé dans `*_brut`, jamais remplacé par zéro |
| assurance | Line Item Insurance (USD) | décimal | Valeurs manquantes |

## Colonnes calculées

| Colonne | Définition |
|---|---|
| annee | Année de `date_livraison` |
| direct | Vrai si `circuit` = `Direct Drop` |
| produit | description + dosage + forme + unités par pack |
| famille | Médicaments (ARV, ACT, ANTM) ou Tests (HRDT, MRDT) |
| accessoire | Consommable accompagnant un test (lancettes, tampons) |
| prix_symbolique | Prix du pack inférieur ou égal à 0,01 $ |
| marque_proprietaire | Marque autre que `Generic`, ou nom de marque entre crochets dans la description (hors `[DON]`) |
| groupe, type_fournisseur | Table `fournisseurs.csv` ; vides pour `From RDC` |
| fabricant | Table `sites.csv`, à partir du site de fabrication |
