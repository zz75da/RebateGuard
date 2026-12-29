"""Paliers, optimisation, règle simple et exécution au volume réel. Aucune lecture de données ici.

Notations : U segments (produits), F fabricants, S scénarios. `x` : parts (U, F). `prix` : (U, F).
"""
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

PART_MAX = 0.70
POIDS_CVAR, ALPHA = 0.5, 0.9
TOLERANCE = 1e-9  # relative, pour un cumul exactement au seuil


def palier(cumul, seuils):
    """0 sous le premier seuil, 3 au-dessus du dernier. `seuils` : (F, 3) ; `cumul` : (..., F)."""
    return (np.asarray(cumul)[..., None] >= seuils * (1 - TOLERANCE)).sum(-1)


def remise(cumul, seuils, taux):
    """Remise en dollars, appliquée à tout le cumul annuel."""
    return cumul * np.asarray(taux)[palier(cumul, seuils)]


def cumuls(x, volumes, base, prix):
    return base + volumes @ (np.nan_to_num(prix) * x)


def cout_net(x, volumes, base, prix, seuils, taux):
    c = cumuls(x, volumes, base, prix)
    return (c - remise(c, seuils, taux)).sum(-1)


def regle_simple(volume, base, prix, admis, capacite, part_max=PART_MAX):
    """Stratégie A. Les taux étant communs, le meilleur prix remisé affiché est le meilleur prix.

    Renvoie None si la capacité ne permet pas de tout placer.
    """
    x, reste = np.zeros(prix.shape), np.maximum(capacite - base, 0.0)
    valeur = volume * np.nanmean(np.where(admis, prix, np.nan), axis=1)
    for u in np.argsort(-valeur, kind="stable"):
        a_placer = 1.0
        for f in np.argsort(np.where(admis[u], prix[u], np.inf), kind="stable")[:admis[u].sum()]:
            unite = volume[u] * prix[u, f]
            part = min(part_max, a_placer, reste[f] / unite if unite > 0 else 1.0)
            x[u, f], a_placer, reste[f] = part, a_placer - part, reste[f] - part * unite
        if a_placer > 1e-9:
            return None
    return x


def optimiser(volumes, base, prix, admis, seuils, taux, capacite, cvar=False, ecart=1e-3, temps=900,
              part_max=PART_MAX):
    """Programme linéaire en nombres entiers. Renvoie (parts, valeur objectif, écart d'optimalité).

    La capacité porte sur la moyenne des scénarios. Le palier de chaque fabricant est choisi scénario par scénario.
    """
    volumes, base = np.atleast_2d(volumes), np.atleast_2d(base)
    ns, (nu, nf) = len(volumes), prix.shape
    prix0 = np.where(admis, np.nan_to_num(prix), 0.0)
    ix = np.arange(nu * nf).reshape(nu, nf)
    lig, col, val, bas, haut = [], [], [], [], []
    n, m = nu * nf, 0
    cout, borne, entier = [np.zeros(n)], [np.where(admis, part_max, 0.0).ravel()], [np.zeros(n)]

    def ligne(cs, vs, lo, hi):
        nonlocal m
        lig.extend([m] * len(cs))
        col.extend(cs)
        val.extend(vs)
        bas.append(lo)
        haut.append(hi)
        m += 1

    for u in range(nu):
        ligne(ix[u], np.ones(nf), 1, 1)
    moyen, base_m = volumes.mean(0), base.mean(0)
    for f in range(nf):
        if np.isfinite(capacite[f]):
            ligne(ix[:, f], moyen * prix0[:, f], -np.inf, max(capacite[f] - base_m[f], 0.0))
    bornes = np.concatenate([np.zeros((nf, 1)), seuils, np.full((nf, 1), np.inf)], axis=1)
    perte = [[] for _ in range(ns)]  # coût net du scénario : liste de (variable, coefficient)
    for s in range(ns):
        for f in range(nf):
            depense = volumes[s] * prix0[:, f]
            maxi = base[s, f] + depense.sum() * part_max
            possibles = [k for k in range(4) if bornes[f, k] <= maxi and bornes[f, k + 1] >= base[s, f]]
            y0, z0, np_ = n, n + len(possibles), len(possibles)
            n += 2 * np_
            cout.append(np.zeros(2 * np_))
            borne.append(np.concatenate([np.full(np_, max(maxi, 0.0)), np.ones(np_)]))
            entier.append(np.concatenate([np.zeros(np_), np.ones(np_)]))
            ligne([*range(y0, y0 + np_), *ix[:, f]], [*np.ones(np_), *-depense], base[s, f], base[s, f])
            ligne(range(z0, z0 + np_), np.ones(np_), 1, 1)
            for i, k in enumerate(possibles):
                ligne([y0 + i, z0 + i], [1, -min(bornes[f, k + 1], maxi)], -np.inf, 0)
                if bornes[f, k] > 0:
                    ligne([y0 + i, z0 + i], [1, -bornes[f, k]], 0, np.inf)
                perte[s].append((y0 + i, 1 - taux[k]))
    poids = (1 - POIDS_CVAR if cvar else 1.0) / ns
    c = np.concatenate(cout)
    for s in range(ns):
        for j, v in perte[s]:
            c[j] += poids * v
    if cvar:
        eta = n
        n += 1 + ns
        c = np.concatenate([c, [POIDS_CVAR], np.full(ns, POIDS_CVAR / ((1 - ALPHA) * ns))])
        borne.append(np.full(1 + ns, np.inf))
        entier.append(np.zeros(1 + ns))
        for s in range(ns):
            ligne([eta, eta + 1 + s, *(j for j, _ in perte[s])], [1, 1, *(-v for _, v in perte[s])], 0, np.inf)
    a = coo_matrix((val, (lig, col)), shape=(m, n)).tocsr()
    r = milp(c, constraints=LinearConstraint(a, bas, haut), bounds=Bounds(0, np.concatenate(borne)),
             integrality=np.concatenate(entier), options={"mip_rel_gap": ecart, "time_limit": temps})
    if r.x is None:
        raise RuntimeError(r.message)
    x = np.clip(r.x[: nu * nf].reshape(nu, nf), 0, part_max)
    return x / x.sum(1, keepdims=True), r.fun, float(r.mip_gap or 0.0)


