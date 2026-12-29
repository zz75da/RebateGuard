"""Builds slides/rebateguard.pptx. Every real figure is read from outputs/: python -m rebateguard.slides"""

import io
from datetime import datetime

import pandas as pd
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION
from pptx.enum.dml import MSO_THEME_COLOR as T
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

from rebateguard import donnees as dn
from rebateguard import simulateur as sim

SORTIE = dn.RACINE / "slides" / "rebateguard.pptx"
IMAGE = dn.RACINE / "docs" / "images" / "simulator_decision.png"
THEME = {"dk1": "1F2A2E", "lt1": "FFFFFF", "dk2": "0B4F4A", "lt2": "EAF2F1", "accent1": "0B6E66", "accent2": "D55E00",
         "accent3": "8A9699", "accent4": "0072B2", "accent5": "CC79A7", "accent6": "56B4E9", "hlink": "0B6E66", "folHlink": "0B6E66"}


def auteur():
    """Name and links, read from LICENSE so the name isn't written in the code."""
    nom = next(li for li in (dn.RACINE / "LICENSE").read_text(encoding="utf-8").splitlines() if li.startswith("Copyright")).split("2026 ")[1]
    prenom, famille = nom.split()
    return nom, f"linkedin.com/in/{prenom[0]}{famille}".lower(), "github.com/zz75da"


def _lire(nom):
    return pd.read_csv(dn.RACINE / "outputs" / nom, sep=";", decimal=",", encoding="utf-8-sig")


def chiffres():
    """Every value quoted in the slides and the README."""
    e = "phase2b/exploratoire/"
    p = _lire("phase2b/plafonds.csv").query("plafond == 1 and grille == 'centrale'").set_index("annee")
    q = _lire(e + "equite.csv").query("grille == 'centrale' and annee == 'cumul'").iloc[0]
    b, r = _lire(e + "controle_9a_B.csv"), _lire(e + "rentabilite.csv").query("annee == 'cumul'").set_index("facteur")
    m = _lire(e + "methode_bornes.csv").query("erreurs == 'P5-P95' and version == 'officiel'").iloc[0]
    i = _lire(e + "part_prix_information.csv").set_index("connu")
    v = _lire(e + "evolution_prix.csv").set_index("annee").loc["2009-2012"]
    x = _lire(e + "effet_prix_etapes.csv").query("version == 'b' and annee == 'cumul'").iloc[0]
    z = _lire(e + "denominateurs.csv").query("annee == 'cumul'").iloc[0]
    s = sim.calculer(sim.EXEMPLE)
    d = dn.charger()
    return {"officiel": p.loc["cumul", "gain_%"], "officiel_M": p.loc["cumul", "gain_M$"], "cout_A_M": p.loc["cumul", "net_A"] / 1e6,
            "par_annee": {a: p.loc[str(a), "gain_%"] for a in range(2009, 2013)}, "gain_a": q["gain_a_%"], "gain_b": q["gain_b_%"],
            "B": b.loc[b.nature == "aucun", "gain_%"].iloc[0], "negatifs": b[b["gain_%"] < 0].set_index("retire")["gain_%"].to_dict(),
            "x13": r.loc[1.3, "gain_%"], "x14": r.loc[1.4, "gain_%"], "bas": m["gain_min_%"], "haut": m["gain_max_%"],
            "estimes": i.loc["volumes", "part"], "prix_median": v["mediane_%"], "prix_baisse": v["part_en_baisse_%"],
            "avantage_M": x.avantage_prix_decision / 1e6, "effet_prix_M": x.effet_prix / 1e6, "gain_b_M": x.gain_obtenu / 1e6,
            "achats": (d.groupby("annee").valeur.sum() / 1e6).to_dict(), "total_M": d.valeur.sum() / 1e6, "lignes": len(d),
            "pays": d.pays.nunique(), "paludisme": int(d.groupe_produit.isin(["ACT", "ANTM", "MRDT"]).sum()),
            # Purchases 2009-2012; the part from manufacturers with no product open to choice; the simple rule's discounts
            "achats_4ans_M": z.total_perimetre / 1e6, "remises_A_M": z.remises_A / 1e6,
            "hors_etude_M": (z.total_perimetre - z.arbitrable_reel - z.hors_arbitrage_sous_contrat) / 1e6, "exemple_gain": s["gain_moyen"], "exemple_remise": 100 * s["remise_min"]}


