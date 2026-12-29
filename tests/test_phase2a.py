import pytest
from test_phase1 import lignes, reel

from rebateguard import analyses as an
from rebateguard import donnees as dn
from rebateguard import phase2a


def test_perimetre_elargi_compte_les_lignes_d_entrepot():
    d = lignes((2008, "X", "A", "F1", 1, 1.0), (2008, "X", "A", "F2", 1, 1.0), (2009, "X", "A", "F1", 1, 1.0))
    d["direct"] = [True, False, True]
    assert not an.marquer(d).arbitrable.any()
    assert an.marquer(d, elargi=True).set_index("annee").arbitrable[2009]


def test_contrats_connus_avant_la_decision():
    d = lignes((2008, "X", "A", "F1", 1, 1.0), (2009, "X", "A", "F2", 1, 1.0), (2010, "X", "A", "F3", 1, 1.0),
               (2008, "X", "B", "F4", 1, 1.0))
    assert phase2a.contrats(d, 2009) == []
    assert phase2a.contrats(d, 2010) == ["F1", "F2"]


@reel
def test_2013_et_apres_absents_par_defaut():
    assert dn.charger().annee.max() == 2012


@reel
def test_perimetre_elargi_boucle():
    d = dn.rattacher(dn.charger())
    m = an.marquer(d, elargi=True)
    assert len(m) == len(d)
    assert not m.arbitrable[m.description.str.contains("Determine")].any()
    assert an.prix_volume_mix(m).residu.abs().max() == pytest.approx(0, abs=0.01)
