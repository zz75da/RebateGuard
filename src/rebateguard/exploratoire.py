""""Exploratory, after the verdict" analyses. None of them changes the verdict: stopping rule reached, 0.63%.

python -m rebateguard.exploratoire [equite 
 rentabilite 
 information 
 prix 
 cas 
 reperes 
 suivi]
"""
import sys

import numpy as np
import pandas as pd
from scipy.optimize import linprog

from rebateguard import calcul, etude
from rebateguard import modele as mo
from rebateguard import preparation as pr
from rebateguard import reglages as rg

MENTION = "exploratoire, après verdict"
SORTIE = rg.SORTIE / "exploratoire"
OPTIMUM = {"ecart": 1e-4, "temps": 1200}


def ecrire(t, nom):
    SORTIE.mkdir(parents=True, exist_ok=True)
    t.assign(mention=MENTION).to_csv(SORTIE / f"{nom}.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
    return t


def regle_a(c):
    """A's shares, the same for every grid."""
    return mo.regle_simple(c.pb.volumes.mean(0), c.pb.base.mean(0), c.pb.prix, c.pb.admis, c.capacite)


def facture(c, q, taux, prix):
    """Cost of given quantities: (net, gross, discounts by manufacturer, totals, tiers)."""
    cumul = c.reel["base"] + (q * np.nan_to_num(prix)).sum(0)
    r = mo.remise(cumul, c.pb.seuils, taux)
    return {"net": cumul.sum() - r.sum(), "brut": cumul.sum(), "remise": r, "cumul": cumul,
            "palier": mo.palier(cumul, c.pb.seuils)}


def ramener(c, q, capacite):
    """Variant (a): moves as little value as possible so that A respects capacities and the maximum share."""
    p, v = np.nan_to_num(c.pb.prix), c.reel["volume"]
    nu, nf = p.shape
    n = nu * nf
    prix = p.ravel()
    # Variables: additions then removals, in quantity, by product and manufacturer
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
    """Inputs of the decision that knows the real volumes. By default, the one behind the verdict."""
    prix = c.pb.prix if prix is None else prix
    if capacite is None:
        k = mo.relever(c.reel["volume"], c.reel["base"], prix, c.pb.admis, c.capacite)
        capacite = c.capacite * (1 + 0.1 * k)
    options = OPTIMUM if part == mo.PART_MAX else {**OPTIMUM, "part_max": part}
    return (c.reel["volume"], c.reel["base"], prix, c.pb.admis, c.pb.seuils, taux, capacite), options


def equite(cas):
    """Official "ceiling", variants (a) and (b), and the steps from A to the "ceiling", which add up exactly."""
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
            # From A to the official "ceiling"
            "effet_prix_de_base": a0["brut"] - b0["brut"], "effet_remises": b0["remise"].sum() - a0["remise"].sum(),
            "effet_capacites": b0["net"] - p0["net"],
            "effet_prix_changes": (a["net"] - a0["net"]) - (p["net"] - p0["net"]),
            "dont_changes_avant_remise": (a["brut"] - a0["brut"]) - (p["brut"] - p0["brut"]),
            "dont_changes_remises": (p["remise"] - p0["remise"]).sum() - (a["remise"] - a0["remise"]).sum(),
            # Same prices, volumes and constraints: never negative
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
        raise SystemExit("STOP: with the same prices, volumes and constraints, the 'ceiling' costs more than A.")
    print("Fairness test: the 'ceiling' never costs more than A.")


def _rentabilite(cas, facteurs=(0.5, 1, 1.2, 1.3, 1.4, 1.5, 2, 3)):
    """Official "ceiling" with the central grid scaled up or down. A curve, not a new verdict."""
    cles = [(c, m) for c in cas for m in facteurs]
    r = calcul.lancer([plafond(c, m * np.array(calcul.GRILLES["centrale"])) for c, m in cles])
    t = []
    for (c, m), (x, _, _) in zip(cles, r, strict=True):
        taux = m * np.array(calcul.GRILLES["centrale"])
        qa = etude.evaluer(c, regle_a(c), "centrale")["quantites"]
        t.append({"facteur": m, "annee": c.annee, "taux": " / ".join(f"{100 * v:.1f}" for v in taux[1:]) + " %",
                  "net_A": facture(c, qa, taux, c.reel["prix"])["net"],
                  "net": facture(c, c.reel["volume"][:, None] * x, taux, c.reel["prix"])["net"]})
    t = ecrire(etude.avec_cumul(pd.DataFrame(t), ["facteur", "taux"]), "rentabilite")
    print(t.pivot(index=["facteur", "taux"], columns="annee", values="gain_%").round(3).to_string())


def _information(cas):
    """What it's worth to know the volumes, the prices, or both. Nobody knows future prices."""
    cles, taches = [], []
    for c in cas:
        v, b = c.pb.volumes.mean(0), c.pb.base.mean(0)
        k = mo.relever(v, b, c.reel["prix"], c.pb.admis, c.capacite)
        for g in etude.GRILLES:
            taux = calcul.GRILLES[g]
            cles.append((c, g))
            taches += [rg.tache(c.pb, c.capacite, g, "B", calcul.PRINCIPAL), plafond(c, taux),
                       ((v, b, c.reel["prix"], c.pb.admis, c.pb.seuils, taux, c.capacite * (1 + 0.1 * k)), OPTIMUM),
                       plafond(c, taux, c.reel["prix"])]
    r, t = calcul.lancer(taches), []
    for i, (c, g) in enumerate(cles):
        ni, vol, prix, deux = (r[4 * i + j][0] for j in range(4))
        def au_reel(x, c=c, g=g):
            return facture(c, c.reel["volume"][:, None] * x, calcul.GRILLES[g], c.reel["prix"])["net"]
        a = etude.evaluer(c, regle_a(c), g)["net"]
        for nom, n in (("rien (B)", etude.evaluer(c, ni, g)["net"]), ("volumes", au_reel(vol)),
                       ("prix", etude.evaluer(c, prix, g)["net"]), ("volumes et prix", au_reel(deux))):
            t.append({"annee": c.annee, "grille": g, "connu": nom, "net_A": a, "net": n})
    t = etude.avec_cumul(pd.DataFrame(t), ["grille", "connu"])
    sans = t[t.connu == "rien (B)"].set_index(["annee", "grille"]).net
    t["valeur_information_M$"] = (sans.reindex(pd.MultiIndex.from_frame(t[["annee", "grille"]])).to_numpy() - t.net) / 1e6
    ecrire(t, "information")
    print(t[t.annee.eq("cumul") | t.grille.eq("centrale")].drop(columns=["net_A", "net"]).round(3).to_string())


def _prix(cas):
    """Savings recalculated after correcting the estimated-price biases measured in checks 7a and 7b."""
    t = pd.read_csv(rg.SORTIE / "controle_7.csv", sep=";", decimal=",").set_index("groupe")["biais_pondere_%"] / 100
    d = {k: v for k, v in etude.decider(cas, etude.GRILLES, calcul.PRINCIPAL).items() if k[1] == "centrale"}
    parfaits = calcul.lancer([plafond(c, calcul.GRILLES["centrale"]) for c in cas])
    lignes = []
    for nom in ("prix du protocole", "7a : biais moyen corrigé", "7b : moins cher et autres corrigés"):
        for c, (x, _, _) in zip(cas, parfaits, strict=True):
            bas = c.pb.prix == np.nanmin(c.pb.prix, axis=1, keepdims=True)
            f = {"p": 1.0, "7a": 1 + t["tous"], "7b": np.where(bas, 1 + t["choisis"], 1 + t["non choisis"])}[
                nom.split(" ")[0] if nom[0] == "7" else "p"]
            prix = np.where(c.reel["estime"], c.reel["prix"] / f, c.reel["prix"])
            a = etude.evaluer(c, d[c.annee, "centrale", "A"][0], "centrale", prix)
            for s in "BCD":
                lignes.append((nom, s, c.annee, a["net"], etude.evaluer(c, d[c.annee, "centrale", s][0], "centrale",
                                                                        prix)["net"]))
            z = facture(c, c.reel["volume"][:, None] * x, calcul.GRILLES["centrale"], prix)["net"]
            lignes.append((nom, "plafond", c.annee, a["net"], z))
    t = etude.avec_cumul(pd.DataFrame(lignes, columns=["prix", "decision", "annee", "net_A", "net"]), ["prix", "decision"])
    ecrire(t, "biais_prix")
    print(t.pivot(index=["prix", "decision"], columns="annee", values="gain_%").round(3).to_string())
    print(t[t.annee.eq("cumul")].drop(columns="annee").round(3).to_string())


def _cas(cas):
    """Three real cases. A case is one product in one year, with every other choice taken from the "ceiling"."""
    taux, tous = calcul.GRILLES["centrale"], []
    r = calcul.lancer([plafond(c, taux) for c in cas])
    for c, (x, _, _) in zip(cas, r, strict=True):
        qa = etude.evaluer(c, regle_a(c), "centrale")["quantites"]
        qp, prix = c.reel["volume"][:, None] * x, c.reel["prix"]
        net = facture(c, qp, taux, prix)["net"]
        for u, produit in enumerate(c.pb.produits):
            avec_a = qp.copy()
            avec_a[u] = qa[u]
            valeur = (qp[u] * np.nan_to_num(prix[u])).sum()
            tous.append({"cas": c, "u": u, "annee": c.annee, "produit": produit, "qa": qa, "qp": qp, "valeur": valeur,
                         "gain": facture(c, avec_a, taux, prix)["net"] - net,
                         "deplace": np.abs(qa[u] - qp[u]).sum() / 2 / max(c.reel["volume"][u], 1e-9)})
    t = pd.DataFrame(tous)
    ecrire(t.drop(columns=["cas", "u", "qa", "qp"]).sort_values("gain", ascending=False), "cas_tous")
    differents = t[(t.deplace > 0.1) & (t.valeur > 1e6)]
    choix = {"gagne": t.gain.idxmax(), "perd": t.gain.idxmin(),
             "neutre": (differents.gain.abs() / differents.valeur).idxmin()}
    for nom, i in choix.items():
        z = t.loc[i]
        c, u, prix = z.cas, z.u, np.nan_to_num(z.cas.reel["prix"])
        autres = c.reel["base"] + (z.qp * prix).sum(0) - z.qp[u] * prix[u]
        d = pd.DataFrame({"fabricant": c.pb.fabricants, "admissible": c.pb.admis[u], "prix_decision": c.pb.prix[u],
                          "prix_achat": c.reel["prix"][u], "prix_achat_estime": c.reel["estime"][u],
                          "volume_prevu": c.pb.volumes[:, u].mean(), "volume_reel": c.reel["volume"][u],
                          "seuil_1": c.pb.seuils[:, 0], "seuil_2": c.pb.seuils[:, 1], "seuil_3": c.pb.seuils[:, 2],
                          "autres_achats": autres})
        for s, q in (("A", z.qa[u]), ("plafond", z.qp[u])):
            cumul = autres + q * prix[u]
            pal = mo.palier(cumul, c.pb.seuils)
            d[f"quantite_{s}"], d[f"cumul_{s}"], d[f"palier_{s}"] = q, cumul, pal
            d[f"taux_{s}"] = np.array(taux)[pal]
            d[f"remise_{s}"] = cumul * d[f"taux_{s}"]
            d[f"cout_{s}"] = cumul - d[f"remise_{s}"]
        assert np.isclose(d.cout_A.sum() - d.cout_plafond.sum(), z.gain, atol=1e-3)
        ecrire(d.assign(annee=z.annee, produit=z.produit), f"cas_{nom}")
        print(f"\n{nom}: {z.annee}, {z.produit}, saving ${z.gain:,.0f}, value ${z.valeur:,.0f}")
        utile = d.admissible | (d.cout_A != d.cout_plafond)
        print(d[utile].T.to_string())


def _reperes(cas):
    """Denominators, forecast bias by year and where that bias comes from."""
    x, p = rg.lignes(), rg.parametres()
    t = []
    for c in cas:
        reel = x[(x.annee == c.annee)]
        arb = reel[reel.libre & reel.produit.isin(c.pb.produits)].valeur.sum()
        a = etude.evaluer(c, regle_a(c), "centrale")
        t.append({"annee": c.annee, "total_perimetre": reel.valeur.sum(), "arbitrable_reel": arb,
                  "arbitrable_A": a["brut_produit"].sum(), "hors_arbitrage_sous_contrat": c.reel["base"].sum(),
                  "remises_A": a["remise"], "cout_net_A": a["net"], "capacite_totale": c.capacite.sum()})
    t = pd.DataFrame(t)
    t = pd.concat([t, t.sum().to_frame().T.assign(annee="cumul")], ignore_index=True)
    print((ecrire(t, "denominateurs").set_index("annee") / 1e6).round(2).to_string())
    origines, produits = [], []
    for a in rg.ANNEES:
        z = rg.previsions(x, a, p["methode"])
        g = z.groupby("produit")[["prevu", "reel"]].sum()
        nouveau, arrete = (z.prevu == 0) & (z.reel > 0), (z.reel == 0) & (z.prevu > 0)
        origines.append({"annee": a, "prevu": z.prevu.sum(), "reel": z.reel.sum(),
                         "biais_%": 100 * (z.prevu.sum() / z.reel.sum() - 1),
                         "couples_nouveaux_ou_repris": -z.reel[nouveau].sum(), "couples_arretes": z.prevu[arrete].sum(),
                         "couples_poursuivis": (z.prevu - z.reel)[~nouveau & ~arrete].sum()})
        e = (g.prevu - g.reel).sort_values()
        produits += [{"annee": a, "produit": n, "prevu_moins_reel": v} for n, v in pd.concat([e.head(3), e.tail(2)]).items()]
    print(ecrire(pd.DataFrame(origines), "biais_prevision").round(1).to_string())
    print(ecrire(pd.DataFrame(produits), "biais_prevision_produits").round(0).to_string())


def _suivi(cas):
    """Tiers aimed for and reached by B, C and the "ceiling", contract by contract, where C is surprising."""
    d, t = etude.decider(cas, etude.GRILLES, calcul.PRINCIPAL), []
    for c in cas:
        for g in ("centrale", "forte"):
            taux, v = calcul.GRILLES[g], c.reel["volume"]
            q = {s: etude.evaluer(c, d[c.annee, g, s][0], g)["quantites"] for s in "BC"}
            q["plafond"] = v[:, None] * calcul.lancer([plafond(c, taux)])[0][0]
            for s, m in q.items():
                avant, apres = facture(c, m, taux, c.pb.prix), facture(c, m, taux, c.reel["prix"])
                for j, f in enumerate(c.pb.fabricants):
                    t.append({"annee": c.annee, "grille": g, "decision": s, "fabricant": f,
                              "cumul_prix_decision": avant["cumul"][j] / 1e6, "cumul_prix_reel": apres["cumul"][j] / 1e6,
                              "palier_avant": avant["palier"][j], "palier_obtenu": apres["palier"][j],
                              "remise": apres["remise"][j] / 1e6, "net": (apres["cumul"][j] - apres["remise"][j]) / 1e6})
    t = ecrire(pd.DataFrame(t), "suivi_paliers")
    t["perdu"] = t.palier_obtenu < t.palier_avant
    print(t.groupby(["grille", "annee", "decision"]).agg(net=("net", "sum"), remise=("remise", "sum"),
                                                      perdus=("perdu", "sum")).round(2).unstack().to_string())
    print(t[(t.annee == 2011) & (t.grille == "forte")].pivot(index="fabricant", columns="decision", values=[
        "cumul_prix_decision", "cumul_prix_reel", "palier_avant", "palier_obtenu"]).round(2).to_string())


def _retraits_b(cas):
    """Check 9a applied to B: without a country, a product or a manufacturer."""
    x, p = rg.lignes(), rg.parametres()
    d = etude.decider(cas, ("centrale",), calcul.PRINCIPAL, "B")
    t = ecrire(etude.retraits(x, cas, d, p, strategie="B"), "controle_9a_B")
    print(t[t.nature != "pays"].round(3).to_string())
    z = t[t.nature == "pays"].sort_values("gain_%")
    print(pd.concat([z.head(5), z.tail(3)]).round(3).to_string())
    print("sign changes:", t[t["gain_%"] < 0].retire.tolist())


def _part_estimee(cas):
    """Share of the price effect that rests on estimated prices, and estimated purchases by information known."""
    z = pd.read_csv(SORTIE / "effet_prix_detail.csv", sep=";", decimal=",")
    z["estime"] = z.estime.astype(str).eq("True")
    a = z[z.nature == "achats"]
    t = a.assign(brut=a.effet.abs()).pivot_table(index=["version", "annee"], columns="estime", values=["effet", "brut"],
                                                aggfunc="sum", fill_value=0.0)
    t = pd.concat([t, pd.concat({v: g.sum().to_frame("cumul").T for v, g in t.groupby(level=0)})]) / 1e6
    t.columns = [f"{'net' if m == 'effet' else 'mouvements'}_{'estime' if e else 'observe'}" for m, e in t.columns]
    t["part_estimee_des_mouvements_%"] = 100 * t.mouvements_estime / (t.mouvements_estime + t.mouvements_observe)
    print(ecrire(t.rename_axis(["version", "annee"]).reset_index(), "part_prix_estimes").round(2).to_string())
    taux, lignes = calcul.GRILLES["centrale"], []
    for c in cas:
        v, b = c.pb.volumes.mean(0), c.pb.base.mean(0)
        k = mo.relever(v, b, c.reel["prix"], c.pb.admis, c.capacite)
        r = calcul.lancer([plafond(c, taux), ((v, b, c.reel["prix"], c.pb.admis, c.pb.seuils, taux,
                                              c.capacite * (1 + 0.1 * k)), OPTIMUM), plafond(c, taux, c.reel["prix"])])
        q = {"A": etude.evaluer(c, regle_a(c), "centrale")["quantites"], "volumes": c.reel["volume"][:, None] * r[0][0],
             "prix": etude.evaluer(c, r[1][0], "centrale")["quantites"],
             "volumes et prix": c.reel["volume"][:, None] * r[2][0]}
        for nom, m in q.items():
            w = m * np.nan_to_num(c.reel["prix"])
            lignes.append({"connu": nom, "achats": w.sum() / 1e6, "estimes": w[c.reel["estime"]].sum() / 1e6})
    t = pd.DataFrame(lignes).groupby("connu", sort=False).sum()
    print(ecrire(t.assign(part=100 * t.estimes / t.achats).reset_index(), "part_prix_information").round(2).to_string())


def _evolution_prix(cas):
    """Yearly change in observed prices, for the same product and manufacturer, between N-1 and N."""
    x = rg.lignes()
    p = pr._prix_annuels(x)
    achats = x[x.libre].groupby(["produit", "fabricant", "annee"]).valeur.sum().unstack("annee")
    r = {a: pd.DataFrame({"r": p[a] / p[a - 1], "w": achats[a - 1]}).dropna() for a in rg.ANNEES}
    r["2009-2012"] = pd.concat(r.values())
    t = pd.DataFrame([{"annee": a, "couples": len(z), "mediane_%": 100 * (z.r.median() - 1),
                       "ponderee_%": 100 * (np.average(z.r, weights=z.w) - 1), "part_en_baisse_%": 100 * (z.r < 1).mean()}
                      for a, z in r.items()])
    print(ecrire(t, "evolution_prix").round(1).to_string())


ETAPES = {"equite": _equite, "rentabilite": _rentabilite, "information": _information, "prix": _prix, "cas": _cas,
          "reperes": _reperes, "suivi": _suivi, "retraits_b": _retraits_b,
          "part_estimee": _part_estimee, "evolution_prix": _evolution_prix}

if __name__ == "__main__":
    probleme = etude.construire(rg.lignes(), rg.ANNEES, rg.parametres())
    for etape in sys.argv[1:]:
        ETAPES[etape](probleme)
