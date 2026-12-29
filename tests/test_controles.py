"""Checks 2, 3 and 4 of the plan: leaks, known cases, cost recalculated separately."""
import numpy as np
import pandas as pd
import pytest
from test_phase1 import lignes, reel

from rebateguard import donnees as dn
from rebateguard import evaluation as ev
from rebateguard import modele as mo
from rebateguard import preparation as pr
from rebateguard import reglages as rg
from rebateguard import verification as ve

TAUX = np.array([0, 0.02, 0.03, 0.05])
P = {"methode": "dernière année", "largeur": 2.0, "plafonner": True, "scenarios": 20, "graine": 0}
CHAMPS = {"éligibilité": "admis", "prix": "prix", "scénarios": "volumes", "valeurs hors arbitrage": "base",
          "seuils": "seuils", "capacités": "capacite"}


def achats(graine=0):
    """Synthetic purchases 2007-2012: 5 products, 4 manufacturers, 6 countries, one product with a single manufacturer."""
    r, t = np.random.default_rng(graine), []
    for a in range(2007, 2013):
        for i, p in enumerate("ABCDE"):
            for pays in "UVWXYZ":
                for j in (range(4) if i < 4 else [0]):
                    if r.random() < 0.6:
                        t.append((a, pays, p, f"F{j}", int(r.integers(100, 5000)), round(r.uniform(4, 12), 2)))
    d = lignes(*t)
    d["type_fournisseur"] = np.where(r.random(len(d)) < 0.1, "distributeur", "fabricant")
    d["molecule"], d["date_livraison"] = d.produit, pd.to_datetime(d.annee.astype(str) + "-06-15")
    return d


def perturber(d, annee):
    """Changes everything after the decision date: volumes, prices, manufacturers, countries, and lines removed."""
    r, futur = np.random.default_rng(1), d.annee >= annee
    z = d.copy()
    z.loc[futur, "quantite"] = d.quantite[futur] * 50 + 7
    z.loc[futur, "valeur"] = d.valeur[futur] * r.uniform(5, 500, futur.sum())
    for c in ("fabricant", "pays", "produit"):
        z.loc[futur, c] = r.permutation(d.loc[futur, c].to_numpy())
    return z[~futur | (r.random(len(z)) < 0.7)]


def verifier_absence_de_fuite(d, annee):
    a, b = (rg.probleme(pr.lignes_utiles(z), annee, P) for z in (d, perturber(d, annee)))
    assert a[0].produits == b[0].produits and a[0].fabricants == b[0].fabricants, "eligibility"
    for nom, champ in CHAMPS.items():
        assert np.array_equal(getattr(a[0], champ), getattr(b[0], champ), equal_nan=champ == "prix"), nom
    assert a[1] == b[1] and np.array_equal(a[2], b[2]), "capacity increase"
    decisions = []
    for pb, _, cap in (a, b):
        v, w = pb.volumes.mean(0), pb.base.mean(0)
        decisions.append((mo.regle_simple(v, w, pb.prix, pb.admis, cap),
                          mo.optimiser(v, w, pb.prix, pb.admis, pb.seuils, TAUX, cap)[0]))
    assert all(np.array_equal(x, y) for x, y in zip(*decisions, strict=True)), "decision"


@pytest.mark.parametrize("annee", [2009, 2012])
def test_2_le_futur_ne_change_rien(annee):
    verifier_absence_de_fuite(achats(), annee)


@reel
@pytest.mark.parametrize("annee", rg.ANNEES)
def test_2_le_futur_ne_change_rien_donnees_reelles(annee):
    verifier_absence_de_fuite(dn.rattacher(dn.charger()), annee)


def test_2_historique_contenant_l_annee_refuse():
    with pytest.raises(ValueError, match="leak"):
        pr.preparer(pr.lignes_utiles(achats()), 2012, "dernière année", 2.0)


