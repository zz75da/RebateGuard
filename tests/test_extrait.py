"""The 20 made-up lines: the code has to find the answers worked out by hand."""
import re
import shutil

import pandas as pd
import pytest

from rebateguard import donnees as dn
from rebateguard import extrait


def test_reponses_calculees_a_la_main():
    t = extrait.comparer()
    assert t.same.all(), t[~t.same]


def test_un_chiffre_faux_est_vu(tmp_path):
    shutil.copytree(extrait.DOSSIER, tmp_path / "x")
    f = tmp_path / "x" / "deliveries.csv"
    s = f.read_text(encoding="latin-1")
    assert s.count(",10,300,30,") == 1
    f.write_text(s.replace(",10,300,30,", ",11,330,30,"), encoding="latin-1")
    t = extrait.comparer(tmp_path / "x")
    assert set(t.index[~t.same]) == {"2011 purchases", "New products", "Total change", "South 2011 purchases", "South discount"}


def test_tableau_du_readme_identique_au_fichier():
    texte = (extrait.DOSSIER / "README.md").read_text(encoding="utf-8")
    lus = [[c.strip() for c in li.strip("|\n").split("|")][:8] for li in texte.splitlines() if re.match(r"\| \d+ \|", li)]
    d = pd.read_csv(extrait.DOSSIER / "deliveries.csv", dtype=str, encoding="latin-1")
    attendus = [[i, j, c, p[-1], s.removesuffix(" site"), q, x, f"{float(v):,g}"] for i, j, c, p, s, q, x, v in zip(
        d["ID"], d["Delivered to Client Date"], d["Fulfill Via"], d["Molecule/Test Type"], d["Manufacturing Site"],
        d["Line Item Quantity"], d["Pack Price"], d["Line Item Value"], strict=True)]
    assert lus == attendus


@pytest.mark.skipif(not dn.BRUT.exists(), reason="real data not available")
def test_aucune_ligne_reelle():
    """No real country, maker, supplier or product."""
    d, x = dn.rattacher(dn.charger()), dn.rattacher(dn.charger(extrait.DOSSIER / "deliveries.csv"), extrait.DOSSIER)
    for c in ("pays", "fabricant", "fournisseur", "description", "site"):
        assert not set(d[c]) & set(x[c]), c
