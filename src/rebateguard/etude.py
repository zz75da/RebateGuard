"""Décisions et gains d'une liste d'années. Utilisé en réglage (2009-2012) puis, une seule fois, au test final."""
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

from rebateguard import calcul, fda
from rebateguard import evaluation as ev
from rebateguard import modele as mo
from rebateguard import preparation as pr
from rebateguard import reglages as rg

GRILLES = ("prudente", "centrale", "forte", "témoin")
STRATEGIES = ("A", "B", "C", "D")
PETIT_FABRICANT = 5e6


@dataclass
class Cas:
    annee: int
    pb: pr.Probleme
    pas: int
    capacite: np.ndarray
    reel: dict
    juge: pr.Probleme     # 2 000 nouveaux scénarios, pour les pires cas


def construire(x, annees, p, options=None):
    cas = []
    for a in annees:
        h = x[x.annee < a]
        pb, k, cap = rg.probleme(x, a, p, options)
        juge = pr.preparer(h, a, p["methode"], p["largeur"], 2000, 12345, options, p["plafonner"])
        cas.append(Cas(a, pb, k, cap, pr.realite(h, x[x.annee == a], pb), juge))
    return cas


def decider(cas, grilles, budget, strategies="BCD"):
    """{(année, grille, stratégie): (parts, écart prouvé)}. La réalité de N n'est jamais transmise."""
    cles = [(c, g, s) for c in cas for g in grilles for s in strategies]
    r = calcul.lancer([rg.tache(c.pb, c.capacite, g, s, budget) for c, g, s in cles])
    d = {(c.annee, g, s): (x, e) for (c, g, s), (x, _, e) in zip(cles, r, strict=True)}
    for c in cas:
        a = mo.regle_simple(c.pb.volumes.mean(0), c.pb.base.mean(0), c.pb.prix, c.pb.admis, c.capacite)
        d.update({(c.annee, g, "A"): (a, np.nan) for g in grilles})
    return d


def evaluer(c, x, grille, prix=None, capacite=None):
    prix = c.reel["prix"] if prix is None else prix
    return ev.evaluer(x, c.reel["volume"], c.reel["base"], c.pb.prix, prix, c.pb.admis,
                      c.capacite if capacite is None else capacite, c.pb.seuils, calcul.GRILLES[grille],
                      c.reel["estime"])


def mesurer(cas, decisions, prix=None):
    """Une ligne par année, grille et stratégie. `prix` : table d'évaluation de remplacement, par année."""
    t = []
    for c in cas:
        v, b, p = c.pb.volumes.mean(0), c.pb.base.mean(0), c.pb.prix
        for (a, g, s), (x, ecart) in decisions.items():
            if a != c.annee:
                continue
            taux = calcul.GRILLES[g]
            e = evaluer(c, x, g, None if prix is None else prix[a])
            scen = np.sort(mo.cout_net(x, c.juge.volumes, c.juge.base, np.nan_to_num(p), c.pb.seuils, taux))
            vise = mo.palier(mo.cumuls(x, v, b, p), c.pb.seuils)
            t.append({"annee": a, "grille": g, "strategie": s, "net": e["net"], "brut": e["brut"],
                      "remise": e["remise"], "bloque": e["bloque"], "estime": e["estime"],
                      "promis": float(mo.cout_net(x, v, b, p, c.pb.seuils, taux)), "scenarios": scen.mean(),
                      "pires": scen[-200:].mean(), "net_prix_decision": evaluer(c, x, g, p)["net"],
                      "paliers_vises": int(vise.sum()), "paliers_atteints": int(e["palier"].sum()),
                      "paliers_manques": int((e["palier"] < vise).sum()), "contrats": len(vise),
                      "remise_petits": e["remise_fabricant"][c.pb.cumul_precedent < PETIT_FABRICANT].sum(),
                      "ecart_solveur_%": 100 * ecart, "relevement_%": 10 * c.pas,
                      "total": c.reel["total"], "arbitre": e["brut_produit"].sum()})
        for g in {g for a, g, _ in decisions if a == c.annee}:
            h = ev.historique(c.reel, c.pb.seuils, calcul.GRILLES[g])
            t.append({"annee": c.annee, "grille": g, "strategie": "Historique", **h, "total": c.reel["total"]})
    return pd.DataFrame(t)


