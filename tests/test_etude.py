import json

import numpy as np
import pytest
from test_controles import P, achats

from rebateguard import calcul, controles, etude, exploratoire, test_final
from rebateguard import evaluation as ev
from rebateguard import modele as mo
from rebateguard import preparation as pr
from rebateguard import reglages as rg


@pytest.fixture(scope="module")
def etudie(tmp_path_factory):
    calcul.CACHE, calcul.PROCESSUS = tmp_path_factory.mktemp("cache"), 1
    x = pr.lignes_utiles(achats())
    cas = etude.construire(x, (2010, 2011), P)
    return x, cas, etude.decider(cas, ("centrale", "témoin"), {"ecart": 1e-3, "temps": 30}, "B")


def test_gain_decompose_exactement(etudie):
    _, cas, d = etudie
    g = etude.gains(etude.mesurer(cas, d))
    g = g[g.strategie == "B"].reset_index(drop=True)
    assert g["gain_M$"].to_numpy() == pytest.approx((g["dont_avant_remise_M$"] + g["dont_remise_M$"]).to_numpy())
    assert (g[g.grille == "témoin"]["dont_remise_M$"] == 0).all()
    c = g[g.grille == "centrale"].set_index("annee")["gain_M$"]
    assert c["cumul"] == pytest.approx(c[2010] + c[2011])
    t = etude.decomposer(cas, d, strategie="B").groupby(["annee", "grille"])
    assert t.gain.sum().to_numpy() == pytest.approx(t.total.first().to_numpy())


def test_decision_parfaite_jamais_plus_chere(etudie):
    _, cas, d = etudie
    assert etude.decision_parfaite(cas, d).ok.all()


def test_plafond_connait_les_vrais_volumes_et_respecte_les_capacites(etudie):
    """Each "ceiling" is redone here, then set against other possible decisions that must not beat it."""
    _, cas, _ = etudie
    t = etude.plafonds(cas, ("centrale",)).set_index(["annee", "plafond"])
    taux = calcul.GRILLES["centrale"]
    for c in cas:
        v, b, admis = c.reel["volume"], c.reel["base"], c.pb.admis
        reel = np.nan_to_num(c.reel["prix"])
        for n, prix in ((1, c.pb.prix), (2, c.reel["prix"])):
            k = mo.relever(v, b, prix, admis, c.capacite)
            cap = c.capacite * (1 + 0.1 * k)
            x, cout, _ = mo.optimiser(v, b, prix, admis, c.pb.seuils, taux, cap, ecart=1e-5)
            cumul = b + (v[:, None] * x * reel).sum(0)
            assert t.net[c.annee, n] == pytest.approx((cumul - mo.remise(cumul, c.pb.seuils, taux)).sum(), rel=2e-3)
            assert t["relevement_supplementaire_%"][c.annee, n] == 10 * k
            autre = mo.regle_simple(v, b, prix, admis, cap)
            assert cout <= mo.cout_net(autre, v, b, prix, c.pb.seuils, taux) * (1 + 1e-4)
        a = etude.evaluer(c, mo.regle_simple(c.pb.volumes.mean(0), c.pb.base.mean(0), c.pb.prix, admis, c.capacite),
                          "centrale")["net"]
        assert t.net_A[c.annee, 1] == pytest.approx(a)
        assert t["gain_%"][c.annee, 1] == pytest.approx(100 * (a - t.net[c.annee, 1]) / a)
        assert t["gain_M$"][c.annee, 1] == pytest.approx((a - t.net[c.annee, 1]) / 1e6)


def test_retrait_vide_redonne_le_gain(etudie):
    x, cas, d = etudie
    _, det = etude._details(x, cas, P)
    for c in cas:
        z, taux = d[c.annee, "centrale", "B"][0], calcul.GRILLES["centrale"]
        assert etude._net(c, det[c.annee], z, taux) == pytest.approx(etude.evaluer(c, z, "centrale")["net"])


