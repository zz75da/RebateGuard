"""Builds demo/discount_simulator.xlsx. Made-up example, real formulas, no macro and no external link.

The file is written once, calculated by Excel, then written again with the values Excel found.
"""

import datetime
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import xlsxwriter

from rebateguard import simulateur as sim
from rebateguard.donnees import RACINE

FICHIER = RACINE / "demo" / "discount_simulator.xlsx"
DEC, PAR, SCE, CON, VER, LIS = "Decision", "Inputs", "Scenarios", "Contracts", "Checks", "Lists"
ORIGINES = ["SIMULATED", "PREDICTED", "EXTERNAL", "CALCULATED", "OBSERVED"]
# Input cells: key in simulateur.EXEMPLE -> cell in the Inputs sheet
SAISIES = {"nom_f": "B6", "nom_c": "C6", "prix_f": "B7", "prix_c": "C7", "nature_f": "B8", "nature_c": "C8",
           "origine_f": "B9", "origine_c": "C9", "volume": "B17", "deplace": "B18", "origine_volume": "C17",
           "origine_deplace": "C18", "origine_paliers": "B28", "vise": "B29"}
PALIERS, VOLUMES, PRIX = range(24, 28), range(33, 36), range(40, 43)
CAS, NIV = range(5, 14), range(22, 33)
NOIR, GRIS, BLEU, SAISIE = "#1F2933", "#66727F", "#1F4E78", "#FFF4CC"