def plafonds(cas, grilles):
    """Décision qui connaît les vrais volumes : 1 au prix de décision (critère d'arrêt), 2 au prix d'évaluation.

    Les capacités sont relevées si besoin, car elles peuvent être impossibles à tenir au volume réel.
    """
    cles, taches = [], []
    for c in cas:
        v, b = c.reel["volume"], c.reel["base"]
        for n, prix in ((1, c.pb.prix), (2, c.reel["prix"])):
            k = mo.relever(v, b, prix, c.pb.admis, c.capacite)
            for g in grilles:
                cles.append((c, g, n, k))
                taches.append(((v, b, prix, c.pb.admis, c.pb.seuils, calcul.GRILLES[g], c.capacite * (1 + 0.1 * k)),
                               {"ecart": 1e-4, "temps": 1200}))
    t = []
    for (c, g, n, k), (x, _, e) in zip(cles, calcul.lancer(taches), strict=True):
        r = evaluer(c, x, g, capacite=np.full(len(c.capacite), np.inf))
        a = mo.regle_simple(c.pb.volumes.mean(0), c.pb.base.mean(0), c.pb.prix, c.pb.admis, c.capacite)
        t.append({"annee": c.annee, "grille": g, "plafond": n, "net_A": evaluer(c, a, g)["net"], "net": r["net"],
                  "ecart_solveur_%": 100 * e, "relevement_supplementaire_%": 10 * k})
    return avec_cumul(pd.DataFrame(t), ["grille", "plafond"])


def avec_cumul(t, cles):
    """Ajoute la ligne « cumul » et le gain face à A."""
    s = t.groupby(cles, as_index=False, sort=False)[["net_A", "net"]].sum().assign(annee="cumul")
    t = pd.concat([t, s], ignore_index=True)
    return t.assign(**{"gain_M$": (t.net_A - t.net) / 1e6, "gain_%": 100 * (1 - t.net / t.net_A)})


def gains(m, reference="A"):
    """Gain face à la référence, par année et cumulé, avec sa décomposition exacte."""
    sommes = ["net", "brut", "remise", "bloque", "estime", "promis", "scenarios", "pires", "net_prix_decision",
              "paliers_vises", "paliers_atteints", "paliers_manques", "contrats", "remise_petits", "total", "arbitre"]
    cumul = m.groupby(["grille", "strategie"], as_index=False, sort=False)[sommes].sum().assign(annee="cumul")
    for c, f in (("ecart_solveur_%", "max"), ("relevement_%", "max")):
        cumul[c] = m.groupby(["grille", "strategie"], sort=False)[c].agg(f).to_numpy()
    m = pd.concat([m, cumul], ignore_index=True)
    r = m.merge(m[m.strategie == reference].drop(columns="strategie"), on=["annee", "grille"], suffixes=("", "_ref"))
    r = r[r.strategie != reference]

    def pc(a, b):
        return 100 * a / b
    return pd.DataFrame({
        "annee": r.annee, "grille": r.grille, "strategie": r.strategie, "gain_M$": (r.net_ref - r.net) / 1e6,
        "gain_%": pc(r.net_ref - r.net, r.net_ref), "dont_avant_remise_M$": (r.brut_ref - r.brut) / 1e6,
        "dont_remise_M$": (r.remise - r.remise_ref) / 1e6,
        "dont_remise_petits_M$": (r.remise_petits - r.remise_petits_ref) / 1e6,
        "promis_%": pc(r.promis_ref - r.promis, r.promis_ref),
        "ecart_promesse_pts": pc(r.promis_ref - r.promis, r.promis_ref) - pc(r.net_ref - r.net, r.net_ref),
        "attendu_scenarios_%": pc(r.scenarios_ref - r.scenarios, r.scenarios_ref),
        "pires_scenarios_%": pc(r.pires_ref - r.pires, r.pires_ref),
        "gain_prix_decision_%": pc(r.net_prix_decision_ref - r.net_prix_decision, r.net_prix_decision_ref),
        "prix_estimes_%_cout": pc(r.estime, r.brut), "prix_estimes_%_cout_ref": pc(r.estime_ref, r.brut_ref),
        "remise_M$": r.remise / 1e6, "remise_ref_M$": r.remise_ref / 1e6,
        "paliers_vises": r.paliers_vises, "paliers_atteints": r.paliers_atteints,
        "contrats_sous_le_palier_vise": r.paliers_manques, "contrats": r.contrats, "bloque_M$": r.bloque / 1e6,
        "ecart_solveur_%": r["ecart_solveur_%"], "relevement_%": r["relevement_%"],
        "couverture_%": pc(r.arbitre, r.total)}).reset_index(drop=True)


