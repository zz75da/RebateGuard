import json

import numpy as np
import pytest
from test_controles import P, achats

from rebateguard import calcul, etude, test_final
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
    """Chaque plafond est refait ici, puis confronté à d'autres décisions possibles qui ne doivent pas le battre."""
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
        with pytest.raises(SystemExit, match="déjà"):
            test_final.verrouiller(bon, verrou, git)
