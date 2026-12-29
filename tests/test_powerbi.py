"""Le modèle Power BI, chargé dans le vrai moteur, comparé à un calcul pandas écrit à part."""

import json
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from rebateguard import analyses as an
from rebateguard import donnees as dn
from rebateguard import powerbi as pb

MOTEUR = Path(r"C:\Program Files\Microsoft Power BI Desktop\bin\msmdsrv.exe")
CENT = 0.01
ANNUELLES = ["Achats", "Variation", "Effet prix", "Effet volume", "Effet mix", "Effet produits nouveaux",
             "Effet produits arrêtés", "Effet prix symboliques", "Écart prix-volume-mix", "Concentration", "Part du premier fabricant",
             "Part à fabricant unique", "Lignes livrées", "Dont changement de fabricant"]
CONTRAT = ["Achats", "Part du fabricant", "Achats du contrat", "Prochain seuil", "Montant manquant", "Manque en %", "Remise actuelle",
           "Remise au prochain seuil", "Situation"]
RETARD = ["Lignes livrées", "Retard médian (jours)", "Part en retard", "Rang de retard"]


def _dax(axes, mesures):
    return "EVALUATE SUMMARIZECOLUMNS(" + ", ".join(axes + [f'"{m}", [{m}]' for m in mesures]) + ")"


TOTAUX = ('EVALUATE ROW("achats", [Achats], "tous", CALCULATE([Achats], REMOVEFILTERS()), "tous pays", CALCULATE([Achats], ALL(Pays)), '
          '"brut", SUMX(ALL(Livraisons), Livraisons[Valeur]), "lignes", COUNTROWS(ALL(Livraisons)), "pays", COUNTROWS(ALL(Pays)), '
          '"paliers", COUNTROWS(ALL(Paliers)), "seuils", SUMX(ALL(Paliers), Paliers[Seuil]), "etude", COUNTROWS(ALL(Resultats)), '
          '"acces", COUNTROWS(ALL(Acces)), "contrats", SUMX(CROSSJOIN(ALL(Fabricants), VALUES(Dates[Année])), [Achats du contrat]), '
          '"manquant", SUMX(CROSSJOIN(ALL(Fabricants), VALUES(Dates[Année])), [Montant manquant]))')


def lire(quoi):
    t = {f.stem: pd.read_csv(f, keep_default_na=False) for f in pb.DOSSIERS[quoi].glob("*.csv")}
    liv = t["livraisons"]
    liv["annee"] = liv.DateLivraison.str[:4].astype(int)
    liv["retard"] = (pd.to_datetime(liv.DateLivraison) - pd.to_datetime(liv.DatePrevue)).dt.days
    liv["sous_classe"] = liv.CleProduit.map(t["produits"].set_index("CleProduit").SousClasse)
    return t


