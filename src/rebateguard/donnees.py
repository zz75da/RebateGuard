"""Ingestion, typage et contrôles. Aucune ligne n'est supprimée : les anomalies sont signalées et journalisées."""
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[2]
BRUT = RACINE / "data" / "raw" / "SCMS_Delivery_History_Dataset_20150929.csv"
REFERENCE = RACINE / "data" / "reference"
ANNEE_MAX = 2012  # 2013 et après restent fermées jusqu'au test unique (phase 2C)
PRIX_SYMBOLIQUE = 0.01  # prix du pack au plus égal à ce montant : don ou prix nominal
SEUIL_PRIX_ATYPIQUE = 5  # rapport à la médiane du produit la même année

COLONNES = {
    "ID": "id", "Project Code": "projet", "PQ #": "pq", "PO / SO #": "commande", "ASN/DN #": "expedition",
    "Country": "pays", "Managed By": "gestionnaire", "Fulfill Via": "circuit", "Vendor INCO Term": "incoterm",
    "Shipment Mode": "transport", "PQ First Sent to Client Date": "date_devis",
    "PO Sent to Vendor Date": "date_commande", "Scheduled Delivery Date": "date_prevue",
    "Delivered to Client Date": "date_livraison", "Delivery Recorded Date": "date_enregistrement",
    "Product Group": "groupe_produit", "Sub Classification": "sous_classe", "Vendor": "fournisseur",
    "Item Description": "description", "Molecule/Test Type": "molecule", "Brand": "marque",
    "Dosage": "dosage", "Dosage Form": "forme", "Unit of Measure (Per Pack)": "unites_par_pack",
    "Line Item Quantity": "quantite", "Line Item Value": "valeur", "Pack Price": "prix_pack",
    "Unit Price": "prix_unitaire", "Manufacturing Site": "site", "First Line Designation": "premiere_ligne",
    "Weight (Kilograms)": "poids_brut", "Freight Cost (USD)": "fret_brut", "Line Item Insurance (USD)": "assurance",
}
CLE_PRODUIT = ["description", "dosage", "forme", "unites_par_pack"]
CLE_DOUBLON = ["pq", "commande", "expedition", "description", "dosage", "quantite", "valeur", "date_livraison"]
REPERES = {"lignes": 10324, "colonnes": 33, "valeur_M$": 1627.6, "pays": 43, "debut": "2006-05-02",
           "fin": "2015-09-14", "lignes_direct": 4920, "valeur_direct_M$": 542.2, "fournisseurs_direct": 72,
           "lignes_rdc": 5404, "valeur_rdc_M$": 1085.4}


def charger(chemin=BRUT, annee_max=ANNEE_MAX):
    """Lit le fichier brut et type les colonnes. Le texte d'origine des dates, du poids et du fret est gardé.

    Les lignes postérieures à `annee_max` sont écartées dès la lecture. `None` ouvre toutes les années.
    """
    brut = pd.read_csv(chemin, encoding="latin-1", dtype=str, keep_default_na=False)
    if list(brut.columns) != list(COLONNES):
        raise ValueError("Colonnes inattendues dans le fichier brut")
    d = brut.rename(columns=COLONNES)
    if annee_max is not None:
        annee = pd.to_datetime(d["date_livraison"], format="mixed").dt.year
        d = d[annee <= annee_max].reset_index(drop=True)
    for c in ["id", "unites_par_pack", "quantite", "valeur", "prix_pack", "prix_unitaire"]:
        d[c] = pd.to_numeric(d[c])
    d["assurance"] = pd.to_numeric(d["assurance"].replace("", None))
    for c in ["poids", "fret"]:
        d[c] = pd.to_numeric(d[f"{c}_brut"], errors="coerce")
    for c in ["date_prevue", "date_livraison", "date_enregistrement"]:
        d[c] = pd.to_datetime(d[c], format="mixed")
    for c in ["date_devis", "date_commande"]:
        d[f"{c}_brut"] = d[c]
        d[c] = pd.to_datetime(d[c], format="mixed", errors="coerce")
    d["annee"] = d["date_livraison"].dt.year
    d["direct"] = d["circuit"].eq("Direct Drop")
    d["produit"] = d[CLE_PRODUIT].astype(str).agg(" | ".join, axis=1)
    d["famille"] = d["groupe_produit"].map(
        {"ARV": "Médicaments", "ACT": "Médicaments", "ANTM": "Médicaments", "HRDT": "Tests", "MRDT": "Tests"})
    d["accessoire"] = d["sous_classe"].eq("HIV test - Ancillary")
    d["prix_symbolique"] = d["prix_pack"].le(PRIX_SYMBOLIQUE)
    entre_crochets = d["description"].str.extract(r"\[([^\]]+)\]")[0]
    d["marque_proprietaire"] = d["marque"].ne("Generic") | (entre_crochets.notna() & entre_crochets.ne("DON"))
    return d


def mesurer_reperes(d):
    x, r = d[d.direct], d[~d.direct]
    return {"lignes": len(d), "colonnes": len(COLONNES), "valeur_M$": round(d.valeur.sum() / 1e6, 1),
            "pays": d.pays.nunique(), "debut": str(d.date_livraison.min().date()),
            "fin": str(d.date_livraison.max().date()), "lignes_direct": len(x),
            "valeur_direct_M$": round(x.valeur.sum() / 1e6, 1), "fournisseurs_direct": x.fournisseur.nunique(),
            "lignes_rdc": len(r), "valeur_rdc_M$": round(r.valeur.sum() / 1e6, 1)}