def realisable(volume, base, prix, admis, capacite, part_max=PART_MAX):
    """Vrai si des parts respectent la part maximale et les capacités."""
    nu, nf = prix.shape
    egal = np.kron(np.eye(nu), np.ones(nf))
    depense = volume[:, None] * np.where(admis, np.nan_to_num(prix), 0.0)
    inf = np.hstack([np.diag(depense[u]) for u in range(nu)])
    libre = np.isfinite(capacite)
    r = linprog(np.zeros(nu * nf), A_ub=inf[libre] if libre.any() else None,
                b_ub=np.maximum(capacite - base, 0.0)[libre] if libre.any() else None, A_eq=egal, b_eq=np.ones(nu),
                bounds=[(0, part_max if a else 0) for a in admis.ravel()])
    return r.status == 0


def relever(volume, base, prix, admis, capacite, depart=0):
    """Plus petit nombre de pas de 10 % rendant la règle A et l'optimisation possibles."""
    for k in range(depart, 500):
        c = capacite * (1 + 0.1 * k)
        if regle_simple(volume, base, prix, admis, c) is not None and realisable(volume, base, prix, admis, c):
            return k
    raise RuntimeError("Aucune solution, même avec des capacités très relevées")


def executer(x, volume, base, prix, admis, capacite):
    """Applique les parts au volume réel, puis déplace ce qui dépasse la capacité.

    Renvoie (quantités (U, F), valeur en excédent restée sans preneur).
    """
    p = np.where(admis, np.nan_to_num(prix), 0.0)
    q = volume[:, None] * x
    arbitrable = (q * p).sum(0)
    exces = np.minimum(np.maximum(base + arbitrable - capacite, 0.0), arbitrable)
    retire = q * np.divide(exces, arbitrable, out=np.zeros_like(exces), where=arbitrable > 0)
    q = q - retire
    reste = np.maximum(capacite - base - (q * p).sum(0), 0.0)
    reste[exces > 0] = 0.0
    bloque = 0.0
    for u in np.argsort(-(retire * p).sum(1), kind="stable"):
        a_placer = retire[u].sum()
        for f in np.argsort(np.where(admis[u], p[u], np.inf), kind="stable")[:admis[u].sum()]:
            pris = min(a_placer, reste[f] / p[u, f])
            q[u, f] += pris
            reste[f] -= pris * p[u, f]
            a_placer -= pris
        if a_placer > 1e-9 * max(volume[u], 1.0):
            retour = retire[u] * a_placer / retire[u].sum()
            q[u] += retour
            bloque += (retour * p[u]).sum()
    return q, bloque
