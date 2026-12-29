"""Prepares the files the Power BI model reads, and recalculates each measure in Python to compare.

python -m rebateguard.powerbi demo   -> demo/powerbi     (made up, public)
python -m rebateguard.powerbi reel   -> outputs/powerbi  (real data up to 2012, not in Git)

The values written to the files stay in French, like the report.
"""

import datetime as dt
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from rebateguard import calcul
from rebateguard import donnees as dn
from rebateguard import preparation as pr

DOSSIERS = {"demo": dn.RACINE / "demo" / "powerbi", "reel": dn.RACINE / "outputs" / "powerbi"}
ORIGINES = ["SIMULÉ", "PRÉDIT", "EXTERNE", "CALCULÉ", "OBSERVÉ"]
CIRCUITS = pd.DataFrame([("Direct Drop", "Livraison directe : fabricant, transport ou client"),
                         ("From RDC", "Entrepôt : ne pas attribuer au fabricant")], columns=["Circuit", "Retard à attribuer à"])
TAUX = calcul.GRILLES["centrale"][1:]
LIGNES_MIN = 30
# Measure shown -> origin rank with real data (1 = SIMULÉ ... 4 = CALCULÉ)
PROVENANCE = {
    "Achats": 4, "Achats année précédente": 4, "Variation": 4, "Variation %": 4, "Quantité": 4, "Prix moyen": 4,
    "Part du fabricant": 4, "Concentration": 4, "Fabricants équivalents": 4, "Part du premier fabricant": 4,
    "Part à fabricant unique": 4, "Effet prix": 4, "Effet volume": 4, "Effet mix": 4, "Dont changement de fabricant": 4,
    "Effet produits nouveaux": 4, "Effet produits arrêtés": 4, "Montant de l'effet": 4, "Effet prix symboliques": 4, "Écart prix-volume-mix": 4,
    "Lignes livrées": 4, "Retard médian (jours)": 4, "Part en retard": 4, "Rang de retard": 4,
    "Achats du contrat": 4, "Prochain seuil": 1, "Montant manquant": 1, "Manque en %": 1, "Remise actuelle": 1,
    "Remise au prochain seuil": 1, "Situation": 1, "Seuil « proche »": 1, "Valeur du résultat": 1}


def _provenance():
    return pd.DataFrame([(m, r, ORIGINES[r - 1]) for m, r in PROVENANCE.items()], columns=["Mesure", "Rang", "Origine avec données réelles"])


def _paliers(contrats):
    """Three tiers per manufacturer and year: 1, 1.2 and 1.5 times the year before."""
    return pd.DataFrame([(f, a, k + 1, round(float(s), 2), TAUX[k]) for f, a, seuils in contrats for k, s in enumerate(seuils)],
                        columns=["CleFabricant", "Annee", "Palier", "Seuil", "Taux"])


