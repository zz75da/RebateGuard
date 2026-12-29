"""Tests de solidité du plafond, « exploratoires, après verdict ». Cherchent à contredire « moins de 1 % ».

python -m rebateguard.robustesse [pays | annees | prix | constantes | biais | effet_prix]
"""
import itertools
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from rebateguard import calcul, etude
from rebateguard import exploratoire as ex
from rebateguard import modele as mo
from rebateguard import preparation as pr
from rebateguard import reglages as rg

TAUX = calcul.GRILLES["centrale"]
GRAINE, SEUIL = 2026, 1.0
BUDGET = {"ecart": 1e-3, "temps": 30}


def problemes():
    x, p = rg.lignes(), rg.parametres()
    if p["methode"] != "dernière année":
        raise NotImplementedError
    cas = etude.construire(x, rg.ANNEES, p)
    pays, det = etude._details(x, cas, p)
    bases = {}
    for c in cas:  # valeur hors arbitrage de N-1, par fabricant et pays : la prévision de l'année N
        h = pr._hors_segments(x[x.annee == c.annee - 1], list(zip(c.pb.produits, c.pb.pays, strict=True)))
        bases[c.annee] = h.astype({"valeur": float}).pivot_table(
            index="fabricant", columns="pays", values="valeur", aggfunc="sum", fill_value=0.0).reindex(
            index=c.pb.fabricants, columns=pays, fill_value=0.0).to_numpy()
    return cas, pays, det, bases


def comparer(c, prevu, base_prevue, volume, base, seuils, capacite, part=mo.PART_MAX):
    """Refait la règle A et le plafond officiel. Renvoie leurs coûts nets."""
    pb = c.pb
    kw = {"part_max": part}
    def pas(v, b, cap):
        for k in range(500):
            z = cap * (1 + 0.1 * k)
            if mo.regle_simple(v, b, pb.prix, pb.admis, z, **kw) is not None and mo.realisable(
                    v, b, pb.prix, pb.admis, z, **kw):
                return z
        raise RuntimeError
    cap = pas(prevu, base_prevue, capacite)
    a = mo.regle_simple(prevu, base_prevue, pb.prix, pb.admis, cap, **kw)
    q, _ = mo.executer(a, volume, base, pb.prix, pb.admis, cap)
    z, *_ = mo.optimiser(volume, base, pb.prix, pb.admis, seuils, TAUX, pas(volume, base, cap), **BUDGET, **kw)
    prix = np.nan_to_num(c.reel["prix"])
    couts = []
    for m in (q, volume[:, None] * z):
        cumul = base + (m * prix).sum(0)
        couts.append(cumul.sum() - mo.remise(cumul, seuils, TAUX).sum())
    return np.array(couts)


def refaire(c, d, base_n1, w):
    """Une année avec des pays pondérés : volumes, seuils, capacités et décisions sont tous refaits."""
    volume, base, seuils, capacite = etude.ev.reponderer(d, 0, w)
    prevu = (d.prevu @ w) / np.nanmean(c.pb.prix, axis=1)
    return comparer(c, prevu, base_n1 @ w, volume, base, seuils, capacite)


_ETAT = []


def _initialiser():
    _ETAT.append(problemes())


def _tirage(w):
    cas, _, det, bases = _ETAT[0]
    return [refaire(c, det[c.annee], bases[c.annee], w) for c in cas]


def _lancer(poids):
    with ProcessPoolExecutor(3, initializer=_initialiser) as pool:
        return np.array(list(pool.map(_tirage, poids, chunksize=4)))  # (tirages, années, A puis plafond)


def _gain(r):
    s = r.sum(1)
    return 100 * (1 - s[:, 1] / s[:, 0])


def _resume(nom, g):
    q = np.quantile(g, [0.05, 0.5, 0.95])
    return {"test": nom, "tirages": len(g), "P5_%": q[0], "mediane_%": q[1], "P95_%": q[2],
            "part_sous_1_%": 100 * np.mean(g < SEUIL), "part_positive_%": 100 * np.mean(g > 0)}


