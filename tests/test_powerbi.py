"""Le modèle Power BI, chargé dans le vrai moteur, comparé à un calcul pandas écrit à part."""

import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from rebateguard import donnees as dn
from rebateguard import powerbi as pb

MOTEUR = Path(r"C:\Program Files\Microsoft Power BI Desktop\bin\msmdsrv.exe")
CENT = 0.01
ANNUELLES = ["Achats", "Variation", "Effet prix", "Effet volume", "Effet changement de fabricant", "Effet produits entrants",
             "Effet produits sortants", "Effet prix symboliques", "Écart prix-volume-mix", "Concentration", "Part du premier fabricant",
             "Part à fabricant unique", "Lignes livrées"]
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
    return t


def _requetes(t):
    axes = {"annee": (["Dates[Année]"], ANNUELLES), "annee_pays": (["Dates[Année]", "Pays[ClePays]"], ["Achats"]),
            "contrat": (["Dates[Année]", "Fabricants[CleFabricant]"], CONTRAT),
            "retard": (["Circuits[Circuit]", "Fabricants[CleFabricant]"], RETARD),
            "retard_total": ([], ["Retard médian (jours)", "Part en retard", "Lignes livrées"]),
            "prix": (["Dates[Année]", "Produits[CleProduit]"], ["Prix moyen", "Quantité"]),
            "prix_total": (["Dates[Année]"], ["Prix moyen", "Quantité", "Achats"])}
    req = [(n, "", _dax(a, m)) for n, (a, m) in axes.items()]
    req.append(("contrat_un_pays", "", "EVALUATE CALCULATETABLE(" + _dax(["Fabricants[CleFabricant]"], ["Achats du contrat"])[9:]
                + f", Dates[Année] = {t['livraisons'].annee.max()}, Pays[ClePays] = 1, Dates[Numéro du mois] = 3)"))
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
    """Prix-volume-mix par boucles simples, conditionnement par conditionnement."""
    e = dict.fromkeys(ANNUELLES[2:8], 0.0)
    n, p = liv[liv.annee == a], liv[liv.annee == a - 1]
    e["Effet prix symboliques"] = n[n.PrixValide == 0].Valeur.sum() - p[p.PrixValide == 0].Valeur.sum()
    n, p = n[n.PrixValide == 1], p[p.PrixValide == 1]
    for produit in set(n.CleProduit) | set(p.CleProduit):
        x, y = n[n.CleProduit == produit], p[p.CleProduit == produit]
        if y.empty:
            e["Effet produits entrants"] += x.Valeur.sum()
            continue
        if x.empty:
            e["Effet produits sortants"] -= y.Valeur.sum()
            continue
        avant = y.Valeur.sum() / y.Quantite.sum()
        e["Effet volume"] += (x.Quantite.sum() - y.Quantite.sum()) * avant
        for f, z in x.groupby("CleFabricant"):
            w = y[y.CleFabricant == f]
            prix = z.Valeur.sum() / z.Quantite.sum()
            reference = w.Valeur.sum() / w.Quantite.sum() if len(w) else prix
            e["Effet prix"] += z.Quantite.sum() * (prix - reference)
            e["Effet changement de fabricant"] += z.Quantite.sum() * (reference - avant)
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
    simule = {("COLUMN", "Paliers", "Seuil"), ("COLUMN", "Paliers", "Taux"), ("COLUMN", "Resultats", "Valeur")}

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
