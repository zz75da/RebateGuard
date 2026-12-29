"""The only settings allowed: forecast, spread, number of scenarios. No saving is calculated here.

python -m rebateguard.reglages [prevision 
 stabilite]
"""
import json
import sys
import time

import numpy as np
import pandas as pd

from rebateguard import calcul
from rebateguard import donnees as dn
from rebateguard import modele as mo
from rebateguard import preparation as pr

ANNEES = (2009, 2010, 2011, 2012)
LARGEURS = (1.0, 1.5, 2.0)
SORTIE = dn.RACINE / "outputs" / "phase2b"
FICHIER = dn.RACINE / "docs" / "parametres.json"


def lignes():
    return pr.lignes_utiles(dn.rattacher(dn.charger()))


def ecrire(t, nom):
    SORTIE.mkdir(parents=True, exist_ok=True)
    t.to_csv(SORTIE / f"{nom}.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
    return t


def previsions(x, annee, methode):
    """Planned and actual by (product, country), for products open to choice at the end of N-1, valued at decision prices."""
    h = x[x.annee < annee]
    livres = h[h.libre].groupby("produit").fabricant.nunique()
    produits = sorted(livres[livres >= 2].index)
    q = pr._table(h[h.libre & h.produit.isin(produits)].assign(unite=lambda z: z.produit), "quantite",
                  list(range(pr.DEBUT, annee)))
    prevu = pr.prevoir(q, annee - 1, methode, pr._croissance(h, produits))
    reel = x[(x.annee == annee) & x.libre & x.produit.isin(produits)].groupby(["produit", "pays"]).quantite.sum()
    t = pd.concat({"prevu": prevu, "reel": reel}, axis=1).fillna(0.0)
    t.index.names = ["produit", "pays"]
    prix = pr.prix_decision(h, annee).groupby(level=0).mean()
    return t.mul(prix.reindex(t.index.get_level_values("produit")).to_numpy(), axis=0).reset_index()


def erreur(t, niveau):
    g = t.groupby(niveau)[["prevu", "reel"]].sum() if niveau else t[["prevu", "reel"]].sum().to_frame().T
    return (g.prevu - g.reel).abs().sum() / g.reel.sum()


def choisir_prevision(x):
    lignes_, tout = [], {}
    for m in pr.METHODES:
        for a in ANNEES:
            t = tout[m, a] = previsions(x, a, m)
            lignes_.append({"methode": m, "annee": a, "wape_produit": erreur(t, "produit"),
                            "biais": t.prevu.sum() / t.reel.sum() - 1, "wape_pays": erreur(t, "pays"),
                            "wape_produit_pays": erreur(t, ["produit", "pays"]), "produits": t.produit.nunique(),
                            "couples": len(t)})
    r = pd.DataFrame(lignes_)
    w = r.pivot(index="annee", columns="methode", values="wape_produit")
    ref = pr.METHODES[0]
    ok = [m for m in pr.METHODES[1:] if w[m].mean() <= 0.95 * w[ref].mean() and (w[m] < w[ref]).sum() >= 3]
    return r, min(ok, key=lambda m: w[m].mean()) if ok else ref


def couverture(x, methode, largeur, plafonner, n=2000):
    """Share of real volumes between P10 and P90, and distribution of total volume against the forecast."""
    dedans, dist = [], []
    for a in ANNEES:
        h = x[x.annee < a]
        pb = pr.preparer(h, a, methode, largeur, n, graine=99, plafonner=plafonner)
        reel = pr.realite(h, x[x.annee == a], pb)["volume"]
        prix = np.nanmean(pb.prix, axis=1)
        bas, haut = np.quantile(pb.volumes, [0.1, 0.9], axis=0)
        dedans += [{"annee": a, "produit": p, "dedans": bool(b <= v <= c), "sous": bool(v < b)}
                   for p, v, b, c in zip(pb.produits, reel, bas, haut, strict=True)]
        valeur = pb.volumes * prix
        gros = np.argsort(-valeur.mean(0))[:5]
        for nom, v, vrai in [("Total", valeur.sum(1), (reel * prix).sum()),
                             *((pb.produits[u], valeur[:, u], reel[u] * prix[u]) for u in gros)]:
            v, vrai = v / v.mean(), vrai / v.mean()
            dist.append({"annee": a, "volume": nom, "moyenne": 1.0, "mediane": np.median(v), "P10": np.quantile(v, 0.1),
                         "P90": np.quantile(v, 0.9), "reel_sur_prevu": vrai})
    return pd.DataFrame(dedans), pd.DataFrame(dist)


def etape_prevision():
    x = lignes()
    erreurs, methode = choisir_prevision(x)
    ecrire(erreurs, "erreurs_prevision")
    print(erreurs.round(3).to_string(), "\n-> forecast:", methode)
    plafonner = False
    while True:
        essais = {g: couverture(x, methode, g, plafonner) for g in LARGEURS}
        taux = {g: e[0].dedans.mean() for g, e in essais.items()}
        largeur = min(LARGEURS, key=lambda g: abs(taux[g] - 0.8))
        dedans, dist = essais[largeur]
        hors = dist[(dist.volume == "Total") & ~dist.mediane.between(0.9, 1.1)]
        print("capping", plafonner, "| coverage", {g: round(float(t), 3) for g, t in taux.items()},
              "| spread", largeur, "| medians outside 0.9-1.1:", hors.annee.tolist())
        if plafonner or hors.empty:
            break
        plafonner = True
    ecrire(dedans, "couverture_produits")
    ecrire(dist, "distribution_scenarios")
    print(dist.round(2).to_string())
    FICHIER.write_text(json.dumps({"methode": methode, "largeur": largeur, "plafonner": plafonner, "scenarios": 50,
                                   "graine": 0}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def parametres():
    return json.loads(FICHIER.read_text(encoding="utf-8"))


def probleme(x, annee, p, options=None, graine=None, n=None):
    """The year's problem and the shared capacity increase. `x` is cut at N-1 right here."""
    pb = pr.preparer(x[x.annee < annee], annee, p["methode"], p["largeur"], n or p["scenarios"],
                     p["graine"] if graine is None else graine, options, p["plafonner"])
    k = mo.relever(pb.volumes.mean(0), pb.base.mean(0), pb.prix, pb.admis, pb.capacite)
    return pb, k, pb.capacite * (1 + 0.1 * k)


def tache(pb, capacite, grille, strategie, budget):
    v, b = pb.volumes, pb.base
    if strategie == "B":
        v, b, budget = v.mean(0), b.mean(0), {"ecart": 1e-4, "temps": budget["temps"]}
    return (v, b, pb.prix, pb.admis, pb.seuils, calcul.GRILLES[grille], capacite), {"cvar": strategie == "D", **budget}


def etape_stabilite(graines=(0, 1, 2), seuil=0.002):
    x, p = lignes(), parametres()
    while True:
        debut = time.time()
        cas = [(a, g, *probleme(x, a, p, graine=g)) for a in ANNEES for g in graines]
        r = calcul.lancer([tache(pb, cap, "centrale", "C", calcul.PRINCIPAL) for _, _, pb, _, cap in cas])
        t = []
        for (a, g, _, k, _), (parts, _, ecart) in zip(cas, r, strict=True):
            juge = pr.preparer(x[x.annee < a], a, p["methode"], p["largeur"], 2000, 12345, None, p["plafonner"])
            cout = mo.cout_net(parts, juge.volumes, juge.base, np.nan_to_num(juge.prix), juge.seuils,
                               calcul.GRILLES["centrale"]).mean()
            t.append({"scenarios": p["scenarios"], "annee": a, "graine": g, "relevement_%": 10 * k, "cout_M$": cout / 1e6,
                      "ecart_solveur_%": 100 * ecart})
        t = pd.DataFrame(t)
        ec = t.groupby("annee")["cout_M$"].agg(lambda s: s.max() / s.min() - 1)
        t["ecart_graines_%"] = 100 * t.annee.map(ec)
        ecrire(t, f"stabilite_{p['scenarios']}")
        print(t.round(3).to_string(), f"\n{time.time() - debut:.0f} s", flush=True)
        if ec.max() <= seuil or p["scenarios"] >= 200:
            return
        p["scenarios"] *= 2
        FICHIER.write_text(json.dumps(p, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    {"prevision": etape_prevision, "stabilite": etape_stabilite}[sys.argv[1]]()
