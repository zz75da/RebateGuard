"""Tiers, optimisation, simple rule and execution at the real volume. No data is read here.

Notation: U segments (products), F manufacturers, S scenarios. `x`: shares (U, F). `prix`: (U, F).
"""
import heapq
import time

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

PART_MAX = 0.70
POIDS_CVAR, ALPHA = 0.5, 0.9
TOLERANCE = 1e-9  # relative, for a total sitting exactly on the threshold


def palier(cumul, seuils):
    """0 below the first threshold, 3 above the last. `seuils`: (F, 3); `cumul`: (..., F)."""
    return (np.asarray(cumul)[..., None] >= seuils * (1 - TOLERANCE)).sum(-1)


def remise(cumul, seuils, taux):
    """Discount in dollars, applied to the whole yearly total."""
    return cumul * np.asarray(taux)[palier(cumul, seuils)]


def cumuls(x, volumes, base, prix):
    return base + volumes @ (np.nan_to_num(prix) * x)


def cout_net(x, volumes, base, prix, seuils, taux):
    c = cumuls(x, volumes, base, prix)
    return (c - remise(c, seuils, taux)).sum(-1)


def regle_simple(volume, base, prix, admis, capacite, part_max=PART_MAX):
    """Strategy A. Since the rates are shared, the best listed discounted price is simply the best price.

    Returns None if capacity doesn't allow everything to be placed.
    """
    x, reste = np.zeros(prix.shape), np.maximum(capacite - base, 0.0)
    valeur = volume * np.nanmean(np.where(admis, prix, np.nan), axis=1)
    for u in np.lexsort((-valeur, admis.sum(1))):  # fewest manufacturers first, then the biggest
        a_placer = 1.0
        for f in np.argsort(np.where(admis[u], prix[u], np.inf), kind="stable")[:admis[u].sum()]:
            unite = volume[u] * prix[u, f]
            part = min(part_max, a_placer, reste[f] / unite if unite > 0 else 1.0)
            x[u, f], a_placer, reste[f] = part, a_placer - part, reste[f] - part * unite
        if a_placer > 1e-9:
            return None
    return x