def controler(d):
    """Renvoie (journal, lignes signalées). Le journal garde aussi les contrôles sans anomalie."""
    ecart = (d.valeur - d.quantite * d.prix_pack).abs()
    normal = d[~d.prix_symbolique]
    ratio = normal.prix_pack / normal.groupby(["produit", "annee"]).prix_pack.transform("median")
    atypique = ((ratio > SEUIL_PRIX_ATYPIQUE) | (ratio < 1 / SEUIL_PRIX_ATYPIQUE)).reindex(d.index, fill_value=False)
    garde = "Conservée et signalée"
    regles = [
        ("Identifiant en double", d.id.duplicated(keep=False), "Aucune", "ID doit être unique"),
        ("Ligne identique hors ID", d.drop(columns="id").duplicated(), garde,
         "Toutes les colonnes sont égales sauf ID, hors première ligne ; incluse dans « Doublon possible »"),
        ("Doublon possible", d.duplicated(CLE_DOUBLON), garde,
         "Même commande, expédition, produit, quantité, valeur et date, hors première ligne ; livraison fractionnée ?"),
        ("Quantité nulle ou négative", d.quantite.le(0), "Aucune", "Quantité attendue positive"),
        ("Valeur négative", d.valeur.lt(0), "Aucune", "Valeur attendue positive"),
        ("Prix du pack nul", d.prix_pack.eq(0), "Exclue des comparaisons de prix", "Don ou remplacement probable"),
        ("Prix du pack de 0,01 $", d.prix_symbolique & d.prix_pack.gt(0), "Exclue des comparaisons de prix",
         "Prix symbolique, pas un prix de marché"),
        ("Prix unitaire arrondi à zéro", d.prix_unitaire.eq(0) & ~d.prix_symbolique, garde,
         "Arrondi à deux décimales : seul le prix du pack est utilisé"),
        ("Prix atypique", atypique, garde,
         f"Plus de {SEUIL_PRIX_ATYPIQUE} fois au-dessus ou au-dessous de la médiane du produit cette année-là"),
        ("Valeur différente de quantité × prix", ecart.gt(d.quantite * 0.005 + 0.011), garde,
         "Écart supérieur à ce que l'arrondi du prix au centime explique"),
        ("Commande après livraison", d.date_commande.gt(d.date_livraison), garde, "Ordre des dates impossible"),
        ("Devis après commande", d.date_devis.gt(d.date_commande), garde, "Ordre des dates improbable"),
        ("Enregistrement avant livraison", d.date_enregistrement.lt(d.date_livraison), garde, "Ordre impossible"),
        ("Date de commande en texte (Direct Drop)", d.direct & d.date_commande.isna(), "Mise à vide, texte gardé",
         "« Date Not Captured »"),
        ("Fret en texte", d.fret.isna(), "Mise à vide, texte gardé",
         "Renvoi à une autre ligne, fret inclus ou facturé à part ; jamais remplacé par zéro"),
        ("Poids en texte", d.poids.isna(), "Mise à vide, texte gardé", "Renvoi à une autre ligne ou saisi à part"),
        ("Dosage absent", d.dosage.isin(["", "N/A"]), garde, "Normal pour les tests de dépistage"),
        ("Dosage absent pour un médicament", d.dosage.isin(["", "N/A"]) & d.famille.eq("Médicaments"), "Aucune",
         "Empêcherait de comparer les produits"),
        ("Mode de transport absent", d.transport.isin(["", "N/A"]), garde, "Non utilisé dans les calculs"),
        ("Site de fabrication non identifié", d.site.isin(["", "Not Applicable"]), "Exclue des produits comparables",
         "Fabricant inconnu"),
        ("Marque « Generic » mais nom de marque dans la description",
         d.marque.eq("Generic") & d.marque_proprietaire, "Traitée comme produit de marque", "Champ Brand erroné"),
    ]
    journal = pd.DataFrame([{"controle": n, "lignes": int(m.sum()), "dont_direct": int((m & d.direct).sum()),
                                 "valeur_USD": round(d.valeur[m].sum(), 2),
                                 "traitement": t if m.any() else "Rien à traiter", "raison": r}
                            for n, m, t, r in regles])
    signalees = pd.concat([d.loc[m, ["id", "annee", "circuit", "fournisseur", "description", "quantite",
                                    "prix_pack", "valeur"]].assign(controle=n) for n, m, _, _ in regles])
    return journal, signalees


def rattacher(d, reference=REFERENCE):
    """Ajoute le groupe fournisseur et le fabricant réel ; échoue si un nom manque dans les référentiels."""
    f = pd.read_csv(reference / "fournisseurs.csv", sep=";", encoding="utf-8-sig").set_index("nom_origine")
    s = pd.read_csv(reference / "sites.csv", sep=";", encoding="utf-8-sig").set_index("site_origine")
    manquants = sorted(set(d.fournisseur[d.direct]) - set(f.index)) + sorted(set(d.site) - set(s.index))
    if manquants or not f.index.is_unique or not s.index.is_unique:
        raise ValueError(f"Référentiel incomplet ou en double : {manquants}")
    return d.assign(groupe=d.fournisseur.map(f.groupe), type_fournisseur=d.fournisseur.map(f.type),
                    fabricant=d.site.map(s.fabricant))