def test_comparaison_equitable(etudie, monkeypatch):
    """The four effects add up to the gain, and with equal prices, volumes and limits the rule never wins."""
    _, cas, d = etudie
    monkeypatch.setattr(etude, "GRILLES", ("centrale", "témoin"))
    t, _, ok = exploratoire.equite(cas)
    assert ok
    assert t.residu.to_numpy() == pytest.approx(0, abs=1e-6)
    assert (t[t.grille == "témoin"].effet_remises == 0).all()
    t = t[t.annee != "cumul"].set_index(["annee", "grille"])
    net = etude.mesurer(cas, d).query("strategie == 'A'").set_index(["annee", "grille"]).net
    officiel = etude.plafonds(cas, etude.GRILLES).query("plafond == 1").set_index(["annee", "grille"]).net
    for k in t.index:
        assert t.cout_A[k] == pytest.approx(net[k]) and t.plafond[k] == pytest.approx(officiel[k])
    # Variant (a): once brought back, the rule fits within the same limits as the "ceiling" and still buys everything
    for c in cas:
        x = exploratoire.regle_a(c)
        q, prix = etude.evaluer(c, x, "centrale")["quantites"], np.nan_to_num(c.pb.prix)
        # A limit that bites: the biggest maker may only sell 90% of what the rule gave it
        cap = np.full(len(c.capacite), np.inf)
        achats_a = c.reel["base"] + (q * prix).sum(0)
        cap[(q * prix).sum(0).argmax()] = c.reel["base"][(q * prix).sum(0).argmax()] + 0.9 * (q * prix).sum(0).max()
        assert (achats_a > cap).any()
        cap = np.minimum(cap, 1e12)
        q2 = exploratoire.ramener(c, q, cap)
        assert q2.sum(1) == pytest.approx(q.sum(1)) and q2.min() >= -1e-6
        assert (c.reel["base"] + (q2 * prix).sum(0) <= cap * (1 + 1e-6)).all()
        assert (q2 <= mo.PART_MAX * c.reel["volume"][:, None] + 1e-6).all()


