"""Checks "ceiling" 1 with the independent calculation and shows where it comes from. Doesn't evaluate B, C or D."""
import numpy as np
import pandas as pd

from rebateguard import calcul, etude
from rebateguard import modele as mo
from rebateguard import reglages as rg
from rebateguard import verification as ve

x, p = rg.lignes(), rg.parametres()
brutes = x[["annee", "produit", "fabricant", "quantite", "valeur", "type_fournisseur", "libre"]].to_dict("records")
t = []
for c in etude.construire(x, rg.ANNEES, p):
    v, b = c.reel["volume"], c.reel["base"]
    k = mo.relever(v, b, c.pb.prix, c.pb.admis, c.capacite)
    a = mo.regle_simple(c.pb.volumes.mean(0), c.pb.base.mean(0), c.pb.prix, c.pb.admis, c.capacite)
    for g in etude.GRILLES:
        taux = calcul.GRILLES[g]
        # Same inputs as `etude.plafonds`: result taken from the cache
        z = calcul.lancer([((v, b, c.pb.prix, c.pb.admis, c.pb.seuils, taux, c.capacite * (1 + 0.1 * k)),
                            {"ecart": 1e-4, "temps": 1200})])[0][0]
        libre = np.full(len(b), np.inf)
        r = {}
        for nom, parts, cap, pas in (("A", a, c.capacite, c.pas), ("P", z, libre, 10_000)):
            r[nom] = etude.evaluer(c, parts, g, capacite=cap)
            r[nom + "0"] = etude.evaluer(c, parts, g, c.pb.prix, cap)
            d = {(c.pb.produits[i], c.pb.fabricants[j]): parts[i, j] for i, j in zip(*np.nonzero(c.pb.admis), strict=True)}
            r[nom + "v"] = ve.cout(brutes, c.annee, d, pas, taux)[0]
        t.append({"annee": c.annee, "grille": g, "net_A": r["A"]["net"], "net_P": r["P"]["net"],
                  "ecart_indep_%": 100 * max(abs(r[n + "v"] / r[n]["net"] - 1) for n in "AP"),
                  "avant_remise_M$": (r["A"]["brut"] - r["P"]["brut"]) / 1e6,
                  "remise_M$": (r["P"]["remise"] - r["A"]["remise"]) / 1e6,
                  "net_A0": r["A0"]["net"], "net_P0": r["P0"]["net"],
                  "paliers_A": r["A"]["palier"].sum(), "paliers_P_vises": r["P0"]["palier"].sum(),
                  "paliers_P_obtenus": r["P"]["palier"].sum(),
                  "contrats_P_sous_le_vise": (r["P"]["palier"] < r["P0"]["palier"]).sum(),
                  "bloque_A_M$": r["A"]["bloque"] / 1e6})
t = pd.DataFrame(t)
s = t.groupby("grille", as_index=False, sort=False).sum(numeric_only=True).assign(annee="cumul")
s["ecart_indep_%"] = t.groupby("grille", sort=False)["ecart_indep_%"].max().to_numpy()
t = pd.concat([t, s], ignore_index=True)
t["gain_%"] = 100 * (1 - t.net_P / t.net_A)
t["gain_prix_de_decision_%"] = 100 * (1 - t.net_P0 / t.net_A0)
rg.ecrire(t, "diagnostic_plafond")
print(t[t.grille.isin(["centrale", "témoin"]) | t.annee.eq("cumul")].drop(columns=["net_A", "net_P", "net_A0", "net_P0"]).round(3).to_string())