def _requetes(t):
    axes = {"annee": (["Dates[Année]"], ANNUELLES), "annee_choisie": (["Dates[Choix de l'année]"], ANNUELLES),
            "annee_pays": (["Dates[Année]", "Pays[ClePays]"], ["Achats"]),
            "contrat": (["Dates[Année]", "Fabricants[CleFabricant]"], CONTRAT),
            "retard": (["Circuits[Circuit]", "Fabricants[CleFabricant]"], RETARD),
            "retard_total": ([], ["Retard médian (jours)", "Part en retard", "Lignes livrées"]),
            "prix": (["Dates[Année]", "Produits[CleProduit]"], ["Prix moyen", "Quantité"]),
            "prix_total": (["Dates[Année]"], ["Prix moyen", "Quantité", "Achats"])}
    req = [(n, "", _dax(a, m)) for n, (a, m) in axes.items()]
    req.append(("contrat_un_pays", "", "EVALUATE CALCULATETABLE(" + _dax(["Fabricants[CleFabricant]"], ["Achats du contrat"])[9:]
                + f", Dates[Année] = {t['livraisons'].annee.max()}, Pays[ClePays] = 1, Dates[Numéro du mois] = 3)"))
    req += [("titre synthese", "", _dax(["Dates[Année]"], ["Titre Synthèse"])),
            ("titre synthese pays", "", _dax(["Dates[Choix de l'année]", "Pays[ClePays]"], ["Titre Synthèse"])),
            ("titre synthese global", "", 'EVALUATE ROW("t", [Titre Synthèse])'),
            ("titre risque", "", _dax(["Dates[Choix de l'année]", "Pays[ClePays]"], ["Titre Risque"])),
            ("titre contrats", "", _dax(["Dates[Année]", "Hypothese[Seuil proche]"], ["Titre contrats"])),
            ("titre retards", "", _dax(["Dates[Année]"], ["Titre retards", "Titre livraison directe", "Titre entrepôt"])),
            ("titre etude", "", 'EVALUATE ROW("t", [Titre étude])')]
    req.append(("dependances", "", ("SELECT [OBJECT], [REFERENCED_OBJECT_TYPE], [REFERENCED_TABLE], [REFERENCED_OBJECT] "
                "FROM $SYSTEM.DISCOVER_CALC_DEPENDENCY WHERE [OBJECT_TYPE] = 'MEASURE'")))
    req.append(("mesures", "", "SELECT [MEASURE_NAME], [MEASURE_IS_VISIBLE] FROM $SYSTEM.MDSCHEMA_MEASURES"))
    req += [(f"etiquette {m}", "", f'EVALUATE CALCULATETABLE(ROW("e", [Étiquette de provenance]), Provenance[Mesure] = "{m}")')
            for m in ("Achats", "Montant manquant")]
    for k, u in zip(t["acces"].ClePays, t["acces"].Utilisateur, strict=True):
        req += [(f"pays {k}", f"Roles=Pays;CustomData={u}", TOTAUX),
                (f"pays {k} annee", f"Roles=Pays;CustomData={u}", _dax(["Dates[Année]"], ANNUELLES)),
                (f"pays {k} fabricants", f"Roles=Pays;CustomData={u}", _dax(["Fabricants[CleFabricant]"], ["Achats", "Part du fabricant"])),
                (f"pays {k} statistiques", f"Roles=Pays;CustomData={u}", "EVALUATE COLUMNSTATISTICS()"),
                (f"pays {k} titres", f"Roles=Pays;CustomData={u}", ('EVALUATE ROW("contrats", [Titre contrats], "tableau", '
                 '[Titre tableau contrats], "etude", [Titre étude], "bandeau", [Bandeau])')),
                (f"pays {k} stockage", f"Roles=Pays;CustomData={u}", "SELECT * FROM $SYSTEM.DISCOVER_STORAGE_TABLES")]
    req += [("inconnu", "Roles=Pays;CustomData=personne@exemple.test", TOTAUX), ("sans adresse", "Roles=Pays", TOTAUX),
            ("groupe", "Roles=Groupe", TOTAUX)]
    return req


@pytest.fixture(scope="session")
def powerbi():
    """Une seule ouverture de Power BI Desktop pour les deux sources."""
    if not MOTEUR.exists() or not shutil.which("powershell.exe"):
        pytest.skip("Power BI Desktop absent : modèle non vérifié")
    tables = {q: lire(q) for q in ("demo", "reel") if (pb.DOSSIERS[q] / "livraisons.csv").exists()}
    r = pb.interroger({q: _requetes(t) for q, t in tables.items()})
    return {q: (q, t, r[q]) for q, t in tables.items()}


@pytest.fixture(params=["demo", "reel"])
def cas(request, powerbi):
    if request.param not in powerbi:
        pytest.skip(f"Données « {request.param} » absentes")
    return powerbi[request.param]


def table(r, *cles):
    assert "erreur" not in r, r
    t = pd.DataFrame(r["lignes"], columns=[re.sub(r"^.*\[|\]$", "", c) for c in r["colonnes"]])
    return t.set_index(list(cles)) if cles else t


