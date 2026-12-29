"""Le classeur public, ouvert et recalculé par Excel, comparé au calcul Python écrit à part."""

import re
import shutil
import subprocess
import zipfile

import pytest
from openpyxl import load_workbook

from rebateguard import classeur as cl
from rebateguard import simulateur as sim

UN = [(1000000, 0.03)]
EXACT = {"volumes": [(0, 0.25), (0, 0.5), (0, 0.25)], "prix": [(0, 0.3), (0, 0.5), (0, 0.2)]}
CAS = {
    "exemple": sim.cas(),
    "remise minimale du cas central": sim.cas(paliers=[(800000, 0.02), (1000000, 0.03 - 9000 / 1050000)]),
    "remise minimale des 9 cas": sim.cas(paliers=[(800000, 0.02), (1000000, 0.03 - 7240.65 / 755460)]),
    **{f"palier {n}, {q}": sim.cas(vise=n, volume=v, **EXACT) for n, s in ((1, 800000), (2, 1000000))
       for q, v in (("juste avant", s / 10 - 15000 - 0.01), ("au seuil", s / 10 - 15000), ("juste après", s / 10 - 15000 + 0.01))},
    "volume nul": sim.cas(volume=0), "aucun effort": sim.cas(deplace=0),
    "un seul palier": sim.cas(paliers=UN, vise=1),
    "quatre paliers, troisième visé": sim.cas(paliers=[(500000, 0.01), (800000, 0.02), (1000000, 0.03), (1100000, 0.05)], vise=3),
    "concurrent moins cher": sim.cas(prix_c=8.0), "concurrent plus cher": sim.cas(prix_c=10.5),
    "concurrent plus cher, palier hors d'atteinte": sim.cas(prix_c=10.5, volume=50000),
    "palier déjà atteint": sim.cas(volume=200000), "palier déjà atteint, écart de prix": sim.cas(volume=200000, prix_c=9.9),
    "palier plus bas préservé": sim.cas(volume=70000), "estimé, palier hors d'atteinte": sim.cas(volume=50000, nature_c="Estimé"),
    "prix du concurrent estimé": sim.cas(nature_c="Estimé"),
    "prix du concurrent estimé, toujours oui": sim.cas(nature_c="Estimé", prix_c=13.0),
    "prix du concurrent estimé, toujours non": sim.cas(nature_c="Estimé", prix_c=7.0),
    "prix du fournisseur estimé": sim.cas(nature_f="Estimé"),
    "les deux prix estimés": sim.cas(nature_f="Estimé", nature_c="Estimé"),
}
REPONSES = {"exemple": sim.OUI, "volume nul": sim.NON, "aucun effort": sim.NON, "concurrent moins cher": sim.NON,
            "concurrent plus cher": sim.OUI, "concurrent plus cher, palier hors d'atteinte": sim.AUTRE,
            "palier déjà atteint": sim.NON, "palier plus bas préservé": sim.AUTRE, "palier déjà atteint, écart de prix": sim.AUTRE,
            "estimé, palier hors d'atteinte": sim.NON, "prix du concurrent estimé": sim.INCERTAIN,
            "prix du concurrent estimé, toujours oui": sim.OUI, "prix du concurrent estimé, toujours non": sim.NON}
# Saisies impossibles : cellule de Paramètres, valeur, refusée dès la frappe ?
REFUS = {"prix négatif": ("B7", -1, True), "prix en texte": ("C7", "abc", True), "prix vide": ("B7", None, False),
         "volume négatif": ("B17", -5, True), "seuils non triés": ("B25", 700000, True),
         "seuil sans remise": ("C25", None, False), "remise décroissante": ("C25", 0.01, True),
         "remise de 100 %": ("C25", 1, True), "palier vide visé": ("B29", 3, True),
         "somme des probabilités": ("C33", 0.30, False), "probabilité négative": ("C41", -0.1, True),
         "écart de volume impossible": ("B33", -1.5, True), "nature inconnue": ("B8", "Peut-être", True),
         "origine inconnue": ("C17", "SÛR", True), "nom vide": ("B6", None, False)}
ORIGINES = {"tout observé sauf les probabilités": {"B9": "OBSERVÉ", "C9": "OBSERVÉ", "C17": "PRÉDIT", "C18": "OBSERVÉ", "B28": "OBSERVÉ"}}