def reel():
    d = dn.rattacher(dn.charger())
    if d.annee.max() > 2012:
        raise ValueError("2013-2014 are closed")
    cle = {c: {v: i + 1 for i, v in enumerate(sorted(d[c].unique()))} for c in ("produit", "fabricant", "pays")}
    liv = pd.DataFrame({"Id": d.id, "DateLivraison": d.date_livraison.dt.date, "DatePrevue": d.date_prevue.dt.date,
                        "CleProduit": d.produit.map(cle["produit"]), "CleFabricant": d.fabricant.map(cle["fabricant"]),
                        "ClePays": d.pays.map(cle["pays"]), "Circuit": d.circuit, "Quantite": d.quantite, "Valeur": d.valeur.round(2),
                        "PrixValide": (~d.prix_symbolique).astype(int)})
    p = d.drop_duplicates("produit")
    produits = pd.DataFrame({"CleProduit": p.produit.map(cle["produit"]), "Produit": p.description, "Dosage": p.dosage, "Forme": p.forme,
                             "UnitesParBoite": p.unites_par_pack, "Famille": p.famille, "SousClasse": p.sous_classe}).sort_values("CleProduit")
    x, contrats = pr.lignes_utiles(d), []
    for a in range(2009, 2013):
        q = pr.preparer(x[x.annee < a], a, "dernière année", 2.0, n_scenarios=2)
        contrats += [(cle["fabricant"][f], a, q.seuils[i]) for i, f in enumerate(q.fabricants)]
    pays = pd.DataFrame({"ClePays": cle["pays"].values(), "Pays": cle["pays"].keys()})
    resultats = pd.DataFrame([
        (1, "Gain d'une décision qui connaît les volumes", 0.0063, "Remises supposées de 2 à 5 %, 2009-2012. Sous le seuil de 1 % fixé avant."),
        (2, "Même calcul, règle simple tenue aux mêmes capacités", 0.0046, "Variante exploratoire, après verdict."),
        (3, "Même calcul, mêmes dépassements permis que la règle simple", 0.0075, "Variante exploratoire, après verdict."),
        (4, "Optimiser sans connaître les volumes", 0.0059, "Signe instable : négatif sans certains produits ou fabricants."),
        (5, "Seuil d'arrêt fixé à l'avance", 0.01, "Choix du projet, pas un seuil statistique.")],
        columns=["Ordre", "Resultat", "Valeur", "Limite"])
    return _assembler("Réel", 5, liv, produits, pd.DataFrame({"CleFabricant": cle["fabricant"].values(), "Fabricant": cle["fabricant"].keys()}),
                      pays, _paliers(contrats), resultats)


def demo():
    """Entirely made-up data, always the same. The countries and manufacturers don't exist."""
    g = np.random.default_rng(20261229)
    pays = ["Lumia", "Nordia", "Ostrie", "Sudéa", "Valoria"]
    fabricants = ["Alpha", "Bêta", "Delta", "Epsilon", "Gamma"]
    produits = [("Produit A", "100 mg", "Comprimé", 30, "Médicaments", 4.0), ("Produit A", "100 mg", "Comprimé", 60, "Médicaments", 7.5),
                ("Produit B", "50 mg", "Comprimé", 60, "Médicaments", 11.0), ("Produit C", "10 mg/ml", "Sirop", 1, "Médicaments", 3.2),
                ("Test D", "", "Kit", 25, "Tests", 28.0), ("Produit E", "200 mg", "Gélule", 30, "Médicaments", 16.0)]
    offre = {0: [0, 1], 1: [0, 1, 4], 2: [1, 2, 4], 3: [2, 4], 4: [3], 5: [0, 2]}
    lignes = []
    for annee in range(2021, 2025):
        for p, (*_, prix) in enumerate(produits):
            if (p == 5 and annee < 2022) or (p == 3 and annee > 2023):
                continue
            for _ in range(int(g.integers(30, 42))):
                choix = [f for f in offre[p] if not (f == 4 and annee < 2022)]
                f = int(g.choice(choix))
                c = int(g.choice(5, p=[0.1, 0.3, 0.15, 0.2, 0.25]))
                direct = bool(g.random() < (0.9 if f != 3 else 0.2))
                prevue = dt.date(annee, 1, 1) + dt.timedelta(days=int(g.integers(20, 330)))
                retard = round(g.normal({0: -2, 1: 9, 2: 1, 3: 4, 4: 0}[f] if direct else 5, 8))
                q = int(g.integers(20, 900)) * 10
                u = prix * 0.95 ** (annee - 2021) * (1 + 0.03 * (f - 2)) * g.uniform(0.97, 1.03)
                symbolique = g.random() < 0.01
                lignes.append((prevue + dt.timedelta(days=retard), prevue, p + 1, f + 1, c + 1, "Direct Drop" if direct else "From RDC", q,
                               round(q * (0.01 if symbolique else round(u, 2)), 2), int(not symbolique)))
    liv = pd.DataFrame(lignes, columns=["DateLivraison", "DatePrevue", "CleProduit", "CleFabricant", "ClePays", "Circuit", "Quantite",
                                        "Valeur", "PrixValide"]).sort_values(["DateLivraison", "CleProduit"], ignore_index=True)
    liv.insert(0, "Id", liv.index + 1)
    prod = pd.DataFrame([(i + 1, *z[:5]) for i, z in enumerate(produits)],
                        columns=["CleProduit", "Produit", "Dosage", "Forme", "UnitesParBoite", "Famille"])
    prod["SousClasse"] = ["Adulte", "Adulte", "Adulte", "Enfant", "Test", "Adulte"]
    v = liv[liv.PrixValide == 1].assign(a=lambda z: pd.to_datetime(z.DateLivraison).dt.year).groupby(["a", "CleFabricant"]).Valeur.sum()
    contrats = [(f, a, v[a - 1, f] * pr.MULTIPLES) for a in range(2022, 2025) for f in range(1, 6) if (a - 1, f) in v]
    resultats = pd.DataFrame([(1, "Gain d'une décision qui connaît les volumes", 0.004, "Chiffre inventé pour la démonstration."),
                              (2, "Optimiser sans connaître les volumes", 0.003, "Chiffre inventé pour la démonstration."),
                              (3, "Seuil d'arrêt fixé à l'avance", 0.02, "Chiffre inventé pour la démonstration.")],
                             columns=["Ordre", "Resultat", "Valeur", "Limite"])
    return _assembler("Démonstration", 1, liv, prod, pd.DataFrame({"CleFabricant": range(1, 6), "Fabricant": fabricants}),
                      pd.DataFrame({"ClePays": range(1, 6), "Pays": pays}), _paliers(contrats), resultats)