def effets(liv, a):
    """Prix-volume-mix par boucles simples, écrit à part de `analyses.prix_volume_mix`."""
    e = dict.fromkeys([*ANNUELLES[2:8], "Dont changement de fabricant"], 0.0)
    n, p = liv[liv.annee == a], liv[liv.annee == a - 1]
    e["Effet prix symboliques"] = n[n.PrixValide == 0].Valeur.sum() - p[p.PrixValide == 0].Valeur.sum()
    n, p = n[n.PrixValide == 1], p[p.PrixValide == 1]
    communs = set(n.CleProduit) & set(p.CleProduit)
    boites = {}
    for s in set(liv.sous_classe):
        x, y = (z[(z.sous_classe == s) & z.CleProduit.isin(communs)].Quantite.sum() for z in (n, p))
        boites[s] = x / y if y else 1.0
    for produit in set(n.CleProduit) | set(p.CleProduit):
        x, y = n[n.CleProduit == produit], p[p.CleProduit == produit]
        if y.empty:
            e["Effet produits nouveaux"] += x.Valeur.sum()
            continue
        if x.empty:
            e["Effet produits arrêtés"] -= y.Valeur.sum()
            continue
        avant = y.Valeur.sum() / y.Quantite.sum()
        k = boites[x.sous_classe.iloc[0]]
        e["Effet volume"] += (k - 1) * y.Valeur.sum()
        e["Effet mix"] += (x.Quantite.sum() - k * y.Quantite.sum()) * avant
        e["Effet prix"] += x.Valeur.sum() - x.Quantite.sum() * avant
        for f, z in x.groupby("CleFabricant"):
            w = y[y.CleFabricant == f]
            prix = z.Valeur.sum() / z.Quantite.sum()
            reference = w.Valeur.sum() / w.Quantite.sum() if len(w) else prix
            e["Dont changement de fabricant"] += z.Quantite.sum() * (reference - avant)
    return e


def annuel(liv, a):
    n = liv[liv.annee == a]
    parts = n.groupby("CleFabricant").Valeur.sum() / n.Valeur.sum()
    seuls = n.groupby("CleProduit").CleFabricant.transform("nunique") == 1
    r = {"Achats": n.Valeur.sum(), "Concentration": (parts**2).sum(), "Part du premier fabricant": parts.max(),
         "Part à fabricant unique": n.Valeur[seuls].sum() / n.Valeur.sum(), "Lignes livrées": len(n)}
    if (liv.annee == a - 1).any():
        r |= {"Variation": n.Valeur.sum() - liv[liv.annee == a - 1].Valeur.sum(), "Écart prix-volume-mix": 0.0, **effets(liv, a)}
    return r


def comparer(obtenu, attendu, tolerance=CENT):
    """Même vide ou même valeur à la tolérance près. Les taux sont comparés à un millionième."""
    for m, x in attendu.items():
        o = obtenu[m]
        assert not pd.isna(o), (m, x)
        tol = 1e-6 if m.startswith(("Part", "Concentration", "Manque", "Remise")) else tolerance
        assert abs(o - x) <= tol, (m, o, x)


def test_totaux_annuels_et_prix_volume_mix(cas):
    _, t, r = cas
    o = table(r["annee"], "Année")
    annees = sorted(t["livraisons"].annee.unique())
    assert sorted(o.index) == annees
    for a in annees:
        comparer(o.loc[a], annuel(t["livraisons"], a))
    assert pd.isna(o.loc[annees[0], "Variation"]) and pd.isna(o.loc[annees[0], "Effet prix"])
    effets_ = o.loc[annees[1:], ANNUELLES[2:8]].astype(float).sum(axis=1)
    assert np.allclose(effets_, o.loc[annees[1:], "Variation"].astype(float), atol=CENT)