# Deux totaux faux (125 % et 80 %) dont le produit vaut pourtant 100 %
COMPENSES = {"C33": 0.25, "C34": 0.5, "C35": 0.5, "C40": 0.3, "C41": 0.3, "C42": 0.2}


@pytest.fixture(scope="session")
def excel():
    if not shutil.which("pwsh"):
        pytest.skip("PowerShell absent : classeur non vérifié dans Excel")
    test = subprocess.run(["pwsh", "-NoProfile", "-Command", "[bool][type]::GetTypeFromProgID('Excel.Application')"],
                          capture_output=True, text=True, check=False)
    if "True" not in test.stdout:
        pytest.skip("Excel absent : classeur non vérifié dans Excel")
    demandes = [{"nom": n, "saisies": cl.saisies(e)} for n, e in CAS.items()]
    demandes += [{"nom": n, "saisies": [{"feuille": cl.PAR, "cellule": c, "valeur": v}]} for n, (c, v, _) in REFUS.items()]
    demandes += [{"nom": n, "saisies": [{"feuille": cl.PAR, "cellule": c, "valeur": v} for c, v in d.items()]}
                 for n, d in [*ORIGINES.items(), ("totaux compensés", COMPENSES)]]
    return {r["nom"]: r for r in cl.executer(demandes)}


@pytest.fixture(scope="session")
def formules():
    return load_workbook(cl.FICHIER)


@pytest.mark.parametrize("nom", CAS)
def test_excel_egal_python(excel, nom):
    f, p = excel[nom]["feuilles"], sim.calculer(CAS[nom])
    d, s = f[cl.DEC], f[cl.SCE]
    assert not [(n, c, x) for n, z in f.items() for c, x in z.items() if isinstance(x, str) and x.startswith("ERREUR")]
    assert d["A5"] == p["reponse"]
    for cel, cle in (("B9", "gain_moyen"), ("B13", "chance_avec"), ("B14", "chance_sans"), ("B15", "pire"),
                     ("B22", "centre_sans"), ("B23", "centre_avec"), ("B24", "centre_gain")):
        assert d[cel] == pytest.approx(p[cle], abs=0.01), cle
    if "Estimé" in (CAS[nom]["nature_f"], CAS[nom]["nature_c"]):
        assert (d["B16"], d["B17"]) == pytest.approx((p["gain_bas"], p["gain_haut"]), abs=0.01)
    else:
        assert d["B16"] == d["B17"] == "Sans objet"
    assert d["B11"] - d["B12"] == pytest.approx(d["B9"], abs=0.02)
    for i, r in enumerate(cl.CAS):
        z = p["lignes"][i]
        for col, cle in zip("FGHJKLNO", ("proba", "sans", "palier_sans", "net_sans", "avec", "palier_avec", "net_avec", "gain")):
            assert s[f"{col}{r}"] == pytest.approx(z[cle], abs=0.01), (i, cle)
        assert s[f"U{r}"] == sim.origine_du_gain(z, CAS[nom]["vise"])
        assert (s[f"S{r}"], s[f"T{r}"]) == pytest.approx((z["part_palier"], z["part_prix"]), abs=0.01)
    for cel, cle in (("B18", "equilibre_c"), ("B26", "equilibre_c_centre")):
        assert d[cel] == ("Sans objet" if p[cle] is None else pytest.approx(p[cle], abs=1e-6))
    assert sum(d.get(f"B{r}", "") == "◄ oui" for r in range(30, 35)) == 1
    assert s["F14"] == pytest.approx(1)
    for cel, cle in (("B10", "remise_min"), ("B25", "remise_min_centre")):
        t, bas = p[cle], [0, *[x for _, x in CAS[nom]["paliers"]]][CAS[nom]["vise"] - 1]
        if t is None:
            assert d[cel] == "Non calculable"
        elif t <= bas:
            assert d[cel].startswith("Rentable dès")
        else:
            assert d[cel] == pytest.approx(t, abs=1e-6)


