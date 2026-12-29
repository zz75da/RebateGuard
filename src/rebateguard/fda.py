"""Extrait la liste FDA PEPFAR : couples produit-fabricant et date de disponibilité. Sensibilité seulement."""
import re

import pandas as pd
from lxml import html

from rebateguard import donnees as dn

PAGE = dn.RACINE / "data" / "external" / "fda_2026-12-29" / "base_pepfar.html"
DELAI = pd.Timedelta(days=30)  # date de mise en ligne inconnue : marge de prudence
FABRICANTS = {"aurobindo": "Aurobindo", "cipla": "Cipla", "emcure": "Emcure", "hetero": "Hetero",
              "macleods": "Macleods", "micro labs": "Micro Labs", "mylan": "Mylan (ex-Matrix)",
              "matrix": "Mylan (ex-Matrix)", "ranbaxy": "Ranbaxy", "sun pharma": "Ranbaxy", "strides": "Strides",
              "aspen": "Aspen", "pharmacare": "Aspen"}
MOLECULES = ["abacavir", "atazanavir", "didanosine", "dolutegravir", "darunavir", "efavirenz", "emtricitabine",
             "lamivudine", "lopinavir", "nevirapine", "raltegravir", "ritonavir", "stavudine", "tenofovir",
             "zidovudine"]


def _molecules(t):
    return frozenset(m for m in MOLECULES if m in t.lower())


def _forme(t):
    t = t.lower()
    for mot, forme in [("solution", "liquide"), ("suspension", "liquide"), ("capsule", "gélule"),
                       ("dispersible", "dispersible"), ("chewable", "dispersible"), ("tablet", "comprimé")]:
        if mot in t:
            return forme
    return "autre"


def _nombres(t):
    return sorted(float(n) for n in re.findall(r"\d+(?:\.\d+)?", t))


def _dosages(t, n_molecules):
    """Dosages possibles. Une virgule sépare des variantes d'un même produit."""
    if n_molecules == 1:
        return [[n] for n in _nombres(t)]
    return [_nombres(x) for x in re.split(r",|;| and (?=\d+\s*mg\s*/)", t)] + [_nombres(t)]


def charger(page=PAGE):
    t = html.fromstring(page.read_bytes().decode("latin-1"))
    tetes = [c.text_content().strip() for c in t.xpath("//th")]
    lignes = [[re.sub(r"\s+", " ", c.text_content()).strip() for c in r.xpath("./td")] for r in t.xpath("//tr")]
    f = pd.DataFrame([x for x in lignes if len(x) == len(tetes)], columns=tetes)
    dates = (f["Application Status History"] + " " + f["Date of FDA Approval or Tentative Approval"]).map(
        lambda x: min((pd.to_datetime(j, format="%m/%d/%Y", errors="coerce")
                       for j in re.findall(r"\d{1,2}/\d{1,2}/\d{4}", x)), default=pd.NaT))
    noms = (f["Company"] + " " + f["Manufacturer"]).str.lower()
    fab = noms.map(lambda x: next((v for k, v in FABRICANTS.items() if k in x), None))
    return pd.DataFrame({"demande": f["Application No."], "fabricant": fab, "molecules": f["Active Ingredient"].map(
        _molecules), "dosage": f["Strength"], "forme": f["Dosage Form"].map(_forme),
        "date_disponibilite": dates + DELAI})


def rattacher(liste, d):
    """Couples (produit, fabricant) des données ayant une autorisation, avec leur première date de disponibilité."""
    x = d[(d.groupe_produit == "ARV") & ~d.marque_proprietaire].drop_duplicates("produit")
    lignes = []
    for r in x.itertuples():
        mol, dose, forme = _molecules(r.molecule), _nombres(r.dosage), _forme(r.forme)
        for f in liste[liste.fabricant.notna() & liste.molecules.eq(mol)].itertuples():
            if f.forme == forme and any(dose == o for o in _dosages(f.dosage, len(mol))):
                lignes.append((r.produit, f.fabricant, f.date_disponibilite))
    t = pd.DataFrame(lignes, columns=["produit", "fabricant", "date_disponibilite"])
    return t.groupby(["produit", "fabricant"], as_index=False).date_disponibilite.min()
