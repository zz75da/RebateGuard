"""Vérifications inspirées de méthodes publiées. « Exploratoire, après verdict ». Références : docs/methodes.md.

python -m rebateguard.methodes [malediction | shapley | signes | bornes | multivers | information | solution]
"""
import itertools
import math
import sys

import numpy as np
import pandas as pd
from scipy.stats import t as student

from rebateguard import calcul, etude
from rebateguard import exploratoire as ex
from rebateguard import modele as mo
from rebateguard import preparation as pr
from rebateguard import reglages as rg
from rebateguard import robustesse as rb

TAUX = calcul.GRILLES["centrale"]
GRAINE = 2026


def _large(c, qa, cap, prix=None):
    """Capacités et part maximale de la variante (b) : celles du plafond, élargies à ce que A a réellement fait."""
    p, v = np.nan_to_num(c.pb.prix if prix is None else prix), c.reel["volume"]
    return (np.maximum(cap, c.reel["base"] + (qa * p).sum(0)) * (1 + 1e-9),
            min(1.0, max(mo.PART_MAX, (qa[v > 0] / v[v > 0, None]).max() + 1e-9)))


def _decisions(cas, taux=TAUX):
    """Quantités de A, du plafond officiel et du plafond de la variante (b)."""
    r = []
    for c in cas:
        qa = etude.evaluer(c, ex.regle_a(c), "centrale")["quantites"]
        off = ex.plafond(c, taux)
        cap, part = _large(c, qa, off[0][6])
        r.append((c, qa, *(c.reel["volume"][:, None] * z[0] for z in calcul.lancer(
            [off, ex.plafond(c, taux, None, cap, part)]))))
    return r


def malediction(cas, melanges=5000):
    """Smith et Winkler (2006) : les prix retenus parce qu'ils étaient bas remontent-ils plus que les autres ?

    Mesure : hausse de prix entre décision et achat, par rapport à la moyenne du même produit la même année,
    pondérée par les achats. Seuls les prix observés comptent. Comparaison : fabricants échangés au hasard.
    """
    lignes = []
    for c, qa, qp, _ in _decisions(cas):
        for u in range(len(qa)):
            vu = np.flatnonzero(c.pb.admis[u] & ~c.reel["estime"][u])
            if len(vu) < 2 or c.reel["volume"][u] == 0:
                continue
            h = c.reel["prix"][u, vu] / c.pb.prix[u, vu] - 1
            lignes.append((h - h.mean(), *(q[u, vu] * c.pb.prix[u, vu] for q in (qa, qp))))
    rng, t = np.random.default_rng(GRAINE), []
    for i, nom in ((1, "A"), (2, "plafond")):
        def mesure(tirage=False, i=i):
            haut = sum((z[0] @ (rng.permutation(z[i]) if tirage else z[i])) for z in lignes)
            return 100 * haut / sum(z[i].sum() for z in lignes)
        vrai = mesure()
        h = np.array([mesure(True) for _ in range(melanges)])
        t.append({"decision": nom, "produits_annees": len(lignes), "hausse_relative_%": vrai,
                  "hasard_P5_%": np.quantile(h, 0.05), "hasard_P95_%": np.quantile(h, 0.95),
                  "part_du_hasard_au_moins_aussi_haute": np.mean(h >= vrai)})
    print(ex.ecrire(pd.DataFrame(t), "methode_malediction").round(3).to_string())


def shapley(cas):
    """Shorrocks (2013) : part de chaque facteur, moyenne sur tous les ordres. Somme exacte."""
    noms, lignes = ("remises", "prix qui changent", "capacités du plafond"), []
    par_taux = {actif: _decisions(cas, TAUX if actif else [0, 0, 0, 0]) for actif in (False, True)}
    for i, c in enumerate(cas):
        def gain(s, c=c, i=i):
            taux = TAUX if 0 in s else [0, 0, 0, 0]
            _, qa, qp, qb = par_taux[0 in s][i]
            prix = c.reel["prix"] if 1 in s else c.pb.prix
            return ex.facture(c, qa, taux, prix)["net"] - ex.facture(c, qp if 2 in s else qb, taux, prix)["net"]
        z = {"annee": c.annee, "base : meilleurs prix, sans remise ni limite de plus": gain(())}
        for f in range(3):
            autres = [j for j in range(3) if j != f]
            z[noms[f]] = sum(math.factorial(len(s)) * math.factorial(2 - len(s)) / 6 * (gain((*s, f)) - gain(s))
                             for n in range(3) for s in itertools.combinations(autres, n))
        z["gain officiel"] = gain((0, 1, 2))
        lignes.append(z)
    t = pd.DataFrame(lignes)
    t = pd.concat([t, t.sum().to_frame().T.assign(annee="cumul")], ignore_index=True).set_index("annee").astype(float) / 1e6
    t["residu"] = t["gain officiel"] - t.drop(columns="gain officiel").sum(axis=1)
    print(ex.ecrire(t.reset_index(), "methode_shapley").round(3).to_string())