def executer(cas, fichier=FICHIER, pdf=None):
    """Runs each case through Excel and returns every calculated value."""
    with tempfile.TemporaryDirectory() as t:
        entree, sortie = Path(t) / "demande.json", Path(t) / "reponse.json"
        entree.write_text(json.dumps({"fichier": str(fichier), "pdf": str(pdf) if pdf else None, "cas": cas},
                                     ensure_ascii=False), encoding="utf-8")
        r = subprocess.run(["pwsh", "-NoProfile", "-File", str(RACINE / "outils" / "excel.ps1"), str(entree),
                            str(sortie)], check=False, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
        if r.returncode or not sortie.exists():
            raise RuntimeError("Excel couldn't calculate the workbook: " + r.stderr)
        return json.loads(sortie.read_text(encoding="utf-8-sig"))["cas"]


def saisies(e):
    """Turns a case from simulateur.py into cells to fill in."""
    s = {SAISIES[k]: v for k, v in e.items() if k in SAISIES}
    for i, r in enumerate(PALIERS):
        s[f"B{r}"], s[f"C{r}"] = e["paliers"][i] if i < len(e["paliers"]) else (None, None)
    for lignes, cle in ((VOLUMES, "volumes"), (PRIX, "prix")):
        for r, (v, p) in zip(lignes, e[cle]):
            s[f"C{r}"] = p
            if r != lignes[1]:  # the central case is locked at 0% change
                s[f"B{r}"] = v
    return [{"feuille": PAR, "cellule": c, "valeur": v} for c, v in s.items()]


class Feuille:
    """A sheet, its formats and the values Excel has already calculated."""

    def __init__(self, wb, nom, valeurs, largeurs, couleur=BLEU):
        self.wb, self.ws, self.nom, self.v = wb, wb.add_worksheet(nom), nom, valeurs.get(nom, {})
        self.ws.hide_gridlines(2)
        self.ws.set_tab_color(couleur)
        for i, w in enumerate(largeurs):
            self.ws.set_column(i, i, w, wb.f())
        self.ws.set_landscape()
        self.ws.set_paper(9)
        self.ws.fit_to_pages(1, 1)
        self.ws.set_margins(0.4, 0.4, 0.4, 0.4)
        self.ws.protect("", {"format_columns": True, "format_rows": True})

    def met(self, cellule, x, **f):
        fmt = self.wb.f(**f)
        if isinstance(x, str) and x.startswith("="):
            self.ws.write_formula(cellule, x, fmt, self.v.get(cellule, ""))
        elif x is None:
            self.ws.write_blank(cellule, None, fmt)
        else:
            self.ws.write(cellule, x, fmt)

    def saisie(self, cellule, x, regle=None, **f):
        self.met(cellule, x, **{"bg_color": SAISIE, "font_color": "#0000FF", "border": 1, "border_color": "#BF9000",
                                "locked": False, "align": "center", **f})
        if regle:
            self.ws.data_validation(cellule, {"ignore_blank": False, "error_type": "stop",
                                              "error_title": "Not accepted", "input_title": "To fill in",
                                              "input_message": regle.get("error_message", ""), **regle})

    def titre(self, texte, sous_titre):
        self.met("A1", texte, bold=True, font_size=16, font_color=BLEU)
        self.met("A2", sous_titre, font_color=GRIS)

    def entete(self, ligne, textes):
        for i, t in enumerate(textes):
            self.met(f"{chr(65 + i)}{ligne}", t, bold=True, font_color="white", bg_color=BLEU, text_wrap=True,
                     valign="vcenter", align="left" if i == 0 else "center")

    def section(self, ligne, texte):
        self.met(f"A{ligne}", texte, bold=True, font_size=12, font_color=BLEU)


class Classeur(xlsxwriter.Workbook):
    def f(self, **k):
        cle = json.dumps(k, sort_keys=True)
        self.cache = getattr(self, "cache", {})
        if cle not in self.cache:
            self.cache[cle] = self.add_format({"font_name": "Arial", "font_size": 10, "font_color": NOIR,
                                               "valign": "vcenter", **k})
        return self.cache[cle]


USD, UNITE, PC, PC2 = '"$"#,##0', '"$"#,##0.00', "0%", "0.00%"
CADRE = {"border": 1, "border_color": "#D5DBE1"}


def origine(*rangs):
    return f"=INDEX(Origins,MIN({','.join(rangs)},4))"


def _listes(wb, v):
    s = Feuille(wb, LIS, v, [28, 10, 104, 4, 18], GRIS)
    s.titre("Lists and where figures come from", "A result takes the weakest origin among its inputs, "
            "meaning the lowest rank.")
    s.entete(4, ["Origin", "Rank", "Meaning"])
    sens = ["Depends on an assumed discount, contract or probability", "Estimated for a value nobody observed",
            "Comes from another source", "Worked out from observed values only", "Read as is in a document or database"]
    for i, (o, t) in enumerate(zip(ORIGINES, sens)):
        s.met(f"A{5 + i}", o)
        s.met(f"B{5 + i}", i + 1, align="center")
        s.met(f"C{5 + i}", t)
    s.met("E4", "Type of price", bold=True, font_color="white", bg_color=BLEU)
    s.met("E5", "Firm")
    s.met("E6", "Estimated")
    s.section(12, "Range for an estimated price")
    s.met("A13", "Spread tested, up and down")
    s.met("B13", sim.ECART, num_format="0%", align="center")
    s.met("C13", "A made-up assumption, not a measurement. An estimated price of $10 is tested from $8 to $12.")
    s.met("E13", "SIMULATED")


def _parametres(wb, v):
    s, e = Feuille(wb, PAR, v, [36, 20, 18, 16, 17, 95], "#BF9000"), sim.EXEMPLE
    s.titre("Inputs: fill in the yellow cells", "Everything else is locked, with no password. "
            "The values in here are a made-up example.")
    aide = {"font_color": GRIS, "italic": True}
    liste = {"validate": "list", "source": "=Origins", "error_message": "Where does this figure come from? OBSERVED: read in a document. PREDICTED: estimated. SIMULATED: made up or assumed."}
    s.section(4, "1. The two suppliers")
    s.entete(5, ["", "Target supplier", "Competitor"])
    for c, k in (("B", "f"), ("C", "c")):
        s.saisie(f"{c}6", e[f"nom_{k}"], {"validate": "length", "criteria": "between", "minimum": 1, "maximum": 30,
                                          "error_message": "Between 1 and 30 characters."})
        s.saisie(f"{c}7", e[f"prix_{k}"], {"validate": "decimal", "criteria": "between", "minimum": 0.0001,
                                           "maximum": 1e6, "error_message": "A positive price, in dollars."}, num_format=UNITE)
        s.saisie(f"{c}8", e[f"nature_{k}"], {"validate": "list", "source": "=Price_types",
                                             "error_message": "Firm or Estimated."})
        s.saisie(f"{c}9", "SIMULATED", liste)
        s.met(f"{c}10", f'=IF({c}8="Estimated",{c}7*(1-Price_spread),{c}7)', num_format=UNITE, align="center")
        s.met(f"{c}11", f'=IF({c}8="Estimated",{c}7*(1+Price_spread),{c}7)', num_format=UNITE, align="center")
        s.met(f"{c}12", f'=IF({c}8="Estimated",Price_spread,"n/a")', num_format='"± "0%" (SIMULATED)"', align="center")
        s.met(f"{c}13", f'=IFERROR(INDEX(Origins,MIN(MATCH({c}9,Origins,0),IF({c}8="Estimated",2,5))),"to choose")',
              align="center")
    for r, t, h in ((6, "Name", "The supplier whose discount you're after, and the one you'd take volume from."),
                    (7, "Unit price", "Price of one unit, before any year-end discount."),
                    (8, "Firm or estimated price?", "Firm: you know the starting price (quote, contract). Estimated: tested at ± 20%. The changes in part 5 come on top either way."),
                    (9, "Where the price comes from", "OBSERVED if you read it in a document, PREDICTED if you're estimating it, SIMULATED if it's made up."),
                    (10, "Low price tested", "Calculated. If the price is an estimate, the answer is tested over the whole range."),
                    (11, "High price tested", "Calculated."), (12, "Spread tested", "The workbook's assumption, set in the Lists sheet."),
                    (13, "Origin used", "An estimated price is PREDICTED at best.")):
        s.met(f"A{r}", t)
        s.met(f"D{r}", h, **aide)
    s.section(15, "2. This year's volumes")
    s.entete(16, ["", "Units", "Origin"])
    entier = {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1e10,
              "error_message": "A number of units, zero or more."}
    for r, t, k, h in ((17, "Planned volume without the effort", "volume", "What you'd buy from the target supplier anyway."),
                       (18, "Volume moved (the effort)", "deplace", ("Units taken from the competitor to reach the tier. "
                        "You can allow some margin. It stays the same when demand changes."))):
        s.met(f"A{r}", t)
        s.saisie(f"B{r}", e[k], entier, num_format="#,##0")
        s.saisie(f"C{r}", "SIMULATED", liste)
        s.met(f"D{r}", h, **aide)
    s.section(20, "3. The target supplier's discount tiers")
    s.met("A21", "Once you reach the threshold, the discount applies to the whole year's purchases.", font_color=GRIS)
    s.entete(22, ["Tier", "Yearly purchases from", "Discount", "Threshold used", "Discount used"])
    s.met("A23", "0 (no discount)", align="left")
    s.met("B23", 0, num_format=USD, align="center")
    s.met("C23", 0, num_format=PC2, align="center")
    s.met("D23", "=B23", num_format=USD, align="center", font_color=GRIS)
    s.met("E23", "=C23", num_format=PC2, align="center", font_color=GRIS)
    for i, r in enumerate(PALIERS):
        seuil, taux = e["paliers"][i] if i < len(e["paliers"]) else (None, None)
        s.met(f"A{r}", i + 1, align="left")
        s.saisie(f"B{r}", seuil, {"validate": "custom", "value": f"=AND(ISNUMBER(B{r}),ISNUMBER(B{r - 1}),B{r}>B{r - 1})",
                                  "ignore_blank": True, "error_message": "Yearly purchase amount. It has to be higher than the row "
                                  "above, which must be filled in."}, num_format=USD)
        s.saisie(f"C{r}", taux, {"validate": "custom", "value": f"=AND(ISNUMBER(C{r}),ISNUMBER(C{r - 1}),C{r}>=C{r - 1},C{r}<1)",
                                 "ignore_blank": True, "error_message": "Total discount on all purchases, not the extra discount. At least as high as "
                                 "the row above, and under 100%."}, num_format=PC2)
        s.met(f"D{r}", f'=IF(B{r}="",1E+99,B{r})', num_format='[>=1000000000000]"not used";"$"#,##0', align="center", font_color=GRIS)
        s.met(f"E{r}", f'=IF(B{r}="",E{r - 1},C{r})', num_format=PC2, align="center", font_color=GRIS)
    s.met("F24", "From the lowest threshold to the highest. If you don't need a row, clear both the threshold AND the discount, starting from the bottom.", **aide)
    s.met("A28", "Origin of the tiers")
    s.saisie("B28", "SIMULATED", liste)
    s.met("C28", "A signed contract: OBSERVED. An assumption: SIMULATED.", **aide)
    s.met("A29", "Tier you're aiming for", bold=True)
    s.saisie("B29", e["vise"], {"validate": "list", "source": "=Filled_tiers",
                                "error_message": "Pick a tier filled in above."}, bold=True)
    s.met("C29", '=IF(IFERROR(AND(B29>=1,B29<=COUNT(B24:B27)),FALSE),"The tier you want to check.",'
          '"ERROR: this tier is empty. Pick one that is filled in.")', **aide)
    s.ws.conditional_format("C29", {"type": "formula", "criteria": '=LEFT($C$29,5)="ERROR"',
                                    "format": wb.add_format({"font_color": "#C00000", "bold": True})})
    s.ws.conditional_format("E24:E27", {"type": "formula", "criteria": '=$B24=""', "format": wb.add_format({"num_format": '"-"'})})
    hyp = "Your assumptions, not measurements. The answer is only as good as they are."
    for r0, t, lignes, noms, cle in ((31, "4. Volume: three cases, with their probability", VOLUMES,
                                      ["Low volume", "Planned volume", "High volume"], "volumes"),
                                     (38, "5. Price: three cases, with their probability", PRIX,
                                      ["Price drops", "Price stays", "Price rises"], "prix")):
        s.section(r0, t)
        s.entete(r0 + 1, ["Case", "Change from plan", "Probability", "Origin"])
        for i, r in enumerate(lignes):
            x, p = e[cle][i]
            s.met(f"A{r}", noms[i])
            if i == 1:
                s.met(f"B{r}", 0, num_format=PC, align="center")
            else:
                mini, maxi = ((-0.99, 0), None, (0, 5))[i]
                s.saisie(f"B{r}", x, {"validate": "decimal", "criteria": "between", "minimum": mini, "maximum": maxi,
                                      "error_message": "A drop, with a minus sign: between -99% and 0%." if i == 0 else "A rise: between 0% and 500%."},
                         num_format="+0.0%;-0.0%;0%")
            s.saisie(f"C{r}", p, {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1,
                                  "error_message": "Your assumption, between 0% and 100%. Case not needed: 0%. The three must add up to 100%."}, num_format="0.0%")
            s.met(f"D{r}", "SIMULATED", align="center")
        fin = lignes[-1] + 1
        s.met(f"A{fin}", "Total", bold=True)
        s.met(f"C{fin}", f"=SUM(C{lignes[0]}:C{lignes[-1]})", num_format="0.0%", align="center", bold=True)
        s.met(f"D{fin}", f'=IF(ABS(C{fin}-1)<0.000001,"OK","ERROR: the total must be 100%")', bold=True)
        s.ws.conditional_format(f"D{fin}", {"type": "cell", "criteria": "!=", "value": '"OK"',
                                            "format": wb.add_format({"font_color": "#C00000"})})
        s.met(f"E{lignes[0]}", hyp, **aide)
    s.met("E41", "Both suppliers' prices move together, by the same percentage. That's an assumption.", **aide)
    s.ws.freeze_panes(2, 0)
    s.ws.fit_to_pages(1, 1)
    s.ws.set_portrait()


def _scenarios(wb, v):
    s = Feuille(wb, SCE, v, [34] + [14] * 19 + [26])
    s.titre("Scenarios: the 9 cases", "\"Without\": you keep the planned split. \"With\": you move the "
            "volume to the target supplier. Net cost = purchases from both suppliers, minus the discount.")
    s.entete(4, ["Case", "Volume", "Price", "Volume change", "Price change", "Probability", "Purchases without", "Tier without",
                 "Discount without", "Net cost without", "Purchases with", "Tier with", "Discount with",
                 "Net cost with", "Gain from the effort", "Target tier reached without", "Target tier reached with", "Origin",
                 "Due to the change of tier", "Due to the price gap", "Where the gain comes from"])
    s.ws.set_row(3, 42)
    c = {**CADRE, "align": "center"}
    for i, r in enumerate(CAS):
        rv, rp = VOLUMES[i // 3], PRIX[i % 3]
        g = {**c, "bold": True} if i == 4 else c
        for col, x, f in (("A", f"Case {i + 1} (central)" if i == 4 else f"Case {i + 1}", {"align": "left"}), ("B", f"='{PAR}'!A{rv}", {}),
                          ("C", f"='{PAR}'!A{rp}", {}), ("D", f"='{PAR}'!B{rv}", {"num_format": "+0.0%;-0.0%;0%"}),
                          ("E", f"='{PAR}'!B{rp}", {"num_format": "+0.0%;-0.0%;0%"}),
                          ("F", f"='{PAR}'!C{rv}*'{PAR}'!C{rp}", {"num_format": "0.0%"}),
                          ("G", f"=ROUND(Planned_volume*(1+D{r})*Target_price*(1+E{r}),2)", {"num_format": USD}),
                          ("H", f"=MATCH(G{r},Thresholds,1)-1", {}), ("I", f"=INDEX(Discounts,H{r}+1)", {"num_format": PC2}),
                          ("J", f"=G{r}*(1-I{r})+ROUND(Moved_volume*Competitor_price*(1+E{r}),2)", {"num_format": USD}),
                          ("K", f"=ROUND((Planned_volume*(1+D{r})+Moved_volume)*Target_price*(1+E{r}),2)", {"num_format": USD}),
                          ("L", f"=MATCH(K{r},Thresholds,1)-1", {}), ("M", f"=INDEX(Discounts,L{r}+1)", {"num_format": PC2}),
                          ("N", f"=K{r}*(1-M{r})", {"num_format": USD}), ("O", f"=J{r}-N{r}", {"num_format": USD}),
                          ("P", f'=IF(H{r}>=Target_tier,1,0)', {"num_format": '"yes";;"no"'}),
                          ("Q", f'=IF(L{r}>=Target_tier,1,0)', {"num_format": '"yes";;"no"'}),
                          ("R", origine("Rank_target_price", "Rank_competitor_price", "Rank_volume", "Rank_moved",
                                        "Rank_tiers", f"MATCH('{PAR}'!D{rv},Origins,0)",
                                        f"MATCH('{PAR}'!D{rp},Origins,0)"), {}),
                          ("S", f"=K{r}*(M{r}-I{r})", {"num_format": USD}), ("T", f"=O{r}-S{r}", {"num_format": USD}),
                          ("U", (f'=IF(O{r}<-0.005,"Loss",IF(O{r}<=0.005,"No effect",IF(S{r}<=T{r},"Price gap",IF(L{r}<Target_tier,'
                                f'"Lower tier kept",IF(H{r}<Target_tier,"Target tier","Higher tier")))))'), {})):
            s.met(f"{col}{r}", x, **{**g, **f})
    t = {**c, "bold": True, "bg_color": "#EAF1F8"}
    for col in "ABCDEFGHIJKLMNOPQRSTU":
        s.met(f"{col}14", None, **t)
    s.met("A14", "Weighted average", **{**t, "align": "left"})
    s.met("F14", "=SUM(F5:F13)", num_format="0.0%", **t)
    for col, f in (("G", USD), ("J", USD), ("K", USD), ("N", USD), ("O", USD), ("P", "0%"), ("Q", "0%"), ("S", USD), ("T", USD)):
        s.met(f"{col}14", f"=SUMPRODUCT($F$5:$F$13,{col}5:{col}13)", num_format=f, **t)
    s.met("R14", "=INDEX(Origins,MIN(MATCH(R5,Origins,0),MATCH(R13,Origins,0)))", **t)
    s.met("A15", '=IF(ABS(F14-1)<0.000001,"Probabilities add up to 100%. OK.",'
          '"ERROR: probabilities must add up to 100%. Fix them in the Inputs sheet.")', bold=True)
    s.met("D15", "The volume moved stays the same when demand changes. Both suppliers' prices move together. "
          "Where the gain comes from: the bigger of the two parts. Here, the price gap includes the discount already earned on the units moved; "
          "the Decision sheet counts it under \"extra discount\". The total is the same.", font_color=GRIS)
    s.section(17, "Behind the scenes, for estimated prices: nothing to read or fill in here")
    s.met("A18", "Average gain recalculated for 11 target supplier prices, from the bottom to the top of the range, with the competitor's low "
          "then high price. If the prices are firm, the 11 rows are identical.", font_color=GRIS)
    s.entete(21, ["Target supplier price"] + [f"Case {i}, excluding competitor" for i in range(1, 10)]
             + ["Average gain, competitor low", "Average gain, competitor high", "Extra chance of reaching the tier",
                "Pays off at worst?", "Pays off at best?", "Origin"])
    s.ws.set_row(20, 54)
    s.met("A19", "Probability of the case")
    s.met("A20", "Volume moved, valued at $1 per unit")
    for i, r in enumerate(CAS):
        col = chr(66 + i)
        s.met(f"{col}19", f"=F{r}", num_format="0.0%", align="center")
        s.met(f"{col}20", f"=Moved_volume*(1+E{r})", num_format="#,##0", align="center")
    for i, r in enumerate(NIV):
        s.met(f"A{r}", f"=Target_price_low+(Target_price_high-Target_price_low)*{i}/10", num_format=UNITE, **c)
        for j, k in enumerate(CAS):
            sans = f"ROUND(Planned_volume*(1+$D${k})*$A{r}*(1+$E${k}),2)"
            avec = f"ROUND((Planned_volume*(1+$D${k})+Moved_volume)*$A{r}*(1+$E${k}),2)"
            s.met(f"{chr(66 + j)}{r}", f"={sans}*(1-INDEX(Discounts,MATCH({sans},Thresholds,1)))"
                  f"-{avec}*(1-INDEX(Discounts,MATCH({avec},Thresholds,1)))", num_format=USD, **c)
        for col, p in (("K", "Competitor_price_low"), ("L", "Competitor_price_high")):
            s.met(f"{col}{r}", f"=ROUND(SUMPRODUCT($B$19:$J$19,B{r}:J{r}+$B$20:$J$20*{p}),2)", num_format=USD, **c)
        a = f"ROUND((Planned_volume*(1+$D$5:$D$13)+Moved_volume)*$A{r}*(1+$E$5:$E$13),2)"
        b = f"ROUND(Planned_volume*(1+$D$5:$D$13)*$A{r}*(1+$E$5:$E$13),2)"
        s.met(f"M{r}", f"=SUMPRODUCT($F$5:$F$13,({a}>=Target_threshold)-({b}>=Target_threshold))", num_format="0%", **c)
        for col, g in (("N", "K"), ("O", "L")):
            s.met(f"{col}{r}", f"=IF(AND({g}{r}>0,M{r}>0.000000001),1,0)", num_format='"yes";;"no"', **c)
        s.met(f"P{r}", "=$R$14", **c)
    s.ws.freeze_panes(4, 1)


def _decision(wb, v):
    s = Feuille(wb, DEC, v, [54, 24, 14, 92], "#2E7D32")
    s.titre("Is this discount tier worth chasing?", None)
    s.met("A2", '=IF(Example_untouched,"MADE-UP EXAMPLE: this answer is not about a real contract. Fill in the Inputs sheet.",'
          '"Answer based on what you entered in the Inputs sheet.")', bold=True, font_color="#C00000")
    s.ws.conditional_format("A2", {"type": "formula", "criteria": "=NOT(Example_untouched)",
                                   "format": wb.add_format({"font_color": GRIS})})
    s.met("A3", "=\"Question: should you move \"&FIXED(Moved_volume,0)&\" units from \"&Competitor_name&\" to \"&Target_name&\" "
          "to reach tier \"&Target_tier&\" (\"&FIXED(100*Target_discount,2)&\"% from $\"&FIXED(Target_threshold,0)&\" of purchases)?\"")
    grand = {"bold": True, "font_size": 20, "align": "center", "border": 1, "border_color": "#D5DBE1", "font_color": "white", "bg_color": "#7F7F7F"}
    s.ws.merge_range("A5:D5", "", wb.f(**grand))
    s.met("A5", '=IFERROR(IF(NOT(Inputs_ok),"Input error: see the Checks sheet",IF(MIN(Pays_at_worst)=1,"Yes",'
          'IF(MAX(Pays_at_best)=0,IF(MIN(\'Scenarios\'!K22:L32)>0,'
          '"No for this tier, but the move pays off for another reason","No"),"Not enough to decide: get a quote"))),'
          '"Input error: see the Checks sheet")', **grand)
    s.ws.set_row(4, 44)
    for texte, coul in (("Yes", "#2E7D32"), ("No for", "#1F4E78"), ("Not enough", "#B26A00"), ("No", "#B3261E")):
        s.ws.conditional_format("A5:D5", {"type": "formula", "criteria": f'=LEFT($A$5,{len(texte)})="{texte}"',
                                          "format": wb.add_format({"bg_color": coul, "font_color": "white"})})
    phrase = {"font_size": 12, "text_wrap": True, "align": "center", "border": 1, "border_color": "#D5DBE1"}
    s.ws.merge_range("A6:D6", "", wb.f(**phrase))
    nom = ('IF(AND(Target_price_low<Target_price_high,Competitor_price_low<Competitor_price_high),"The prices of "&Target_name&" and "'
           '&Competitor_name&" are estimates",IF(Target_price_low<Target_price_high,"The price of "&Target_name&" is an estimate",'
           '"The price of "&Competitor_name&" is an estimate"))')
    s.met("A6", '=IFERROR(IF(NOT(Inputs_ok),"To fix in the Inputs sheet. This check fails: "&INDEX(\'Checks\'!A6:A17,MATCH("ERROR",\'Checks\'!B6:B17,0))&".",'
          'IF(LEFT(A5,6)="No for","The effort does not make the target tier any more likely ("&FIXED(100*B13,0)&"% with, "'
          '&FIXED(100*B14,0)&"% without), but "&IF(\'Scenarios\'!S14>\'Scenarios\'!T14,"it keeps or earns another tier: ",'
          'Target_name&", with the discount already earned, is cheaper than "&Competitor_name&": ")&"$"&FIXED(B9,0)&" gained on average.",'
          'IF(A5="No",IF(MAX(Extra_chance)<=0.000000001,"The effort never makes the target tier more likely: "'
          '&FIXED(100*B13,0)&"% with, "&FIXED(100*B14,0)&"% without."&IF(MAX(\'Scenarios\'!K22:L32)>0," Depending on the real price, the move could still pay off.",""),'
          '"On average, the extra discount ($"&FIXED(B11,0)&") does not cover the extra purchase cost ($"&FIXED(B12,0)&").'
          '"),IF(A5="Yes",IF(B12>0,"On average, the extra discount ($"&FIXED(B11,0)&") beats the extra purchase cost ($"&FIXED(B12,0)&'
          '")","Moving this volume costs no more, and adds $"&FIXED(B11,0)&'
          '" of discount on average")&". You reach the tier "&FIXED(100*B13,0)&"% of the time"&IF(B15<0,", and the worst case loses $"&FIXED(-B15,0)&".",", and no case loses money."),'
          + nom + '&". Depending on the real price, the average gain goes from "&IF(B16<0,"-","")&"$"&FIXED(ABS(B16),0)&" to "&IF(B17<0,"-","")&"$"&FIXED(ABS(B17),0)&"."'
          '&IF(Target_price_low<Target_price_high,""," The effort pays off if "&Competitor_name&" charges more than $"&FIXED(B18,2)&".")'
          ')))),"Fix the inputs.")', **phrase)
    s.ws.set_row(5, 34)
    s.entete(8, ["The figures behind the answer", "Value", "Origin", "How to read it"])
    ok = "=IF(Inputs_ok,{},\"-\")"
    taux_bas = "INDEX(Discounts,Target_tier)"

    def remise(gain, base):
        t = f"Target_discount-{gain}/({base})"
        return ok.format(f'IF(({base})<=0,"Cannot be calculated",IF({t}>=1,"No discount is enough",IF({t}<={taux_bas},'
                         f'"Pays off from "&FIXED(100*{taux_bas},2)&"%",{t})))')

    f = f"'{SCE}'!"
    moy = (f"SUMPRODUCT({f}$F$5:$F$13,{f}$K$5:$K$13*({f}$L$5:$L$13=Target_tier)-{f}$G$5:$G$13*({f}$H$5:$H$13=Target_tier))")
    cen = f"{f}$K$9*({f}$L$9=Target_tier)-{f}$G$9*({f}$H$9=Target_tier)"
    tous = origine("Rank_target_price", "Rank_competitor_price", "Rank_volume", "Rank_moved", "Rank_tiers", "Rank_assumptions")
    lignes = [
        (9, "Average gain from the effort", ok.format(f"{f}O14"), USD, '="Average of the 9 cases, weighted by probability."&IF(Prices_estimated," At the price entered only: one price is an estimate.","")'),
        (10, "Minimum discount to negotiate", remise(f"{f}$O$14", moy), PC2,
         '="Total rate for the target tier, on the whole year. "&Target_name&" offers "&FIXED(100*Target_discount,2)&"%; tier below: "&FIXED(100*INDEX(Discounts,Target_tier),2)&"%."&IF(Prices_estimated," At the price entered only: one price is an estimate.","")'),
        (11, "Gain breakdown: extra discount", ok.format(f"SUMPRODUCT({f}F5:F13,{f}K5:K13*{f}M5:M13-{f}G5:G13*{f}I5:I13)"), USD,
         "All tiers together: the effort can also earn you a lower tier (see case 1 in the Scenarios sheet)."),
        (12, "Gain breakdown: extra purchase cost", ok.format(f"SUMPRODUCT({f}F5:F13,1+{f}E5:E13)*Moved_volume*(Target_price-Competitor_price)"),
         USD, "=\"Price gap between \"&Target_name&\" and \"&Competitor_name&\" on the units moved. Negative: \"&Target_name&\" is cheaper.\""),
        (13, "Chance of reaching the tier with the effort", ok.format(f"{f}Q14"), PC, "Sum of the probabilities of the cases where you reach the threshold."),
        (14, "Chance of reaching the tier without it", ok.format(f"{f}P14"), PC, "If it's the same as above, the effort doesn't help you reach this tier. It can still pay off in other ways."),
        (15, "Worst of the 9 cases", ok.format(f"MIN({f}O5:O13)"), USD, '="The effort loses money "&FIXED(100*SUMPRODUCT(\'Scenarios\'!F5:F13,--(\'Scenarios\'!O5:O13<-0.005)),1)&"% of the time."'),
        (16, "Average gain if the estimated prices turn out badly", ok.format(f'IF(Prices_estimated,MIN({f}K22:L32),"N/A")'), USD, "Only useful if a price is an estimate."),
        (17, "Average gain if the estimated prices turn out well", ok.format(f'IF(Prices_estimated,MAX({f}K22:L32),"N/A")'), USD, "Only useful if a price is an estimate."),
        (18, "Competitor price below which it stops paying off", ok.format("IF(Moved_volume=0,\"N/A\",Competitor_price-"
         f"{f}O14/(Moved_volume*SUMPRODUCT({f}F5:F13,1+{f}E5:E13)))"), UNITE,
         "=\"On average over the 9 cases, if \"&Competitor_name&\" cuts its price and \"&Target_name&\" doesn't.\"")]
    for r, t, x, fmt, lecture in lignes:
        fort = {"bold": True, "font_size": 12} if r in (9, 10) else {}
        s.met(f"A{r}", t, **CADRE, **fort)
        s.met(f"B{r}", x, num_format=fmt, align="center", **CADRE, **fort)
        s.met(f"C{r}", tous, align="center", font_size=9, **CADRE)
        s.met(f"D{r}", lecture, font_color=GRIS, **CADRE)
    s.section(20, "For information: if everything goes exactly to plan")
    s.entete(21, ["", "Value", "Origin", "How to read it"])
    for r, t, x, fmt, lecture in (
            (22, "Net cost without the effort", ok.format(f"{f}J9"), USD, "Purchases from the target supplier, minus the discount, plus just the units you'd move, still at the competitor."),
            (23, "Net cost with the effort", ok.format(f"{f}N9"), USD, "Same total quantity, but the units moved are now at the target supplier."),
            (24, "Gain from the effort", ok.format(f"{f}O9"), USD, "What you'd gain if everything went to plan. The answer doesn't use this figure."),
            (25, "Break-even if all goes to plan: discount", remise(f"{f}$O$9", cen), PC2,
             "Don't negotiate with this one: it ignores the other 8 cases. Use \"Minimum discount to negotiate\"."),
            (26, "Break-even if all goes to plan: competitor price", ok.format('IF(Moved_volume=0,"N/A",Competitor_price-'
             f'{f}O9/Moved_volume)'), UNITE, "Same idea: this price ignores the other 8 cases.")):
        s.met(f"A{r}", t, **CADRE)
        s.met(f"B{r}", x, num_format=fmt, align="center", **CADRE)
        s.met(f"C{r}", tous, align="center", font_size=9, **CADRE)
        s.met(f"D{r}", lecture, font_color=GRIS, **CADRE)
    s.section(28, "The exact rule, applied in this order")
    s.entete(29, ["Answer", "Applies here?", "", "Rule"])
    regles = [("Input error", "An input check fails (Checks sheet)."),
              ("Yes", "At EVERY price tested: the average gain is above $0 AND the effort makes the target tier more likely."),
              ("No for this tier, but it pays off anyway", "Those two conditions are met at NO price tested, but the average gain is positive at EVERY one."),
              ("No", "Those two conditions are met at NO price tested, and the average gain isn't always positive."),
              ("Not enough to decide: get a quote", ("They're met at some of the prices tested and not at others. "
               "Only possible if a price is an estimate."))]
    for i, (n, t) in enumerate(regles):
        r = 30 + i
        s.met(f"A{r}", n, bold=True, **CADRE)
        s.met(f"B{r}", f'=IF(LEFT($A$5,8)="{n[:8]}","◄ yes","")', align="center", bold=True, **CADRE)
        s.met(f"C{r}", None, **CADRE)
        s.met(f"D{r}", t, text_wrap=True, **CADRE)
        s.ws.set_row(r - 1, 20)
    s.met("A35", "Prices tested: the price you entered if it's firm. If it's an estimate: the bottom and top of the range for the competitor, "
          "and 11 prices spread across the range for the target supplier (Scenarios sheet).", font_color=GRIS)
    s.met("A36", "Keep in mind: the probabilities are your own assumptions. The answer is only as good as they are.",
          font_color=GRIS)
    s.met("A37", "Price assumption: in all 9 cases, both suppliers' prices move together, by the same percentage. "
          "If only the competitor cuts its price, compare it with \"Competitor price below which it stops paying off\".", font_color=GRIS)
    s.met("A38", "Volume assumption: the volume moved stays the same when demand changes.", font_color=GRIS)
    s.met("A39", "Not counted: any discount you'd lose with the competitor by buying less. Check that separately.", font_color=GRIS)


def _contrats(wb, v):
    s = Feuille(wb, CON, v, [22, 10, 18, 14, 18, 14, 18, 14, 14, 16, 16])
    s.titre("Contracts: which ones should you look at?", "A quick way to spot contracts close to a threshold. "
            "It doesn't feed the other sheets: copy the contract you want to study by hand. Suppliers and amounts are made up.")
    s.met("A4", "A contract is \"close\" if you're short by no more than")
    s.saisie("E4", 0.15, {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1,
                          "error_message": "Between 0% and 100%."}, num_format=PC)
    s.met("F4", "of planned purchases.")
    s.entete(6, ["Supplier", "Year", "Planned purchases", "Current discount", "Next threshold", "Discount at that threshold",
                 "Amount short", "Short by %", "Status", "Origin of the inputs", "Origin of the result"])
    s.ws.set_row(5, 30)
    lignes = [("Alpha", 900000, 0.02, 1000000, 0.03), ("Beta", 460000, 0.0, 800000, 0.02),
              ("Gamma", 512000, 0.0, 500000, 0.02), ("Delta", 1180000, 0.03, 1250000, 0.05)] + [(None,) * 5] * 6
    pos = {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1e12, "error_message": "A positive amount."}
    taux = {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 0.9999, "error_message": "Between 0% and 100%."}
    for i, (n, a, t0, sl, t1) in enumerate(lignes):
        r = 7 + i
        s.saisie(f"A{r}", n, align="left")
        s.saisie(f"B{r}", "Year 1" if n else None)
        s.saisie(f"C{r}", a, pos, num_format=USD)
        s.saisie(f"D{r}", t0, taux, num_format=PC2)
        s.saisie(f"E{r}", sl, pos, num_format=USD)
        s.saisie(f"F{r}", t1, taux, num_format=PC2)
        s.met(f"G{r}", f'=IF(COUNT(C{r},E{r})<2,"",MAX(0,E{r}-C{r}))', num_format=USD, align="center", **CADRE)
        s.met(f"H{r}", f'=IF(OR(G{r}="",C{r}=0),"",G{r}/C{r})', num_format="0.0%", align="center", **CADRE)
        s.met(f"I{r}", f'=IF(G{r}="","",IF(G{r}=0,"Reached",IF(H{r}="","Far",IF(H{r}<=$E$4,"Close","Far"))))',
              align="center", bold=True, **CADRE)
        s.saisie(f"J{r}", "SIMULATED" if n else None, {"validate": "list", "source": "=Origins",
                                                   "error_message": "Pick an origin from the list."})
        s.met(f"K{r}", f'=IF(G{r}="","",IFERROR(INDEX(Origins,MIN(MATCH(J{r},Origins,0),4)),"to choose"))', align="center", **CADRE)
    s.ws.conditional_format("I7:I16", {"type": "cell", "criteria": "==", "value": '"Close"',
                                       "format": wb.add_format({"bg_color": "#FCE4B6"})})
    s.met("A18", "Got a \"close\" contract? Copy its figures into the Inputs sheet, then read the Decision sheet.", bold=True)


def _controles(wb, v, exemple):
    s = Feuille(wb, VER, v, [78, 20, 20, 14, 14, 14], GRIS)
    s.titre("Checks", "If an input is impossible or missing, the Decision sheet won't show an answer.")
    s.section(4, "Inputs")
    s.entete(5, ["Check", "Result"])
    p = f"'{PAR}'!"
    tri = ",".join(f'IF({p}B{r}="",{p}C{r}="",AND(ISNUMBER({p}B{r}),ISNUMBER({p}B{r - 1}),N({p}B{r})>N({p}B{r - 1})))' for r in PALIERS)
    tx = ",".join(f'IF({p}B{r}="",TRUE,AND(ISNUMBER({p}C{r}),N({p}C{r})>=N({p}C{r - 1}),N({p}C{r})<1))' for r in PALIERS)

    def probas(z):
        a, b = z[0], z[-1]
        return (f"AND(COUNT({p}C{a}:C{b})=3,MIN({p}C{a}:C{b})>=0,ABS(SUM({p}C{a}:C{b})-1)<0.000001,"
                f"COUNT({p}B{a}:B{b})=3,N({p}B{a})<=0,N({p}B{a})>-1,N({p}B{b})>=0)")
    tests = [("Both names are filled in", f'AND({p}B6<>"",{p}C6<>"")'),
             ("Both prices are positive", f"AND(COUNT({p}B7:C7)=2,MIN({p}B7:C7)>0)"),
             ("Each price is Firm or Estimated", f"AND(COUNTIF(Price_types,{p}B8)=1,COUNTIF(Price_types,{p}C8)=1)"),
             ("Volumes are filled in and not negative", f"AND(COUNT({p}B17:B18)=2,MIN({p}B17:B18)>=0)"),
             ("At least one tier, thresholds from lowest to highest, no empty row in between", f"AND(ISNUMBER({p}B24),{tri})"),
             ("Discounts go up with the tiers and stay under 100%", f"AND({tx})"),
             ("The target tier exists", f"AND(ISNUMBER({p}B29),N({p}B29)>=1,N({p}B29)<=COUNT({p}B24:B27),N({p}B29)=INT(N({p}B29)))"),
             ("Volume: probabilities between 0 and 100%, total of 100%, changes possible", probas(VOLUMES)),
             ("Price: probabilities between 0 and 100%, total of 100%, changes possible", probas(PRIX)),
             ("The 9 probabilities add up to 100%", f"ABS('{SCE}'!F14-1)<0.000001"),
             ("Every input has an origin", "ISNUMBER(Rank_target_price+Rank_competitor_price+Rank_volume+Rank_moved+Rank_tiers)"),
             ("No calculation error in the Scenarios sheet", f"SUMPRODUCT(--ISERROR('{SCE}'!D5:R14))+SUMPRODUCT(--ISERROR('{SCE}'!A22:O32))=0")]
    for i, (t, x) in enumerate(tests):
        s.met(f"A{6 + i}", t, **CADRE)
        s.met(f"B{6 + i}", f'=IF(IFERROR({x},FALSE),"OK","ERROR")', align="center", bold=True, **CADRE)
    fin = 5 + len(tests)
    s.met(f"A{fin + 1}", "All inputs are fine", bold=True, bg_color="#EAF1F8", **CADRE)
    s.met(f"B{fin + 1}", f'=COUNTIF(B6:B{fin},"OK")={len(tests)}', bold=True, align="center", bg_color="#EAF1F8", **CADRE)
    s.ws.conditional_format(f"B6:B{fin}", {"type": "cell", "criteria": "==", "value": '"ERROR"',
                                          "format": wb.add_format({"bg_color": "#B3261E", "font_color": "white"})})
    wb.define_name("Inputs_ok", f"='{VER}'!$B${fin + 1}")
    d = fin + 4
    s.section(d - 1, "Alpha / Beta example: Excel against a separate Python calculation")
    s.entete(d, ["Result", "Excel", "Separate calculation (Python)", "Gap", "Status", "Origin"])
    q, a, b = f"'{DEC}'!", f"'{SCE}'!", exemple
    compare = [("Net cost without the effort, central case", f"={q}B22", b["centre_sans"], USD), ("Net cost with the effort, central case", f"={q}B23", b["centre_avec"], USD),
               ("Gain, central case", f"={q}B24", b["centre_gain"], USD), ("Minimum discount, central case", f"={q}B25", b["remise_min_centre"], "0.0000%"),
               ("Average gain", f"={q}B9", b["gain_moyen"], UNITE), ("Minimum discount, 9 cases", f"={q}B10", b["remise_min"], "0.0000%"),
               ("Chance with the effort", f"={q}B13", b["chance_avec"], PC), ("Worst case", f"={q}B15", b["pire"], UNITE)]
    compare += [(f"Gain in case {i + 1}", f"={a}O{r}", b["lignes"][i]["gain"], UNITE) for i, r in enumerate(CAS)]
    s.ws.set_row(d - 1, 18)
    nums = [(f"{p}{x['cellule']}", x["valeur"]) for x in saisies(sim.EXEMPLE) if not isinstance(x["valeur"], str)]
    meme = ",".join(f'{c}=""' if n is None else f"{c}={n!r}" for c, n in nums)
    nat = f'{p}B8="Firm",{p}C8="Firm"'
    s.met(f"A{d + 1}", "The inputs are those of the example", **CADRE)
    s.met(f"B{d + 1}", f"=IFERROR(AND({meme},{nat}),FALSE)", align="center", **CADRE)
    for i, (t, x, py, fmt) in enumerate(compare):
        r = d + 2 + i
        s.met(f"A{r}", t, **CADRE)
        s.met(f"B{r}", x, num_format=fmt, align="center", **CADRE)
        s.met(f"C{r}", py, num_format=fmt, align="center", **CADRE)
        s.met(f"D{r}", f'=IF($B${d + 1},ABS(B{r}-C{r}),"")', num_format="0.0000", align="center", **CADRE)
        s.met(f"E{r}", f'=IF($B${d + 1},IF(D{r}<={"0.000001" if "%" in fmt else "0.01"},"OK","ERROR"),"n/a")',
              align="center", bold=True, **CADRE)
        s.met(f"F{r}", "SIMULATED", align="center", **CADRE)
    s.met(f"A{d + 2 + len(compare)}", "As soon as you change an input, the comparison shows \"n/a\": Python only calculated the example.",
          font_color=GRIS)


NOMS = {"Target_name": f"='{PAR}'!$B$6", "Competitor_name": f"='{PAR}'!$C$6", "Target_price": f"='{PAR}'!$B$7",
        "Competitor_price": f"='{PAR}'!$C$7", "Target_price_low": f"='{PAR}'!$B$10", "Target_price_high": f"='{PAR}'!$B$11",
        "Competitor_price_low": f"='{PAR}'!$C$10", "Competitor_price_high": f"='{PAR}'!$C$11",
        "Planned_volume": f"='{PAR}'!$B$17", "Moved_volume": f"='{PAR}'!$B$18", "Target_tier": f"='{PAR}'!$B$29",
        "Thresholds": f"='{PAR}'!$D$23:$D$27", "Discounts": f"='{PAR}'!$E$23:$E$27",
        "Target_threshold": f"=INDEX('{PAR}'!$D$23:$D$27,'{PAR}'!$B$29+1)", "Target_discount": f"=INDEX('{PAR}'!$E$23:$E$27,'{PAR}'!$B$29+1)",
        "Filled_tiers": f"='{PAR}'!$A$24:INDEX('{PAR}'!$A$24:$A$27,MAX(1,COUNT('{PAR}'!$B$24:$B$27)))",
        "Prices_estimated": f"=OR('{PAR}'!$B$8=\"Estimated\",'{PAR}'!$C$8=\"Estimated\")", "Example_untouched": f"='{VER}'!$B$22",
        "Origins": f"={LIS}!$A$5:$A$9", "Price_types": f"={LIS}!$E$5:$E$6", "Price_spread": f"={LIS}!$B$13",
        "Rank_target_price": f"=MATCH('{PAR}'!$B$13,{LIS}!$A$5:$A$9,0)", "Rank_competitor_price": f"=MATCH('{PAR}'!$C$13,{LIS}!$A$5:$A$9,0)",
        "Rank_volume": f"=MATCH('{PAR}'!$C$17,{LIS}!$A$5:$A$9,0)", "Rank_moved": f"=MATCH('{PAR}'!$C$18,{LIS}!$A$5:$A$9,0)",
        "Rank_tiers": f"=MATCH('{PAR}'!$B$28,{LIS}!$A$5:$A$9,0)", "Rank_assumptions": f"=MATCH('{PAR}'!$D$33,{LIS}!$A$5:$A$9,0)",
        "Pays_at_worst": f"='{SCE}'!$N$22:$N$32", "Pays_at_best": f"='{SCE}'!$O$22:$O$32",
        "Extra_chance": f"='{SCE}'!$M$22:$M$32"}


def ecrire(fichier, valeurs):
    wb = Classeur(str(fichier))
    wb.set_properties({"title": "Discount simulator", "author": "RebateGuard", "created": datetime.datetime(2026, 12, 29),
                       "comments": "Entirely made-up example"})
    wb.set_calc_mode("auto")
    for n, x in NOMS.items():
        wb.define_name(n, x)
    _decision(wb, valeurs)
    _parametres(wb, valeurs)
    _scenarios(wb, valeurs)
    _contrats(wb, valeurs)
    _controles(wb, valeurs, sim.calculer(sim.EXEMPLE))
    _listes(wb, valeurs)
    wb.close()


def construire(fichier=FICHIER, pdf=None):
    """Two passes: the second one saves the values Excel has just calculated."""
    fichier.parent.mkdir(exist_ok=True)
    ecrire(fichier, {})
    ecrire(fichier, executer([{"nom": "exemple", "saisies": []}], fichier)[0]["feuilles"])
    return executer([{"nom": "exemple", "saisies": []}], fichier, pdf)[0]["feuilles"]


if __name__ == "__main__":
    v = construire(pdf=Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None)
    for r in (3, 5, 6):
        print(v[DEC].get(f"A{r}"))
    for r in list(range(9, 19)) + list(range(22, 26)):
        print(f"{v[DEC][f'A{r}']:55} {v[DEC].get(f'B{r}')}  {v[DEC].get(f'C{r}')}")