def _modele():
    """Theme, font and a single layout: title on the left, in the same place everywhere."""
    p = Presentation()
    p.slide_width, p.slide_height = Inches(13.333), Inches(7.5)
    partie = next(r.target_part for r in p.slide_master.part.rels.values() if r.reltype.endswith("/theme"))
    x = etree.fromstring(partie.blob)
    a = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    x.set("name", "RebateGuard")
    for nom, valeur in THEME.items():
        n = x.find(f".//{a}clrScheme/{a}{nom}")
        for enfant in list(n):
            n.remove(enfant)
        etree.SubElement(n, a + "srgbClr").set("val", valeur)
    partie._blob = etree.tostring(x, xml_declaration=True, encoding="UTF-8", standalone=True)
    m = next(c for c in p.slide_layouts if c.name == "Title Only")
    for c in list(p.slide_layouts):
        if c is not m:
            p.slide_layouts.remove(c)
    for forme in list(m.placeholders) + list(p.slide_master.placeholders):
        if forme.placeholder_format.type == 1 or "Title" in forme.name:
            forme.left, forme.top, forme.width, forme.height = Inches(0.6), Inches(0.4), Inches(12.13), Inches(1.25)
            forme.text_frame.vertical_anchor = MSO_ANCHOR.TOP
            forme.text_frame.margin_left = 0
        else:
            forme._element.getparent().remove(forme._element)
    style = p.slide_master._element.find(qn("p:txStyles")).find(qn("p:titleStyle")).find(qn("a:lvl1pPr"))
    style.set("algn", "l")
    c = style.find(qn("a:defRPr"))
    c.set("sz", "3200")
    c.set("b", "1")
    c.find(qn("a:solidFill")).find(qn("a:schemeClr")).set("val", "tx2")
    return p, m


def _texte(slide, zone, lignes, taille=16, couleur=T.TEXT_1, gras=False, nom="Text", ancre=MSO_ANCHOR.TOP):
    f = slide.shapes.add_textbox(*(Inches(v) for v in zone))
    f.name, t = nom, f.text_frame
    t.word_wrap, t.vertical_anchor = True, ancre
    t.margin_left = t.margin_right = t.margin_top = t.margin_bottom = 0
    for i, ligne in enumerate([lignes] if isinstance(lignes, str) else lignes):
        z = t.paragraphs[0] if i == 0 else t.add_paragraph()
        z.space_after = Pt(4)
        fort = ligne.startswith("**")
        u = z.add_run()
        u.text = ligne.strip("*")
        u.font.size, u.font.bold = Pt(taille), gras or fort
        u.font.color.theme_color = couleur
    return f


def _provenance(slide, texte):
    _texte(slide, (0.6, 6.85, 12.1, 0.35), texte, 12, T.TEXT_1, nom="Provenance")


def _signature(slide, zone):
    """Author line, with working links."""
    f = _texte(slide, zone, "", 16, nom="Author")
    z = f.text_frame.paragraphs[0]
    for i, morceau in enumerate(auteur()):
        if i:
            z.add_run().text = "  |  "
        u = z.add_run()
        u.text = morceau
        if i:
            u.hyperlink.address = "https://" + ("www." if "linkedin" in morceau else "") + morceau
    for u in z.runs:
        u.font.size, u.font.color.theme_color = Pt(16), T.TEXT_1
    z.runs[0].font.bold = z.runs[1].font.bold = True