def signes(cas, tirages=200_000):
    """Canay, Romano et Shaikh (2017) : changements de signe par groupe, ici les pays, puis les années.

    Écart de chaque groupe au seuil de 1 %. La remise de chaque fabricant est répartie au prorata des achats.
    """
    pays, det = etude._details(rg.lignes(), cas, rg.parametres())
    ecarts = {n: np.zeros((len(cas), len(pays))) for n in ("officiel", "variante b")}
    for i, (c, qa, qp, qb) in enumerate(_decisions(cas)):
        d, prix, v = det[c.annee], np.nan_to_num(c.reel["prix"]), c.reel["volume"]
        def cout(q, c=c, d=d, prix=prix, v=v):
            f = ex.facture(c, q, TAUX, prix)
            net = 1 - f["remise"] / np.maximum(f["cumul"], 1e-9)
            parts = np.divide(q, v[:, None], out=np.zeros_like(q), where=v[:, None] > 0)
            z = d.volume.T @ (parts * prix) @ net + net @ d.base
            assert np.isclose(z.sum(), f["net"])
            return z
        a = cout(qa)
        for nom, q in (("officiel", qp), ("variante b", qb)):
            ecarts[nom][i] = (a - cout(q)) - 0.01 * a
    rng, t = np.random.default_rng(GRAINE), []
    for nom, e in ecarts.items():
        for groupe, z in (("pays", e.sum(0)), ("année", e.sum(1)), ("pays et année", e.ravel())):
            z = z[np.abs(z) > 1e-6]
            s = (np.array(list(itertools.product((1, -1), repeat=len(z)))) if len(z) <= 12
                 else rng.choice((1, -1), (tirages, len(z))))
            t.append({"version": nom, "groupe": groupe, "nombre": len(z), "ecart_au_seuil_M$": z.sum() / 1e6,
                      "groupes_sous_le_seuil": int((z < 0).sum()),
                      "part_du_hasard_au_moins_aussi_basse": np.mean(s @ z <= z.sum() + 1e-6)})
    print(ex.ecrire(pd.DataFrame(t), "methode_signes").round(3).to_string())


def bornes(cas):
    """Manski : sans hypothèse sur l'erreur des prix estimés, sinon son amplitude, jusqu'où va le gain ?

    Chaque prix estimé peut valoir le bas ou le haut des erreurs mesurées. Recherche prix par prix : les bornes
    trouvées sont donc des valeurs atteintes, peut-être pas les plus extrêmes.
    """
    r, t = 1 / rb._erreurs().rapport, []
    for nom, (bas, haut) in (("P25-P75", np.quantile(r, [0.25, 0.75])), ("P5-P95", np.quantile(r, [0.05, 0.95])),
                             ("minimum-maximum", (r.min(), r.max()))):
        for k, version in ((2, "officiel"), (3, "variante b")):
            z = {"erreurs": nom, "bas": bas, "haut": haut, "version": version}
            for sens, cle in ((-1, "gain_min_%"), (1, "gain_max_%")):
                total = np.zeros(2)
                for d in _decisions(cas):
                    c, qa, q = d[0], d[1], d[k]
                    f = np.ones(qa.shape)
                    def nets(f, c=c, qa=qa, q=q):
                        prix = np.where(c.reel["estime"], c.reel["prix"] * f, c.reel["prix"])
                        return np.array([ex.facture(c, m, TAUX, prix)["net"] for m in (qa, q)])
                    # Coût de référence fixe : le but est l'écart en dollars
                    cellules = [i for i in zip(*np.nonzero(c.reel["estime"]), strict=True) if qa[i] + q[i] > 0]
                    f[tuple(np.array(cellules).T)] = [bas if (qa[i] - q[i]) * sens < 0 else haut for i in cellules] \
                        if cellules else []
                    for _ in range(5):
                        avant = f.copy()
                        for i in cellules:
                            essais = []
                            for v in (bas, 1.0, haut):
                                f[i] = v
                                n = nets(f)
                                essais.append((sens * (n[0] - n[1]), v))
                            f[i] = max(essais)[1]
                        if (f == avant).all():
                            break
                    total += nets(f)
                z[cle] = 100 * (1 - total[1] / total[0])
            t.append(z)
    print(ex.ecrire(pd.DataFrame(t), "methode_bornes").round(3).to_string())


