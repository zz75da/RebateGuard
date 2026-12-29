"""The 20 made-up lines: the code has to find the answers worked out by hand."""
import re
import shutil
from decimal import ROUND_HALF_UP, Decimal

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


def test_trois_decisions_a_la_main():
    """Section 8 of explanations.md: every line and every gain comes out of the code."""
    texte = (dn.RACINE / "docs" / "explanations.md").read_text(encoding="utf-8").split("\n## 8. ")[1]
    parties = dict(zip(("intro", "gain", "loss", "draw"), texte.split("\n### "), strict=True))
    assert "SIMULATED, on made-up data" in parties["intro"]

    def ecrit(li):
        return (f"{li['B' if cas != 'loss' else 'A']:.0f}", f"{li.purchases:,.2f}", f"{li.rate:.0%}", Decimal(f"{li.cost:.4f}"))
    for cas, t in extrait.decisions().items():
        paye = t[t.prices == "paid"]
        lus = [[c.strip(" *") for c in li.strip("|").split("|")] for li in parties[cas].splitlines() if li.startswith(("| North", "| South"))]
        for lu, f in zip(lus, ("North", "South"), strict=True):
            for morceau, (_, li) in zip((lu[1:5], lu[5:9]), paye[paye.maker == f].iterrows(), strict=True):
                *debut, cout = ecrit(li)
                assert morceau == [*debut, f"{cout.quantize(Decimal('0.01'), ROUND_HALF_UP):,}"], (cas, f)
        cout = t.groupby(["prices", "split"]).cost.sum()
        gain = cout["paid", "simple"] - cout["paid", "tier"]
        assert f"${abs(gain):.2f}" in parties[cas].splitlines()[0] and (gain < 0) == (cas == "loss")
        for s in ("simple", "tier"):
            total = Decimal(f"{cout['paid', s]:.4f}").quantize(Decimal("0.01"), ROUND_HALF_UP)
            assert f"**{total:,}**" in parties[cas]
        if cas == "loss":
            assert f"promised a ${cout['planned', 'simple'] - cout['planned', 'tier']:.2f} saving" in parties[cas]


@pytest.mark.skipif(not dn.BRUT.exists(), reason="real data not available")
def test_aucune_ligne_reelle():
    """No real country, maker, supplier or product."""
    d, x = dn.rattacher(dn.charger()), dn.rattacher(dn.charger(extrait.DOSSIER / "deliveries.csv"), extrait.DOSSIER)
    for c in ("pays", "fabricant", "fournisseur", "description", "site"):
        assert not set(d[c]) & set(x[c]), c
