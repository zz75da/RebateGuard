"""Phase 1 business analysis. Rejects any data after 2012."""
import pandas as pd

from rebateguard.donnees import ANNEE_MAX

INCONNU = "Non identifié"


def limiter(d):
    """The only way into the business analysis: 2013-2014 stay closed until the end of phase 2."""
    return d[d.annee <= ANNEE_MAX].copy()


def _verifier(d):
    if d.annee.max() > ANNEE_MAX:
        raise ValueError(f"Business analysis not allowed after {ANNEE_MAX}")


def fabricants_connus(d, annee, par_pays=False, depuis=None):
    """Number of manufacturers that had delivered each product before `annee` (strictly)."""
    h = d[(d.annee < annee) & d.fabricant.ne(INCONNU)]
    if depuis is not None:
        h = h[h.annee >= depuis]
    return h.groupby((["pays"] if par_pays else []) + ["produit"]).fabricant.nunique()


def _nombre(x, connus, par_pays=False):
    cle = pd.MultiIndex.from_frame(x[["pays", "produit"]]) if par_pays else x["produit"]
    return pd.Series(connus.reindex(cle).fillna(0).to_numpy(), index=x.index)


def marquer(d, elargi=False):
    """Tags each line with the steps of the cascade; each step is contained in the previous one.

    Scope: Direct Drop only, or Direct Drop and From RDC if `elargi`.
    """
    _verifier(d)
    direct = d if elargi else d[d.direct]
    blocs = []
    for annee, x in direct.groupby("annee"):
        x = x.copy()
        connus = fabricants_connus(direct, annee)
        ouvert = ~x.accessoire & ~x.prix_symbolique & x.fabricant.ne(INCONNU)
        libre = ouvert & ~x.marque_proprietaire
        x["comparable"] = ouvert & x.produit.isin(direct.produit[direct.annee < annee])
        x["deux_fabricants"] = x.comparable & (_nombre(x, connus) >= 2)
        x["arbitrable"] = x.deux_fabricants & ~x.marque_proprietaire
        x["arb_meme_pays"] = libre & (_nombre(x, fabricants_connus(direct, annee, True), True) >= 2)
        x["arb_actifs"] = libre & (_nombre(x, fabricants_connus(direct, annee, depuis=annee - 2)) >= 2)
        x["arb_avec_rdc"] = libre & (_nombre(x, fabricants_connus(d, annee)) >= 2)
        blocs.append(x)
    return pd.concat(blocs)


ETAPES = [("2. Direct Drop", None), ("3. Produits comparables", "comparable"),
          ("4. Au moins deux fabricants", "deux_fabricants"), ("5. Arbitrable final", "arbitrable")]
SENSIBILITES = [("Déjà livré dans le même pays", "arb_meme_pays"),
                ("Au moins deux fabricants actifs en N-1 ou N-2", "arb_actifs"),
                ("Historique élargi à From RDC", "arb_avec_rdc")]


def option_rdc(d):
    """Lines open to choice if From RDC were added, at manufacturer level (the supplier is hidden there)."""
    _verifier(d)
    ouvert = ~d.accessoire & ~d.prix_symbolique & d.fabricant.ne(INCONNU) & ~d.marque_proprietaire
    return pd.concat([ouvert[d.annee == a] & (_nombre(d[d.annee == a], fabricants_connus(d, a)) >= 2)
                      for a in sorted(d.annee.unique())]).reindex(d.index)


def cascade(d, m):
    """Cascade by year and family, in $M and as a % of that year and family's total."""
    _verifier(d)
    elargi = option_rdc(d)
    lignes = []
    for annee in sorted(d.annee.unique()):
        for famille in ["Ensemble", "Médicaments", "Tests"]:
            a, b = d[d.annee == annee], m[m.annee == annee]
            if famille != "Ensemble":
                a, b = a[a.famille == famille], b[b.famille == famille]
            total, direct = a.valeur.sum(), b.valeur.sum()
            etapes = [("1. Total", a)] + [(n, b if c is None else b[b[c]]) for n, c in ETAPES]
            etapes += [(f"Sensibilité : {n}", b[b[c]]) for n, c in SENSIBILITES]
            etapes += [("Détail : arbitrable vendu par un distributeur",
                        b[b.arbitrable & b.type_fournisseur.eq("distributeur")]),
                       ("Option : Direct Drop et From RDC, par fabricant", a[elargi[a.index]])]
            for nom, x in etapes:
                lignes.append({"annee": annee, "famille": famille, "etape": nom, "valeur_M$": x.valeur.sum() / 1e6,
                               "%_total": 100 * x.valeur.sum() / total if total else 0.0,
                               "%_direct": 100 * x.valeur.sum() / direct if direct and not nom.startswith(("1.", "Option")) else None,
                               "produits": x.produit.nunique(),
                               # From RDC hides the supplier: no count on the total
                               "fournisseurs": None if nom.startswith(("1.", "Option")) else x.groupe.nunique(),
                               "fabricants": x.fabricant[x.fabricant.ne(INCONNU)].nunique()})
    return pd.DataFrame(lignes)


