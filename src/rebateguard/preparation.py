"""Construit le problème de décision de l'année N à partir de l'historique, et la réalité de N à part."""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from rebateguard import analyses as an

DEBUT = 2007
HAUSSE_MAX, PLANCHER_CAPACITE, PLANCHER_REFERENCE = 1.6, 0.05, 0.01
MULTIPLES = np.array([1.0, 1.2, 1.5])
BORNES_RAPPORT = (0.2, 5.0)
METHODES = ("dernière année", "moyenne 2 ans", "tendance")


@dataclass
class Options:
    direct_seul: bool = False
    meme_pays: bool = False
    decalage: int = 0
    capacite: bool = True
    seuils_dollars: bool = False
    oms: float = 0.0
    fda: pd.DataFrame | None = field(default=None, repr=False)


@dataclass
class Probleme:
    annee: int
    produits: list          # produit de chaque segment
    pays: list              # pays de chaque segment (None : tous)
    fabricants: list
    admis: np.ndarray
    prix: np.ndarray
    volumes: np.ndarray     # (S, U)
    base: np.ndarray        # (S, F) valeur non arbitrable
    seuils: np.ndarray
    capacite: np.ndarray
    cumul_precedent: np.ndarray


def lignes_utiles(d, options=None):
    """Lignes du périmètre, avec l'année d'achat. Les prix symboliques sortent du calcul."""
    o = options or Options()
    x = d[~d.prix_symbolique & (d.direct if o.direct_seul else True)].copy()
    if o.decalage:
        avancee = x.date_livraison - pd.DateOffset(months=o.decalage)
        x["annee"] = x.date_livraison.where(x.direct, avancee).dt.year
    x["libre"] = ~x.accessoire & ~x.marque_proprietaire & x.fabricant.ne(an.INCONNU)
    return x


def _prix_annuels(x):
    """Prix moyen (produit, fabricant) × année. Les ventes de distributeurs ne servent qu'à défaut d'autre vente."""
    x = x[x.libre]
    cle = ["produit", "fabricant", "annee"]
    dist = x.type_fournisseur.eq("distributeur")
    def moyen(z):
        s = z.groupby(cle)[["valeur", "quantite"]].sum()
        return s.valeur / s.quantite
    p = moyen(x[~dist])
    return p.combine_first(moyen(x[dist])).unstack("annee")


def _evolution(p, a):
    """Évolution médiane du prix de chaque produit entre a-1 et a, chez les fabricants présents les deux années."""
    if a not in p or a - 1 not in p:
        return pd.Series(dtype=float)
    return (p[a] / p[a - 1]).dropna().groupby("produit").median()


def prix_decision(h, annee):
    p = _prix_annuels(h)
    r = {}
    for (produit, fabricant), s in p.iterrows():
        a = s.last_valid_index()
        v = s[a]
        for b in range(a + 1, annee):
            v *= _evolution(p, b).get(produit, 1.0)
        r[produit, fabricant] = v
    return pd.Series(r)


def prix_evaluation(h, reel, annee, decision):
    """Prix observés en N, sinon prix de décision corrigé de l'évolution médiane. Renvoie (prix, estimé ?)."""
    p = _prix_annuels(pd.concat([h[h.annee == annee - 1], reel]))
    observe = p[annee].dropna() if annee in p else pd.Series(dtype=float)
    evol = _evolution(p, annee)
    estime = ~decision.index.isin(observe.index)
    v = pd.Series([observe.get(k, x * evol.get(k[0], 1.0)) for k, x in decision.items()], index=decision.index)
    return v, pd.Series(estime, index=decision.index)


def prevoir(q, t, methode, croissance):
    """Prévision de l'année t+1 avec les colonnes d'années jusqu'à t."""
    if methode == "moyenne 2 ans" and t > DEBUT:
        return (q[t] + q[t - 1]) / 2
    if methode == "tendance":
        return q[t] * croissance.get(t, 1.0)
    return q[t]