def _limite(slide, graphe, zone, valeur, maximum, texte):
    """Vertical line at `valeur`. The plot area gets a fixed place, so the line lands exactly on the scale."""
    gauche, largeur = 0.27, 0.70
    graphe.value_axis.minimum_scale, graphe.value_axis.maximum_scale = 0, maximum
    aire = graphe._chartSpace.chart.plotArea
    for n in aire.findall(qn("c:layout")):
        aire.remove(n)
    m = etree.SubElement(etree.Element(qn("c:layout")), qn("c:manualLayout"))
    for nom, v in (("layoutTarget", "inner"), ("xMode", "edge"), ("yMode", "edge"), ("x", gauche), ("y", 0.02), ("w", largeur), ("h", 0.96)):
        etree.SubElement(m, qn("c:" + nom)).set("val", str(v))
    aire.insert(0, m.getparent())
    x = zone[0] + zone[2] * (gauche + largeur * valeur / maximum)
    trait = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(zone[1] - 0.02), Inches(x), Inches(zone[1] + zone[3]))
    trait.name = "Limit line"
    trait.line.color.theme_color, trait.line.width = T.ACCENT_2, Pt(3)
    t = _texte(slide, (x - 2.0, zone[1] - 0.4, 4.0, 0.35), texte, 16, T.ACCENT_2, True, "Limit label")
    t.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER


def _carte(slide, zone, titre, corps, numero=None):
    x, y, w, h = zone
    f = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, *(Inches(v) for v in zone))
    f.name, f.adjustments[0] = "Card", 0.05
    f.fill.solid()
    f.fill.fore_color.theme_color = T.BACKGROUND_2
    f.line.fill.background()
    f.shadow.inherit = False
    if numero:
        r = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.3), Inches(y + 0.3), Inches(0.6), Inches(0.6))
        r.name = "Number"
        r.fill.solid()
        r.fill.fore_color.theme_color = T.ACCENT_1
        r.line.fill.background()
        r.shadow.inherit = False
        r.text_frame.margin_left = r.text_frame.margin_right = 0
        r.text_frame.text = str(numero)
        q = r.text_frame.paragraphs[0]
        q.alignment = 2
        q.runs[0].font.size, q.runs[0].font.bold = Pt(20), True
        q.runs[0].font.color.theme_color = T.BACKGROUND_1
        y += 0.85
        h -= 0.85
    _texte(slide, (x + 0.3, y + 0.25, w - 0.6, 0.8), titre, 20, T.TEXT_2, True, "Card title")
    ecart = 1.15 if numero else 0.75
    _texte(slide, (x + 0.3, y + ecart, w - 0.6, h - ecart - 0.15), corps, 16, nom="Card text")


def _graphique(slide, zone, genre, categories, valeurs, couleurs, form, nom, alt):
    d = CategoryChartData()
    d.categories = categories
    d.add_series(nom, valeurs)
    cadre = slide.shapes.add_chart(genre, *(Inches(v) for v in zone), d)
    cadre.name = nom
    cadre._element.nvGraphicFramePr.cNvPr.set("descr", alt)
    c = cadre.chart
    c.has_legend, c.has_title = False, False
    c.font.size = Pt(14)
    c.font.color.theme_color = T.TEXT_1
    c.value_axis.visible = False
    c.value_axis.has_major_gridlines = False
    c.category_axis.has_major_gridlines = False
    c.category_axis.format.line.fill.background()
    c.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    p = c.plots[0]
    p.gap_width, p.has_data_labels = 45, True
    p.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    p.data_labels.font.size, p.data_labels.font.bold = Pt(16), True
    s = p.series[0]
    s.invert_if_negative = False
    for i, k in enumerate(couleurs):
        s.points[i].format.fill.solid()
        s.points[i].format.fill.fore_color.theme_color = k
        point = s._element.findall(qn("c:dPt"))[i]  # without this tag, PowerPoint draws negative bars empty
        point.find(qn("c:idx")).addnext(etree.SubElement(point, qn("c:invertIfNegative"), val="0"))
        # Fixed text: the decimal point stays a point on a PC set to French
        e = s.points[i].data_label
        e.has_text_frame = True
        e.text_frame.text = form.format(valeurs[i])
        e.position = XL_LABEL_POSITION.OUTSIDE_END
        e.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
        e.text_frame.paragraphs[0].runs[0].font.bold = True
    return c


def titres(c):
    return ["Stick with the simple rule, but watch contracts near a discount threshold",
            "The deliveries and prices are real; I had to assume the contracts",
            f"The optimiser would have saved just {c['officiel']:.2f}%, short of the 1% I'd set in advance",
            "Handle with care: the discounts are assumed, and the gain can turn negative",
            "Next: run your own contracts through the simulator before buying a tool"]