def test_une_seule_definition_du_prix_volume_mix(cas):
    """Power BI et `analyses.prix_volume_mix` (phase 2A, décision 11) : mêmes effets, année par année."""
    quoi, t, r = cas
    if quoi == "reel":
        x, decalage = dn.rattacher(dn.charger()), 0
    else:  # les années inventées sont décalées : la fonction refuse toute année après 2012
        liv, decalage = t["livraisons"], 15
        x = pd.DataFrame({"annee": liv.annee - decalage, "sous_classe": liv.sous_classe, "produit": liv.CleProduit, "quantite": liv.Quantite,
                          "valeur": liv.Valeur, "prix_symbolique": liv.PrixValide == 0})
    noms = {"prix": "Effet prix", "volume": "Effet volume", "mix": "Effet mix", "nouveaux": "Effet produits nouveaux",
            "arretes": "Effet produits arrêtés", "symbolique": "Effet prix symboliques", "ecart": "Variation"}
    python = an.prix_volume_mix(x).groupby("annee")[list(noms)].sum()
    o = table(r["annee"], "Année")
    assert len(python) == len(o) - 1
    for a, ligne in python.iterrows():
        comparer(o.loc[a + decalage], {noms[c]: v for c, v in ligne.items()})
    if quoi == "reel":
        assert (python.loc[2012] / 1e6).round(1).to_dict() == {
            "prix": -35.2, "volume": -8.5, "mix": 55.5, "nouveaux": 3.8, "arretes": -4.7, "symbolique": 0.0, "ecart": 10.9}


def test_filtre_annee_des_pages(cas):
    """Le filtre des pages (« Dernière année », 2011...) donne exactement les mêmes chiffres que l'année elle-même."""
    r = cas[2]
    o, x = table(r["annee"], "Année"), table(r["annee_choisie"], "Choix de l'année")
    x.index = [o.index.max() if c == "Dernière année" else int(c) for c in x.index]
    pd.testing.assert_frame_equal(x.sort_index().astype(float), o.sort_index().astype(float), check_names=False, rtol=1e-9, atol=1e-6)


def test_total_general_et_par_pays(cas):
    quoi, t, r = cas
    x = t["livraisons"].groupby(["annee", "ClePays"]).Valeur.sum()
    o = table(r["annee_pays"], "Année", "ClePays").Achats.astype(float).rename_axis(x.index.names)
    assert set(o.index) == set(x.index) and (o - x).abs().max() <= CENT
    assert table(r["groupe"]).achats[0] == pytest.approx(t["livraisons"].Valeur.sum(), abs=CENT)
    if quoi == "reel":
        assert t["livraisons"].Valeur.sum() == pytest.approx(dn.charger().valeur.sum(), abs=CENT)
        assert t["livraisons"].annee.max() == 2012


def test_contrats_et_paliers(cas):
    _, t, r = cas
    liv, o = t["livraisons"], table(r["contrat"], "Année", "CleFabricant")
    v = liv[liv.PrixValide == 1].groupby(["annee", "CleFabricant"]).Valeur.sum()
    vus = 0
    for (a, f), p in t["paliers"].groupby(["Annee", "CleFabricant"]):
        achats, z = v.get((a, f), 0.0), o.loc[(a, f)]
        suivants = p[p.Seuil > achats]
        attendu = {"Achats du contrat": achats, "Remise actuelle": p[p.Seuil <= achats].Taux.max() if (p.Seuil <= achats).any() else 0.0}
        if len(suivants):
            manque = suivants.Seuil.min() - achats
            attendu |= {"Prochain seuil": suivants.Seuil.min(), "Montant manquant": manque, "Remise au prochain seuil": suivants.Taux.min()}
            situation = "Proche" if achats and manque / achats <= 0.15 else "Loin"
        else:
            assert pd.isna(z["Montant manquant"])
            situation = "Dernier palier atteint"
        comparer(z, attendu)
        assert z.Situation == situation
        vus += 1
    assert vus == o["Achats du contrat"].notna().sum()
    # Le contrat porte sur tous les pays et toute l'année, même si la page est filtrée sur un pays et un mois
    fin, un = liv.annee.max(), table(r["contrat_un_pays"], "CleFabricant")["Achats du contrat"].dropna()
    assert len(un) and all(abs(x - v.get((fin, f), 0.0)) <= CENT for f, x in un.items())


def test_part_de_fournisseur(cas):
    _, t, r = cas
    v = t["livraisons"].groupby(["annee", "CleFabricant"]).Valeur.sum()
    o = table(r["contrat"], "Année", "CleFabricant")["Part du fabricant"].dropna().astype(float).rename_axis(v.index.names)
    assert set(o.index) == set(v.index) and ((v / v.groupby("annee").transform("sum")) - o).abs().max() < 1e-9