def _assembler(source, rang, liv, produits, fabricants, pays, paliers, resultats):
    annees = pd.to_datetime(liv.DateLivraison).dt.year
    acces = pd.DataFrame({"Utilisateur": [f"pays{k:02d}@exemple.test" for k in pays.ClePays], "ClePays": pays.ClePays})
    infos = pd.DataFrame([(source, rang, int(annees.min()), int(annees.max()))], columns=["Source", "RangSource", "AnneeMin", "AnneeMax"])
    return {"livraisons": liv, "produits": produits, "fabricants": fabricants, "pays": pays, "circuits": CIRCUITS, "paliers": paliers,
            "resultats": resultats, "acces": acces, "infos": infos, "provenance": _provenance()}


PROJET = dn.RACINE / "powerbi"
MODELE = PROJET / "RebateGuard.SemanticModel" / "definition"
SOURCES = {"demo": "Démonstration", "reel": "Réel"}


def interroger(lots, projet=PROJET):
    """Opens a copy of the project in Power BI Desktop and runs queries (name, connection, dax) for each source."""
    with tempfile.TemporaryDirectory() as t:
        entree, sortie = Path(t) / "demande.json", Path(t) / "reponse.json"
        cas = [{"nom": q, "parametres": {"DossierProjet": str(dn.RACINE), "SourceDonnees": SOURCES[q]},
                "requetes": [{"nom": n, "connexion": c, "dax": x} for n, c, x in requetes]} for q, requetes in lots.items()]
        entree.write_text(json.dumps({"projet": str(projet), "cas": cas}, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(dn.RACINE / "outils" / "powerbi.ps1"),
                            str(entree), str(sortie)], check=False, capture_output=True, timeout=240)
        if not sortie.exists():
            raise RuntimeError("Power BI Desktop rejected the project: " + r.stderr.decode("cp850", "replace"))
        return {c["nom"]: {x["nom"]: x for x in c["requetes"]} for c in json.loads(sortie.read_text(encoding="utf-8-sig"))["cas"]}


def ecrire(quoi):
    tables = {"demo": demo, "reel": reel}[quoi]()
    DOSSIERS[quoi].mkdir(parents=True, exist_ok=True)
    for nom, t in tables.items():
        t.to_csv(DOSSIERS[quoi] / f"{nom}.csv", index=False, encoding="utf-8", lineterminator="\n")
    return tables


if __name__ == "__main__":
    for quoi in sys.argv[1:]:
        t = ecrire(quoi)
        print(quoi, {n: len(x) for n, x in t.items()}, round(t["livraisons"].Valeur.sum(), 2))