class _Programme:
    """Integer programme, for given share bounds and tiers.

    For each scenario and manufacturer, exactly one tier is chosen (binary variable). Two equivalent ways to
    write it: `simple`, which splits the total between tiers; `serree`, which splits each product share between
    tiers. The second one is bigger, but its relaxation is much closer to the optimum.
    """

    def __init__(self, volumes, base, prix, admis, seuils, taux, capacite, cvar):
        self.v, self.b, self.p, self.admis = volumes, base, prix, admis
        self.seuils, self.taux, self.capacite, self.cvar = seuils, np.asarray(taux, float), capacite, cvar
        self.ns, (self.nu, self.nf) = len(volumes), prix.shape
        self.bornes = np.concatenate([np.zeros((self.nf, 1)), seuils, np.full((self.nf, 1), np.inf)], axis=1)

    def objectif(self, x):
        c = np.sort(cout_net(x, self.v, self.b, self.p, self.seuils, self.taux))
        if not self.cvar:
            return c.mean()
        return (1 - POIDS_CVAR) * c.mean() + POIDS_CVAR * _cvar(c)

    def resoudre(self, bas, haut, entier=False, serree=False, temps=60.0, ecart=1e-3, plafond=None, direction=None,
                 paliers=None):
        """Solves with `bas` <= x <= `haut`. `direction` replaces the objective; `paliers` fixes the tier (S, F).

        The net cost of each scenario is carried by a variable `c_s`.
        """
        ns, nu, nf, v, b, p = self.ns, self.nu, self.nf, self.v, self.b, self.p
        mini, maxi = b + v @ (p * bas), b + v @ (p * haut)
        ix = np.arange(nu * nf).reshape(nu, nf)
        lig, col, val, inf, sup = [], [], [], [], []
        x_bas, x_haut = [bas.ravel(), np.zeros(ns)], [haut.ravel(), np.full(ns, np.inf)]
        binaire = [np.zeros(nu * nf + ns)]
        n, m, net = nu * nf + ns, 0, nu * nf + np.arange(ns)

        def ligne(c, w, lo, hi):
            nonlocal m
            lig.append(np.full(len(c), m))
            col.append(np.asarray(c))
            val.append(np.asarray(w, float))
            inf.append([lo])
            sup.append([hi])
            m += 1

        def bloc(c, w, lo, hi):
            """Several rows at once: `c` (rows, terms), `w` of a compatible shape."""
            nonlocal m
            k, t = c.shape
            lig.append(np.repeat(np.arange(m, m + k), t))
            col.append(c.ravel())
            val.append(np.broadcast_to(w, c.shape).ravel())
            inf.append(np.full(k, float(lo)))
            sup.append(np.full(k, float(hi)))
            m += k

        bloc(ix, np.ones((1, nf)), 1, 1)
        for f in np.flatnonzero(np.isfinite(self.capacite)):
            ligne(ix[:, f], v.mean(0) * p[:, f], -np.inf, max(self.capacite[f] - b[:, f].mean(), 0.0))
        eps = 1e-9 * max(maxi.max(), 1.0)
        for s in range(ns):
            cs, ws, fixe = [np.array([net[s]])], [np.array([-1.0])], 0.0  # sum of costs - c_s = -fixed
            for f in range(nf):
                us = np.flatnonzero(haut[:, f] > 0)
                w = v[s, us] * p[us, f]
                if paliers is None:
                    ks = np.flatnonzero((self.bornes[f, :4] <= maxi[s, f] + eps)
                                        & (self.bornes[f, 1:] >= mini[s, f] - eps))
                else:
                    ks = [paliers[s, f]]
                if len(ks) == 1:
                    k = ks[0]
                    cs.append(ix[us, f])
                    ws.append((1 - self.taux[k]) * w)
                    fixe += (1 - self.taux[k]) * b[s, f]
                    if paliers is not None and len(us):
                        ligne(ix[us, f], w, self.bornes[f, k] - b[s, f], self.bornes[f, k + 1] - b[s, f])
                    continue
                large = len(us) if serree else 1  # continuous variables per tier
                y = n + np.arange(len(ks) * (large + 1)).reshape(len(ks), large + 1)
                n += y.size
                z = y[:, -1]
                x_bas.append(np.zeros(y.size))
                x_haut.append(np.tile(np.r_[haut[us, f] if serree else maxi[s, f] - b[s, f], 1.0], len(ks)))
                binaire.append(np.tile(np.r_[np.zeros(large), 1.0], len(ks)))
                ks = np.asarray(ks)
                poids = np.append(w if serree else 1.0, b[s, f])  # contribution to the total, base included
                cs.append(y.ravel())
                ws.append(((1 - self.taux[ks])[:, None] * poids).ravel())
                for limite, a, c in ((np.maximum(self.bornes[f, ks], mini[s, f]), 0, np.inf),
                                     (np.minimum(self.bornes[f, ks + 1], maxi[s, f]), -np.inf, 0)):
                    t = np.tile(poids, (len(ks), 1))
                    t[:, -1] -= limite
                    bloc(y, t, a, c)
                ligne(z, np.ones(len(ks)), 1, 1)
                if serree:
                    liens = np.stack([y[:, :-1].ravel(), np.repeat(z, large)], 1)
                    t = np.ones((len(liens), 2))
                    t[:, 1] = -np.tile(haut[us, f], len(ks))
                    bloc(liens, t, -np.inf, 0)
                    t = np.ones((len(liens), 2))
                    t[:, 1] = -np.tile(bas[us, f], len(ks))
                    utile = np.tile(bas[us, f] > 0, len(ks))
                    bloc(liens[utile], t[utile], 0, np.inf)
                    bloc(np.column_stack([y[:, :-1].T, ix[us, f]]), np.append(np.ones(len(ks)), -1.0)[None], 0, 0)
                else:
                    ligne(np.r_[y[:, 0], ix[us, f]], np.r_[np.ones(len(ks)), -w], 0, 0)
            ligne(np.concatenate(cs), np.concatenate(ws), -fixe, -fixe)
        cout = np.zeros(n + (1 + ns if self.cvar else 0))
        cout[net] = (1 - POIDS_CVAR if self.cvar else 1.0) / ns
        if self.cvar:  # eta, then one overrun per scenario
            cout[n] = POIDS_CVAR
            cout[n + 1:] = POIDS_CVAR / ((1 - ALPHA) * ns)
            x_bas.append(np.zeros(1 + ns))
            x_haut.append(np.full(1 + ns, np.inf))
            binaire.append(np.zeros(1 + ns))
            for s in range(ns):
                ligne([n, n + 1 + s, net[s]], [1, 1, -1], 0, np.inf)
        if plafond is not None:
            k = np.flatnonzero(cout)
            ligne(k, cout[k], -np.inf, plafond)
        a = coo_matrix((np.concatenate(val), (np.concatenate(lig), np.concatenate(col))), shape=(m, len(cout))).tocsr()
        if direction is not None:
            cout = np.zeros(len(cout))
            cout[: nu * nf] = direction
        return milp(cout, constraints=LinearConstraint(a, np.concatenate(inf), np.concatenate(sup)),
                    bounds=Bounds(np.concatenate(x_bas), np.concatenate(x_haut)),
                    integrality=np.concatenate(binaire) if entier else None,
                    options={"mip_rel_gap": ecart, "time_limit": max(temps, 1.0)})

    def noeud(self, bas, haut):
        """Lower bound of the cost for `bas` <= x <= `haut`, or None if nothing is feasible there."""
        for _ in range(3):  # a product's shares add up to 1
            haut = np.minimum(haut, 1 - (bas.sum(1, keepdims=True) - bas))
            bas = np.maximum(bas, 1 - (haut.sum(1, keepdims=True) - haut))
        if (bas > haut + 1e-9).any():
            return None
        haut = np.maximum(haut, bas)
        r = self.resoudre(bas, haut, serree=True)
        if r.status == 2:
            return None
        if r.status != 0:
            raise RuntimeError(r.message)
        return r.fun, bas, haut, np.clip(r.x[: self.nu * self.nf].reshape(self.nu, self.nf), bas, haut)

    def separer(self, n):
        """Splits in two the share that leaves the most doubt about the tiers."""
        _, bas, haut, x = n
        mini, maxi = self.b + self.v @ (self.p * bas), self.b + self.v @ (self.p * haut)
        doute = ((palier(maxi, self.seuils) - palier(mini, self.seuils)) * cumuls(x, self.v, self.b, self.p)).mean(0)
        note = (haut - bas) * self.v.mean(0)[:, None] * self.p * doute / np.maximum((maxi - mini).mean(0), 1e-9)
        u, f = np.unravel_index(np.argmax(note), note.shape)
        if note[u, f] <= 0:
            u, f = np.unravel_index(np.argmax(haut - bas), note.shape)
        large = haut[u, f] - bas[u, f]
        milieu = np.clip(x[u, f], bas[u, f] + 0.3 * large, haut[u, f] - 0.3 * large)
        gauche, droite = haut.copy(), bas.copy()
        gauche[u, f] = droite[u, f] = milieu
        return [(bas, gauche), (droite, haut)]

    def parts(self, r):
        x = np.where(self.admis, np.clip(r.x[: self.nu * self.nf].reshape(self.nu, self.nf), 0, None), 0.0)
        return x / x.sum(1, keepdims=True)

    def polir(self, x, bas, haut):
        """Improves `x` while keeping its tiers, for as long as the cost goes down."""
        mieux = self.objectif(x)
        for _ in range(30):
            r = self.resoudre(bas, haut, paliers=palier(cumuls(x, self.v, self.b, self.p), self.seuils))
            if r.x is None:
                break
            z = self.parts(r)
            o = self.objectif(z)
            if o >= mieux * (1 - 1e-7):
                break
            x, mieux = z, o
        return x, mieux