def test_prix_cache_vraiment_cache():
    """Triple one real price: the estimate for that maker must not move, or the check is looking at the answer."""
    x = pr.lignes_utiles(achats())
    t = controles.prix_caches(x).set_index(["annee", "produit", "fabricant"])
    annee, prod, fab = cle = t.index[len(t) // 2]
    y, ici = x.copy(), (x.annee == annee) & (x.produit == prod) & (x.fabricant == fab)
    y.loc[ici, "valeur"] *= 3
    u = controles.prix_caches(y).set_index(["annee", "produit", "fabricant"])

    def estime(z):
        return z.vrai[cle] * (1 + z["erreur_%"][cle] / 100)
    assert u.vrai[cle] == pytest.approx(3 * t.vrai[cle]) and estime(u) == pytest.approx(estime(t))
    # Same rise for everyone: the estimate is exact
    z = x.assign(valeur=x.quantite * (x.fabricant.str[-1].astype(int) + 4.0) * 1.1 ** (x.annee - 2007))
    v = controles.prix_caches(z)
    assert len(v) == len(t) and v["erreur_%"].to_numpy() == pytest.approx(0, abs=1e-9)
    assert (v[v.choisi].groupby(["annee", "produit"]).size() <= 1).all()


def test_retraits_refaits_a_part(etudie, monkeypatch):
    """Each country, product or maker taken out, checked against the same purchases with its lines really deleted."""
    x, cas, d = etudie
    t = etude.retraits(x, cas, d, P, budget={"ecart": 1e-3, "temps": 30}, strategie="B").set_index(["nature", "retire"])
    g = etude.gains(etude.mesurer(cas, d)).query("annee == 'cumul' and grille == 'centrale' and strategie == 'B'").iloc[0]
    assert t["gain_%"]["aucun", "aucun"] == pytest.approx(g["gain_%"])
    assert set(t.loc["pays"].index) == set(x.pays) and len(t.loc["fabricant"]) == 4
    assert set(t.loc["produit"].index) == set().union(*(c.pb.produits for c in cas))
    taux = calcul.GRILLES["centrale"]

    def refaire(z, c, y, sans=None):
        """Same shares, everything else worked out again from the lines that are left."""
        avant, ici = z[z.annee == c.annee - 1], z[z.annee == c.annee]
        fabs, libre = c.pb.fabricants, ici.libre & ici.produit.isin(c.pb.produits)
        cumul = avant.groupby("fabricant").valeur.sum().reindex(fabs, fill_value=0).to_numpy()
        seuils = np.maximum(cumul, pr.PLANCHER_REFERENCE * avant.valeur.sum())[:, None] * pr.MULTIPLES
        v = ici[libre].groupby("produit").quantite.sum().reindex(c.pb.produits, fill_value=0).to_numpy(float)
        b = ici[~libre].groupby("fabricant").valeur.sum().reindex(fabs, fill_value=0).to_numpy()
        prevu = avant[avant.libre & avant.produit.isin(c.pb.produits)].groupby("produit").quantite.sum()
        prevu = prevu.reindex(c.pb.produits, fill_value=0).to_numpy() @ np.nanmean(c.pb.prix, axis=1)
        cap = np.maximum(pr.HAUSSE_MAX * cumul, pr.PLANCHER_CAPACITE * prevu) * (1 + 0.1 * c.pas)
        return ev.evaluer(y, v, b, c.pb.prix, c.reel["prix"], c.pb.admis, cap, seuils, taux)["net"]
    for nature, colonne in (("pays", "pays"), ("produit", "produit")):
        for nom in t.loc[nature].index:
            z = x[x[colonne] != nom]
            a, b = np.sum([[refaire(z, c, d[c.annee, "centrale", s][0]) for s in "AB"] for c in cas], axis=0)
            assert t["gain_%"][nature, nom] == pytest.approx(100 * (1 - b / a)), (nature, nom)
    # Without a maker, the optimiser starts again. Give it the simple rule's own shares: no gain left, and no trace of the maker
    vus = []

    def simple(taches):
        vus.extend(z[0] for z in taches)
        return [(mo.regle_simple(*z[0][:4], z[0][6]), 0.0, 0.0) for z in taches]
    monkeypatch.setattr(calcul, "lancer", simple)
    f = etude.retraits(x, cas, d, P, strategie="B").query("nature == 'fabricant'")
    assert f["gain_M$"].to_numpy() == pytest.approx(0, abs=1e-12)
    attendus = [(c, n) for n in f.retire for c in cas]
    for (c, n), (_, base, prix, admis, seuils, _, cap) in zip(attendus, vus, strict=True):
        reste = [i for i, v in enumerate(c.pb.fabricants) if v != n]
        lignes = c.pb.admis[:, reste].sum(1) >= 2
        assert base == pytest.approx(c.pb.base.mean(0)[reste]) and np.array_equal(seuils, c.pb.seuils[reste])
        assert np.array_equal(prix, c.pb.prix[np.ix_(lignes, reste)], equal_nan=True) and (admis.sum(1) >= 2).all()
        assert (cap >= c.pb.capacite[reste] - 1e-9).all()


def test_historique_reprend_les_achats_reels(etudie):
    x, cas, _ = etudie
    for c in cas:
        h = ev.historique(c.reel, c.pb.seuils, [0, 0, 0, 0])
        assert h["net"] == pytest.approx(x[(x.annee == c.annee) & x.fabricant.isin(c.pb.fabricants)].valeur.sum())


def test_chaque_sensibilite_prepare_un_probleme():
    x = achats()
    for o in (pr.Options(direct_seul=True), pr.Options(meme_pays=True), pr.Options(decalage=6),
              pr.Options(capacite=False), pr.Options(seuils_dollars=True), pr.Options(oms=0.15)):
        pb, k, _ = rg.probleme(pr.lignes_utiles(x, o), 2011, P, o)
        assert len(pb.produits) == len(pb.prix) and np.isfinite(pb.volumes).all() and k >= 0


def test_final_verrouille_sans_lire_de_donnees(tmp_path):
    verrou = tmp_path / "v" / "verrou.json"
    def git(*a, sale="", tag="protocole-v1"):
        return {"tag": tag, "status": sale, "rev-parse": "abc"}[a[0]]
    bon = [test_final.OPTION]
    for args, g in (([], git), (bon, lambda *a: git(*a, tag="")), (bon, lambda *a: git(*a, sale=" M x"))):
        with pytest.raises(SystemExit):
            test_final.verrouiller(args, verrou, g)
        assert not verrou.exists()
    if test_final.dn.BRUT.exists():
        test_final.verrouiller(bon, verrou, git)
        assert json.loads(verrou.read_text(encoding="utf-8"))["commit"] == "abc"
        with pytest.raises(SystemExit, match="already"):
            test_final.verrouiller(bon, verrou, git)