def test_2_donnee_externe_sans_date_ou_trop_tardive():
    x = pr.lignes_utiles(achats())
    h = x[x.annee < 2011]
    fda = pd.DataFrame([(p, f, "2009-01-01") for p in "ABC" for f in ("F0", "F1", "F2")] + [("A", "F3", "2011-01-01")],
                       columns=["produit", "fabricant", "date_disponibilite"])
    fda["date_disponibilite"] = pd.to_datetime(fda.date_disponibilite)
    pb = pr.preparer(h, 2011, "dernière année", 1.0, options=pr.Options(fda=fda))
    assert "F3" not in pb.fabricants
    fda.loc[0, "date_disponibilite"] = pd.NaT
    with pytest.raises(ValueError, match="date"):
        pr.preparer(h, 2011, "dernière année", 1.0, options=pr.Options(fda=fda))


def test_scenarios_recentres_sur_la_prevision():
    x = pr.lignes_utiles(achats())
    for a in (2009, 2012):
        pb, *_ = rg.probleme(x, a, P)
        prevu = x[(x.annee == a - 1) & x.libre].groupby("produit").quantite.sum()[pb.produits]
        assert pb.volumes.mean(0) == pytest.approx(prevu.to_numpy())
        assert pb.volumes.min() >= 0 and pb.volumes.std(0).min() > 0


def synthetique(ns=12, bruit=0.3, graine=3):
    r = np.random.default_rng(graine)
    v = r.uniform(5, 20, 3) * np.clip(1 + r.normal(0, bruit, (ns, 3)), 0.2, None)
    seuils = r.uniform(5, 12, 3)[:, None] * np.array([1.0, 1.2, 1.5])
    return v, np.zeros((ns, 3)), r.uniform(0.9, 1.1, (3, 3)), np.ones((3, 3), bool), seuils


LIBRE = np.full(3, np.inf)


def test_3a_sans_incertitude_b_egale_c():
    v, b, p, adm, s = synthetique(bruit=0)
    _, cb, eb = mo.optimiser(v.mean(0), b.mean(0), p, adm, s, TAUX, LIBRE)
    _, cc, ec = mo.optimiser(v, b, p, adm, s, TAUX, LIBRE)
    assert cc == pytest.approx(cb, rel=eb + ec + 1e-6)


def test_3b_sans_remise_ni_capacite_b_egale_c():
    v, b, p, adm, s = synthetique()
    xb, _, eb = mo.optimiser(v.mean(0), b.mean(0), p, adm, s, 0 * TAUX, LIBRE)
    _, cc, ec = mo.optimiser(v, b, p, adm, s, 0 * TAUX, LIBRE)
    assert cc == pytest.approx(mo.cout_net(xb, v, b, p, s, 0 * TAUX).mean(), rel=eb + ec + 1e-6)


@pytest.mark.parametrize("change", [{"taux": 2 * TAUX}, {"hausse": 1.3}, {"part": 0.9}], ids=["remise", "capacite", "part"])
def test_3c_remises_plus_fortes_ou_contraintes_plus_souples_jamais_plus_cher(change):
    v, b, p, adm, s = synthetique(ns=8)
    def c(taux=TAUX, hausse=1.0, part=0.7):
        capacite = np.full(3, v.mean(0).sum() * 0.45) * hausse
        return mo.optimiser(v, b, p, adm, s, taux, capacite, part_max=part)[1]
    assert c(**change) <= c() * (1 + 1e-3)


def pres_d_un_seuil(bruit):
    """One product, two manufacturers at the same price, a tier at 50 each for an average volume of 100."""
    r = np.random.default_rng(0)
    def tirer(n):
        z = np.clip(1 + r.normal(0, bruit, (n, 1)), 0, None)
        return 100 * z / z.mean()
    s = np.array([[50.0, 500, 1000]] * 2)
    v, neuf, zero = tirer(50), tirer(5000), np.zeros(2)
    fixe = (np.ones((1, 2)), np.ones((1, 2), bool), s, TAUX, np.full(2, np.inf))
    xb = mo.optimiser(v.mean(0), zero, *fixe)[0]
    xc = mo.optimiser(v, np.zeros((50, 2)), *fixe)[0]
    cb, cc = (mo.cout_net(x, neuf, np.zeros((5000, 2)), fixe[0], s, TAUX).mean() for x in (xb, xc))
    return 100 * (cb - cc) / cb