def _croissance(h, produits):
    v = h[h.libre & h.produit.isin(produits)].groupby("annee").valeur.sum()
    return {a: float(np.clip(v[a] / v[a - 1], 0.8, 1.5)) for a in v.index if a - 1 in v.index and a - 1 >= DEBUT}


def _admissibles(h, annee, o):
    """Couples (produit, fabricant) admissibles, tous pays confondus."""
    livres = h[h.libre].groupby(["produit", "fabricant"]).size().index
    if o.fda is None:
        return set(livres)
    limite = pd.Timestamp(annee - 1, 12, 31)
    if o.fda.date_disponibilite.isna().any():
        raise ValueError("Donnée externe sans date de disponibilité")
    f = o.fda[(o.fda.date_disponibilite <= limite) & o.fda.fabricant.isin(h.fabricant.unique())]
    return set(zip(f.produit, f.fabricant, strict=True))


def _table(x, valeur, annees):
    return x.astype({valeur: float}).pivot_table(index=["unite", "pays"], columns="annee", values=valeur, aggfunc="sum", fill_value=0.0
                         ).reindex(columns=annees, fill_value=0.0)


def preparer(h, annee, methode, largeur, n_scenarios=50, graine=0, options=None, plafonner=False):
    """Problème de l'année `annee`. `h` ne doit contenir aucune ligne de cette année ou d'après."""
    o = options or Options()
    if h.annee.max() >= annee:
        raise ValueError("Fuite temporelle : l'historique contient l'année à décider")
    t, annees = annee - 1, list(range(DEBUT, annee))
    couples = _admissibles(h, annee, o)
    livres = h[h.libre].groupby("produit").fabricant.nunique()
    arbitrables = sorted(livres[livres >= 2].index)
    croissance = _croissance(h, arbitrables)
    q = h[h.libre & h.produit.isin(arbitrables)].assign(unite=lambda z: z.produit)
    q = _table(q, "quantite", annees)
    prev = prevoir(q, t, methode, croissance)

    # Segments : un par produit, ou un par produit et pays si l'éligibilité est locale
    segments = []
    if o.meme_pays:
        local = h[h.libre].groupby(["produit", "pays"]).fabricant.unique()
        for (p, pays), v in prev.items():
            f = {b for b in local.get((p, pays), []) if (p, b) in couples}
            if v > 0 and len(f) >= 2:
                segments.append((p, pays, f, v))
    else:
        for p in arbitrables:
            f = {b for a, b in couples if a == p}
            if prev[p].sum() > 0 and len(f) >= 2:
                segments.append((p, None, f, prev[p].sum()))
    fabricants = sorted(set().union(*(s[2] for s in segments)))
    nu, nf = len(segments), len(fabricants)
    admis = np.array([[f in s[2] for f in fabricants] for s in segments])
    dec = prix_decision(h, annee)
    prix = np.full((nu, nf), np.nan)
    for u, s in enumerate(segments):
        connus = dec[s[0]]
        for j, f in enumerate(fabricants):
            if admis[u, j]:
                prix[u, j] = connus.get(f, connus.max())  # autorisé mais jamais vu : prix le plus élevé
    prevu = np.array([s[3] for s in segments])

    # Valeur non arbitrable de chaque fabricant : tout ce qui n'est pas dans un segment
    reste = _hors_segments(h[h.fabricant.isin(fabricants) & (h.annee >= DEBUT)], segments)
    b = _table(reste.assign(unite=reste.fabricant), "valeur", annees)
    prev_b = prevoir(b, t, methode, croissance).groupby("unite").sum().reindex(fabricants, fill_value=0.0).to_numpy()

    produits = sorted({s[0] for s in segments})
    rapports = _rapports(h, q, b, produits, fabricants, annee, methode, croissance, n_scenarios, graine)
    rapports = recentrer(rapports, largeur, len(produits), plafonner)
    colonne = [produits.index(s[0]) for s in segments]
    volumes, base = prevu * rapports[:, colonne], prev_b * rapports[:, len(produits):]
    if o.oms:
        volumes, base = _substituer(h, segments, fabricants, volumes, base, annee, o.oms, dec)

    total = h[h.annee == t].valeur.sum()
    cumul = h[h.annee == t].groupby("fabricant").valeur.sum().reindex(fabricants, fill_value=0.0).to_numpy()
    if o.seuils_dollars:
        seuils = np.tile(np.quantile(cumul, [0.25, 0.5, 0.75]), (nf, 1))
    else:
        seuils = np.maximum(cumul, PLANCHER_REFERENCE * total)[:, None] * MULTIPLES
    depense = (volumes.mean(0) * np.nanmean(prix, axis=1)).sum()
    capacite = np.maximum(HAUSSE_MAX * cumul, PLANCHER_CAPACITE * depense) if o.capacite else np.full(nf, np.inf)
    return Probleme(annee, [s[0] for s in segments], [s[1] for s in segments], fabricants, admis, prix, volumes, base,
                    seuils, capacite, cumul)