def test_prix_moyen_a_conditionnement_identique(cas):
    _, t, r = cas
    liv = t["livraisons"]
    s = liv[liv.PrixValide == 1].groupby(["annee", "CleProduit"])[["Valeur", "Quantite"]].sum()
    o = table(r["prix"], "Année", "CleProduit").dropna().astype(float)
    assert len(o) == len(s) and np.allclose(o["Prix moyen"].sort_index(), (s.Valeur / s.Quantite).sort_index(), rtol=1e-9)
    z = table(r["prix_total"], "Année")
    assert z["Prix moyen"].isna().all() and z["Quantité"].isna().all()


def test_retards(cas):
    _, t, r = cas
    o = table(r["retard"], "Circuit", "CleFabricant")
    g = t["livraisons"].groupby(["Circuit", "CleFabricant"]).retard
    x = pd.DataFrame({"n": g.size(), "mediane": g.median(), "part": g.apply(lambda s: (s > 0).mean())})
    assert len(o) == len(x)
    for k, z in x.iterrows():
        assert o.loc[k, "Lignes livrées"] == z.n and o.loc[k, "Retard médian (jours)"] == z.mediane
        assert o.loc[k, "Part en retard"] == pytest.approx(z.part)
        grands = x.loc[[k[0]]][lambda y: y.n >= pb.LIGNES_MIN]
        if z.n < pb.LIGNES_MIN:
            assert pd.isna(o.loc[k, "Rang de retard"])
        else:
            assert o.loc[k, "Rang de retard"] == 1 + (grands.part > z.part + 1e-12).sum()
    assert (x.n < pb.LIGNES_MIN).any()
    # Les deux circuits mélangés : aucun retard affiché, mais le nombre de lignes reste
    z = table(r["retard_total"]).iloc[0]
    assert pd.isna(z["Retard médian (jours)"]) and pd.isna(z["Part en retard"]) and z["Lignes livrées"] == len(t["livraisons"])


def test_un_pays_ne_voit_que_ses_donnees(cas):
    _, t, r = cas
    liv = t["livraisons"]
    for k in t["pays"].ClePays:
        x, z = liv[liv.ClePays == k], table(r[f"pays {k}"]).iloc[0]
        for c in ("achats", "tous", "tous pays", "brut"):
            assert z[c] == pytest.approx(x.Valeur.sum(), abs=CENT), (k, c)
        assert z.lignes == len(x) and z.pays == 1 and z.acces == 1
        assert z[["paliers", "seuils", "etude", "contrats", "manquant"]].isna().all()
        o = table(r[f"pays {k} annee"], "Année")
        for a in sorted(x.annee.unique()):
            comparer(o.loc[a], annuel(x, a))
        f = table(r[f"pays {k} fabricants"], "CleFabricant")
        assert f["Part du fabricant"].astype(float).sum() == pytest.approx(1)
        assert set(f.index) == set(x.CleFabricant)


def _pct(x):
    return f"{100 * x:.1f}".replace(".", ",") + " %"


def titre_synthese(liv, a):
    """Phrase attendue, reconstruite sans Power BI."""
    v = liv.groupby("annee").Valeur.sum()
    if a not in v:
        return "Aucun achat dans cette sélection"
    if a - 1 not in v:
        return f"Achats {a} : "
    s = -1 if v[a] < v[a - 1] else 1
    if abs(v[a] / v[a - 1] - 1) < 0.0005:
        return f"Achats {a} stables : "
    sens = {"Effet prix": ("des prix en hausse", "des prix en baisse"), "Effet volume": ("plus de boîtes", "moins de boîtes"),
            "Effet mix": ("des produits plus chers", "des produits moins chers"), "Effet produits nouveaux": ("des produits nouveaux",) * 2,
            "Effet produits arrêtés": ("des produits arrêtés",) * 2, "Effet prix symboliques": ("des lignes à prix symbolique",) * 2}
    e = {k: x for k, x in effets(liv, a).items() if k in sens and abs(x) > 1e-6}
    cause, contre = max(e, key=lambda k: e[k] * s), min(e, key=lambda k: e[k] * s)
    t = f"Achats {a} en {'hausse' if s > 0 else 'baisse'} de {_pct(abs(v[a] / v[a - 1] - 1))} : {sens[cause][int(e[cause] < 0)]}"
    return t + (f", malgré {sens[contre][int(e[contre] < 0)]}" if e[contre] * s < 0 and abs(e[contre]) >= 0.1 * abs(e[cause]) else "")