def test_3d_piege_pres_d_un_seuil_c_bat_b():
    assert pres_d_un_seuil(0.2) > 0.1


def test_3e_demande_stable_c_n_apporte_rien():
    assert abs(pres_d_un_seuil(0.0)) <= 0.1


def verifier_cout(x, annee, p):
    """4a and 4b: decision B, evaluated by the main code then by the independent rewrite."""
    pb, k, cap = rg.probleme(x, annee, p)
    r = pr.realite(x[x.annee < annee], x[x.annee == annee], pb)
    v, b = pb.volumes.mean(0), pb.base.mean(0)
    parts, annonce, _ = mo.optimiser(v, b, pb.prix, pb.admis, pb.seuils, TAUX, cap)
    assert parts.sum(1) == pytest.approx(np.ones(len(parts)))
    assert parts.max() <= 0.7 + 1e-6 and parts.min() >= 0 and not parts[~pb.admis].any()
    assert (b + (v[:, None] * parts * np.nan_to_num(pb.prix)).sum(0) <= cap * (1 + 1e-6) + 1e-6).all()
    assert mo.cout_net(parts, v, b, pb.prix, pb.seuils, TAUX) == pytest.approx(annonce, rel=1e-4)
    colonnes = ["annee", "produit", "fabricant", "quantite", "valeur", "type_fournisseur", "libre"]
    brutes = x[colonnes].to_dict("records")
    for z in (parts, mo.regle_simple(v, b, pb.prix, pb.admis, cap)):
        e = ev.evaluer(z, r["volume"], r["base"], pb.prix, r["prix"], pb.admis, cap, pb.seuils, TAUX)
        d = {(pb.produits[u], pb.fabricants[f]): z[u, f] for u, f in zip(*np.nonzero(pb.admis), strict=True)}
        net, produits, fabricants = ve.cout(brutes, annee, d, k, TAUX)
        assert produits == set(pb.produits) and fabricants == set(pb.fabricants)
        assert e["net"] == pytest.approx(net, rel=1e-6)
        assert e["quantites"].sum(1) == pytest.approx(r["volume"])


@pytest.mark.parametrize(("graine", "annee"), [(0, 2009), (1, 2011), (2, 2012)])
def test_4_cout_recalcule_a_part(graine, annee):
    verifier_cout(pr.lignes_utiles(achats(graine)), annee, P)


@reel
@pytest.mark.parametrize("annee", rg.ANNEES)
def test_4_cout_recalcule_a_part_donnees_reelles(annee):
    verifier_cout(rg.lignes(), annee, P)


def test_poids_unitaires_redonnent_le_probleme():
    x = pr.lignes_utiles(achats())
    pb, k, cap = rg.probleme(x, 2011, P)
    r = pr.realite(x[x.annee < 2011], x[x.annee == 2011], pb)
    d = ev.detailler(x, pb, P["methode"], sorted(x.pays.unique()))
    for a, b in zip(ev.reponderer(d, k), (r["volume"], r["base"], pb.seuils, cap), strict=True):
        assert a == pytest.approx(b)
    sans = ev.reponderer(d, k, sans=0)
    y = x[(x.produit != pb.produits[0]) | ~x.libre]
    assert sans[0][0] == 0 and sans[1] == pytest.approx(r["base"])
    total = y[y.annee == 2010].valeur.sum()
    cumul = y[y.annee == 2010].groupby("fabricant").valeur.sum()[pb.fabricants]
    assert sans[2][:, 0] == pytest.approx(np.maximum(cumul, 0.01 * total).to_numpy())