def recentrer(r, largeur, n_produits, plafonner=False):
    """Moyenne 1 par colonne : les scénarios portent l'incertitude, pas la prévision."""
    if plafonner:
        r = np.clip(r, *np.quantile(r[:, :n_produits], [0.05, 0.95]))

    def centrer(z):
        m = z.mean(0)
        return z / np.where(m > 0, m, 1.0)
    return centrer(np.maximum(1 + largeur * (centrer(r) - 1), 0.0))


def _hors_segments(x, segments):
    entiers = {p for p, pays, *_ in segments if pays is None}
    locaux = {(p, pays) for p, pays, *_ in segments if pays is not None}
    dedans = x.produit.isin(entiers) | pd.Series([k in locaux for k in zip(x.produit, x.pays, strict=True)],
                                                 index=x.index, dtype=bool)
    return x[~(dedans & x.libre)]


def _rapports(h, q, b, produits, fabricants, annee, methode, croissance, n, graine):
    """Rapports réel / prévu, par tirage d'une transition passée puis de pays entiers."""
    rng = np.random.default_rng([graine, annee])
    med = h[h.famille.eq("Médicaments")].assign(unite=lambda z: z.produit)
    mq = _table(med, "quantite", q.columns)
    transitions = []
    for t in range(DEBUT, annee - 1):
        # Les années postérieures à t+1 ne servent pas ; la croissance utilisée est celle connue en t
        fq, fb = prevoir(q, t, methode, croissance), prevoir(b, t, methode, croissance)
        pays = sorted(set(q.index.get_level_values("pays")) | set(b.index.get_level_values("pays"))
                      | set(mq.index.get_level_values("pays")))
        def mat(s, unites, pays=pays):
            return s.unstack("pays", fill_value=0.0).reindex(index=unites, columns=pays, fill_value=0.0).to_numpy()
        f = np.vstack([mat(fq, produits), mat(fb, fabricants)])
        a = np.vstack([mat(q[t + 1], produits), mat(b[t + 1], fabricants)])
        s = med[med.annee == t].groupby("produit")[["valeur", "quantite"]].sum()
        p0 = (s.valeur / s.quantite).reindex(mq.index.get_level_values("unite")).fillna(0.0).to_numpy()
        ff = mat((prevoir(mq, t, methode, croissance) * p0).groupby("pays").sum().to_frame("x").T.stack(), ["x"])[0]
        fa = mat((mq[t + 1] * p0).groupby("pays").sum().to_frame("x").T.stack(), ["x"])[0]
        actifs = (f.sum(0) + a.sum(0) + ff + fa) > 0
        transitions.append((f[:, actifs], a[:, actifs], ff[actifs], fa[actifs]))
    r = np.empty((n, len(produits) + len(fabricants)))
    for s in range(n):
        f, a, ff, fa = transitions[rng.integers(len(transitions))]
        w = np.bincount(rng.integers(f.shape[1], size=f.shape[1]), minlength=f.shape[1])
        famille = (fa @ w) / max(ff @ w, 1e-9)
        nf, na = f @ w, a @ w
        rare = ((f + a) > 0).sum(1) < 3
        brut = np.where(nf > 0, na / np.where(nf > 0, nf, 1.0), np.where(na > 0, np.inf, famille))
        r[s] = np.clip(np.where(rare, famille, brut), *BORNES_RAPPORT)
    return r


