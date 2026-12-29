"""Rules that must hold for any discount tiers, tried on hundreds of random contracts (Hypothesis).

Left out on purpose, because they're false when the discount covers the whole volume: "prices up 10%, so cost up 10%"
and "more purchases, so a higher cost". The last test shows why.
"""
import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from rebateguard import modele as mo
from rebateguard import simulateur as sim

DOLLARS = st.integers(1, 10**8)
PAS = st.lists(st.integers(0, 1000), min_size=3, max_size=3)  # steps between two rates, in 1/10,000


@st.composite
def contrats(draw):
    """Purchases, 3 rising thresholds and 4 rising rates. One time in two, the purchases land exactly on a threshold."""
    s = sorted(draw(st.lists(DOLLARS, min_size=3, max_size=3, unique=True)))
    achats = draw(st.one_of(DOLLARS, st.sampled_from(s)))
    return np.array([float(achats)]), np.array([s], float), np.cumsum([0, *draw(PAS)]) / 10_000


def net(achats, seuils, taux):
    return (achats - mo.remise(achats, seuils, taux))[0]


@settings(max_examples=500, deadline=None)
@given(contrats(), st.integers(1, 100_000))
def test_prix_et_seuils_multiplies_cout_multiplie(c, k):
    achats, seuils, taux = c
    k = k / 1000
    assert net(achats * k, seuils * k, taux) == pytest.approx(k * net(achats, seuils, taux), rel=1e-9)


@settings(max_examples=500, deadline=None)
@given(contrats(), PAS)
def test_taux_plus_hauts_cout_jamais_plus_haut(c, hausses):
    achats, seuils, taux = c
    assert net(achats, seuils, taux + np.array([0, *hausses]) / 10_000) <= net(achats, seuils, taux)


@settings(max_examples=500, deadline=None)
@given(contrats())
def test_etude_et_simulateur_donnent_le_meme_palier(c):
    """The study and the simulator each have their own tier function: same tier, same rate."""
    achats, seuils, taux = c
    n = int(mo.palier(achats, seuils)[0])
    assert (n, taux[n]) == sim.palier(achats[0], list(zip(seuils[0], taux[1:], strict=True)))


def test_acheter_plus_peut_couter_moins():
    seuils, taux = np.array([[800_000.0, 1_000_000.0, 2_000_000.0]]), [0, 0.02, 0.03, 0.05]
    assert net(np.array([999_000.0]), seuils, taux) == pytest.approx(979_020)
    assert net(np.array([1_000_000.0]), seuils, taux) == pytest.approx(970_000)