def notes(c):
    a = c["par_annee"]
    return [
        ("Say you split your yearly volumes between several manufacturers, and some of them give you a discount once you've bought enough. Do "
         "you need a tool to get the split right, or will a simple rule do? My answer: keep the simple rule. For each product, plan most of "
         "the volume with the manufacturer that's cheapest after discount, and the rest with the next one. I capped each manufacturer at "
         "seventy percent. That limit is my assumption. Then do two things by hand. Look at the few contracts that will end the year close to "
         "a threshold, because a small price drop can cost you a whole discount tier. And ask for prices again just before you commit. Don't "
         "lock prices in: here, they mostly went down. I'm not saying optimisation is useless. This is what I found on these purchases, with "
         "the discounts I assumed."),
        (f"The purchases are real. {c['lignes']:,} delivery lines, {c['pays']} countries, 2006 to 2012, about "
         f"{c['total_M']:.0f} million dollars. Almost all of it is HIV medicines and tests; {c['paludisme']} lines are malaria products. It's public data from USAID. What's missing is the contracts: there isn't a single one in the "
         "file. So I had to assume the discounts, the thresholds and the supply limits, and I used the same ones for every method. The green "
         "bars are the years I made decisions for. I'd set 2013 and 2014 aside for one final test, and it never ran, because my stopping rule "
         "kicked in first, though a few of their figures and lines were seen early on."),
        ("Before running anything, I wrote down a rule: under one percent, I stop. That's the line on the chart, and it's my own judgement "
         f"call. Over four years, the optimiser saves {c['officiel']:.2f} percent. That's {c['officiel_M']:.2f} million "
         f"dollars out of {c['cout_A_M']:.0f} million, and it had a head start, because it knew the volumes in advance. Purchases were {c['achats_4ans_M']:.0f} "
         f"million, but {c['hors_etude_M']:.0f} came from manufacturers with nothing to choose between. The grey bars are fairer comparisons I ran afterwards: {c['gain_a']:.2f} and {c['gain_b']:.2f} percent. Still under one. It's uneven too: "
         f"{a[2009]:.1f} percent in 2009, only {a[2011]:.1f} in 2011. Why so little? Prices move between the decision and the purchase. With "
         f"the same rules on both sides, {c['avantage_M']:.1f} million on paper turned into {c['gain_b_M']:.1f} million."),
        ("Three things to keep in mind. One, I assumed the discounts. Make them 1.3 to 1.4 times bigger and the official result reaches one "
         "percent. Two, the gain is shaky. This chart shows the more realistic optimiser, the one that doesn't know the volumes in advance. "
         f"It saves {c['B']:.2f} percent. But take out one product, efavirenz or nevirapine, or one manufacturer, Hetero or Strides, and it "
         "loses money. Three, some prices are estimates, because the manufacturer sold nothing that year. That's about "
         f"{c['estimes']:.0f} percent of the purchases the official calculation allocates. With large errors, the official result could be "
         f"anywhere from minus {abs(c['bas']):.1f} to {c['haut']:.1f} percent. So please don't read this as a general law. It's four years and "
         "one type of purchase."),
        ("So what can you do with this on Monday? Open the Excel simulator and type in your prices, volumes, discount tiers and probabilities. "
         "It tells you if a tier is worth chasing: yes, no, or go and get a quote. The example on screen is made up. It shows an average gain "
         f"of {c['exemple_gain']:,.0f} dollars, and {c['exemple_remise']:.2f} percent as the minimum discount to negotiate. Start with the "
         "contracts closest to a threshold. Add up the gains and compare them with what a tool would really cost you. If the gains are "
         "clearly bigger, run a study on your real contracts, and write your stopping rule before you look at any result. If they're not, "
         "you've just saved the price of the tool. So, which of your contracts is closest to a threshold this year?")]