def test_valeurs_attendues_a_la_main(excel):
    d = excel["exemple"]["feuilles"][cl.DEC]
    assert (d["B22"], d["B23"], d["B24"]) == pytest.approx((1027500, 1018500, 9000))
    assert round(d["B25"], 4) == 0.0214 and round(d["B9"]) == 7241 and round(d["B15"]) == -1530
    gains = [excel["exemple"]["feuilles"][cl.SCE][f"O{r}"] for r in cl.CAS]
    assert gains == pytest.approx([14259, -1500, -1530, 8730, 9000, 9180, 9603, 9900, 0], abs=0.01)
    assert round(d["B18"], 4) == 9.2149 and round(d["B26"], 2) == 9.10
    assert [excel["exemple"]["feuilles"][cl.SCE][f"U{r}"] for r in cl.CAS] == [
        "Palier inférieur préservé", "Perte", "Perte", *["Palier visé"] * 5, "Aucun effet"]
    assert excel["remise minimale du cas central"]["feuilles"][cl.DEC]["B24"] == pytest.approx(0, abs=0.01)
    assert excel["remise minimale des 9 cas"]["feuilles"][cl.DEC]["B9"] == pytest.approx(0, abs=0.01)


@pytest.mark.parametrize("nom", REPONSES)
def test_reponse_attendue(excel, nom):
    assert excel[nom]["feuilles"][cl.DEC]["A5"] == REPONSES[nom]


@pytest.mark.parametrize("n", (1, 2))
def test_seuil_exact_compte_comme_atteint(excel, n):
    atteint = [excel[f"palier {n}, {q}"]["feuilles"][cl.SCE]["L9"] for q in ("juste avant", "au seuil", "juste après")]
    assert atteint == [n - 1, n, n]


@pytest.mark.parametrize("nom", REFUS)
def test_saisie_impossible(excel, nom):
    r = excel[nom]
    assert r["feuilles"][cl.DEC]["A5"].startswith("Erreur de saisie")
    assert r["feuilles"][cl.DEC]["A6"].startswith("À corriger dans l'onglet Paramètres : ")
    assert r["feuilles"][cl.DEC]["B9"] == "-"
    if REFUS[nom][2]:
        assert r["valide"] == [False], "Excel aurait dû refuser cette valeur"


def test_totaux_faux_qui_se_compensent(excel):
    f = excel["totaux compensés"]["feuilles"]
    assert f[cl.SCE]["F14"] == pytest.approx(1) and f[cl.DEC]["A5"].startswith("Erreur de saisie")


def test_saisies_de_l_exemple_acceptees(excel):
    assert all(v for v, s in zip(excel["exemple"]["valide"], cl.saisies(sim.EXEMPLE)) if s["valeur"] is not None)


def test_controles_du_classeur(excel):
    v = excel["exemple"]["feuilles"][cl.VER]
    assert v["B18"] is True and v["B22"] is True
    assert [v[f"E{r}"] for r in range(23, 40)] == ["OK"] * 17
    autre = excel["volume nul"]["feuilles"][cl.VER]
    assert autre["B22"] is False and autre["E23"] == "sans objet"


def _feuilles_lues(wb, onglet, cellule, vus):
    """Remonte toutes les cellules de saisie dont dépend une cellule, en lisant les formules."""
    if (onglet, cellule) in vus:
        return
    vus.add((onglet, cellule))
    x = wb[onglet][cellule].value
    if not (isinstance(x, str) and x.startswith("=")):
        return
    x = re.sub(r'"[^"]*"', "", x)
    for nom in cl.NOMS:
        x = re.sub(rf"\b{nom}\b", cl.NOMS[nom][1:], x)
    for f, a, b in re.findall(r"(?:'([^']+)'|\b(?:Listes))?!?(\$?[A-Z]\$?\d+)(?::(\$?[A-Z]\$?\d+))?", x):
        a, b = a.replace("$", ""), (b or a).replace("$", "")
        for c in range(ord(a[0]), ord(b[0]) + 1):
            for r in range(int(a[1:]), int(b[1:]) + 1):
                _feuilles_lues(wb, f or (cl.LIS if f"{cl.LIS}!" in x and not f and onglet != cl.SCE else onglet), f"{chr(c)}{r}", vus)


def _rang_attendu(wb, valeurs, onglet, cellule):
    """Origine la plus fragile parmi les saisies lues, sans utiliser les colonnes Origine du classeur."""
    source = {"B7": "B9", "C7": "C9", "B17": "C17", "B18": "C18", "B29": None}
    source |= {f"{c}{r}": "B28" for c in "BC" for r in cl.PALIERS}
    source |= {f"{c}{r}": "SIMULÉ" for c in "BC" for z in (cl.VOLUMES, cl.PRIX) for r in z}
    vus = set()
    _feuilles_lues(wb, onglet, cellule, vus)
    rangs = [4]
    for f, c in vus:
        o = source.get(c) if f == cl.PAR else None
        if o:
            rangs.append(cl.ORIGINES.index(o if o == "SIMULÉ" else valeurs[cl.PAR][o]) + 1)
        if f == cl.PAR and c in ("B8", "C8") and valeurs[cl.PAR][c] == "Estimé":
            rangs.append(2)
    return cl.ORIGINES[min(rangs) - 1]


