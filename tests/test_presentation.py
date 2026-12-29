"""Slides, README et fiche d'entretien : mêmes chiffres que les fichiers de résultats."""

import re

import pytest
from pptx import Presentation

from rebateguard import donnees as dn
from rebateguard import slides as sl

README = (dn.RACINE / "README.md").read_text(encoding="utf-8")
FICHE = (dn.RACINE / "docs" / "fiche_entretien.md").read_text(encoding="utf-8")
reel = pytest.mark.skipif(not (dn.RACINE / "outputs/phase2b/exploratoire/equite.csv").exists(),
                          reason="résultats réels absents")


def _slides():
    return list(Presentation(sl.SORTIE).slides)


def _textes(slide):
    return [f.text_frame.text for f in slide.shapes if f.has_text_frame]


@pytest.fixture(scope="module")
def c():
    return sl.chiffres()


def test_cinq_slides_avec_provenance_et_notes_de_60_secondes():
    slides = _slides()
    assert len(slides) == 5
    for i, s in enumerate(slides):
        source = [t for t in _textes(s) if t.startswith("Source:")]
        assert len(source) == 1 and ("CALCULATED" if i == 1 else "SIMULATED") in source[0]
        assert 110 <= len(s.notes_slide.notes_text_frame.text.split()) <= 150


@reel
def test_slides_a_jour(c):
    slides = _slides()
    assert [s.shapes.title.text_frame.text for s in slides] == list(sl.titres(c))
    assert [s.notes_slide.notes_text_frame.text for s in slides] == sl.notes(c)
    valeurs = {i: next(f.chart.plots[0].series[0].values for f in slides[i].shapes if f.has_chart) for i in (1, 2, 3)}
    assert valeurs[1] == pytest.approx(list(c["achats"].values()))
    assert sorted(valeurs[2]) == pytest.approx(sorted([c["officiel"], c["gain_a"], c["gain_b"], 1]))
    assert sorted(valeurs[3]) == pytest.approx(sorted([c["B"], *c["negatifs"].values()]))


@reel
def test_readme(c):
    attendus = [f"**{c['officiel']:.2f}%**", f"US${c['officiel_M']:.2f} million out of {c['cout_A_M']:.1f} million",
                f"saves {c['B']:.2f}%", f"from {c['bas']:.1f}% to {c['haut']:.1f}%", f"{c['officiel']:.2f} %".replace(".", ",")]
    assert [a for a in attendus if a not in README] == []
    assert c["x13"] < 1 < c["x14"] and len(c["negatifs"]) == 4


@reel
def test_fiche(c):
    def fr(x, n=2):
        return f"{x:.{n}f}".replace(".", ",")

    e = "phase2b/exploratoire/"
    contre_b = sl._lire(e + "gains_contre_B.csv").query("annee == 'cumul' and grille == 'centrale' and strategie == 'C'")
    face_a = sl._lire(e + "gains.csv").query("annee == 'cumul' and grille == 'centrale' and strategie == 'C'")
    biais = sl._lire(e + "biais_prix.csv").query("annee == 'cumul' and decision == 'plafond'")
    pays = sl._lire(e + "robustesse_pays.csv").iloc[0]
    attendus = [f"{fr(c['officiel'])} %, soit {fr(c['officiel_M'])} M$", f"{fr(c['officiel'])} %, {fr(c['gain_a'])} % et {fr(c['gain_b'])} %",
                f"{fr(contre_b['gain_%'].iloc[0])} % pour C face à B", f"C gagne {fr(face_a['gain_%'].iloc[0])} %", f"{fr(c['B'])} % pour B",
                f"de {fr(c['avantage_M'], 1)} M$ aux prix de décision tombe à {fr(c['gain_b_M'], 1)} M$",
                f"{fr(c['effet_prix_M'], 1)} M$ et {fr(c['prix_median'], 1)} % par an", f"à {fr(biais['gain_%'].max())} % au plus",
                f"de {fr(c['bas'], 1)} à {fr(c['haut'], 1)} %", f"{c['estimes']:.0f} % des achats arbitrés",
                f"entre {fr(pays['P5_%'])} et {fr(pays['P95_%'])} %", f"{fr(c['x13'])} % à × 1,3 et {fr(c['x14'])} % à × 1,4"]
    assert [a for a in attendus if a not in FICHE] == []


def test_nombre_de_decisions():
    lignes = [li for li in (dn.RACINE / "docs/decisions.md").read_text(encoding="utf-8").splitlines() if re.match(r"\| \d+ \|", li)]
    validees = sum(li.split("|")[-2].strip().startswith("Validée") for li in lignes)
    annulees = sum("**Annulée" in li for li in lignes)
    autres = len(lignes) - validees - annulees
    assert f"{len(lignes)} décisions consignées : {validees} validées par moi, {autres} choix" in FICHE
    assert annulees == 1