def sensibilites(d, annees, p, budget=calcul.SENSIBILITE, derniere_annee=None):
    """Une modification à la fois, grille centrale. `d` : données rattachées. `derniere_annee` : dernière lue."""
    liste = fda.rattacher(fda.charger(), d)
    variantes = {"Direct Drop seul": pr.Options(direct_seul=True), "Même pays": pr.Options(meme_pays=True),
                 "Seuils en dollars": pr.Options(seuils_dollars=True), "FDA": pr.Options(fda=liste),
                 "Achat d'entrepôt 6 mois avant": pr.Options(decalage=6),
                 "Sans limite de capacité": pr.Options(capacite=False), "OMS 15 %": pr.Options(oms=0.15),
                 "OMS 30 %": pr.Options(oms=0.30)}
    t = []
    for nom, o in variantes.items():
        # Décalage de 6 mois : l'année N demande les livraisons d'entrepôt de janvier à juin N+1
        retenues = [a for a in annees if not o.decalage or a < derniere_annee]
        cas = construire(pr.lignes_utiles(d, o), retenues, p, o)
        # « Même pays » : jusqu'à 94 décisions au lieu de 20. C et D dépassent le temps permis, seule B est calculée
        d_ = decider(cas, ["centrale"], budget, "B" if o.meme_pays else "BCD")
        t.append(gains(mesurer(cas, d_)).assign(sensibilite=nom))
        print("  sensibilité terminée :", nom, flush=True)
    return pd.concat(t, ignore_index=True)


def prix_estimes(cas, decisions):
    """Prix d'évaluation estimés, et eux seuls, à ± 5 %. Décisions inchangées."""
    d = {k: v for k, v in decisions.items() if k[1] == "centrale"}
    return pd.concat([gains(mesurer(cas, d, {c.annee: c.reel["prix"] * np.where(c.reel["estime"], f, 1.0)
                                             for c in cas})).assign(sensibilite=f"Prix estimés {n}")
                      for n, f in (("-5 %", 0.95), ("+5 %", 1.05))], ignore_index=True)


def decision_parfaite(cas, decisions):
    """8a : optimum aux vrais volumes et prix d'évaluation, avec des limites couvrant toutes les stratégies."""
    groupes = {}
    for (a, g, s), (x, _) in decisions.items():
        c = next(c for c in cas if c.annee == a)
        groupes.setdefault((a, g), (c, {}))[1][s] = evaluer(c, x, g)
    taches = []
    for (_, g), (c, e) in groupes.items():
        cap = np.max([z["cumul"] for z in e.values()], axis=0) * (1 + 1e-6) + 1e-6
        v = c.reel["volume"]
        part = max((z["quantites"][v > 0] / v[v > 0, None]).max() for z in e.values()) + 1e-6
        taches.append(((v, c.reel["base"], c.reel["prix"], c.pb.admis, c.pb.seuils, calcul.GRILLES[g], cap),
                       {"ecart": 1e-4, "temps": 600, "part_max": min(max(part, mo.PART_MAX), 1.0)}))
    t = []
    for ((a, g), (c, e)), (_, cout, ecart) in zip(groupes.items(), calcul.lancer(taches), strict=True):
        meilleur = min(e, key=lambda s: e[s]["net"])
        t.append({"annee": a, "grille": g, "parfaite_M$": cout / 1e6, "meilleure": meilleur,
                  "meilleure_M$": e[meilleur]["net"] / 1e6, "ecart_solveur_%": 100 * ecart,
                  "ok": cout <= e[meilleur]["net"] * (1 + ecart + 1e-6),
                  "historique_M$": ev.historique(c.reel, c.pb.seuils, calcul.GRILLES[g])["net"] / 1e6})
    return pd.DataFrame(t)


def decomposer(cas, decisions, reference="A", strategie="C"):
    """8b : gain par produit (prix avant remise) et par fabricant (remise). Leur somme doit égaler le total."""
    t = []
    for c in cas:
        for g in sorted({g for a, g, _ in decisions if a == c.annee}):
            r, s = (evaluer(c, decisions[c.annee, g, z][0], g) for z in (reference, strategie))
            lignes = [("produit", n, v) for n, v in zip(c.pb.produits, r["brut_produit"] - s["brut_produit"], strict=True)]
            lignes += [("fabricant", n, v) for n, v in zip(c.pb.fabricants, s["remise_fabricant"] - r["remise_fabricant"],
                                                           strict=True)]
            t.append(pd.DataFrame(lignes, columns=["nature", "nom", "gain"]).assign(
                annee=c.annee, grille=g, total=r["net"] - s["net"], cout=r["net"]))
    return pd.concat(t, ignore_index=True)


def _details(x, cas, p):
    pays = sorted(x.pays.unique())
    return pays, {c.annee: ev.detailler(x, c.pb, p["methode"], pays) for c in cas}