def multivers(cas):
    """Steegen et al. (2016) : toutes les combinaisons de choix raisonnables, pas seulement la nôtre."""
    cas, _, det, bases = rb.problemes()
    biais = pd.read_csv(rg.SORTIE / "controle_7.csv", sep=";", decimal=",").set_index("groupe")["biais_pondere_%"] / 100
    t = []
    for part, hausse, multiples in itertools.product((0.6, 0.7, 0.8), (1.4, 1.6, 2.0),
                                                     ((1.0, 1.1, 1.25), (1.0, 1.2, 1.5), (1.1, 1.3, 1.6))):
        sommes = {}
        for c in cas:
            d, pb = det[c.annee], c.pb
            volume, base, _, _ = etude.ev.reponderer(d, 0)
            cumul, prevu = d.cumul.sum(1), d.prevu.sum(1) / np.nanmean(pb.prix, axis=1)
            seuils = np.maximum(cumul, pr.PLANCHER_REFERENCE * d.total.sum())[:, None] * np.array(multiples)
            cap = np.maximum(hausse * cumul, pr.PLANCHER_CAPACITE * d.prevu.sum())
            def pas(v, b, cap, pb=pb, part=part):
                k = next(k for k in range(500) if mo.regle_simple(v, b, pb.prix, pb.admis, cap * (1 + k / 10), part)
                         is not None and mo.realisable(v, b, pb.prix, pb.admis, cap * (1 + k / 10), part))
                return cap * (1 + k / 10)
            cap = pas(prevu, bases[c.annee].sum(1), cap)
            a = mo.regle_simple(prevu, bases[c.annee].sum(1), pb.prix, pb.admis, cap, part)
            qa, _ = mo.executer(a, volume, base, pb.prix, pb.admis, cap)
            limite = pas(volume, base, cap)
            large, part_large = _large(c, qa, limite)
            for version, z, m in (("officiel", limite, part), ("variante b", large, max(part, part_large))):
                q = volume[:, None] * mo.optimiser(volume, base, pb.prix, pb.admis, seuils, TAUX, z, part_max=m,
                                                   **rb.BUDGET)[0]
                for lecture, prix in (("achat", c.reel["prix"]), ("décision", pb.prix), ("achat, biais corrigé", np.where(
                        c.reel["estime"], c.reel["prix"] / (1 + biais["tous"]), c.reel["prix"]))):
                    n = []
                    for y in (qa, q):
                        s = base + (y * np.nan_to_num(prix)).sum(0)
                        n.append(s.sum() - mo.remise(s, seuils, TAUX).sum())
                    sommes[version, lecture] = sommes.get((version, lecture), 0) + np.array(n)
        t += [{"part_max": part, "hausse_max": hausse, "seuils": "/".join(map(str, multiples)), "version": v, "prix": m,
               "gain_%": 100 * (1 - s[1] / s[0])} for (v, m), s in sommes.items()]
    t = ex.ecrire(pd.DataFrame(t), "methode_multivers")
    print(t.groupby(["prix", "version"])["gain_%"].agg(
        combinaisons="count", minimum="min", mediane="median", maximum="max",
        part_sous_1=lambda z: 100 * (z < 1).mean()).round(2).to_string())


