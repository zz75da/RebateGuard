"""Slides, README and quality page: same figures as the result files."""

import pytest
from pptx import Presentation
from pptx.oxml.ns import qn

from rebateguard import donnees as dn
from rebateguard import slides as sl

README = (dn.RACINE / "README.md").read_text(encoding="utf-8")
reel = pytest.mark.skipif(not (dn.RACINE / "outputs/phase2b/exploratoire/equite.csv").exists(),
                          reason="real results not available")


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
    assert "  |  ".join(sl.auteur()) in _textes(slides[0])
    for i, s in enumerate(slides):
        source = [t for t in _textes(s) if t.startswith("Source:")]
        assert len(source) == 1 and ("CALCULATED" if i == 1 else "SIMULATED") in source[0]
        assert 110 <= len(s.notes_slide.notes_text_frame.text.split()) <= 155


@reel
def test_slides_a_jour(c):
    slides = _slides()
    assert [s.shapes.title.text_frame.text for s in slides] == list(sl.titres(c))
    assert [s.notes_slide.notes_text_frame.text for s in slides] == sl.notes(c)
    valeurs = {i: next(f.chart.plots[0].series[0].values for f in slides[i].shapes if f.has_chart) for i in (1, 2, 3)}
    assert valeurs[1] == pytest.approx(list(c["achats"].values()))
    assert sorted(valeurs[2]) == pytest.approx(sorted([c["officiel"], c["gain_a"], c["gain_b"]]))
    # The 1% limit is a line, placed on the chart's own scale
    formes = {f.name: f for f in slides[2].shapes}
    cadre, trait = formes["Saving"], formes["Limit line"]
    aire = cadre.chart._chartSpace.chart.plotArea.find(qn("c:layout")).find(qn("c:manualLayout"))
    x, w = (float(aire.find(qn("c:" + n)).get("val")) for n in "xw")
    assert trait.left == trait.left + trait.width == pytest.approx(
        cadre.left + cadre.width * (x + w / cadre.chart.value_axis.maximum_scale), abs=2)
    assert formes["Scope"].text_frame.text.startswith(f"Why not the ${c['achats_4ans_M']:.0f}M bought? ${c['hors_etude_M']:.0f}M")
    assert c["achats_4ans_M"] - c["hors_etude_M"] - c["remises_A_M"] == pytest.approx(c["cout_A_M"], abs=1)
    assert f"{c['paludisme']} lines are malaria products" in slides[1].notes_slide.notes_text_frame.text
    assert sorted(valeurs[3]) == pytest.approx(sorted([c["B"], *c["negatifs"].values()]))


@reel
def test_readme(c):
    attendus = [f"**{c['officiel']:.2f}%**", f"US${c['officiel_M']:.2f} million out of {c['cout_A_M']:.1f} million",
                f"saves {c['B']:.2f}%", f"from {c['bas']:.1f}% to {c['haut']:.1f}%"]
    assert [a for a in attendus if a not in README] == []
    assert c["x13"] < 1 < c["x14"] and len(c["negatifs"]) == 4


@reel
def test_page_qualite(c):
    q, e = (dn.RACINE / "docs" / "quality.md").read_text(encoding="utf-8"), "phase2b/exploratoire/"
    prix = sl._lire("phase2b/controle_7.csv").set_index("groupe")
    biais = prix["biais_pondere_%"]
    prevu = -100 * sl._lire("phase2b/erreurs_prevision.csv").query("methode == 'dernière année'").biais
    tirages = sl._lire(e + "controle_9b.csv").set_index("comparaison").loc["C_contre_A_%"]
    d = dn.rattacher(dn.charger())
    vides = dn.controler(d)[0].set_index("controle").lignes
    attendus = [f"Hide {prix.couples['tous']:.0f} known prices", f"{biais['tous']:.2f}% too high",
                (f"{-biais['choisis']:.1f}% too low for the cheapest, {biais['non choisis']:.1f}% too high for the rest: "
                 f"{biais['non choisis'] - biais['choisis']:.1f} points"), f"by {prevu.min():.0f} to {prevu.max():.0f}%",
                f"optimiser's {c['B']:.2f}% saving", f"between {tirages['0.05']:.2f}% and {tirages['0.95']:.2f}%",
                f"{vides['Date de commande en texte (Direct Drop)']} of {d.direct.sum():,} have no usable",
                f"{vides['Fret en texte']:,} of {len(d):,} lines", f"{len(d):,} lines and ${d.valeur.sum() / 1e6:.1f}M"]
    assert [a for a in attendus if a not in q] == []
    assert prevu.min() > 0 and len(q.split()) < 1100