def _substituer(h, segments, fabricants, volumes, base, annee, taux, dec):
    """Hypothèse OMS : une part du volume prévu passe aux traitements recommandés. Un pack vaut un mois."""
    if annee < 2010:
        return volumes, base
    infos = h.drop_duplicates("produit").set_index("produit")[["molecule", "sous_classe"]]
    mol = [infos.molecule[s[0]] for s in segments]
    adulte = np.array([infos.sous_classe[s[0]] == "Adult" for s in segments])
    tdf_efv = np.array(["Tenofovir" in m and "Efavirenz" in m for m in mol])
    if annee >= 2014:
        donne = adulte & np.array([("Zidovudine" in m or "Stavudine" in m) for m in mol])
        recoit = adulte & tdf_efv
    else:
        donne = adulte & np.array(["Stavudine" in m for m in mol])
        recoit = adulte & np.array([("Tenofovir" in m or "Zidovudine" in m) and "Stavudine" not in m for m in mol])
    deplace = taux * volumes[:, donne].sum(1)
    volumes, base = volumes.copy(), base.copy()
    volumes[:, donne] *= 1 - taux
    if recoit.any():
        cle = volumes[:, recoit].mean(0)
        volumes[:, recoit] += np.outer(deplace, cle / cle.sum())
    else:  # combinaison recommandée non arbitrable : le volume va à ses fabricants actuels
        x = h[(h.annee == annee - 1) & h.libre & h.molecule.str.contains("Tenofovir") & h.molecule.str.contains(
            "Efavirenz")].groupby("fabricant")[["valeur", "quantite"]].sum().reindex(fabricants, fill_value=0.0)
        if x.quantite.sum() > 0:
            base += np.outer(deplace, (x.valeur / x.quantite.sum()).to_numpy())
    return volumes, base


def realite(h, reel, pb):
    """Volumes, valeurs non arbitrables et prix de l'année N, pour évaluer. Jamais transmis à la décision."""
    x = reel[reel.libre]
    par = x.groupby(["produit", "pays"]).quantite.sum()
    segments = list(zip(pb.produits, pb.pays, strict=True))
    volume = np.array([(par[p].sum() if p in par.index else 0.0) if c is None else par.get((p, c), 0.0)
                       for p, c in segments], dtype=float)
    hors = _hors_segments(reel, segments)
    base = hors.groupby("fabricant").valeur.sum().reindex(pb.fabricants, fill_value=0.0).to_numpy()
    cles = [(p, f) for u, p in enumerate(pb.produits) for j, f in enumerate(pb.fabricants) if pb.admis[u, j]]
    dec = pd.Series([pb.prix[u, j] for u in range(len(segments)) for j in range(len(pb.fabricants))
                     if pb.admis[u, j]], index=pd.MultiIndex.from_tuples(cles))
    dec = dec[~dec.index.duplicated()]
    v, e = prix_evaluation(h, reel, pb.annee, dec)
    prix = np.array([[v.get((p, f), np.nan) for f in pb.fabricants] for p in pb.produits])
    estime = np.array([[bool(e.get((p, f), False)) for f in pb.fabricants] for p in pb.produits])
    # Répartition historique : ce que chaque fabricant a réellement livré dans les segments
    dedans = x[~x.index.isin(hors.index)].groupby("fabricant").valeur.sum()
    return {"volume": volume, "base": base, "prix": np.where(pb.admis, prix, np.nan), "estime": estime & pb.admis,
            "historique": dedans.reindex(pb.fabricants, fill_value=0.0).to_numpy(),
            "historique_hors_contrat": dedans[~dedans.index.isin(pb.fabricants)].sum(), "total": reel.valeur.sum()}
