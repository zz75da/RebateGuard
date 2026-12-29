"""Construit demo/simulateur_renouvellement.xlsx. Exemple inventé, vraies formules, ni macro ni lien externe.

Le fichier est écrit une première fois, calculé par Excel, puis réécrit avec les valeurs obtenues.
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

FICHIER = RACINE / "demo" / "simulateur_renouvellement.xlsx"
DEC, PAR, SCE, CON, VER, LIS = "Décision", "Paramètres", "Scénarios", "Contrats", "Contrôles", "Listes"
ORIGINES = ["SIMULÉ", "PRÉDIT", "EXTERNE", "CALCULÉ", "OBSERVÉ"]
# Cellules de saisie : clé de simulateur.EXEMPLE -> cellule de l'onglet Paramètres
SAISIES = {"nom_f": "B6", "nom_c": "C6", "prix_f": "B7", "prix_c": "C7", "nature_f": "B8", "nature_c": "C8",
           "origine_f": "B9", "origine_c": "C9", "volume": "B17", "deplace": "B18", "origine_volume": "C17",
           "origine_deplace": "C18", "origine_paliers": "B28", "vise": "B29"}
PALIERS, VOLUMES, PRIX = range(24, 28), range(33, 36), range(40, 43)
CAS, NIV = range(5, 14), range(22, 33)
NOIR, GRIS, BLEU, SAISIE = "#1F2933", "#66727F", "#1F4E78", "#FFF4CC"


def executer(cas, fichier=FICHIER, pdf=None):
    """Applique chaque cas dans Excel et rend toutes les valeurs calculées."""
    with tempfile.TemporaryDirectory() as t:
        entree, sortie = Path(t) / "demande.json", Path(t) / "reponse.json"
        entree.write_text(json.dumps({"fichier": str(fichier), "pdf": str(pdf) if pdf else None, "cas": cas},
                                     ensure_ascii=False), encoding="utf-8")
        r = subprocess.run(["pwsh", "-NoProfile", "-File", str(RACINE / "outils" / "excel.ps1"), str(entree),
                            str(sortie)], check=False, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
        if r.returncode or not sortie.exists():
            raise RuntimeError("Excel n'a pas pu calculer le classeur : " + r.stderr)
        return json.loads(sortie.read_text(encoding="utf-8-sig"))["cas"]


def saisies(e):
    """Traduit un cas de simulateur.py en cellules à remplir."""
    s = {SAISIES[k]: v for k, v in e.items() if k in SAISIES}
    for i, r in enumerate(PALIERS):
        s[f"B{r}"], s[f"C{r}"] = e["paliers"][i] if i < len(e["paliers"]) else (None, None)
    for lignes, cle in ((VOLUMES, "volumes"), (PRIX, "prix")):
        for r, (v, p) in zip(lignes, e[cle]):
            s[f"C{r}"] = p
            if r != lignes[1]:  # l'écart du cas central est verrouillé à 0 %
                s[f"B{r}"] = v
    return [{"feuille": PAR, "cellule": c, "valeur": v} for c, v in s.items()]


class Feuille:
    """Une feuille, ses formats et les valeurs déjà calculées par Excel."""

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
                                              "error_title": "Valeur refusée", "input_title": "À remplir",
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


USD, UNITE, PC, PC2 = '#,##0 "$"', '#,##0.00 "$"', "0%", "0.00%"
CADRE = {"border": 1, "border_color": "#D5DBE1"}


def origine(*rangs):
    return f"=INDEX(Origines,MIN({','.join(rangs)},4))"


def _listes(wb, v):
    s = Feuille(wb, LIS, v, [28, 10, 104, 4, 18], GRIS)
    s.titre("Listes et origine des chiffres", "Un résultat prend l'origine la plus fragile de ses entrées, c'est-à-dire "
            "le plus petit rang.")
    s.entete(4, ["Origine", "Rang", "Sens"])
    sens = ["Dépend d'une remise, d'un contrat ou d'une probabilité supposés", "Estimé pour une valeur non observée",
            "Vient d'une autre source", "Tiré seulement de valeurs observées", "Lu tel quel dans un document ou une base"]
    for i, (o, t) in enumerate(zip(ORIGINES, sens)):
        s.met(f"A{5 + i}", o)
        s.met(f"B{5 + i}", i + 1, align="center")
        s.met(f"C{5 + i}", t)
    s.met("E4", "Nature d'un prix", bold=True, font_color="white", bg_color=BLEU)
    s.met("E5", "Ferme")
    s.met("E6", "Estimé")
    s.section(12, "Fourchette d'un prix estimé")
    s.met("A13", "Écart testé, en plus et en moins")
    s.met("B13", sim.ECART, num_format="0%", align="center")
    s.met("C13", "Hypothèse inventée, pas une mesure. Un prix estimé de 10 $ est testé de 8 $ à 12 $.")
    s.met("E13", "SIMULÉ")


def _parametres(wb, v):
    s, e = Feuille(wb, PAR, v, [36, 20, 18, 16, 17, 95], "#BF9000"), sim.EXEMPLE
    s.titre("Paramètres : remplissez les cellules jaunes", "Tout le reste est verrouillé, sans mot de passe. "
            "Les valeurs présentes sont un exemple entièrement inventé.")
    aide = {"font_color": GRIS, "italic": True}
    liste = {"validate": "list", "source": "=Origines", "error_message": "D'où vient ce chiffre ? OBSERVÉ : lu dans un document. PRÉDIT : estimé. SIMULÉ : inventé ou supposé."}
    s.section(4, "1. Les deux fournisseurs")
    s.entete(5, ["", "Fournisseur visé", "Concurrent"])
    for c, k in (("B", "f"), ("C", "c")):
        s.saisie(f"{c}6", e[f"nom_{k}"], {"validate": "length", "criteria": "between", "minimum": 1, "maximum": 30,
                                          "error_message": "Entre 1 et 30 caractères."})
        s.saisie(f"{c}7", e[f"prix_{k}"], {"validate": "decimal", "criteria": "between", "minimum": 0.0001,
                                           "maximum": 1e6, "error_message": "Un prix positif, en dollars."}, num_format=UNITE)
        s.saisie(f"{c}8", e[f"nature_{k}"], {"validate": "list", "source": "=Natures",
                                             "error_message": "Ferme ou Estimé."})
        s.saisie(f"{c}9", "SIMULÉ", liste)
        s.met(f"{c}10", f'=IF({c}8="Estimé",{c}7*(1-Ecart_prix),{c}7)', num_format=UNITE, align="center")
        s.met(f"{c}11", f'=IF({c}8="Estimé",{c}7*(1+Ecart_prix),{c}7)', num_format=UNITE, align="center")
        s.met(f"{c}12", f'=IF({c}8="Estimé",Ecart_prix,"sans objet")', num_format='"± "0%" (SIMULÉ)"', align="center")
        s.met(f"{c}13", f'=IFERROR(INDEX(Origines,MIN(MATCH({c}9,Origines,0),IF({c}8="Estimé",2,5))),"à choisir")',
              align="center")
    for r, t, h in ((6, "Nom", "Le fournisseur dont vous visez la remise, et celui à qui vous retirez des volumes."),
                    (7, "Prix unitaire", "Prix d'une unité, hors remise de fin d'année."),
                    (8, "Prix ferme ou estimé ?", "Ferme : prix de départ connu (devis, contrat). Estimé : testé à ± 20 %. Les variations de la partie 5 s'ajoutent dans les deux cas."),
                    (9, "Source du prix", "OBSERVÉ si vous lisez le prix dans un document, PRÉDIT si vous l'estimez, SIMULÉ s'il est inventé."),
                    (10, "Prix bas testé", "Calculé. Si le prix est estimé, la réponse est testée sur toute la fourchette."),
                    (11, "Prix haut testé", "Calculé."), (12, "Écart testé", "Hypothèse du classeur, écrite dans l'onglet Listes."),
                    (13, "Origine retenue", "Un prix estimé vaut au mieux PRÉDIT.")):
        s.met(f"A{r}", t)
        s.met(f"D{r}", h, **aide)
    s.section(15, "2. Les volumes de l'année")
    s.entete(16, ["", "Unités", "Origine"])
    entier = {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1e10,
              "error_message": "Un nombre d'unités positif ou nul."}
    for r, t, k, h in ((17, "Volume prévu sans effort", "volume", "Ce que vous achèteriez de toute façon au fournisseur visé."),
                       (18, "Volume déplacé (l'effort)", "deplace", ("Unités prises au concurrent pour atteindre le palier. "
                        "Prévoir une marge est permis. Il reste fixe quand la demande change."))):
        s.met(f"A{r}", t)
        s.saisie(f"B{r}", e[k], entier, num_format="#,##0")
        s.saisie(f"C{r}", "SIMULÉ", liste)
        s.met(f"D{r}", h, **aide)
    s.section(20, "3. Les paliers de remise du fournisseur visé")
    s.met("A21", "La remise s'applique à tous les achats de l'année dès que le seuil est atteint.", font_color=GRIS)
    s.entete(22, ["Palier", "Achats annuels dès", "Remise", "Seuil utilisé", "Remise utilisée"])
    s.met("A23", "0 (sans remise)", align="left")
    s.met("B23", 0, num_format=USD, align="center")
    s.met("C23", 0, num_format=PC2, align="center")
    s.met("D23", "=B23", num_format=USD, align="center", font_color=GRIS)
    s.met("E23", "=C23", num_format=PC2, align="center", font_color=GRIS)
    for i, r in enumerate(PALIERS):
        seuil, taux = e["paliers"][i] if i < len(e["paliers"]) else (None, None)
        s.met(f"A{r}", i + 1, align="left")
        s.saisie(f"B{r}", seuil, {"validate": "custom", "value": f"=AND(ISNUMBER(B{r}),ISNUMBER(B{r - 1}),B{r}>B{r - 1})",
                                  "ignore_blank": True, "error_message": "Montant d'achats annuels. Il doit dépasser celui de la ligne "
                                  "au-dessus, qui doit être remplie."}, num_format=USD)
        s.saisie(f"C{r}", taux, {"validate": "custom", "value": f"=AND(ISNUMBER(C{r}),ISNUMBER(C{r - 1}),C{r}>=C{r - 1},C{r}<1)",
                                 "ignore_blank": True, "error_message": "Remise totale sur tous les achats, pas la remise en plus. Au moins égale à celle de "
                                 "la ligne au-dessus, et sous 100 %."}, num_format=PC2)
        s.met(f"D{r}", f'=IF(B{r}="",1E+99,B{r})', num_format='[>=1000000000000]"non utilisé";#,##0 "$"', align="center", font_color=GRIS)
        s.met(f"E{r}", f'=IF(B{r}="",E{r - 1},C{r})', num_format=PC2, align="center", font_color=GRIS)
    s.met("F24", "Du plus petit seuil au plus grand. Pour une ligne inutile, videz le seuil ET la remise, en partant du bas.", **aide)
    s.met("A28", "Origine des paliers")
    s.saisie("B28", "SIMULÉ", liste)
    s.met("C28", "Un contrat signé : OBSERVÉ. Une hypothèse : SIMULÉ.", **aide)
    s.met("A29", "Palier visé", bold=True)
    s.saisie("B29", e["vise"], {"validate": "list", "source": "=Paliers_remplis",
                                "error_message": "Choisissez un palier rempli ci-dessus."}, bold=True)
    s.met("C29", '=IF(IFERROR(AND(B29>=1,B29<=COUNT(B24:B27)),FALSE),"Le palier dont vous voulez savoir s\'il vaut l\'effort.",'
          '"ERREUR : ce palier est vide. Choisissez un palier rempli.")', **aide)
    s.ws.conditional_format("C29", {"type": "formula", "criteria": '=LEFT($C$29,6)="ERREUR"',
                                    "format": wb.add_format({"font_color": "#C00000", "bold": True})})
    s.ws.conditional_format("E24:E27", {"type": "formula", "criteria": '=$B24=""', "format": wb.add_format({"num_format": '"-"'})})
    hyp = "Vos hypothèses, pas des mesures. La réponse ne vaut que ce qu'elles valent."
    for r0, t, lignes, noms, cle in ((31, "4. Volume : trois cas, avec leur probabilité", VOLUMES,
                                      ["Volume bas", "Volume prévu", "Volume haut"], "volumes"),
                                     (38, "5. Prix : trois cas, avec leur probabilité", PRIX,
                                      ["Prix en baisse", "Prix stable", "Prix en hausse"], "prix")):
        s.section(r0, t)
        s.entete(r0 + 1, ["Cas", "Écart au prévu", "Probabilité", "Origine"])
        for i, r in enumerate(lignes):
            x, p = e[cle][i]
            s.met(f"A{r}", noms[i])
            if i == 1:
                s.met(f"B{r}", 0, num_format=PC, align="center")
            else:
                mini, maxi = ((-0.99, 0), None, (0, 5))[i]
                s.saisie(f"B{r}", x, {"validate": "decimal", "criteria": "between", "minimum": mini, "maximum": maxi,
                                      "error_message": "Une baisse, avec le signe moins : entre -99 % et 0 %." if i == 0 else "Une hausse : entre 0 % et 500 %."},
                         num_format="+0.0%;-0.0%;0%")
            s.saisie(f"C{r}", p, {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1,
                                  "error_message": "Votre hypothèse, entre 0 % et 100 %. Cas inutile : 0 %. Les trois doivent totaliser 100 %."}, num_format="0.0%")
            s.met(f"D{r}", "SIMULÉ", align="center")
        fin = lignes[-1] + 1
        s.met(f"A{fin}", "Total", bold=True)
        s.met(f"C{fin}", f"=SUM(C{lignes[0]}:C{lignes[-1]})", num_format="0.0%", align="center", bold=True)
        s.met(f"D{fin}", f'=IF(ABS(C{fin}-1)<0.000001,"OK","ERREUR : le total doit valoir 100 %")', bold=True)
        s.ws.conditional_format(f"D{fin}", {"type": "cell", "criteria": "!=", "value": '"OK"',
                                            "format": wb.add_format({"font_color": "#C00000"})})
        s.met(f"E{lignes[0]}", hyp, **aide)
    s.met("E41", "Les prix des deux fournisseurs bougent ensemble, du même pourcentage : c'est une hypothèse.", **aide)
    s.ws.freeze_panes(2, 0)
    s.ws.fit_to_pages(1, 1)
    s.ws.set_portrait()


def _scenarios(wb, v):
    s = Feuille(wb, SCE, v, [34] + [14] * 19 + [26])
    s.titre("Scénarios : les 9 cas", "« Sans effort » : on garde la répartition prévue. « Avec effort » : on déplace les "
            "volumes vers le fournisseur visé. Coût net = achats chez les deux fournisseurs, remise déduite.")
    s.entete(4, ["Cas", "Volume", "Prix", "Écart volume", "Écart prix", "Probabilité", "Achats sans effort", "Palier sans",
                 "Remise sans", "Coût net sans effort", "Achats avec effort", "Palier avec", "Remise avec",
                 "Coût net avec effort", "Gain de l'effort", "Palier visé atteint sans", "Palier visé atteint avec", "Origine",
                 "Part due au changement de palier", "Part due à l'écart de prix", "Origine du gain"])
    s.ws.set_row(3, 42)
    c = {**CADRE, "align": "center"}
    for i, r in enumerate(CAS):
        rv, rp = VOLUMES[i // 3], PRIX[i % 3]
        g = {**c, "bold": True} if i == 4 else c
        for col, x, f in (("A", f"Cas {i + 1} (cas central)" if i == 4 else f"Cas {i + 1}", {"align": "left"}), ("B", f"='{PAR}'!A{rv}", {}),
                          ("C", f"='{PAR}'!A{rp}", {}), ("D", f"='{PAR}'!B{rv}", {"num_format": "+0.0%;-0.0%;0%"}),
                          ("E", f"='{PAR}'!B{rp}", {"num_format": "+0.0%;-0.0%;0%"}),
                          ("F", f"='{PAR}'!C{rv}*'{PAR}'!C{rp}", {"num_format": "0.0%"}),
                          ("G", f"=ROUND(Volume_prevu*(1+D{r})*Prix_vise*(1+E{r}),2)", {"num_format": USD}),
                          ("H", f"=MATCH(G{r},Seuils,1)-1", {}), ("I", f"=INDEX(Remises,H{r}+1)", {"num_format": PC2}),
                          ("J", f"=G{r}*(1-I{r})+ROUND(Volume_deplace*Prix_concurrent*(1+E{r}),2)", {"num_format": USD}),
                          ("K", f"=ROUND((Volume_prevu*(1+D{r})+Volume_deplace)*Prix_vise*(1+E{r}),2)", {"num_format": USD}),
                          ("L", f"=MATCH(K{r},Seuils,1)-1", {}), ("M", f"=INDEX(Remises,L{r}+1)", {"num_format": PC2}),
                          ("N", f"=K{r}*(1-M{r})", {"num_format": USD}), ("O", f"=J{r}-N{r}", {"num_format": USD}),
                          ("P", f'=IF(H{r}>=Palier_vise,1,0)', {"num_format": '"oui";;"non"'}),
                          ("Q", f'=IF(L{r}>=Palier_vise,1,0)', {"num_format": '"oui";;"non"'}),
                          ("R", origine("Rang_prix_vise", "Rang_prix_concurrent", "Rang_volume", "Rang_deplace",
                                        "Rang_paliers", f"MATCH('{PAR}'!D{rv},Origines,0)",
                                        f"MATCH('{PAR}'!D{rp},Origines,0)"), {}),
                          ("S", f"=K{r}*(M{r}-I{r})", {"num_format": USD}), ("T", f"=O{r}-S{r}", {"num_format": USD}),
                          ("U", (f'=IF(O{r}<-0.005,"Perte",IF(O{r}<=0.005,"Aucun effet",IF(S{r}<=T{r},"Écart de prix",IF(L{r}<Palier_vise,'
                                f'"Palier inférieur préservé",IF(H{r}<Palier_vise,"Palier visé","Palier supérieur")))))'), {})):
            s.met(f"{col}{r}", x, **{**g, **f})
    t = {**c, "bold": True, "bg_color": "#EAF1F8"}
    for col in "ABCDEFGHIJKLMNOPQRSTU":
        s.met(f"{col}14", None, **t)
    s.met("A14", "Moyenne pondérée", **{**t, "align": "left"})
    s.met("F14", "=SUM(F5:F13)", num_format="0.0%", **t)
    for col, f in (("G", USD), ("J", USD), ("K", USD), ("N", USD), ("O", USD), ("P", "0%"), ("Q", "0%"), ("S", USD), ("T", USD)):
        s.met(f"{col}14", f"=SUMPRODUCT($F$5:$F$13,{col}5:{col}13)", num_format=f, **t)
    s.met("R14", "=INDEX(Origines,MIN(MATCH(R5,Origines,0),MATCH(R13,Origines,0)))", **t)
    s.met("A15", '=IF(ABS(F14-1)<0.000001,"Somme des probabilités : 100 %. OK.",'
          '"ERREUR : la somme des probabilités doit valoir 100 %. Corrigez l\'onglet Paramètres.")', bold=True)
    s.met("D15", "Le volume déplacé reste fixe quand la demande change. Les prix des deux fournisseurs bougent ensemble. "
          "Origine du gain : la plus grande des deux parts. L'écart de prix compte ici la remise déjà acquise sur les unités déplacées ; "
          "l'onglet Décision la compte dans « remise en plus ». Le total est le même.", font_color=GRIS)
    s.section(17, "Calcul interne pour les prix estimés : rien à lire ni à remplir ici")
    s.met("A18", "Gain moyen recalculé pour 11 prix du fournisseur visé, du bas au haut de sa fourchette, avec le prix bas "
          "puis haut du concurrent. Si les prix sont fermes, les 11 lignes sont identiques.", font_color=GRIS)
    s.entete(21, ["Prix du fournisseur visé"] + [f"Cas {i}, hors concurrent" for i in range(1, 10)]
             + ["Gain moyen, concurrent bas", "Gain moyen, concurrent haut", "Chance en plus d'atteindre le palier",
                "Rapporte au pire ?", "Rapporte au mieux ?", "Origine"])
    s.ws.set_row(20, 54)
    s.met("A19", "Probabilité du cas")
    s.met("A20", "Volume déplacé, valorisé à 1 $ l'unité")
    for i, r in enumerate(CAS):
        col = chr(66 + i)
        s.met(f"{col}19", f"=F{r}", num_format="0.0%", align="center")
        s.met(f"{col}20", f"=Volume_deplace*(1+E{r})", num_format="#,##0", align="center")
    for i, r in enumerate(NIV):
        s.met(f"A{r}", f"=Prix_vise_bas+(Prix_vise_haut-Prix_vise_bas)*{i}/10", num_format=UNITE, **c)
        for j, k in enumerate(CAS):
            sans = f"ROUND(Volume_prevu*(1+$D${k})*$A{r}*(1+$E${k}),2)"
            avec = f"ROUND((Volume_prevu*(1+$D${k})+Volume_deplace)*$A{r}*(1+$E${k}),2)"
            s.met(f"{chr(66 + j)}{r}", f"={sans}*(1-INDEX(Remises,MATCH({sans},Seuils,1)))"
                  f"-{avec}*(1-INDEX(Remises,MATCH({avec},Seuils,1)))", num_format=USD, **c)
        for col, p in (("K", "Prix_concurrent_bas"), ("L", "Prix_concurrent_haut")):
            s.met(f"{col}{r}", f"=ROUND(SUMPRODUCT($B$19:$J$19,B{r}:J{r}+$B$20:$J$20*{p}),2)", num_format=USD, **c)
        a = f"ROUND((Volume_prevu*(1+$D$5:$D$13)+Volume_deplace)*$A{r}*(1+$E$5:$E$13),2)"
        b = f"ROUND(Volume_prevu*(1+$D$5:$D$13)*$A{r}*(1+$E$5:$E$13),2)"
        s.met(f"M{r}", f"=SUMPRODUCT($F$5:$F$13,({a}>=Seuil_vise)-({b}>=Seuil_vise))", num_format="0%", **c)
        for col, g in (("N", "K"), ("O", "L")):
            s.met(f"{col}{r}", f"=IF(AND({g}{r}>0,M{r}>0.000000001),1,0)", num_format='"oui";;"non"', **c)
        s.met(f"P{r}", "=$R$14", **c)
    s.ws.freeze_panes(4, 1)


def _decision(wb, v):
    s = Feuille(wb, DEC, v, [54, 24, 14, 92], "#2E7D32")
    s.titre("Ce palier de remise vaut-il la peine d'être visé ?", None)
    s.met("A2", '=IF(Exemple_intact,"EXEMPLE INVENTÉ : cette réponse ne concerne aucun vrai contrat. Remplissez l\'onglet Paramètres.",'
          '"Réponse calculée avec les saisies de l\'onglet Paramètres.")', bold=True, font_color="#C00000")
    s.ws.conditional_format("A2", {"type": "formula", "criteria": "=NOT(Exemple_intact)",
                                   "format": wb.add_format({"font_color": GRIS})})
    s.met("A3", "=\"Question : faut-il déplacer \"&FIXED(Volume_deplace,0)&\" unités de \"&Nom_concurrent&\" vers \"&Nom_vise&\" "
          "pour viser le palier \"&Palier_vise&\" (\"&FIXED(100*Remise_visee,2)&\" % dès \"&FIXED(Seuil_vise,0)&\" $ d'achats) ?\"")
    grand = {"bold": True, "font_size": 20, "align": "center", "border": 1, "border_color": "#D5DBE1", "font_color": "white", "bg_color": "#7F7F7F"}
    s.ws.merge_range("A5:D5", "", wb.f(**grand))
    s.met("A5", '=IFERROR(IF(NOT(Saisie_ok),"Erreur de saisie : voir l\'onglet Contrôles",IF(MIN(Rapporte_au_pire)=1,"Oui",'
          'IF(MAX(Rapporte_au_mieux)=0,IF(MIN(\'Scénarios\'!K22:L32)>0,'
          '"Non pour le palier, mais le transfert est rentable pour une autre raison","Non"),"On ne peut pas conclure : demander un devis"))),'
          '"Erreur de saisie : voir l\'onglet Contrôles")', **grand)
    s.ws.set_row(4, 44)
    for texte, coul in (("Oui", "#2E7D32"), ("Non pour", "#1F4E78"), ("Non", "#B3261E"), ("On ne", "#B26A00")):
        s.ws.conditional_format("A5:D5", {"type": "formula", "criteria": f'=LEFT($A$5,{len(texte)})="{texte}"',
                                          "format": wb.add_format({"bg_color": coul, "font_color": "white"})})
    phrase = {"font_size": 12, "text_wrap": True, "align": "center", "border": 1, "border_color": "#D5DBE1"}
    s.ws.merge_range("A6:D6", "", wb.f(**phrase))
    nom = ('IF(AND(Prix_vise_bas<Prix_vise_haut,Prix_concurrent_bas<Prix_concurrent_haut),"Les prix de "&Nom_vise&" et de "'
           '&Nom_concurrent&" sont estimés",IF(Prix_vise_bas<Prix_vise_haut,"Le prix de "&Nom_vise&" est estimé",'
           '"Le prix de "&Nom_concurrent&" est estimé"))')
    s.met("A6", '=IFERROR(IF(NOT(Saisie_ok),"À corriger dans l\'onglet Paramètres : "&INDEX(\'Contrôles\'!A6:A17,MATCH("ERREUR",\'Contrôles\'!B6:B17,0))&".",'
          'IF(LEFT(A5,8)="Non pour","L\'effort n\'augmente pas les chances d\'atteindre le palier visé ("&FIXED(100*B13,0)&" % avec, "'
          '&FIXED(100*B14,0)&" % sans), mais "&IF(\'Scénarios\'!S14>\'Scénarios\'!T14,"il préserve ou fait gagner un autre palier : ",'
          'Nom_vise&", remise déjà acquise comprise, est moins cher que "&Nom_concurrent&" : ")&FIXED(B9,0)&" $ gagnés en moyenne.",'
          'IF(A5="Non",IF(MAX(Chance_en_plus)<=0.000000001,"L\'effort n\'augmente jamais les chances d\'atteindre le palier visé : "'
          '&FIXED(100*B13,0)&" % avec, "&FIXED(100*B14,0)&" % sans."&IF(MAX(\'Scénarios\'!K22:L32)>0," Selon le vrai prix, le transfert peut pourtant rapporter.",""),'
          '"En moyenne, les "&FIXED(B11,0)&" $ de remise en plus ne couvrent pas les "&FIXED(B12,0)&" $ de surcoût d\'achat.'
          '"),IF(A5="Oui",IF(B12>0,"En moyenne, les "&FIXED(B11,0)&" $ de remise en plus dépassent les "&FIXED(B12,0)&'
          '" $ de surcoût d\'achat","Déplacer ces volumes ne coûte pas plus cher, et ajoute en moyenne "&FIXED(B11,0)&'
          '" $ de remise")&" ; le palier est atteint "&FIXED(100*B13,0)&" fois sur 100"&IF(B15<0," et le pire cas perd "&FIXED(-B15,0)&" $."," et aucun cas ne perd."),'
          + nom + '&" : selon le vrai prix, le gain moyen va de "&FIXED(B16,0)&" à "&FIXED(B17,0)&" $."'
          '&IF(Prix_vise_bas<Prix_vise_haut,""," L\'effort rapporte si "&Nom_concurrent&" vend à plus de "&FIXED(B18,2)&" $.")'
          ')))),"Corrigez la saisie.")', **phrase)
    s.ws.set_row(5, 34)
    s.entete(8, ["Les chiffres de la réponse", "Valeur", "Origine", "Comment le lire"])
    ok = "=IF(Saisie_ok,{},\"-\")"
    taux_bas = "INDEX(Remises,Palier_vise)"

    def remise(gain, base):
        t = f"Remise_visee-{gain}/({base})"
        return ok.format(f'IF(({base})<=0,"Non calculable",IF({t}>=1,"Aucune ne suffit",IF({t}<={taux_bas},'
                         f'"Rentable dès "&FIXED(100*{taux_bas},2)&" %",{t})))')

    f = f"'{SCE}'!"
    moy = (f"SUMPRODUCT({f}$F$5:$F$13,{f}$K$5:$K$13*({f}$L$5:$L$13=Palier_vise)-{f}$G$5:$G$13*({f}$H$5:$H$13=Palier_vise))")
    cen = f"{f}$K$9*({f}$L$9=Palier_vise)-{f}$G$9*({f}$H$9=Palier_vise)"
    tous = origine("Rang_prix_vise", "Rang_prix_concurrent", "Rang_volume", "Rang_deplace", "Rang_paliers", "Rang_hypotheses")
    lignes = [
        (9, "Gain moyen de l'effort", ok.format(f"{f}O14"), USD, '="Moyenne des 9 cas, chacun pesé par sa probabilité."&IF(Prix_estimes," Au prix saisi seulement : un prix est estimé.","")'),
        (10, "Remise minimale à négocier", remise(f"{f}$O$14", moy), PC2,
         '="Taux total du palier visé, sur tous les achats de l\'année. "&Nom_vise&" propose "&FIXED(100*Remise_visee,2)&" % ; palier en dessous : "&FIXED(100*INDEX(Remises,Palier_vise),2)&" %."&IF(Prix_estimes," Au prix saisi seulement : un prix est estimé.","")'),
        (11, "Dans ce gain : remise en plus", ok.format(f"SUMPRODUCT({f}F5:F13,{f}K5:K13*{f}M5:M13-{f}G5:G13*{f}I5:I13)"), USD,
         "Tous paliers confondus : l'effort peut aussi faire gagner un palier plus bas (exemple : cas 1 de l'onglet Scénarios)."),
        (12, "Dans ce gain : surcoût d'achat", ok.format(f"SUMPRODUCT({f}F5:F13,1+{f}E5:E13)*Volume_deplace*(Prix_vise-Prix_concurrent)"),
         USD, "=\"Écart de prix entre \"&Nom_vise&\" et \"&Nom_concurrent&\" sur les unités déplacées. Négatif : \"&Nom_vise&\" est moins cher.\""),
        (13, "Chances d'atteindre le palier avec l'effort", ok.format(f"{f}Q14"), PC, "Somme des probabilités des cas où le seuil est atteint."),
        (14, "Chances d'atteindre le palier sans effort", ok.format(f"{f}P14"), PC, "Si elles sont égales aux précédentes, l'effort n'aide pas à atteindre ce palier. Il peut rester rentable autrement."),
        (15, "Pire des 9 cas", ok.format(f"MIN({f}O5:O13)"), USD, '="L\'effort fait perdre de l\'argent "&FIXED(100*SUMPRODUCT(\'Scénarios\'!F5:F13,--(\'Scénarios\'!O5:O13<-0.005)),1)&" fois sur 100."'),
        (16, "Gain moyen si les prix estimés sont défavorables", ok.format(f'IF(Prix_estimes,MIN({f}K22:L32),"Sans objet")'), USD, "Utile seulement si un prix est estimé."),
        (17, "Gain moyen si les prix estimés sont favorables", ok.format(f'IF(Prix_estimes,MAX({f}K22:L32),"Sans objet")'), USD, "Utile seulement si un prix est estimé."),
        (18, "Prix du concurrent sous lequel l'effort n'est plus rentable", ok.format("IF(Volume_deplace=0,\"Sans objet\",Prix_concurrent-"
         f"{f}O14/(Volume_deplace*SUMPRODUCT({f}F5:F13,1+{f}E5:E13)))"), UNITE,
         "=\"En moyenne sur les 9 cas, si \"&Nom_concurrent&\" baisse seul son prix et que \"&Nom_vise&\" garde le sien.\"")]
    for r, t, x, fmt, lecture in lignes:
        fort = {"bold": True, "font_size": 12} if r in (9, 10) else {}
        s.met(f"A{r}", t, **CADRE, **fort)
        s.met(f"B{r}", x, num_format=fmt, align="center", **CADRE, **fort)
        s.met(f"C{r}", tous, align="center", font_size=9, **CADRE)
        s.met(f"D{r}", lecture, font_color=GRIS, **CADRE)
    s.section(20, "Pour information : si tout se passe exactement comme prévu")
    s.entete(21, ["", "Valeur", "Origine", "Comment le lire"])
    for r, t, x, fmt, lecture in (
            (22, "Coût net sans effort", ok.format(f"{f}J9"), USD, "Achats chez le fournisseur visé, remise déduite, plus les seules unités à déplacer chez le concurrent."),
            (23, "Coût net avec effort", ok.format(f"{f}N9"), USD, "Même quantité totale, mais les unités déplacées sont chez le fournisseur visé."),
            (24, "Gain", ok.format(f"{f}O9"), USD, "Ce que l'on gagnerait si tout se passait comme prévu. La réponse n'utilise pas ce chiffre."),
            (25, "Équilibre dans le cas prévu : remise", remise(f"{f}$O$9", cen), PC2,
             "Ne pas l'utiliser pour négocier : elle ignore les 8 autres cas. Prenez « Remise minimale à négocier »."),
            (26, "Équilibre dans le cas prévu : prix du concurrent", ok.format('IF(Volume_deplace=0,"Sans objet",Prix_concurrent-'
             f'{f}O9/Volume_deplace)'), UNITE, "Même idée : ce prix ignore les 8 autres cas.")):
        s.met(f"A{r}", t, **CADRE)
        s.met(f"B{r}", x, num_format=fmt, align="center", **CADRE)
        s.met(f"C{r}", tous, align="center", font_size=9, **CADRE)
        s.met(f"D{r}", lecture, font_color=GRIS, **CADRE)
    s.section(28, "La règle exacte, appliquée dans cet ordre")
    s.entete(29, ["Réponse", "S'applique ici ?", "", "Règle"])
    regles = [("Erreur de saisie", "Un contrôle de saisie échoue (onglet Contrôles)."),
              ("Oui", "Pour TOUS les prix testés : gain moyen supérieur à 0 $ ET l'effort augmente les chances d'atteindre le palier visé."),
              ("Non pour le palier, mais rentable autrement", "Pour AUCUN prix testé, ces deux conditions ne sont réunies, mais le gain moyen est positif pour TOUS."),
              ("Non", "Pour AUCUN prix testé, ces deux conditions ne sont réunies, et le gain moyen n'est pas toujours positif."),
              ("On ne peut pas conclure : demander un devis", ("Elles le sont pour certains prix testés et pas pour d'autres. "
               "Possible seulement si un prix est estimé."))]
    for i, (n, t) in enumerate(regles):
        r = 30 + i
        s.met(f"A{r}", n, bold=True, **CADRE)
        s.met(f"B{r}", f'=IF(LEFT($A$5,8)="{n[:8]}","◄ oui","")', align="center", bold=True, **CADRE)
        s.met(f"C{r}", None, **CADRE)
        s.met(f"D{r}", t, text_wrap=True, **CADRE)
        s.ws.set_row(r - 1, 20)
    s.met("A35", "Prix testés : le prix saisi s'il est ferme. S'il est estimé : le bas et le haut de sa fourchette pour le concurrent, "
          "et 11 prix répartis entre les deux pour le fournisseur visé (onglet Scénarios).", font_color=GRIS)
    s.met("A36", "Limite : les probabilités sont des hypothèses saisies par l'acheteur. La réponse ne vaut que ce qu'elles valent.",
          font_color=GRIS)
    s.met("A37", "Hypothèse sur les prix : dans les 9 cas, les prix des deux fournisseurs bougent ensemble, du même pourcentage. "
          "Si le concurrent baisse seul, comparez son prix à « Prix du concurrent sous lequel l'effort n'est plus rentable ».", font_color=GRIS)
    s.met("A38", "Hypothèse sur les volumes : le volume déplacé reste fixe quand la demande change.", font_color=GRIS)
    s.met("A39", "Non compté : une remise que vous perdriez chez le concurrent en lui achetant moins. Vérifiez-la à part.", font_color=GRIS)


def _contrats(wb, v):
    s = Feuille(wb, CON, v, [22, 10, 18, 14, 18, 14, 18, 14, 14, 16, 16])
    s.titre("Contrats : lesquels examiner ?", "Un aide-mémoire pour repérer les contrats proches d'un seuil. "
            "Il n'alimente pas les autres onglets : recopiez à la main le contrat à étudier. Fournisseurs et montants inventés.")
    s.met("A4", "Un contrat est « proche » s'il manque moins de")
    s.saisie("E4", 0.15, {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1,
                          "error_message": "Entre 0 % et 100 %."}, num_format=PC)
    s.met("F4", "des achats prévus.")
    s.entete(6, ["Fournisseur", "Année", "Achats prévus", "Remise actuelle", "Prochain seuil", "Remise à ce seuil",
                 "Montant manquant", "Manque en %", "Situation", "Origine des saisies", "Origine du calcul"])
    s.ws.set_row(5, 30)
    lignes = [("Alpha", 900000, 0.02, 1000000, 0.03), ("Bêta", 460000, 0.0, 800000, 0.02),
              ("Gamma", 512000, 0.0, 500000, 0.02), ("Delta", 1180000, 0.03, 1250000, 0.05)] + [(None,) * 5] * 6
    pos = {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1e12, "error_message": "Un montant positif."}
    taux = {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 0.9999, "error_message": "Entre 0 % et 100 %."}
    for i, (n, a, t0, sl, t1) in enumerate(lignes):
        r = 7 + i
        s.saisie(f"A{r}", n, align="left")
        s.saisie(f"B{r}", "Année 1" if n else None)
        s.saisie(f"C{r}", a, pos, num_format=USD)
        s.saisie(f"D{r}", t0, taux, num_format=PC2)
        s.saisie(f"E{r}", sl, pos, num_format=USD)
        s.saisie(f"F{r}", t1, taux, num_format=PC2)
        s.met(f"G{r}", f'=IF(COUNT(C{r},E{r})<2,"",MAX(0,E{r}-C{r}))', num_format=USD, align="center", **CADRE)
        s.met(f"H{r}", f'=IF(OR(G{r}="",C{r}=0),"",G{r}/C{r})', num_format="0.0%", align="center", **CADRE)
        s.met(f"I{r}", f'=IF(G{r}="","",IF(G{r}=0,"Atteint",IF(H{r}="","Loin",IF(H{r}<=$E$4,"Proche","Loin"))))',
              align="center", bold=True, **CADRE)
        s.saisie(f"J{r}", "SIMULÉ" if n else None, {"validate": "list", "source": "=Origines",
                                                   "error_message": "Choisissez une origine dans la liste."})
        s.met(f"K{r}", f'=IF(G{r}="","",IFERROR(INDEX(Origines,MIN(MATCH(J{r},Origines,0),4)),"à choisir"))', align="center", **CADRE)
    s.ws.conditional_format("I7:I16", {"type": "cell", "criteria": "==", "value": '"Proche"',
                                       "format": wb.add_format({"bg_color": "#FCE4B6"})})
    s.met("A18", "Contrat « proche » : reportez ses chiffres dans l'onglet Paramètres, puis lisez l'onglet Décision.", bold=True)


def _controles(wb, v, exemple):
    s = Feuille(wb, VER, v, [78, 20, 20, 14, 14, 14], GRIS)
    s.titre("Contrôles", "Si une saisie est impossible ou incomplète, l'onglet Décision n'affiche aucune réponse.")
    s.section(4, "Saisies")
    s.entete(5, ["Contrôle", "Résultat"])
    p = f"'{PAR}'!"
    tri = ",".join(f'IF({p}B{r}="",{p}C{r}="",AND(ISNUMBER({p}B{r}),ISNUMBER({p}B{r - 1}),N({p}B{r})>N({p}B{r - 1})))' for r in PALIERS)
    tx = ",".join(f'IF({p}B{r}="",TRUE,AND(ISNUMBER({p}C{r}),N({p}C{r})>=N({p}C{r - 1}),N({p}C{r})<1))' for r in PALIERS)

    def probas(z):
        a, b = z[0], z[-1]
        return (f"AND(COUNT({p}C{a}:C{b})=3,MIN({p}C{a}:C{b})>=0,ABS(SUM({p}C{a}:C{b})-1)<0.000001,"
                f"COUNT({p}B{a}:B{b})=3,N({p}B{a})<=0,N({p}B{a})>-1,N({p}B{b})>=0)")
    tests = [("Les deux noms sont remplis", f'AND({p}B6<>"",{p}C6<>"")'),
             ("Les deux prix sont positifs", f"AND(COUNT({p}B7:C7)=2,MIN({p}B7:C7)>0)"),
             ("Chaque prix est « Ferme » ou « Estimé »", f"AND(COUNTIF(Natures,{p}B8)=1,COUNTIF(Natures,{p}C8)=1)"),
             ("Les volumes sont remplis et positifs ou nuls", f"AND(COUNT({p}B17:B18)=2,MIN({p}B17:B18)>=0)"),
             ("Au moins un palier, seuils du plus petit au plus grand, sans ligne vide au milieu", f"AND(ISNUMBER({p}B24),{tri})"),
             ("Les remises augmentent avec les paliers et restent sous 100 %", f"AND({tx})"),
             ("Le palier visé existe", f"AND(ISNUMBER({p}B29),N({p}B29)>=1,N({p}B29)<=COUNT({p}B24:B27),N({p}B29)=INT(N({p}B29)))"),
             ("Volume : probabilités entre 0 et 100 %, total de 100 %, écarts possibles", probas(VOLUMES)),
             ("Prix : probabilités entre 0 et 100 %, total de 100 %, écarts possibles", probas(PRIX)),
             ("Les 9 probabilités totalisent 100 %", f"ABS('{SCE}'!F14-1)<0.000001"),
             ("Chaque saisie a une origine", "ISNUMBER(Rang_prix_vise+Rang_prix_concurrent+Rang_volume+Rang_deplace+Rang_paliers)"),
             ("Aucune erreur de calcul dans l'onglet Scénarios", f"SUMPRODUCT(--ISERROR('{SCE}'!D5:R14))+SUMPRODUCT(--ISERROR('{SCE}'!A22:O32))=0")]
    for i, (t, x) in enumerate(tests):
        s.met(f"A{6 + i}", t, **CADRE)
        s.met(f"B{6 + i}", f'=IF(IFERROR({x},FALSE),"OK","ERREUR")', align="center", bold=True, **CADRE)
    fin = 5 + len(tests)
    s.met(f"A{fin + 1}", "Toutes les saisies sont correctes", bold=True, bg_color="#EAF1F8", **CADRE)
    s.met(f"B{fin + 1}", f'=COUNTIF(B6:B{fin},"OK")={len(tests)}', bold=True, align="center", bg_color="#EAF1F8", **CADRE)
    s.ws.conditional_format(f"B6:B{fin}", {"type": "cell", "criteria": "==", "value": '"ERREUR"',
                                          "format": wb.add_format({"bg_color": "#B3261E", "font_color": "white"})})
    wb.define_name("Saisie_ok", f"='{VER}'!$B${fin + 1}")
    d = fin + 4
    s.section(d - 1, "Exemple Alpha / Bêta : Excel contre un calcul Python séparé")
    s.entete(d, ["Résultat", "Excel", "Calcul séparé (Python)", "Écart", "Statut", "Origine"])
    q, a, b = f"'{DEC}'!", f"'{SCE}'!", exemple
    compare = [("Coût net sans effort, cas central", f"={q}B22", b["centre_sans"], USD), ("Coût net avec effort, cas central", f"={q}B23", b["centre_avec"], USD),
               ("Gain, cas central", f"={q}B24", b["centre_gain"], USD), ("Remise minimale, cas central", f"={q}B25", b["remise_min_centre"], "0.0000%"),
               ("Gain moyen", f"={q}B9", b["gain_moyen"], UNITE), ("Remise minimale, 9 cas", f"={q}B10", b["remise_min"], "0.0000%"),
               ("Chances avec l'effort", f"={q}B13", b["chance_avec"], PC), ("Pire cas", f"={q}B15", b["pire"], UNITE)]
    compare += [(f"Gain du cas {i + 1}", f"={a}O{r}", b["lignes"][i]["gain"], UNITE) for i, r in enumerate(CAS)]
    s.ws.set_row(d - 1, 18)
    nums = [(f"{p}{x['cellule']}", x["valeur"]) for x in saisies(sim.EXEMPLE) if not isinstance(x["valeur"], str)]
    meme = ",".join(f'{c}=""' if n is None else f"{c}={n!r}" for c, n in nums)
    nat = f'{p}B8="Ferme",{p}C8="Ferme"'
    s.met(f"A{d + 1}", "Les saisies sont celles de l'exemple", **CADRE)
    s.met(f"B{d + 1}", f"=IFERROR(AND({meme},{nat}),FALSE)", align="center", **CADRE)
    for i, (t, x, py, fmt) in enumerate(compare):
        r = d + 2 + i
        s.met(f"A{r}", t, **CADRE)
        s.met(f"B{r}", x, num_format=fmt, align="center", **CADRE)
        s.met(f"C{r}", py, num_format=fmt, align="center", **CADRE)
        s.met(f"D{r}", f'=IF($B${d + 1},ABS(B{r}-C{r}),"")', num_format="0.0000", align="center", **CADRE)
        s.met(f"E{r}", f'=IF($B${d + 1},IF(D{r}<={"0.000001" if "%" in fmt else "0.01"},"OK","ERREUR"),"sans objet")',
              align="center", bold=True, **CADRE)
        s.met(f"F{r}", "SIMULÉ", align="center", **CADRE)
    s.met(f"A{d + 2 + len(compare)}", "Dès que vous changez une saisie, la comparaison devient « sans objet » : Python n'a calculé que l'exemple.",
          font_color=GRIS)


NOMS = {"Nom_vise": f"='{PAR}'!$B$6", "Nom_concurrent": f"='{PAR}'!$C$6", "Prix_vise": f"='{PAR}'!$B$7",
        "Prix_concurrent": f"='{PAR}'!$C$7", "Prix_vise_bas": f"='{PAR}'!$B$10", "Prix_vise_haut": f"='{PAR}'!$B$11",
        "Prix_concurrent_bas": f"='{PAR}'!$C$10", "Prix_concurrent_haut": f"='{PAR}'!$C$11",
        "Volume_prevu": f"='{PAR}'!$B$17", "Volume_deplace": f"='{PAR}'!$B$18", "Palier_vise": f"='{PAR}'!$B$29",
        "Seuils": f"='{PAR}'!$D$23:$D$27", "Remises": f"='{PAR}'!$E$23:$E$27",
        "Seuil_vise": f"=INDEX('{PAR}'!$D$23:$D$27,'{PAR}'!$B$29+1)", "Remise_visee": f"=INDEX('{PAR}'!$E$23:$E$27,'{PAR}'!$B$29+1)",
        "Paliers_remplis": f"='{PAR}'!$A$24:INDEX('{PAR}'!$A$24:$A$27,MAX(1,COUNT('{PAR}'!$B$24:$B$27)))",
        "Prix_estimes": f"=OR('{PAR}'!$B$8=\"Estimé\",'{PAR}'!$C$8=\"Estimé\")", "Exemple_intact": f"='{VER}'!$B$22",
        "Origines": f"={LIS}!$A$5:$A$9", "Natures": f"={LIS}!$E$5:$E$6", "Ecart_prix": f"={LIS}!$B$13",
        "Rang_prix_vise": f"=MATCH('{PAR}'!$B$13,{LIS}!$A$5:$A$9,0)", "Rang_prix_concurrent": f"=MATCH('{PAR}'!$C$13,{LIS}!$A$5:$A$9,0)",
        "Rang_volume": f"=MATCH('{PAR}'!$C$17,{LIS}!$A$5:$A$9,0)", "Rang_deplace": f"=MATCH('{PAR}'!$C$18,{LIS}!$A$5:$A$9,0)",
        "Rang_paliers": f"=MATCH('{PAR}'!$B$28,{LIS}!$A$5:$A$9,0)", "Rang_hypotheses": f"=MATCH('{PAR}'!$D$33,{LIS}!$A$5:$A$9,0)",
        "Rapporte_au_pire": f"='{SCE}'!$N$22:$N$32", "Rapporte_au_mieux": f"='{SCE}'!$O$22:$O$32",
        "Chance_en_plus": f"='{SCE}'!$M$22:$M$32"}


def ecrire(fichier, valeurs):
    wb = Classeur(str(fichier))
    wb.set_properties({"title": "Simulateur de renouvellement", "author": "RebateGuard", "created": datetime.datetime(2026, 12, 29),
                       "comments": "Exemple entièrement synthétique"})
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
    """Deux passages : le second enregistre les valeurs qu'Excel vient de calculer."""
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
