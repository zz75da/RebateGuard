"""Cost of a decision at the real volume, and breakdown by country and product for the robustness checks."""
from dataclasses import dataclass

import numpy as np

from rebateguard import modele as mo
from rebateguard import preparation as pr


def evaluer(x, volume, base, prix_decision, prix, admis, capacite, seuils, taux, estime=None):
    """Carries out the shares, then works out totals, tiers and discounts at the prices in `prix`."""
    q, bloque = mo.executer(x, volume, base, prix_decision, admis, capacite)
    valeur = q * np.where(admis, np.nan_to_num(prix), 0.0)
    cumul = base + valeur.sum(0)
    rem = mo.remise(cumul, seuils, taux)
    return {"net": cumul.sum() - rem.sum(), "brut": cumul.sum(), "remise": rem.sum(), "bloque": bloque,
            "estime": valeur[estime].sum() if estime is not None else 0.0, "remise_fabricant": rem,
            "brut_produit": valeur.sum(1), "cumul": cumul, "palier": mo.palier(cumul, seuils), "quantites": q}


def historique(r, seuils, taux):
    """The split actually observed, with the same simulated tiers. A benchmark, outside the verdict."""
    cumul = r["base"] + r["historique"]
    rem = mo.remise(cumul, seuils, taux)
    brut = cumul.sum() + r["historique_hors_contrat"]
    return {"net": brut - rem.sum(), "brut": brut, "remise": rem.sum(), "bloque": 0.0, "estime": 0.0}


@dataclass
class Detail:
    """Same quantities as the problem, split by country (columns) or by product."""
    pays: list
    volume: np.ndarray           # (U, P) actual
    base: np.ndarray             # (F, P) actual
    cumul: np.ndarray            # (F, P) N-1
    total: np.ndarray            # (P,) N-1
    prevu: np.ndarray            # (U, P) planned value
    cumul_produit: np.ndarray    # (F, U) N-1


def detailler(x, pb, methode, pays):
    h, reel = x[x.annee < pb.annee], x[x.annee == pb.annee]
    avant = h[h.annee == pb.annee - 1]
    segments = list(zip(pb.produits, pb.pays, strict=True))

    def table(z, ligne, valeur, lignes, colonne="pays", colonnes=pays):
        return z.astype({valeur: float}).pivot_table(index=ligne, columns=colonne, values=valeur, aggfunc="sum", fill_value=0.0).reindex(
            index=lignes, columns=colonnes, fill_value=0.0).to_numpy(float)
    dedans = h[h.libre & h.produit.isin(pb.produits)].assign(unite=lambda z: z.produit)
    q = pr._table(dedans, "quantite", list(range(pr.DEBUT, pb.annee)))
    prevu = pr.prevoir(q, pb.annee - 1, methode, pr._croissance(h, pb.produits)).unstack("pays", fill_value=0.0)
    prevu = prevu.reindex(index=pb.produits, columns=pays, fill_value=0.0).to_numpy(float)
    libre = avant[avant.libre]
    return Detail(pays, table(reel[reel.libre], "produit", "quantite", pb.produits),
                  table(pr._hors_segments(reel, segments), "fabricant", "valeur", pb.fabricants),
                  table(avant, "fabricant", "valeur", pb.fabricants), table(avant, "annee", "valeur", [pb.annee - 1])[0],
                  prevu * np.nanmean(pb.prix, axis=1)[:, None],
                  table(libre, "fabricant", "valeur", pb.fabricants, "produit", pb.produits))


def reponderer(d, k, poids=None, sans=None):
    """Volumes, totals, thresholds and capacities recalculated with country weights, or without a product."""
    w = np.ones(len(d.pays)) if poids is None else poids
    garde = np.ones(len(d.volume))
    cumul, total = d.cumul @ w, d.total @ w
    if sans is not None:
        garde[sans] = 0
        cumul, total = cumul - d.cumul_produit[:, sans], total - d.cumul_produit[:, sans].sum()
    cumul = np.maximum(cumul, 0.0)
    seuils = np.maximum(cumul, pr.PLANCHER_REFERENCE * total)[:, None] * pr.MULTIPLES
    prevu = garde @ (d.prevu @ w)
    capacite = np.maximum(pr.HAUSSE_MAX * cumul, pr.PLANCHER_CAPACITE * prevu) * (1 + 0.1 * k)
    return garde * (d.volume @ w), d.base @ w, seuils, capacite