def _etiquettes(valeurs):
    d, s = valeurs[cl.DEC], valeurs[cl.SCE]
    return ([(cl.DEC, f"B{r}", d[f"C{r}"]) for r in [*range(9, 19), *range(22, 26)]]
            + [(cl.SCE, f"O{r}", s[f"R{r}"]) for r in cl.CAS] + [(cl.SCE, f"K{r}", s[f"P{r}"]) for r in cl.NIV])


@pytest.mark.parametrize("nom", ["exemple", "prix du concurrent estimé", *ORIGINES])
def test_provenance_la_plus_fragile(excel, formules, nom):
    v = excel[nom]["feuilles"]
    faux = [(f, c, o) for f, c, o in _etiquettes(v) if o != _rang_attendu(formules, v, f, c)]
    assert not faux
    # Une fausse étiquette posée exprès doit être vue
    v[cl.DEC]["C9"] = "OBSERVÉ"
    assert [(f, c) for f, c, o in _etiquettes(v) if o != _rang_attendu(formules, v, f, c)] == [(cl.DEC, "B9")]
    v[cl.DEC]["C9"] = "SIMULÉ"


def test_prix_estime_au_mieux_predit(excel):
    p = excel["prix du concurrent estimé"]["feuilles"][cl.PAR]
    assert (p["C10"], p["C11"], p["C12"]) == pytest.approx((7.76, 11.64, 0.2))
    assert excel["tout observé sauf les probabilités"]["feuilles"][cl.PAR]["C13"] == "OBSERVÉ"


def test_fichier_public_propre(formules):
    """Ni macro, ni lien externe, ni aléatoire, ni fonction récente, ni donnée personnelle. Seules les saisies s'ouvrent."""
    with zipfile.ZipFile(cl.FICHIER) as z:
        noms, texte = z.namelist(), "".join(z.read(n).decode("utf-8") for n in z.namelist() if n.endswith((".xml", ".rels")))
    assert not [n for n in noms if "vba" in n.lower() or "externalLink" in n]
    assert not re.search(r"\bRAND|_xlfn|XLOOKUP|\bLET\(|OFFSET\(|INDIRECT\(|TargetMode=\"External\"", texte)
    assert not re.search(r"(?i)users\\|private-user|private-name|@yahoo", texte)
    for ws in formules:
        assert ws.protection.sheet and not ws.protection.password
        for ligne in ws.iter_rows():
            for c in ligne:
                jaune = c.fill.fgColor.rgb == "FF" + cl.SAISIE[1:]
                assert jaune == (not c.protection.locked), (ws.title, c.coordinate)
                assert not (jaune and str(c.value).startswith("="))


def test_valeurs_enregistrees_dans_le_fichier():
    d = load_workbook(cl.FICHIER, data_only=True)[cl.DEC]
    assert d["A5"].value == sim.OUI and d["B24"].value == pytest.approx(9000)


def test_exemple_signale_puis_efface(excel):
    assert excel["exemple"]["feuilles"][cl.DEC]["A2"].startswith("EXEMPLE INVENTÉ")
    assert excel["volume nul"]["feuilles"][cl.DEC]["A2"].startswith("Réponse calculée")
    assert excel["palier vide visé"]["feuilles"][cl.PAR]["C29"].startswith("ERREUR")


def test_chaque_saisie_a_une_aide(formules):
    ws = formules[cl.PAR]
    aides = {c for v in ws.data_validations.dataValidation if v.prompt for z in v.sqref.ranges for c in [z.coord]}
    assert not [c.coordinate for ligne in ws.iter_rows() for c in ligne if not c.protection.locked and c.coordinate not in aides]


def test_aucune_mesure_reelle():
    """Ni les coefficients d'erreur mesurés en 2B, ni leurs 145 observations, ni le nom de la source."""
    for valeurs in (False, True):
        for ws in load_workbook(cl.FICHIER, data_only=valeurs):
            for c in (c for ligne in ws.iter_rows() for c in ligne if c.value is not None):
                assert c.value != 145 and not re.search(r"0[.,]82[12]|1[.,]19[34]|\b145\b|USAID|SCMS", str(c.value)), (ws.title, c.coordinate)