def pays(tirages=400):
    cas, noms, *_ = problemes()
    rng, n = np.random.default_rng(GRAINE), len(noms)
    poids = [np.ones(n)] + [1.0 - np.eye(n)[i] for i in range(n)]
    poids += [np.bincount(rng.integers(n, size=n), minlength=n).astype(float) for _ in range(tirages)]
    r = _lancer(poids)
    g = _gain(r)
    print("sans modification :", g[0].round(4), "par année", (100 * (1 - r[0, :, 1] / r[0, :, 0])).round(3))
    sans = ex.ecrire(pd.DataFrame({"pays_retire": noms, "gain_%": g[1:n + 1]}).sort_values("gain_%"), "robustesse_sans_un_pays")
    print(pd.concat([sans.head(3), sans.tail(5)]).round(3).to_string())
    t = [_resume("Pays tirés au hasard, décisions refaites", g[n + 1:])]
    for i, c in enumerate(cas):
        z = r[n + 1:, i]
        t.append(_resume(f"dont {c.annee}", 100 * (1 - z[:, 1] / z[:, 0])))
    print(ex.ecrire(pd.DataFrame(t), "robustesse_pays").round(3).to_string())


def annees():
    e = pd.read_csv(ex.SORTIE / "equite.csv", sep=";", decimal=",")
    e = e[(e.grille == "centrale") & e.annee.ne("cumul")]
    t = []
    for nom, gain, cout in (("officiel", "gain_officiel", "cout_A"), ("a", "gain_a", "cout_A_ramenee"),
                            ("b", "gain_b", "cout_A")):
        a, c = e[gain].to_numpy(), e[cout].to_numpy()
        ecart = a - 0.01 * c  # écart au seuil de 1 %, en dollars
        signes = np.array(list(itertools.product((1, -1), repeat=4)))
        t.append({"version": nom, **{f"sans_{y}_%": 100 * (a.sum() - a[i]) / (c.sum() - c[i])
                                    for i, y in enumerate(e.annee)},
                  "annees_sous_1_%": int((ecart < 0).sum()),
                  # part des 16 combinaisons de signes au moins aussi loin sous 1 % ; minimum possible 1/16
                  "test_des_signes": np.mean((signes * ecart).sum(1) <= ecart.sum() + 1e-6)})
    print(ex.ecrire(pd.DataFrame(t), "robustesse_annees").round(3).to_string())


def _erreurs():
    t = pd.read_csv(rg.SORTIE / "controle_7_couples.csv", sep=";", decimal=",")
    return t.assign(rapport=1 + t["erreur_%"] / 100, choisi=t.choisi.astype(str).eq("True"))


def prix(tirages=2000):
    """Chaque prix estimé est divisé par une erreur tirée parmi celles mesurées. Décisions inchangées."""
    cas, e, rng = etude.construire(rg.lignes(), rg.ANNEES, rg.parametres()), _erreurs(), np.random.default_rng(GRAINE)
    parts = calcul.lancer([ex.plafond(c, TAUX) for c in cas])
    g = {"toutes erreurs": [], "erreurs selon le rang de prix": []}
    for nom, sortie in g.items():
        for _ in range(tirages):
            s = np.zeros(2)
            for c, (x, _, _) in zip(cas, parts, strict=True):
                bas = c.pb.prix == np.nanmin(c.pb.prix, axis=1, keepdims=True)
                f = rng.choice(e.rapport, bas.shape)
                if nom != "toutes erreurs":
                    f = np.where(bas, rng.choice(e.rapport[e.choisi], bas.shape), rng.choice(e.rapport[~e.choisi], bas.shape))
                p = np.where(c.reel["estime"], c.reel["prix"] / f, c.reel["prix"])
                qa = c.__dict__.setdefault("qa", etude.evaluer(c, ex.regle_a(c), "centrale")["quantites"])
                s += [ex.facture(c, q, TAUX, p)["net"] for q in (qa, c.reel["volume"][:, None] * x)]
            sortie.append(100 * (1 - s[1] / s[0]))
    print(ex.ecrire(pd.DataFrame([_resume(f"Prix estimés, {n}", np.array(v)) for n, v in g.items()]),
                    "robustesse_prix").round(3).to_string())


