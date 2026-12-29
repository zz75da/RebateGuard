import pandas as pd
import pytest

from rebateguard import analyses as an
from rebateguard import donnees as dn


def lignes(*r):
    """(année, pays, produit, fabricant, quantité, prix) : données entièrement synthétiques."""
    d = pd.DataFrame(r, columns=["annee", "pays", "produit", "fabricant", "quantite", "prix_pack"])
    return d.assign(valeur=d.quantite * d.prix_pack, direct=True, accessoire=False, famille="Médicaments",
                    prix_symbolique=d.prix_pack <= 0.01, marque_proprietaire=d.produit.str.startswith("M"),
                    groupe=d.fabricant, sous_classe="Adult", incoterm="EXW", type_fournisseur="fabricant")


def test_pvm_cas_calcule_a_la_main():
    d = lignes((2010, "X", "A", "F", 10, 2.0), (2010, "X", "B", "F", 10, 4.0), (2010, "X", "C", "F", 1, 5.0),
               (2011, "X", "A", "F", 30, 3.0), (2011, "X", "B", "F", 10, 4.0), (2011, "X", "D", "F", 2, 7.0),
               (2011, "X", "A", "F", 100, 0.01))
    r = an.prix_volume_mix(d).iloc[0]
    # Q : 20 -> 40. Volume 60 x (2-1) = 60 ; mix (30-20)x2 + (10-20)x4 = -20 ; prix 30 x 1 = 30
    assert [r.prix, r.volume, r.mix, r.nouveaux, r.arretes, r.symbolique] == pytest.approx([30, 60, -20, 14, -5, 1])
    assert r.residu == pytest.approx(0)


def test_pvm_sans_produit_commun():
    r = an.prix_volume_mix(lignes((2010, "X", "A", "F", 1, 2.0), (2011, "X", "B", "F", 1, 3.0))).iloc[0]
    assert (r.nouveaux, r.arretes, r.residu) == (3, -2, 0)


def test_arbitrable_utilise_seulement_le_passe():
    base = [(2008, "X", "A", "F1", 1, 1.0), (2009, "X", "A", "F2", 1, 1.0), (2010, "X", "A", "F1", 1, 1.0)]
    m = an.marquer(lignes(*base)).set_index("annee").arbitrable
    assert m.to_dict() == {2008: False, 2009: False, 2010: True}
    # Un fabricant qui apparaît en 2011 ne change rien aux années précédentes
    m2 = an.marquer(lignes(*base, (2011, "X", "A", "F3", 1, 1.0))).set_index("annee").arbitrable
    assert m2[m2.index <= 2010].to_dict() == m.to_dict()


def test_marque_exclue_et_sensibilite_meme_pays():
    m = an.marquer(lignes((2008, "X", "M", "F1", 1, 1.0), (2008, "Y", "M", "F2", 1, 1.0), (2009, "X", "M", "F1", 1, 1.0),
                          (2008, "X", "A", "F1", 1, 1.0), (2008, "Y", "A", "F2", 1, 1.0), (2009, "X", "A", "F1", 1, 1.0)))
    m = m[m.annee == 2009].set_index("produit")
    assert m.deux_fabricants.all() and not m.arbitrable["M"] and m.arbitrable["A"] and not m.arb_meme_pays["A"]


def test_periode_de_test_fermee():
    d = lignes((2012, "X", "A", "F", 1, 1.0), (2013, "X", "A", "F", 1, 1.0))
    for f in (an.marquer, an.prix_volume_mix, an.parts, an.ecarts_prix):
        with pytest.raises(ValueError):
            f(d)
    assert an.limiter(d).annee.max() == 2012


reel = pytest.mark.skipif(not dn.BRUT.exists(), reason="données réelles absentes")


@pytest.fixture(scope="module")
def achats():
    d = dn.rattacher(dn.charger())
    assert d.annee.max() == 2012
    return d


@reel
@pytest.mark.toutes_annees
def test_reperes():
    assert dn.mesurer_reperes(dn.charger(annee_max=None)) == dn.REPERES


@reel
def test_cascade_emboitee_et_pvm_qui_boucle(achats):
    d = an.limiter(achats)
    m = an.marquer(d)
    c = an.cascade(d, m)
    c = c[c.etape.str[0].str.isdigit()]
    for _, g in c.groupby(["annee", "famille"]):
        assert g.sort_values("etape")["valeur_M$"].is_monotonic_decreasing
    assert not m.arbitrable[m.description.str.contains("Determine")].any()
    p = an.prix_volume_mix(m)
    assert p.residu.abs().max() < 0.01
    ecart = m.valeur[m.annee == 2012].sum() - m.valeur[m.annee == 2006].sum()
    assert p.ecart.sum() == pytest.approx(ecart)


@reel
def test_abbott_abbvie_et_distributeurs_separes(achats):
    g = achats[achats.direct].groupby("groupe")
    assert set(achats.groupe.dropna()) >= {"Abbott (diagnostic)", "AbbVie (médicaments)"}
    assert (g.type_fournisseur.nunique() == 1).all()  # jamais un distributeur dans le groupe d'un fabricant
