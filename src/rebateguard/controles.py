"""Contrôles 1, 6 et 7 du plan, avant l'étiquette. Aucun gain de stratégie. Données jusqu'à 2012."""
import numpy as np
import pandas as pd

from rebateguard import donnees as dn
from rebateguard import preparation as pr
from rebateguard import reglages as rg


def jointures(p):
    """1a : lignes, valeur et quantités conservées à chaque étape."""
    brut = dn.charger()
    d = dn.rattacher(brut)
    x = pr.lignes_utiles(d)
    t = [("rattachement : lignes", len(brut), len(d)), ("rattachement : valeur", brut.valeur.sum(), d.valeur.sum()),
         ("rattachement : quantité", brut.quantite.sum(), d.quantite.sum()),
         ("périmètre : valeur, prix symboliques à part", brut.valeur.sum(),
          x.valeur.sum() + d.valeur[d.prix_symbolique].sum())]
    for a in rg.ANNEES:
        reel = x[x.annee == a]
        pb = rg.probleme(x, a, p)[0]
        r = pr.realite(x[x.annee < a], reel, pb)
        contrat = reel.fabricant.isin(pb.fabricants)
        segment = reel.libre & reel.produit.isin(pb.produits)
        t += [(f"{a} : valeur arbitrée + reprise à l'identique + hors contrat", reel.valeur.sum(),
               r["historique"].sum() + r["historique_hors_contrat"] + r["base"].sum()
               + reel.valeur[~contrat & ~segment].sum()),
              (f"{a} : quantité arbitrée", reel.quantite[segment].sum(), r["volume"].sum())]
    t = pd.DataFrame(t, columns=["controle", "avant", "apres"])
    return t.assign(ecart=t.apres - t.avant)


def anomalies(x):
    """1b : unités ; 1c : poids des doublons possibles et des prix atypiques dans la valeur arbitrable."""
    unites = int(x[x.libre].groupby("produit")[["dosage", "forme", "unites_par_pack"]].nunique().max().max())
    _, signalees = dn.controler(x)
    t = []
    for a in rg.ANNEES:
        h = x[x.annee < a]
        n = h[h.libre].groupby("produit").fabricant.nunique()
        z = x[(x.annee == a) & x.libre & x.produit.isin(n[n >= 2].index)]
        for c in ("Doublon possible", "Prix atypique"):
            dedans = z[z.id.isin(signalees.id[signalees.controle == c])]
            t.append({"annee": a, "anomalie": c, "lignes": len(dedans), "valeur_M$": dedans.valeur.sum() / 1e6,
                      "part_%": 100 * dedans.valeur.sum() / z.valeur.sum()})
    return unites, pd.DataFrame(t)


def dependance(x, p):
    """6b : corrélation moyenne entre produits des rapports réel / prévu, historique contre scénarios.

    Historique : corrélation entre pays, transition par transition, produits présents dans au moins 5 pays.
    Scénarios : 2 000 tirages, mêmes produits. Les deux mesures ne sont pas strictement de même nature.
    """
    t = []
    for a in rg.ANNEES:
        h = x[x.annee < a]
        pb = pr.preparer(h, a, p["methode"], p["largeur"], 2000, 99, plafonner=p["plafonner"])
        q = h[h.libre & h.produit.isin(pb.produits)].astype({"quantite": float}).pivot_table(index=["annee", "pays"], columns="produit",
                                                                 values="quantite", aggfunc="sum", fill_value=0.0)
        r = [np.log((q.loc[b + 1] / q.loc[b]).clip(*pr.BORNES_RAPPORT)).where(lambda z: np.isfinite(z))
             for b in range(pr.DEBUT, a - 1)]
        hist = pd.concat(r).corr(min_periods=5)
        scen = pd.DataFrame(pb.volumes, columns=pb.produits).corr().reindex(index=hist.index, columns=hist.columns)
        haut = np.triu(np.ones(hist.shape, bool), 1) & hist.notna().to_numpy() & scen.notna().to_numpy()
        tous = np.corrcoef(pb.volumes.T)[np.triu_indices(len(pb.produits), 1)]
        t.append({"annee": a, "paires": int(haut.sum()), "historique": hist.to_numpy()[haut].mean(),
                  "scenarios": scen.to_numpy()[haut].mean(), "scenarios_toutes_paires": np.nanmean(tous)})
    return pd.DataFrame(t)


def prix_caches(x):
    """7a et 7b : chaque prix observé en N est caché, estimé avec les autres, puis comparé.

    Un fabricant est dit « choisi » s'il a le prix de décision le plus bas du produit.
    """
    t = []
    for a in rg.ANNEES:
        h, reel = x[x.annee < a], x[(x.annee == a) & x.libre]
        dec = pr.prix_decision(h, a)
        n = dec.groupby(level=0).size()
        dec = dec[dec.index.get_level_values(0).isin(n[n >= 2].index)]
        rang = dec.groupby(level=0).rank(method="first")
        for (prod, fab), z in reel.groupby(["produit", "fabricant"]):
            if (prod, fab) not in dec.index:
                continue
            vrai = pr._prix_annuels(z)[a].iloc[0]
            v, e = pr.prix_evaluation(h, reel.drop(z.index), a, dec[[prod]])
            assert e[prod, fab]
            t.append({"annee": a, "produit": prod, "fabricant": fab, "valeur": z.valeur.sum(), "vrai": vrai,
                      "erreur_%": 100 * (v[prod, fab] / vrai - 1), "erreur_decision_%": 100 * (dec[prod, fab] / vrai - 1),
                      "choisi": rang[prod, fab] == 1})
    return pd.DataFrame(t)


def _resume(g):
    e, w = g["erreur_%"], g.valeur
    return pd.Series({"couples": len(g), "biais_moyen_%": e.mean(), "biais_median_%": e.median(),
                      "biais_pondere_%": np.average(e, weights=w), "erreur_absolue_mediane_%": e.abs().median(),
                      "decision_biais_pondere_%": np.average(g["erreur_decision_%"], weights=w)})


if __name__ == "__main__":
    x, p = rg.lignes(), rg.parametres()
    unites, anom = anomalies(x)
    caches = prix_caches(x)
    print("1a\n", rg.ecrire(jointures(p), "controle_1a").round(2).to_string())
    print("1b : combinaisons d'unités par produit :", unites)
    print("1c\n", rg.ecrire(anom, "controle_1c").round(2).to_string())
    print("6b\n", rg.ecrire(dependance(x, p), "controle_6b").round(2).to_string())
    rg.ecrire(caches, "controle_7_couples")
    r = pd.concat({"tous": _resume(caches), "choisis": _resume(caches[caches.choisi]),
                   "non choisis": _resume(caches[~caches.choisi]),
                   **{str(a): _resume(g) for a, g in caches.groupby("annee")}}, axis=1).T
    print("7\n", rg.ecrire(r.reset_index(names="groupe"), "controle_7").round(2).to_string())