def constantes():
    """Constantes arbitraires modifiées ensemble : part maximale, hausse de capacité, seuils."""
    cas, noms, det, bases = problemes()
    un, t = np.ones(len(noms)), []
    for part, hausse, multiples in itertools.product((0.6, 0.7, 0.8), (1.4, 1.6, 2.0, 5.0),
                                                     ((1.0, 1.1, 1.25), (1.0, 1.2, 1.5), (1.1, 1.3, 1.6))):
        s = np.zeros(2)
        for c in cas:
            d = det[c.annee]
            volume, base, _, _ = etude.ev.reponderer(d, 0)
            cumul = d.cumul @ un
            seuils = np.maximum(cumul, pr.PLANCHER_REFERENCE * d.total.sum())[:, None] * np.array(multiples)
            capacite = np.maximum(hausse * cumul, pr.PLANCHER_CAPACITE * d.prevu.sum())
            s += comparer(c, d.prevu.sum(1) / np.nanmean(c.pb.prix, axis=1), bases[c.annee] @ un, volume, base, seuils,
                          capacite, part)
        t.append({"part_max": part, "hausse_max": hausse, "seuils": "/".join(map(str, multiples)),
                  "gain_%": 100 * (1 - s[1] / s[0])})
    t = ex.ecrire(pd.DataFrame(t), "robustesse_constantes")
    print(t.pivot(index=["part_max", "seuils"], columns="hausse_max", values="gain_%").round(2).to_string())
    print("combinaisons sous 1 % :", int((t["gain_%"] < SEUIL).sum()), "sur", len(t))