def test_titre_synthese_toujours_vrai(cas):
    quoi, t, r = cas
    liv = t["livraisons"]
    for a, z in table(r["titre synthese"], "Année").iloc[:, 0].items():
        assert z.startswith(titre_synthese(liv, a)), (a, z)
    o, vus = table(r["titre synthese pays"], "Choix de l'année", "ClePays").iloc[:, 0], 0
    for (c, k), z in o.items():
        a = liv.annee.max() if c == "Dernière année" else int(c)
        assert z.startswith(titre_synthese(liv[liv.ClePays == k], a)), (a, k, z)
        vus += 1
    assert vus >= len(t["pays"])
    assert "Choisissez une année" in table(r["titre synthese global"]).iloc[0, 0]
    if quoi == "reel":
        assert table(r["titre synthese"], "Année").iloc[:, 0][2012] == \
            "Achats 2012 en hausse de 4,8 % : des produits plus chers, malgré des prix en baisse"


def test_titre_risque_toujours_vrai(cas):
    _, t, r = cas
    liv = t["livraisons"].merge(t["fabricants"], on="CleFabricant")
    for (c, k), z in table(r["titre risque"], "Choix de l'année", "ClePays").iloc[:, 0].items():
        a = liv.annee.max() if c == "Dernière année" else int(c)
        x = liv[(liv.ClePays == k) & (liv.annee == a)]
        if x.Valeur.sum() == 0:
            assert z.startswith("Aucun achat"), z
            continue
        parts = x.groupby("Fabricant").Valeur.sum() / x.Valeur.sum()
        premiers = parts[parts > parts.max() - 1e-7].index
        assert all(f.replace("Non identifié", "l'ensemble des sites non identifiés") in z for f in premiers), (a, k, z)
        assert f" {_pct(parts.max())} des achats" in z and str(a) in z
        assert f"; {_pct(annuel(x, a)['Part à fabricant unique'])} viennent" in z


def test_titre_contrats_toujours_vrai(cas):
    _, t, r = cas
    liv, noms = t["livraisons"], t["fabricants"].set_index("CleFabricant").Fabricant
    v = liv[liv.PrixValide == 1].groupby(["annee", "CleFabricant"]).Valeur.sum()
    vus = set()
    for (a, h), z in table(r["titre contrats"], "Année", "Seuil proche").iloc[:, 0].items():
        p = t["paliers"][t["paliers"].Annee == a]
        if p.empty:
            assert z == f"Aucun palier supposé pour {a}"
            continue
        proches = []
        for f, q in p.groupby("CleFabricant"):
            achats = v.get((a, f), 0.0)
            suivants = q.Seuil[q.Seuil > achats]
            if achats and len(suivants) and suivants.min() / achats - 1 <= h:
                proches.append(noms[f])
        n = len(proches)
        vus.add(n)
        assert z.startswith("Aucun contrat proche" if n == 0 else "Un contrat proche" if n == 1 else f"{n} contrats proches"), (a, h, z, n)
        assert n > 3 or all(f in z for f in proches)
        assert f"{100 * h:.0f} % au plus" in z and str(a) in z
    assert 0 in vus and len(vus) > 1