def _cvar(couts):
    """Average of the 10% worst scenarios, `couts` sorted in ascending order (a non-integer number of scenarios is fine)."""
    k = (1 - ALPHA) * len(couts)
    entier = int(k + 1e-9)
    total = couts[len(couts) - entier:].sum() + (k - entier) * couts[len(couts) - entier - 1]
    return total / k


def optimiser(volumes, base, prix, admis, seuils, taux, capacite, cvar=False, ecart=1e-3, temps=1200,
              part_max=PART_MAX, departs=()):
    """Returns (shares, recalculated objective value, proven optimality gap).

    One scenario: integer programme. Several scenarios: branch and bound on the shares, where each lower bound
    is a linear relaxation solved by HiGHS.
    """
    debut = time.monotonic()
    volumes, base = np.atleast_2d(volumes).astype(float), np.atleast_2d(base).astype(float)
    p = np.where(admis, np.nan_to_num(prix), 0.0)
    # Scaling: volumes as value, amounts around 100
    echelle = 100 / max((base.sum(1) + (volumes * p.max(1)).sum(1)).mean(), 1e-9)
    unite = np.where(p.max(1) > 0, p.max(1), 1.0)
    g = _Programme(volumes * unite * echelle, base * echelle, p / unite[:, None], admis, seuils * echelle, taux,
                   np.asarray(capacite, float) * echelle, cvar)
    bas, haut = np.zeros(p.shape), np.where(admis, float(part_max), 0.0)
    bas0, haut0 = bas.copy(), haut.copy()
    r = g.resoudre(bas, haut)
    if r.x is None:
        raise RuntimeError(r.message)
    x, mieux = min((g.polir(z, bas, haut) for z in (g.parts(r), *departs)), key=lambda a: a[1])
    minorant = r.fun

    def ecoule():
        return time.monotonic() - debut

    if len(volumes) == 1:
        r = g.resoudre(bas, haut, entier=True, temps=temps, ecart=ecart / 2)
        if r.x is not None:
            x, mieux = min((x, mieux), g.polir(g.parts(r), bas, haut), key=lambda a: a[1])
            minorant = max(minorant, min(r.mip_dual_bound, mieux))
        return x, mieux / echelle, max(mieux - minorant, 0.0) / mieux

    # Local search from perturbed starting points, fixed seed
    alea = np.random.default_rng(0)
    for _ in range(60):
        z = np.clip(x + alea.normal(0, 0.15, p.shape) * admis, 0, None)
        z /= np.maximum(z.sum(1, keepdims=True), 1e-12)
        r = g.resoudre(bas, haut, paliers=palier(cumuls(z, g.v, g.b, g.p), g.seuils))
        if r.x is not None:
            x, mieux = min((x, mieux), g.polir(g.parts(r), bas, haut), key=lambda a: a[1])

    # Possible shares for any solution at least as good as the best one known
    for u, f in zip(*np.nonzero(haut - bas > 1e-3), strict=True):
        d = np.zeros(p.shape)
        d[u, f] = 1
        for signe in (1, -1):
            r = g.resoudre(bas, haut, plafond=mieux * (1 + 1e-7), direction=(signe * d).ravel())
            if r.status == 0 and signe == 1:
                bas[u, f] = max(bas[u, f], r.fun - 1e-6)
            elif r.status == 0:
                haut[u, f] = min(haut[u, f], -r.fun + 1e-6)

    # Branch and bound. `coupe`: lowest bound among nodes dropped because they couldn't gain `ecart`
    racine = g.noeud(bas, haut)
    file, numero, coupe = [(racine[0], 0, racine)] if racine else [], 0, np.inf
    while file and ecoule() < temps and file[0][0] < mieux * (1 - ecart):
        for enfant in g.separer(heapq.heappop(file)[2]):
            n = g.noeud(*enfant)
            numero += 1
            if n is None:
                continue
            z = n[3] / n[3].sum(1, keepdims=True)
            o = g.objectif(z)
            if o < mieux:
                x, mieux = z, o
            if numero % 10 == 0:
                x, mieux = min((x, mieux), g.polir(z, bas0, haut0), key=lambda a: a[1])
            if n[0] >= mieux * (1 - 0.99 * ecart):
                coupe = min(coupe, n[0])
            else:
                heapq.heappush(file, (n[0], numero, n))
    minorant = max(minorant, min(mieux, coupe, file[0][0] if file else np.inf))
    return x, mieux / echelle, max(mieux - minorant, 0.0) / mieux


def realisable(volume, base, prix, admis, capacite, part_max=PART_MAX):
    """True if some shares respect the maximum share and the capacities."""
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
    """Smallest number of 10% steps that makes rule A and the optimisation feasible."""
    for k in range(depart, 500):
        c = capacite * (1 + 0.1 * k)
        if regle_simple(volume, base, prix, admis, c) is not None and realisable(volume, base, prix, admis, c):
            return k
    raise RuntimeError("No solution, even with much higher capacities")


def executer(x, volume, base, prix, admis, capacite):
    """Applies the shares to the real volume, then moves whatever exceeds capacity.

    Returns (quantities (U, F), excess value that nobody could take).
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