def biais(tirages=5000):
    """Solidité des biais de prix 7a et 7b : produits tirés entiers, puis étiquettes « moins cher » mélangées."""
    e, rng = _erreurs(), np.random.default_rng(GRAINE)
    groupes = [z for _, z in e.groupby("produit")]
    def mesures(z):
        m = [np.average(v["erreur_%"], weights=v.valeur) if len(v) else np.nan for v in (z, z[z.choisi], z[~z.choisi])]
        return m[0], m[2] - m[1]
    vrai = mesures(e)
    b = np.array([mesures(pd.concat([groupes[i] for i in rng.integers(len(groupes), size=len(groupes))]))
                  for _ in range(tirages // 5)])
    cle = e.annee.astype(str) + e.produit
    melange = [mesures(e.assign(choisi=e.choisi.groupby(cle).transform(lambda v: rng.permutation(v.to_numpy()))))[1]
               for _ in range(tirages // 5)]
    t = pd.DataFrame([{"mesure": n, "valeur": vrai[i], "P5": np.nanquantile(b[:, i], 0.05),
                       "P95": np.nanquantile(b[:, i], 0.95)} for i, n in enumerate(("7a : biais, %", "7b : écart, points"))])
    t["part_des_melanges_au_moins_aussi_forts"] = [np.nan, np.nanmean(np.abs(melange) >= abs(vrai[1]))]
    print(ex.ecrire(t, "robustesse_biais_prix").round(3).to_string())


def effet_prix():
    """Effet des prix qui changent, à capacités égales (variante b) et officiel : par produit, fabricant, estimation."""
    cas, cellules, etapes = etude.construire(rg.lignes(), rg.ANNEES, rg.parametres()), [], []
    for c in cas:
        qa = etude.evaluer(c, ex.regle_a(c), "centrale")["quantites"]
        dec, reel, v = np.nan_to_num(c.pb.prix), np.nan_to_num(c.reel["prix"]), c.reel["volume"]
        off = ex.plafond(c, TAUX)
        cap = np.maximum(off[0][6], c.reel["base"] + (qa * dec).sum(0)) * (1 + 1e-9)
        part = min(1.0, max(mo.PART_MAX, (qa[v > 0] / v[v > 0, None]).max() + 1e-9))
        for nom, t in (("officiel", off), ("b", ex.plafond(c, TAUX, None, cap, part))):
            q = v[:, None] * calcul.lancer([t])[0][0]
            f = {(s, m): ex.facture(c, z, TAUX, p) for s, z in (("A", qa), ("P", q)) for m, p in (("dec", dec), ("reel", reel))}
            avant, apres = (f["A", m]["net"] - f["P", m]["net"] for m in ("dec", "reel"))
            brut = (qa - q) * (reel - dec)
            remise = (f["P", "reel"]["remise"] - f["P", "dec"]["remise"]) - (f["A", "reel"]["remise"] - f["A", "dec"]["remise"])
            assert np.isclose(apres - avant, brut.sum() + remise.sum(), atol=1e-3)
            etapes.append({"version": nom, "annee": c.annee, "cout_A_decision": f["A", "dec"]["net"],
                           "cout_A": f["A", "reel"]["net"], "avantage_prix_decision": avant, "effet_prix": apres - avant,
                           "gain_obtenu": apres, "dont_achats": brut.sum(), "dont_remises": remise.sum(),
                           "dont_achats_prix_estimes": brut[c.reel["estime"]].sum(),
                           "achats_P": (q * reel).sum(), "achats_P_estimes": (q * reel)[c.reel["estime"]].sum(),
                           "achats_A": (qa * reel).sum(), "achats_A_estimes": (qa * reel)[c.reel["estime"]].sum()})
            for (i, p), (j, g) in itertools.product(enumerate(c.pb.produits), enumerate(c.pb.fabricants)):
                cellules.append({"version": nom, "annee": c.annee, "nature": "achats", "produit": p, "fabricant": g,
                                 "effet": brut[i, j], "estime": c.reel["estime"][i, j]})
            cellules += [{"version": nom, "annee": c.annee, "nature": "remises", "produit": "", "fabricant": g,
                          "effet": remise[j], "estime": False} for j, g in enumerate(c.pb.fabricants)]
    t = pd.DataFrame(etapes)
    t = pd.concat([t, t.groupby("version", as_index=False).sum(numeric_only=True).assign(annee="cumul")], ignore_index=True)
    t["avantage_%"], t["gain_%"] = 100 * t.avantage_prix_decision / t.cout_A_decision, 100 * t.gain_obtenu / t.cout_A
    ex.ecrire(t, "effet_prix_etapes")
    print(t.set_index(["version", "annee"]).pipe(lambda z: z.assign(**{k: z[k] / 1e6 for k in z if not k.endswith("%")}))
          .round(2).T.to_string())
    z = ex.ecrire(pd.DataFrame(cellules), "effet_prix_detail")
    z = z[z.version == "b"]
    print((z.groupby(["fabricant", "nature"]).effet.sum().unstack() / 1e6).round(2).to_string())
    print((z.groupby(["annee", "fabricant"]).effet.sum().unstack() / 1e6).round(2).to_string())
    s = (z[z.nature == "achats"].groupby("produit").effet.sum() / 1e6).sort_values()
    print(pd.concat([s.head(6), s.tail(4)]).round(2).to_string())
    print("top 5 couples année-fabricant-nature\n", (z.groupby(["annee", "fabricant", "nature"]).effet.sum() / 1e6)
          .sort_values().head(8).round(2).to_string())


if __name__ == "__main__":
    for etape in sys.argv[1:]:
        {"pays": pays, "annees": annees, "prix": prix, "constantes": constantes, "biais": biais,
         "effet_prix": effet_prix}[etape]()