def test_titres_des_retards(cas):
    """Toutes les années, quel que soit le filtre Année ; nombre de lignes et médiane à côté de la part en retard."""
    _, t, r = cas
    liv, noms, o = t["livraisons"], t["fabricants"].set_index("CleFabricant").Fabricant, table(r["titre retards"], "Année")
    assert (o.nunique() == 1).all()
    z, ans = o.iloc[0], f"{liv.annee.min()}-{liv.annee.max()}"
    d = liv[liv.Circuit == "Direct Drop"]
    g = d.groupby("CleFabricant").retard.agg(["size", "median", lambda s: (s > 0).mean()])
    pire = g[g["size"] >= pb.LIGNES_MIN].sort_values("<lambda_0>").iloc[-1]
    assert z["Titre retards"] == (f"Livraison directe {ans}, fabricants d'au moins 30 lignes : {noms[pire.name]} a la plus grande part en retard, {_pct(pire['<lambda_0>'])} de "
                                  f"{pire['size']:.0f} lignes (médiane {pire['median']:.1f} j)".replace(".", ","))
    for c, circuit in (("Titre livraison directe", "Direct Drop"), ("Titre entrepôt", "From RDC")):
        x = liv[liv.Circuit == circuit]
        texte = re.sub(r"\s", "", z[c])
        assert ans in texte and f"{len(x)}lignes,médiane{x.retard.median():.1f}j,".replace(".", ",") in texte
        assert z[c].endswith(f"{_pct((x.retard > 0).mean())} en retard")


def test_titres_pour_un_pays_et_etude(cas):
    quoi, t, r = cas
    for k, nom in zip(t["pays"].ClePays, t["pays"].Pays, strict=True):
        z = table(r[f"pays {k} titres"]).iloc[0]
        assert z.contrats.startswith("Paliers masqués") and z.tableau.startswith("Contrats masqués") and z.etude.startswith("Étude masquée")
        assert z.bandeau.endswith(f"Pays : {nom}")
    e = table(r["titre etude"]).iloc[0, 0]
    assert ("Résultat réel : voir le README" in e and "SIMULÉ" in e) if quoi == "demo" else "0,63 %, sous le seuil de 1 %" in e


def test_utilisateur_inconnu_ne_voit_rien(cas):
    for nom in ("inconnu", "sans adresse"):
        assert table(cas[2][nom]).isna().all(axis=None), nom


def test_chemins_detournes_fermes(cas):
    """Statistiques de stockage refusées ; statistiques de colonnes (minimum, maximum, nombre) limitées au pays."""
    _, t, r = cas
    for k in t["pays"].ClePays:
        x = t["livraisons"][t["livraisons"].ClePays == k]
        assert "erreur" in r[f"pays {k} stockage"]
        s = table(r[f"pays {k} statistiques"], "Table Name", "Column Name")
        for c in ("Id", "CleProduit", "CleFabricant", "ClePays", "Quantite", "Valeur"):
            z = s.loc[("Livraisons", c)]
            assert (z.Min, z.Max, z.Cardinality) == (x[c].min(), x[c].max(), x[c].nunique()), (k, c)
        assert s.loc[("Pays", "Pays"), "Cardinality"] == 1 and s.loc[("Acces", "Utilisateur"), "Cardinality"] == 1
        assert s.loc[["Paliers", "Resultats"]].isna().all(axis=None)


def _rangs(r):
    """Origine déduite des dépendances : tout ce qui lit un seuil, un taux ou un résultat de l'étude est SIMULÉ."""
    liens = {}
    for m, genre, tb, o in r["dependances"]["lignes"]:
        liens.setdefault(m, set()).add((genre, tb, o))
    simule = {("COLUMN", "Paliers", "Seuil"), ("COLUMN", "Paliers", "Taux"), ("COLUMN", "Resultats", "Valeur"),
              ("COLUMN", "Hypothese", "Seuil proche")}

    def touche(m, vus=()):
        return any(d in simule or (d[0] == "MEASURE" and d[2] not in vus and touche(d[2], (*vus, m))) for d in liens.get(m, ()))
    return {m: 1 if touche(m) else 4 for m in liens}


def test_provenance(cas):
    quoi, _, r = cas
    rangs = _rangs(r)
    textes = {"Étiquette de provenance", "Origine des achats", "Origine des paliers", "Source chargée"}
    visibles = {m for m, v in r["mesures"]["lignes"] if v and not m.startswith("_")} - textes
    assert visibles == set(pb.PROVENANCE)
    assert {m: rangs[m] for m in pb.PROVENANCE} == pb.PROVENANCE
    assert {**pb.PROVENANCE, "Montant manquant": 5} != {m: rangs[m] for m in pb.PROVENANCE}
    e = [table(r[f"etiquette {m}"]).iloc[0, 0] for m in ("Achats", "Montant manquant")]
    assert e == (["SIMULÉ", "SIMULÉ"] if quoi == "demo" else ["CALCULÉ", "SIMULÉ"])