def concentration(x, cle):
    """Shares, top three and HHI (0 to 10,000) by year."""
    _verifier(x)
    v = x.groupby(["annee", cle]).valeur.sum()
    p = v / v.groupby("annee").transform("sum")
    t = p.groupby("annee").agg(nombre="size", part_1er=lambda s: s.max(), part_2_premiers=lambda s: s.nlargest(2).sum(),
                               part_3_premiers=lambda s: s.nlargest(3).sum(), HHI=lambda s: 1e4 * (s**2).sum())
    t["premier"] = p.groupby("annee").idxmax().map(lambda i: i[1])
    return t.reset_index()


def parts(x, cle="groupe"):
    _verifier(x)
    v = x.groupby(["annee", cle]).valeur.sum().rename("valeur").reset_index()
    v["part_%"] = 100 * v.valeur / v.groupby("annee").valeur.transform("sum")
    return v.sort_values(["annee", "valeur"], ascending=[True, False])


def ecarts_prix(m):
    """Weighted average prices of the manufacturers of one product in one year, brands excluded."""
    _verifier(m)
    x = m[~m.prix_symbolique & ~m.accessoire & ~m.marque_proprietaire & m.fabricant.ne(INCONNU)]
    f = x.groupby(["annee", "produit", "fabricant"]).agg(
        valeur=("valeur", "sum"), quantite=("quantite", "sum"),
        incoterms=("incoterm", lambda s: "/".join(sorted(set(s)))),
        via_distributeur=("type_fournisseur", lambda s: s.eq("distributeur").any())).reset_index()
    f["prix"] = f.valeur / f.quantite
    lignes = []
    for (annee, produit), g in f.groupby(["annee", "produit"]):
        if len(g) < 2:
            continue
        g = g.sort_values("prix")
        lignes.append({"annee": annee, "produit": produit, "fabricants": len(g), "valeur_M$": g.valeur.sum() / 1e6,
                       "moins_cher": g.fabricant.iloc[0], "prix_min": g.prix.iloc[0],
                       "plus_cher": g.fabricant.iloc[-1], "prix_max": g.prix.iloc[-1],
                       "ecart_%": 100 * (g.prix.iloc[-1] / g.prix.iloc[0] - 1),
                       "incoterms_differents": g.incoterms.nunique() > 1, "incoterms": " ; ".join(g.incoterms),
                       "via_distributeur": g.via_distributeur.any()})
    return pd.DataFrame(lignes).sort_values(["annee", "valeur_M$"], ascending=[True, False])


def prix_direct_rdc(d):
    """From RDC / Direct Drop price ratio for the same product, manufacturer and year, distributors excluded."""
    _verifier(d)
    x = d[~d.prix_symbolique & ~d.accessoire & ~d.marque_proprietaire & d.fabricant.ne(INCONNU)
          & d.type_fournisseur.ne("distributeur")]
    t = x.groupby(["annee", "produit", "fabricant", "direct"])[["valeur", "quantite"]].sum()
    p = (t.valeur / t.quantite).unstack("direct").dropna()
    return (p[False] / p[True]).rename("prix_rdc_sur_direct").reset_index()


def prix_volume_mix(x):
    """Breaks down the change in value between two years in a row.

    You can't add up packs from different families, so it's worked out per sub-class, then summed.
    Products present in both years: price = q1 (p1 - p0); volume = q0 p0 (Q1/Q0 - 1); mix = (q1 - q0 Q1/Q0) p0.
    New products, stopped products and token prices are kept apart. `residu` compares the sum of the effects with the change measured separately.
    """
    _verifier(x)
    normal = x[~x.prix_symbolique]
    t = normal.groupby(["annee", "sous_classe", "produit"])[["quantite", "valeur"]].sum()
    brut = x.groupby(["annee", "sous_classe"]).valeur.sum()
    symbolique = x[x.prix_symbolique].groupby(["annee", "sous_classe"]).valeur.sum()
    lignes = []
    for a1 in sorted(x.annee.unique())[1:]:
        a0 = a1 - 1
        for s in sorted(x.sous_classe[x.annee.isin([a0, a1])].unique()):
            def bloc(a, s=s):
                return t.loc[(a, s)] if (a, s) in t.index.droplevel("produit") else t.iloc[0:0].droplevel([0, 1])
            j = bloc(a0).join(bloc(a1), how="outer", suffixes=("0", "1"))
            c = j.dropna()
            q0, q1, v0, v1 = c.quantite0, c.quantite1, c.valeur0, c.valeur1
            p0, k = v0 / q0, (q1.sum() / q0.sum() if len(c) else 1.0)
            lignes.append({
                "annee": a1, "sous_classe": s, "valeur_N-1": brut.get((a0, s), 0.0), "valeur_N": brut.get((a1, s), 0.0),
                "prix": (q1 * (v1 / q1 - p0)).sum(), "volume": v0.sum() * (k - 1), "mix": ((q1 - k * q0) * p0).sum(),
                "nouveaux": j.valeur1[j.valeur0.isna()].sum(), "arretes": -j.valeur0[j.valeur1.isna()].sum(),
                "symbolique": symbolique.get((a1, s), 0.0) - symbolique.get((a0, s), 0.0)})
    r = pd.DataFrame(lignes)
    r["ecart"] = r["valeur_N"] - r["valeur_N-1"]
    r["residu"] = r.ecart - r[["prix", "volume", "mix", "nouveaux", "arretes", "symbolique"]].sum(axis=1)
    return r
