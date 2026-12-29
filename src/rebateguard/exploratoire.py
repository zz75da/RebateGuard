"""Analyses « exploratoires, après verdict ». Aucune ne modifie le verdict : critère d'arrêt atteint, 0,63 %.

python -m rebateguard.exploratoire [equite | rentabilite | information | prix | cas | reperes]
"""
import sys

import numpy as np
import pandas as pd
from scipy.optimize import linprog

from rebateguard import calcul, etude
from rebateguard import modele as mo
from rebateguard import reglages as rg

MENTION = "exploratoire, après verdict"
SORTIE = rg.SORTIE / "exploratoire"
OPTIMUM = {"ecart": 1e-4, "temps": 1200}


def ecrire(t, nom):
    SORTIE.mkdir(parents=True, exist_ok=True)
    t.assign(mention=MENTION).to_csv(SORTIE / f"{nom}.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
    return t


def regle_a(c):
    """Parts de A, identiques pour toutes les grilles."""
    return mo.regle_simple(c.pb.volumes.mean(0), c.pb.base.mean(0), c.pb.prix, c.pb.admis, c.capacite)


def facture(c, q, taux, prix):
    """Coût de quantités données : (net, brut, remises par fabricant, cumuls, paliers)."""
    cumul = c.reel["base"] + (q * np.nan_to_num(prix)).sum(0)
    r = mo.remise(cumul, c.pb.seuils, taux)
    return {"net": cumul.sum() - r.sum(), "brut": cumul.sum(), "remise": r, "cumul": cumul,
            "palier": mo.palier(cumul, c.pb.seuils)}


def ramener(c, q, capacite):
    """Variante (a) : déplace le moins de valeur possible pour que A respecte capacités et part maximale."""
    p, v = np.nan_to_num(c.pb.prix), c.reel["volume"]
    nu, nf = p.shape
    n = nu * nf
    prix = p.ravel()
    # Variables : ajouts puis retraits, en quantité, par produit et fabricant
    somme = np.kron(np.eye(nu), np.ones(nf))
    depense = np.hstack([np.diag(p[u]) for u in range(nu)])
    a_ub = np.vstack([np.hstack([depense, -depense]), np.hstack([np.eye(n), -np.eye(n)])])
    limite = np.where(c.pb.admis, mo.PART_MAX * v[:, None], 0.0)
    b_ub = np.concatenate([capacite - c.reel["base"] - (q * p).sum(0), (limite - q).ravel()])
    r = linprog(np.concatenate([prix * (1 + 1e-6 * prix / prix.max()), prix]), A_ub=a_ub, b_ub=b_ub,
                A_eq=np.hstack([somme, -somme]), b_eq=np.zeros(nu),
                bounds=[(0, None if a else 0) for a in c.pb.admis.ravel()] + [(0, x) for x in q.ravel()])
    if r.status != 0:
        raise RuntimeError(r.message)
    return q + (r.x[:n] - r.x[n:]).reshape(nu, nf)


def plafond(c, taux, prix=None, capacite=None, part=mo.PART_MAX):
    """Entrées de la décision qui connaît les vrais volumes. Par défaut, celle du verdict."""
    prix = c.pb.prix if prix is None else prix
    if capacite is None:
        k = mo.relever(c.reel["volume"], c.reel["base"], prix, c.pb.admis, c.capacite)
        capacite = c.capacite * (1 + 0.1 * k)
    options = OPTIMUM if part == mo.PART_MAX else {**OPTIMUM, "part_max": part}
    return (c.reel["volume"], c.reel["base"], prix, c.pb.admis, c.pb.seuils, taux, capacite), options


def equite(cas):
    """Plafond officiel, variantes (a) et (b), et passage de A au plafond, dont la somme est exacte."""
    cles, taches = [], []
    for c in cas:
        x = regle_a(c)
        for g in etude.GRILLES:
            taux = calcul.GRILLES[g]
            qa = etude.evaluer(c, x, g)["quantites"]
            officiel = plafond(c, taux)
            v = c.reel["volume"]
            part = min(1.0, max(mo.PART_MAX, (qa[v > 0] / v[v > 0, None]).max() + 1e-9))
            def large(prix, c=c, qa=qa, cap=officiel[0][6]):
                return np.maximum(cap, c.reel["base"] + (qa * np.nan_to_num(prix)).sum(0)) * (1 + 1e-9)
            taches += [officiel, plafond(c, taux, None, large(c.pb.prix), part),
                       plafond(c, taux, c.reel["prix"], large(c.reel["prix"]), part)]
            cles.append((c, g, qa, officiel[0][6]))
    r = calcul.lancer(taches)
    lignes, contrats = [], []
    for i, (c, g, qa, cap) in enumerate(cles):
        taux, v = calcul.GRILLES[g], c.reel["volume"][:, None]
        dec, reel = c.pb.prix, c.reel["prix"]
        qp, qb, qr = (v * r[3 * i + j][0] for j in range(3))
        qa2 = ramener(c, qa, cap)
        def f(q, prix, c=c, taux=taux):
            return facture(c, q, taux, prix)
        a, p, b, a2 = f(qa, reel), f(qp, reel), f(qb, reel), f(qa2, reel)
        a0, p0, b0, a20 = f(qa, dec), f(qp, dec), f(qb, dec), f(qa2, dec)
        lignes.append({
            "annee": c.annee, "grille": g, "cout_A": a["net"], "plafond": p["net"], "gain_officiel": a["net"] - p["net"],
            "cout_A_ramenee": a2["net"], "gain_a": a2["net"] - p["net"], "plafond_large": b["net"],
            "gain_b": a["net"] - b["net"],
            # Passage de A au plafond officiel
            "effet_prix_de_base": a0["brut"] - b0["brut"], "effet_remises": b0["remise"].sum() - a0["remise"].sum(),
            "effet_capacites": b0["net"] - p0["net"],
            "effet_prix_changes": (a["net"] - a0["net"]) - (p["net"] - p0["net"]),
            "dont_changes_avant_remise": (a["brut"] - a0["brut"]) - (p["brut"] - p0["brut"]),
            "dont_changes_remises": (p["remise"] - p0["remise"]).sum() - (a["remise"] - a0["remise"]).sum(),
            # À prix, volumes et contraintes identiques : jamais négatif
            "test_a": a20["net"] - p0["net"], "test_b": a0["net"] - b0["net"], "test_c": a["net"] - f(qr, reel)["net"],
            "valeur_deplacee": np.maximum(qa2 - qa, 0).ravel() @ np.nan_to_num(dec).ravel(),
            "depassement_A": np.maximum(a0["cumul"] - c.capacite, 0).sum(),
            "arbitrable_A": (qa * np.nan_to_num(reel)).sum(), "marge": r[3 * i][2] * p0["net"]})
        for nom, avant, apres in (("A", a0, a), ("plafond", p0, p)):
            for j, fab in enumerate(c.pb.fabricants):
                contrats.append({"annee": c.annee, "grille": g, "decision": nom, "fabricant": fab,
                                 "seuil_1": c.pb.seuils[j, 0], "seuil_2": c.pb.seuils[j, 1], "seuil_3": c.pb.seuils[j, 2],
                                 "capacite": c.capacite[j], "hors_arbitrage": c.reel["base"][j],
                                 "cumul_prix_decision": avant["cumul"][j], "cumul_prix_reel": apres["cumul"][j],
                                 "palier_vise": avant["palier"][j], "palier_obtenu": apres["palier"][j],
                                 "remise_visee": avant["remise"][j], "remise_obtenue": apres["remise"][j]})
    t = pd.DataFrame(lignes)
    s = t.groupby("grille", as_index=False, sort=False).sum(numeric_only=True).assign(annee="cumul")
    t = pd.concat([t, s], ignore_index=True)
    effets = ["effet_prix_de_base", "effet_remises", "effet_capacites", "effet_prix_changes"]
    t["residu"] = t.gain_officiel - t[effets].sum(axis=1)
    t["gain_officiel_%"] = 100 * t.gain_officiel / t.cout_A
    t["gain_a_%"], t["gain_b_%"] = 100 * t.gain_a / t.cout_A_ramenee, 100 * t.gain_b / t.cout_A
    t["gain_officiel_%_arbitrable"] = 100 * t.gain_officiel / t.arbitrable_A
    ok = (t[["test_a", "test_b", "test_c"]] >= -1e-6 * t.cout_A.to_numpy()[:, None]).all().all()
    return t, pd.DataFrame(contrats), ok


def _equite(cas):
    t, contrats, ok = equite(cas)
    ecrire(t, "equite")
    ecrire(contrats, "contrats")
    m = t.set_index(["grille", "annee"])
    print(m[["gain_officiel_%", "gain_a_%", "gain_b_%", "gain_officiel_%_arbitrable"]].round(3).to_string())
    print((m[["cout_A", "effet_prix_de_base", "effet_remises", "effet_capacites", "effet_prix_changes",
              "dont_changes_avant_remise", "dont_changes_remises", "plafond", "residu"]] / 1e6).round(3).to_string())
    print((m[["test_a", "test_b", "test_c", "valeur_deplacee", "depassement_A", "arbitrable_A"]] / 1e6).round(3).to_string())
    if not ok:
        raise SystemExit("ARRÊT : à prix, volumes et contraintes identiques, le plafond coûte plus que A.")
    print("Test d'équité : le plafond coûte au plus autant que A dans tous les cas.")


ETAPES = {"equite": _equite}

if __name__ == "__main__":
    ETAPES[sys.argv[1]](etude.construire(rg.lignes(), rg.ANNEES, rg.parametres()))