def test_demo_inventee():
    """Aucun nom, aucune ligne et aucun résultat réel dans demo/, et des fichiers identiques à chaque fabrication."""
    textes = "\n".join(f.read_text(encoding="utf-8") for f in pb.DOSSIERS["demo"].glob("*.csv"))
    assert not re.search(r"0\.0063|0\.0046|0\.0075|0\.0059|USAID|SCMS|private-user", textes)
    for nom, x in pb.demo().items():
        assert (pb.DOSSIERS["demo"] / f"{nom}.csv").read_text(encoding="utf-8") == x.to_csv(index=False, lineterminator="\n")
    if dn.BRUT.exists():
        d, demo = dn.rattacher(dn.charger()), lire("demo")
        for c in ("pays", "fabricant", "fournisseur", "description"):
            assert not [n for n in d[c].unique() if len(n) > 3 and n in textes], c
        assert not set(zip(d.quantite, d.valeur, strict=True)) & set(zip(demo["livraisons"].Quantite, demo["livraisons"].Valeur, strict=True))


def test_pages_du_rapport():
    """Trois pages, cinq visuels de données au plus, champs existants, titres écrits par des mesures, couleurs choisies."""
    texte = (dn.RACINE / "powerbi" / "RebateGuard.Report" / "report.json").read_text(encoding="utf-8")
    champs = {}
    for f in (pb.MODELE / "tables").glob("*.tmdl"):
        x = f.read_text(encoding="utf-8")
        champs[f.stem] = {(a or b).replace("''", "'") for a, b in re.findall(r"^\t(?:column|measure) (?:'((?:[^']|'')+)'|(\w+))", x, re.MULTILINE)}
    pages = json.loads(texte)["sections"]
    assert [p["displayName"] for p in pages] == ["Synthèse", "Contrats et paliers", "Risque"]
    for p in pages:
        donnees, mesures = 0, set()
        for v in p["visualContainers"]:
            s = json.loads(v["config"])["singleVisual"]
            assert v["x"] + v["width"] <= p["width"] and v["y"] + v["height"] <= p["height"]
            q = s.get("prototypeQuery", {"From": [], "Select": []})
            alias = {f["Name"]: f["Entity"] for f in q["From"]}
            for c in q["Select"]:
                e = c.get("Measure") or c.get("Column")
                assert e["Property"] in champs[alias[e["Expression"]["SourceRef"]["Source"]]], e
                mesures.add(e["Property"])
            if s["visualType"] not in ("card", "slicer", "textbox"):
                donnees += 1
                titre = s["vcObjects"]["title"][0]["properties"].get("text")
                assert titre is None or titre["expr"]["Measure"]["Property"] in champs["Mesures"]
        assert donnees <= 5 and "Bandeau" in mesures and any(m.startswith("Titre ") for m in mesures), p["displayName"]
    assert set(re.findall(r"#[0-9A-F]{6}", texte)) <= {"#0072B2", "#D55E00", "#7F7F7F", "#222222", "#444444", "#D0D0D0", "#FFFFFF", "#F5F6F8"}
    assert not re.search(r"0,63|0\.0063|Mylan|Cipla|Aurobindo", texte)


def test_projet_sans_donnee_ni_chemin_personnel():
    racine = dn.RACINE / "powerbi"
    for f in racine.rglob("*"):
        if f.is_file() and ".pbi" not in f.parts:
            t = f.read_text(encoding="utf-8")
            assert not re.search(r"(?i)users\\|private-user|private-name", t), f
    e = (pb.MODELE / "expressions.tmdl").read_text(encoding="utf-8")
    assert 'SourceDonnees = "Démonstration"' in e
    roles = (pb.MODELE / "roles" / "Pays.tmdl").read_text(encoding="utf-8")
    assert "USERPRINCIPALNAME()" in roles and "CUSTOMDATA" not in roles
    for f in (pb.MODELE / "tables").glob("*.tmdl"):
        assert f.name == "Mesures.tmdl" or "Grain :" in f.read_text(encoding="utf-8"), f
