import json

import numpy as np
import pytest
from test_controles import P, achats

from rebateguard import calcul, etude, test_final
from rebateguard import evaluation as ev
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


def test_plafond_un_utilise_les_prix_de_decision_et_les_vrais_volumes(etudie):
    _, cas, _ = etudie
    t = etude.plafonds(cas, ("centrale",))
    assert set(t.plafond) == {1, 2} and (t["ecart_solveur_%"].dropna() <= 0.1).all()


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