def construire(sortie=SORTIE):
    c, (p, modele) = chiffres(), _modele()
    p.core_properties.title, p.core_properties.author = "RebateGuard", "RebateGuard project"
    p.core_properties.last_modified_by = "RebateGuard project"  # otherwise PowerPoint shows the library's own defaults
    p.core_properties.created = p.core_properties.modified = datetime(2026, 12, 29)
    s = []
    for titre, note in zip(titres(c), notes(c), strict=True):
        d = p.slides.add_slide(modele)
        d.shapes.title.text = titre
        d.notes_slide.notes_text_frame.text = note
        s.append(d)

    for i, (t, corps) in enumerate((("Keep the simple rule", "Plan most of the volume with the manufacturer that's cheapest after discount, and the rest with the next one."),
                                    ("Watch the close calls", "Near a threshold, a small price drop can cost you a whole discount tier."),
                                    ("Ask for prices again", "Do it just before you commit volumes, and add a price review clause."))):
        _carte(s[0], (0.6 + 4.14 * i, 2.1, 3.84, 3.5), t, corps, numero=i + 1)
    _texte(s[0], (0.6, 5.95, 12.1, 0.5), f"Why? An optimiser would have saved just {c['officiel']:.2f}% on these purchases, with the discounts I assumed.", 18, T.TEXT_1, True, "Reason")
    _signature(s[0], (0.6, 6.38, 12.1, 0.35))
    _provenance(s[0], "Source: RebateGuard study, 2009-2012  |  Real purchases, assumed discounts: SIMULATED")

    ans = list(c["achats"])
    _texte(s[1], (0.6, 1.95, 7.6, 0.4), "Purchases by delivery year, US$ million", 16, T.TEXT_1, True, "Chart title")
    _graphique(s[1], (0.6, 2.35, 7.6, 4.25), XL_CHART_TYPE.COLUMN_CLUSTERED, [str(a) for a in ans], [c["achats"][a] for a in ans],
               [T.ACCENT_3] * 3 + [T.ACCENT_1] * 4, "{:.0f}", "Purchases", "Purchases by year, 2006 to 2012, in US$ million")
    _carte(s[1], (8.6, 1.95, 4.13, 2.2), "Real", f"{c['lignes']:,} delivery lines, {c['pays']} countries. HIV medicines and tests: quantities, prices, manufacturers.")
    _carte(s[1], (8.6, 4.4, 4.13, 2.2), "Assumed", "Discounts of 2, 3 and 5%, the thresholds, and how much each supplier can deliver.")
    _provenance(s[1], "Source: USAID SCMS Delivery History  |  Chart: CALCULATED from real deliveries  |  Green: years studied  |  2013-2014 set aside")

    _texte(s[2], (0.6, 1.95, 12.1, 0.4), "Saving compared with the simple rule, 2009-2012, % of its cost", 16, T.TEXT_1, True, "Chart title")
    zone = (0.6, 2.75, 12.1, 2.7)
    g = _graphique(s[2], zone, XL_CHART_TYPE.BAR_CLUSTERED, ["Both may exceed supply limits", "Both respect supply limits", "Official result"],
                   [c["gain_b"], c["gain_a"], c["officiel"]], [T.ACCENT_3, T.ACCENT_3, T.ACCENT_1], "{:.2f}%", "Saving",
                   "Official result and two variants, all to the left of a vertical line at my 1% limit")
    _limite(s[2], g, zone, 1.0, 1.2, "My limit: 1%, set in advance")
    _texte(s[2], (0.6, 5.55, 12.1, 0.35), f"US${c['officiel_M']:.2f} million out of {c['cout_A_M']:.1f} million over four years, and that's with volumes known in advance. "
           "I didn't run the final test.", 16, nom="Reading")
    _texte(s[2], (0.6, 5.95, 12.1, 0.7), f"Why not the ${c['achats_4ans_M']:.0f}M bought? ${c['hors_etude_M']:.0f}M went to makers with nothing open to choice (tests, brand-name drugs); "
           f"assumed discounts take off ${c['remises_A_M']:.0f}M.", 14, nom="Scope")
    _provenance(s[2], "Source: RebateGuard study  |  SIMULATED: real purchases, assumed discounts  |  Grey bars: exploratory, run after the verdict")

    noms = {"Efavirenz": "Without efavirenz", "Nevirapine": "Without nevirapine", "Hetero": "Without Hetero", "Strides": "Without Strides"}
    neg = sorted(((next(v for k, v in noms.items() if n.startswith(k)), g) for n, g in c["negatifs"].items()), key=lambda z: z[1])
    _texte(s[3], (0.6, 1.95, 6.9, 0.7), "Saving when the optimiser doesn't know the volumes in advance, %", 16, T.TEXT_1, True, "Chart title")
    g = _graphique(s[3], (0.6, 2.65, 6.9, 3.95), XL_CHART_TYPE.BAR_CLUSTERED, [n for n, _ in neg] + ["All data"], [g for _, g in neg] + [c["B"]],
               [T.ACCENT_2] * len(neg) + [T.ACCENT_1], "{:.2f}%", "Saving", "Saving with all data, then without one product or manufacturer")
    g.value_axis.minimum_scale, g.value_axis.maximum_scale = -0.9, 0.8
    for i, (t, corps) in enumerate((("The discounts are my assumption", "Make them 1.3 to 1.4 times bigger and the official result reaches 1%."),
                                    ("The gain is shaky", "Take out one of these products or manufacturers and it's gone."),
                                    ("Some prices are estimates", (f"About {c['estimes']:.0f}% of allocated purchases. With large errors, the official "
                                     f"result could be anywhere from {c['bas']:.1f} to {c['haut']:.1f}%.")))):
        _texte(s[3], (8.0, 2.0 + 1.55 * i, 4.73, 0.4), t, 20, T.TEXT_2, True, "Limit")
        _texte(s[3], (8.0, 2.42 + 1.55 * i, 4.73, 1.0), corps, 16, nom="Limit text")
    _provenance(s[3], "Source: RebateGuard study, 2009-2012  |  SIMULATED  |  Exploratory, run after the verdict")

    # Three crops of the same screenshot, all at the same scale: the question, the answer and the first two figures
    im = Image.open(IMAGE).convert("RGB")
    k = im.width / 1438  # crops measured on the image at its first size
    y = 1.75
    for nom, (x0, y0, x1, y1), alt in (
            ("Question", (22, 60, 722, 83), "Question: should you move 15,000 units from Beta to Alpha to reach tier 2?"),
            ("Answer", (170, 98, 1270, 208), "Answer: yes, with the reason in one sentence"),
            ("Figures", (20, 223, 726, 286), f"Average gain ${c['exemple_gain']:,.0f}, minimum discount to negotiate {c['exemple_remise']:.2f}%")):
        f = io.BytesIO()
        im.crop([round(v * k) for v in (x0, y0, x1, y1)]).save(f, "PNG")
        f.seek(0)
        w = 12.13 * (x1 - x0) / 1100
        photo = s[4].shapes.add_picture(f, Inches(0.6), Inches(y), Inches(w))
        photo.name = "Simulator: " + nom.lower()
        photo._element.nvPicPr.cNvPr.set("descr", alt)
        y += w * (y1 - y0) / (x1 - x0) + 0.12
    _texte(s[4], (8.75, y - 0.62, 3.98, 0.5), "From the simulator's Decision sheet. The example is made up.", 14, nom="Caption")
    for i, (t, corps) in enumerate((("Enter your contracts", "Prices, volumes, tiers and probabilities."),
                                    ("Add up the gains", "Start with the ones closest to a threshold."),
                                    ("Compare with a tool's cost", "And write your stopping rule first."))):
        x = 0.6 + 4.14 * i
        r = s[4].shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(5.15), Inches(0.6), Inches(0.6))
        r.name = "Number"
        r.fill.solid()
        r.fill.fore_color.theme_color = T.ACCENT_1
        r.line.fill.background()
        r.shadow.inherit = False
        r.text_frame.text = str(i + 1)
        q = r.text_frame.paragraphs[0]
        q.alignment = 2
        q.runs[0].font.size, q.runs[0].font.bold = Pt(20), True
        q.runs[0].font.color.theme_color = T.BACKGROUND_1
        _texte(s[4], (x + 0.75, 5.2, 3.1, 0.4), t, 20, T.TEXT_2, True, "Step")
        _texte(s[4], (x + 0.75, 5.65, 3.1, 0.65), corps, 16, nom="Step text")
    _provenance(s[4], "Source: demo/discount_simulator.xlsx  |  SIMULATED: every figure in the example is made up")
    sortie.parent.mkdir(exist_ok=True)
    p.save(sortie)
    return sortie


if __name__ == "__main__":
    print(construire())