def _parfait(c, v, b, capacite):
    """Coût minimal connaissant le scénario.

    HiGHS ne fournit pas de borne quand le prétraitement suffit à résoudre. Si le statut est « optimal », la borne
    est alors la valeur trouvée. Corrigé ici, sans toucher au solveur figé par l'étiquette.
    """
    origine = mo.milp
    def complet(*args, **options):
        r = origine(*args, **options)
        if r.status == 0 and r.mip_dual_bound is None:
            r.mip_dual_bound = r.fun
        return r
    mo.milp = complet
    try:
        return mo.optimiser(v, b, c.pb.prix, c.pb.admis, c.pb.seuils, TAUX, capacite * (1 + 1e-6), ecart=1e-3, temps=30)[1]
    finally:
        mo.milp = origine


def information(cas, n=100):
    """Birge (1982) : valeur de la solution stochastique (B - C) et de l'information parfaite, avant de connaître N.

    Moyennes sur les scénarios du modèle, aux prix de décision : elles ne dépendent pas des volumes réels de N.
    """
    d = etude.decider(cas, ("centrale",), calcul.PRINCIPAL, "BC")
    t = []
    for c in cas:
        x = {s: d[c.annee, "centrale", s][0] for s in "ABC"}
        v, b, p = c.juge.volumes, c.juge.base, np.nan_to_num(c.pb.prix)
        net = {s: mo.cout_net(z, v, b, p, c.pb.seuils, TAUX) for s, z in x.items()}
        # Limites élargies à ce que C fait dans chaque scénario : le coût de l'information parfaite est une borne basse
        ws = np.array([_parfait(c, v[s], b[s], np.maximum(c.capacite, mo.cumuls(x["C"], v[s], b[s], p))) for s in range(n)])
        ecart = net["C"][:n] - ws
        t.append({"annee": c.annee, "cout_A": net["A"].mean(), "C_contre_A_%": 100 * (1 - net["C"].mean() / net["A"].mean()),
                  "valeur_stochastique_B_moins_C_%": 100 * (net["B"] - net["C"]).mean() / net["A"].mean(),
                  "information_parfaite_%": 100 * ecart.mean() / net["A"][:n].mean(),
                  "marge_90_%": 100 * 1.645 * ecart.std(ddof=1) / n**0.5 / net["A"][:n].mean()})
    print(ex.ecrire(pd.DataFrame(t), "methode_information").round(3).to_string())


def solution(cas, lots=8):
    """Mak, Morton et Wood (1999) : écart maximal entre notre décision C et la vraie meilleure, mêmes tirages."""
    p, x = rg.parametres(), rg.lignes()
    d = etude.decider(cas, ("centrale",), calcul.PRINCIPAL, "C")
    cles = [(c, g) for c in cas for g in range(101, 101 + lots)]
    pbs = [pr.preparer(x[x.annee < c.annee], c.annee, p["methode"], p["largeur"], p["scenarios"], g, None, p["plafonner"])
           for c, g in cles]
    r = calcul.lancer([rg.tache(z, c.capacite, "centrale", "C", {"ecart": 2e-3, "temps": 180})
                       for (c, _), z in zip(cles, pbs, strict=True)])
    t = {}
    for (c, _), z, (_, cout, ecart) in zip(cles, pbs, r, strict=True):
        notre = mo.cout_net(d[c.annee, "centrale", "C"][0], z.volumes, z.base, np.nan_to_num(c.pb.prix), c.pb.seuils, TAUX).mean()
        t.setdefault(c.annee, []).append(100 * (notre - cout * (1 - ecart)) / notre)
    t = pd.DataFrame([{"annee": a, "lots": lots, "ecart_moyen_%": np.mean(g), "ecart_max_a_95_%": np.mean(g) + student.ppf(
        0.95, lots - 1) * np.std(g, ddof=1) / lots**0.5} for a, g in t.items()])
    print(ex.ecrire(t, "methode_solution").round(3).to_string())


if __name__ == "__main__":
    probleme = etude.construire(rg.lignes(), rg.ANNEES, rg.parametres())
    for etape in sys.argv[1:]:
        print("\n==", etape, flush=True)
        {"malediction": malediction, "shapley": shapley, "signes": signes, "bornes": bornes, "multivers": multivers,
         "information": information, "solution": solution}[etape](probleme)
