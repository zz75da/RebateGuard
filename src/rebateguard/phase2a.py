"""Phase 2A : périmètre élargi et mesures utiles au protocole, jusqu'à 2012. Aucune stratégie n'est calculée.

python -m rebateguard.phase2a écrit dans outputs/phase2a (hors Git).
"""
import numpy as np
import pandas as pd

from rebateguard import analyses as an
from rebateguard import donnees as dn

SORTIE = dn.RACINE / "outputs" / "phase2a"
DEBUT = 2007  # 2006 est incomplète ; elle sert seulement à prouver une livraison passée


def contrats(d, annee):
    """Fabricants contractables pour `annee` : un produit arbitrable au moins, d'après l'historique seul."""
    h = d[(d.annee < annee) & ~d.accessoire & ~d.prix_symbolique & ~d.marque_proprietaire
          & d.fabricant.ne(an.INCONNU)]
    n = h.groupby("produit").fabricant.nunique()
    return sorted(h.fabricant[h.produit.isin(n[n >= 2].index)].unique())


def cascade(d, m, direct):
    lignes = []
    for annee in range(DEBUT, dn.ANNEE_MAX + 1):
        x, y, liste = m[m.annee == annee], direct[direct.annee == annee], contrats(d, annee)
        total = x.valeur.sum()
        for nom, z in [("1. Total", x), ("2. Produits comparables", x[x.comparable]),
                       ("3. Au moins deux fabricants", x[x.deux_fabricants]), ("4. Arbitrable", x[x.arbitrable]),
                       ("Sensibilité : même pays", x[x.arb_meme_pays]),
                       ("Sensibilité : Direct Drop seul", y[y.arbitrable]),
                       ("Contrats : cumul des fabricants concernés", x[x.fabricant.isin(liste)])]:
            lignes.append({"annee": annee, "etape": nom, "valeur_M$": z.valeur.sum() / 1e6,
                           "%_total": 100 * z.valeur.sum() / total, "produits": z.produit.nunique(),
                           "fabricants": z.fabricant[z.fabricant.ne(an.INCONNU)].nunique(), "pays": z.pays.nunique()})
    return pd.DataFrame(lignes)


def cas_douteux(d, m):
    """Effet sur l'arbitrable si le fabricant d'un site incertain était inconnu."""
    s = pd.read_csv(dn.REFERENCE / "sites.csv", sep=";", encoding="utf-8-sig")
    base = m[m.arbitrable].groupby("annee").valeur.sum()
    lignes = []
    for r in s[s.confiance.ne("élevée")].itertuples():
        if not d.site.eq(r.site_origine).any():
            continue
        v = an.marquer(d.assign(fabricant=d.fabricant.mask(d.site.eq(r.site_origine), an.INCONNU)), elargi=True)
        e = 100 * (v[v.arbitrable].groupby("annee").valeur.sum().reindex(base.index, fill_value=0) / base - 1)
        lignes.append({"site": r.site_origine, "fabricant": r.fabricant, "confiance": r.confiance,
                       "effet_max_%": e.loc[DEBUT:].abs().max(), "annee": e.loc[DEBUT:].abs().idxmax()})
    return pd.DataFrame(lignes).sort_values("effet_max_%", ascending=False)


def calibration(m):
    """Mesures passées : croissance, parts, prix. Elles justifient les paramètres du protocole."""
    x = m[m.annee >= DEBUT]
    v = x[x.fabricant.ne(an.INCONNU)].pivot_table(index="fabricant", columns="annee", values="valeur", aggfunc="sum",
                                                 fill_value=0)
    arb = x[x.arbitrable]
    croissance = []
    # Volume à prix constant : quantités de N valorisées au prix de N-1, sur les produits vendus les deux années
    t = arb.groupby(["fabricant", "produit", "annee"])[["valeur", "quantite"]].sum()
    for a in range(DEBUT + 1, dn.ANNEE_MAX + 1):
        for f in sorted(set(arb.fabricant)):
            ref, val = v.loc[f, a - 1], v.loc[f, a]
            croissance.append({"annee": a, "fabricant": f, "valeur_N-1_M$": ref / 1e6, "valeur_N_M$": val / 1e6,
                               "rapport": val / ref if ref else np.nan})
    s = arb.groupby(["annee", "produit", "fabricant"]).valeur.sum()
    part = (s / s.groupby(["annee", "produit"]).transform("sum")).groupby(["annee", "produit"]).agg(["max", "size"])
    part = part.reset_index().rename(columns={"max": "part_premier", "size": "fabricants"})
    p = (t.valeur / t.quantite).unstack("annee")
    evol = (p / p.shift(axis=1) - 1).stack().rename("evolution_prix").reset_index()
    q = arb.groupby(["produit", "annee"]).quantite.sum().unstack(fill_value=0)
    toutes = x[x.produit.isin(q.index)].groupby(["produit", "annee"]).quantite.sum().unstack(fill_value=0)
    vol = (toutes / toutes.shift(axis=1)).stack().rename("rapport_volume").reset_index()
    # Prix et taille : à produit, fabricant et année identiques, effet d'une ligne deux fois plus grosse
    z = arb[arb.type_fournisseur.ne("distributeur")]
    cle = [z.produit, z.fabricant, z.annee]
    lp, lq = np.log(z.prix_pack), np.log(z.quantite)
    dp, dq = lp - lp.groupby(cle).transform("mean"), lq - lq.groupby(cle).transform("mean")
    pente = (dp * dq).sum() / (dq**2).sum()
    taille = pd.DataFrame([{"lignes": len(z), "pente_log": pente, "effet_doublement_%": 100 * (2**pente - 1)}])
    return {"croissance_fabricants": pd.DataFrame(croissance), "part_premier_fabricant": part,
            "evolution_prix": evol, "evolution_volumes": vol, "prix_et_taille": taille}


def main():
    SORTIE.mkdir(parents=True, exist_ok=True)
    d = dn.rattacher(dn.charger())
    m, direct = an.marquer(d, elargi=True), an.marquer(d)
    arb = m[m.arbitrable & (m.annee >= DEBUT)]
    x = m[m.annee >= DEBUT]
    tables = {
        "cascade_elargie": cascade(d, m, direct), "prix_volume_mix": an.prix_volume_mix(x),
        "prix_volume_mix_hors_distributeurs": an.prix_volume_mix(x[x.type_fournisseur.ne("distributeur")]),
        "concentration_produits": an.concentration(arb, "produit"),
        "concentration_fabricants": an.concentration(arb, "fabricant"),
        "parts_produits": an.parts(arb, "produit"), "parts_fabricants": an.parts(arb, "fabricant"),
        "ecarts_prix": an.ecarts_prix(x[x.arbitrable]), "cas_douteux": cas_douteux(d, m), **calibration(m)}
    for nom, t in tables.items():
        t.to_csv(SORTIE / f"{nom}.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
    print(f"{len(tables)} tables dans {SORTIE} | résidu : {tables['prix_volume_mix'].residu.abs().max():.6f} $")


if __name__ == "__main__":
    main()
