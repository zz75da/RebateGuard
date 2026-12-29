# Data dictionary

The clean table is `outputs/phase1/achats_propres.csv`, with one row per delivery line in the source file. No row was dropped. Everything here is **real data**, apart from the columns listed as calculated. Column names are in French because the code uses them.

## Original columns

| Column | Source name | Type | Notes |
|---|---|---|---|
| id | ID | integer | Unique ID |
| projet, pq, commande, expedition | Project Code, PQ #, PO / SO #, ASN/DN # | text | Internal references |
| pays | Country | text | The "member" of the buying group |
| gestionnaire | Managed By | text | |
| circuit | Fulfill Via | text | `Direct Drop` or `From RDC` |
| incoterm | Vendor INCO Term | text | Not filled in for `From RDC` |
| transport | Shipment Mode | text | Some values missing |
| date_devis, date_commande | PQ First Sent to Client Date, PO Sent to Vendor Date | date | Empty when the file holds text; the text is kept in `*_brut` |
| date_prevue, date_livraison, date_enregistrement | Scheduled Delivery, Delivered to Client, Delivery Recorded Date | date | Always filled in |
| groupe_produit, sous_classe | Product Group, Sub Classification | text | ARVs, tests, malaria |
| fournisseur | Vendor | text | "SCMS from RDC" hides the real supplier. Names were changed retroactively (AbbVie shows up from 2006) |
| description, molecule, marque, dosage, forme | Item Description, Molecule/Test Type, Brand, Dosage, Dosage Form | text | `Generic` is shared by several manufacturers |
| unites_par_pack | Unit of Measure (Per Pack) | integer | |
| quantite | Line Item Quantity | integer | In packs |
| valeur | Line Item Value | decimal | USD, freight not included |
| prix_pack, prix_unitaire | Pack Price, Unit Price | decimal | USD. The unit price is rounded: don't use it |
| site | Manufacturing Site | text | Filled in for `From RDC` too |
| premiere_ligne | First Line Designation | text | |
| poids, fret | Weight (Kilograms), Freight Cost (USD) | decimal | Empty when it's text; the text is kept in `*_brut`, never turned into zero |
| assurance | Line Item Insurance (USD) | decimal | Some values missing |

## Calculated columns

| Column | Definition |
|---|---|
| annee | Year of `date_livraison` |
| direct | True if `circuit` = `Direct Drop` |
| produit | description + dosage + form + units per pack |
| famille | Drugs (ARV, ACT, ANTM) or tests (HRDT, MRDT) |
| accessoire | Consumable that goes with a test (lancets, swabs) |
| prix_symbolique | Pack price of $0.01 or less |
| marque_proprietaire | Any brand other than `Generic`, or a brand name in brackets in the description (except `[DON]`) |
| groupe, type_fournisseur | From the `fournisseurs.csv` table; empty for `From RDC` |
| fabricant | From the `sites.csv` table, based on the manufacturing site |
