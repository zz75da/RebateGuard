"""The 20 made-up lines in demo/extract, run through the project's own code. Expected answers: expected.csv."""
import numpy as np
import pandas as pd

from rebateguard import analyses as an
from rebateguard import calcul
from rebateguard import donnees as dn
from rebateguard import modele as mo

DOSSIER = dn.RACINE / "demo" / "extract"
JOURNAL = {"Possible duplicates": "Doublon possible", "Token-price lines": "Prix du pack de 0,01 $",
           "Orders dated after delivery": "Commande après livraison",
           "Missing order dates": "Date de commande en texte (Direct Drop)", "Freight given as text": "Fret en texte"}
EFFETS = {"Price effect": "prix", "Volume effect": "volume", "Mix effect": "mix", "New products": "nouveaux",
          "Stopped products": "arretes", "Token prices": "symbolique", "Total change": "ecart"}


def calculer(dossier=DOSSIER):
    """{figure: value}, with the same names as expected.csv."""
    lues = len(pd.read_csv(dossier / "deliveries.csv", encoding="latin-1"))
    d = dn.rattacher(dn.charger(dossier / "deliveries.csv"), dossier)
    r = {"Lines in the file": lues, "Lines kept": len(d)}
    r |= {f"{a} purchases": d.valeur[d.annee == a].sum() for a in (2010, 2011)}
    pvm = an.prix_volume_mix(d).iloc[0]
    r |= {n: pvm[c] for n, c in EFFETS.items()}
    m = an.marquer(d, elargi=True)
    r["2011 purchases open to choice"] = m.valeur[m.arbitrable & (m.annee == 2011)].sum()
    t = d.pivot_table(index="fabricant", columns="annee", values="valeur", aggfunc="sum")
    seuils = t[2010].to_numpy()[:, None] * np.array([1.0, 1.2, 1.5])
    cumul, taux = t[2011].to_numpy(), calcul.GRILLES["centrale"]
    for f, c, n, x in zip(t.index, cumul, mo.palier(cumul, seuils), mo.remise(cumul, seuils, taux), strict=True):
        r |= {f"{f} 2011 purchases": c, f"{f} tier": n, f"{f} discount": x}
    journal = dn.controler(d)[0].set_index("controle").lignes
    return r | {n: journal[c] for n, c in JOURNAL.items()}


def comparer(dossier=DOSSIER):
    """One row per figure: worked out by hand, found by the code, same or not."""
    t, r = pd.read_csv(dossier / "expected.csv").set_index("figure"), calculer(dossier)
    if set(t.index) != set(r):
        raise ValueError(f"Figures without a match: {sorted(set(t.index) ^ set(r))}")
    t["code"] = pd.Series(r).reindex(t.index).astype(float)
    return t.assign(same=np.isclose(t.expected, t.code, rtol=0, atol=1e-6))
