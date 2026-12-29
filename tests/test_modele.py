import itertools

import numpy as np
import pytest

from rebateguard import modele as mo

TAUX = np.array([0, 0.02, 0.03, 0.05])


def cas(graine=0, nu=3, nf=3, ns=20):
    r = np.random.default_rng(graine)
    volumes = r.uniform(5, 20, nu) * np.clip(1 + r.normal(0, 0.3, (ns, nu)), 0.2, None)
    prix, base = r.uniform(0.9, 1.1, (nu, nf)), np.tile(r.uniform(0, 5, nf), (ns, 1))
    seuils = r.uniform(5, 12, nf)[:, None] * np.array([1.0, 1.2, 1.5])
    return volumes, base, prix, np.ones((nu, nf), bool), seuils


def test_palier_avant_au_seuil_et_apres():
    s = np.array([[100.0, 120.0, 150.0]])
    valeurs = [99.99, 100.0, 100.01, 119.99, 120.0, 149.99, 150.0, 1000.0]
    assert [int(mo.palier([v], s)[0]) for v in valeurs] == [0, 1, 1, 1, 2, 2, 3, 3]
    # The discount applies to the whole total, not just to the bracket
    assert mo.remise(np.array([120.0]), s, TAUX)[0] == pytest.approx(3.6)
    assert mo.remise(np.array([99.99]), s, TAUX)[0] == 0


@pytest.mark.parametrize("graine", range(4))
def test_optimum_verifie_par_enumeration(graine):
    volumes, base, prix, admis, seuils = cas(graine, nu=2, nf=2, ns=3)
    x, obj, _ = mo.optimiser(volumes, base, prix, admis, seuils, TAUX, np.full(2, np.inf), ecart=1e-5)
    pas = np.linspace(0.3, 0.7, 401)
    grille = np.array(list(itertools.product(pas, pas)))
    parts = np.stack([grille, 1 - grille], -1)  # (trials, products, manufacturers)
    cumul = base[None] + np.einsum("su,uf,euf->esf", volumes, prix, parts)
    meilleur = (cumul - mo.remise(cumul, seuils, TAUX)).sum(-1).mean(-1).min()
    assert obj <= meilleur * (1 + 2e-5)
    assert obj == pytest.approx(meilleur, rel=2e-3)
    assert mo.cout_net(x, volumes, base, prix, seuils, TAUX).mean() == pytest.approx(obj, rel=1e-4)


@pytest.mark.parametrize("cvar", [False, True])
def test_contraintes_respectees(cvar):
    volumes, base, prix, admis, seuils = cas(5, nu=4, nf=4)
    admis[0, 0] = False
    capacite = np.full(4, volumes.mean(0).sum() * 0.35 + 5)
    x, _, ecart = mo.optimiser(volumes, base, prix, admis, seuils, TAUX, capacite, cvar=cvar)
    assert x.sum(1) == pytest.approx(np.ones(4))
    assert x.max() <= mo.PART_MAX + 1e-6 and x.min() >= 0 and x[0, 0] == 0
    assert (mo.cumuls(x, volumes.mean(0), base.mean(0), prix) <= capacite + 1e-4).all()
    assert ecart <= 1e-3


@pytest.mark.parametrize("graine", range(3))
def test_c_au_moins_aussi_bonne_que_b_sur_ses_scenarios(graine):
    volumes, base, prix, admis, seuils = cas(graine, nu=4, nf=4, ns=12)
    libre = np.full(4, np.inf)
    b, *_ = mo.optimiser(volumes.mean(0), base.mean(0), prix, admis, seuils, TAUX, libre)
    c, *_ = mo.optimiser(volumes, base, prix, admis, seuils, TAUX, libre)
    cb, cc = (mo.cout_net(x, volumes, base, prix, seuils, TAUX).mean() for x in (b, c))
    assert cc <= cb * (1 + 1e-3)


def test_regle_simple_et_capacite():
    prix, admis = np.array([[1.0, 2.0, 3.0]]), np.ones((1, 3), bool)
    base, libre = np.zeros(3), np.full(3, np.inf)
    assert mo.regle_simple(np.array([10.0]), base, prix, admis, libre) == pytest.approx(np.array([[0.7, 0.3, 0]]))
    x = mo.regle_simple(np.array([10.0]), base, prix, admis, np.array([5.0, 6.0, 100.0]))
    assert x == pytest.approx(np.array([[0.5, 0.3, 0.2]]))
    assert mo.regle_simple(np.array([10.0]), base, prix, admis, np.full(3, 1.0)) is None
    assert mo.relever(np.array([10.0]), base, prix, admis, np.full(3, 5.0)) > 0


def test_excedent_deplace_ou_bloque():
    x, prix, admis = np.array([[0.7, 0.3]]), np.array([[1.0, 2.0]]), np.ones((1, 2), bool)
    q, bloque = mo.executer(x, np.array([10.0]), np.zeros(2), prix, admis, np.array([5.0, 100.0]))
    assert q == pytest.approx(np.array([[5.0, 5.0]])) and bloque == 0
    q, bloque = mo.executer(x, np.array([10.0]), np.zeros(2), prix, admis, np.array([5.0, 6.0]))
    assert q.sum() == pytest.approx(10) and bloque == pytest.approx(2.0)