def _net(c, d, x, taux, **k):
    v, b, s, cap = ev.reponderer(d, c.pas, **k)
    return ev.evaluer(x, v, b, c.pb.prix, c.reel["prix"], c.pb.admis, cap, s, taux)["net"]


def retraits(x, cas, decisions, p, grille="centrale", budget=calcul.SENSIBILITE, strategie="C"):
    """9a : sans un pays, sans un des 10 plus gros produits (parts gardées), sans un fabricant (décisions refaites)."""
    pays, det = _details(x, cas, p)
    taux, t = calcul.GRILLES[grille], []
    parts = {c.annee: [decisions[c.annee, grille, s][0] for s in ("A", strategie)] for c in cas}

    def ajouter(nature, nom, couples):
        a, c = np.sum(couples, axis=0)
        t.append({"nature": nature, "retire": nom, "gain_M$": (a - c) / 1e6, "gain_%": 100 * (1 - c / a)})
    ajouter("aucun", "aucun", [[_net(c, det[c.annee], z, taux) for z in parts[c.annee]] for c in cas])
    for i, n in enumerate(pays):
        w = np.ones(len(pays))
        w[i] = 0
        ajouter("pays", n, [[_net(c, det[c.annee], z, taux, poids=w) for z in parts[c.annee]] for c in cas])
    valeur = pd.concat([pd.Series(c.reel["volume"] * np.nanmean(c.reel["prix"], axis=1), index=c.pb.produits)
                        for c in cas]).groupby(level=0).sum()
    for n in valeur.nlargest(10).index:
        ajouter("produit", n, [[_net(c, det[c.annee], z, taux, sans=c.pb.produits.index(n) if n in c.pb.produits
                                     else None) for z in parts[c.annee]] for c in cas])
    # Fabricant retiré : ses volumes vont ailleurs ; un produit sans second fabricant sort de la comparaison
    essais = []
    for n in sorted(set().union(*(c.pb.fabricants for c in cas))):
        for c in cas:
            f = [i for i, v in enumerate(c.pb.fabricants) if v != n]
            u = np.flatnonzero(c.pb.admis[:, f].sum(1) >= 2)
            pb = replace(c.pb, produits=[c.pb.produits[i] for i in u], pays=[c.pb.pays[i] for i in u],
                         fabricants=[c.pb.fabricants[i] for i in f], admis=c.pb.admis[np.ix_(u, f)],
                         prix=c.pb.prix[np.ix_(u, f)], volumes=c.pb.volumes[:, u], base=c.pb.base[:, f],
                         seuils=c.pb.seuils[f], capacite=c.pb.capacite[f], cumul_precedent=c.pb.cumul_precedent[f])
            k = mo.relever(pb.volumes.mean(0), pb.base.mean(0), pb.prix, pb.admis, pb.capacite)
            reel = {"volume": c.reel["volume"][u], "base": c.reel["base"][f], "prix": c.reel["prix"][np.ix_(u, f)],
                    "estime": c.reel["estime"][np.ix_(u, f)], "total": c.reel["total"]}
            essais.append((n, Cas(c.annee, pb, k, pb.capacite * (1 + 0.1 * k), reel, None)))
    r = calcul.lancer([rg.tache(c.pb, c.capacite, grille, strategie, budget) for _, c in essais])
    couples = {}
    for (n, c), (z, _, _) in zip(essais, r, strict=True):
        a = mo.regle_simple(c.pb.volumes.mean(0), c.pb.base.mean(0), c.pb.prix, c.pb.admis, c.capacite)
        couples.setdefault(n, []).append([evaluer(c, y, grille)["net"] for y in (a, z)])
    for n, v in couples.items():
        ajouter("fabricant", n, v)
    return pd.DataFrame(t)


def reechantillonner(x, cas, decisions, p, grille="centrale", tirages=2000, graine=2026):
    """9b : pays tirés avec remise, les mêmes pour toutes les années et stratégies. Seuils recalculés."""
    pays, det = _details(x, cas, p)
    rng, taux, t = np.random.default_rng(graine), calcul.GRILLES[grille], []
    for _ in range(tirages):
        w = np.bincount(rng.integers(len(pays), size=len(pays)), minlength=len(pays)).astype(float)
        a, b, c = np.sum([[_net(z, det[z.annee], decisions[z.annee, grille, s][0], taux, poids=w) for s in "ABC"]
                          for z in cas], axis=0)
        t.append({"C_contre_A_%": 100 * (1 - c / a), "C_contre_B_%": 100 * (1 - c / b)})
    t = pd.DataFrame(t)
    q = t.quantile([0.05, 0.5, 0.95]).T.reset_index(names="comparaison")
    return q.assign(part_positive=[(t[c] > 0).mean() for c in q.comparaison])
