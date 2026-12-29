"""Prototype: splitting a buying group's volumes when suppliers give tiered year-end discounts.

100% SYNTHETIC DATA. Compares three ways of deciding, on several fictional markets:
  A. simple rule: 70% to the supplier with the best listed discount, 30% to the next one
  B. optimisation on the AVERAGE planned volume
  C. optimisation over many volume scenarios (stochastic)
All of them are evaluated on volumes the optimisers have never seen.
Usage: python prototype_renouvellement.py [number_of_markets]
"""
import sys
import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

C, S, K = 6, 5, 4            # categories, suppliers, tiers
W_TRAIN, W_TEST = 30, 5000   # scenarios for optimising / testing
MAX_SHARE = 0.70             # at least two sources per category
SD_COMMON, SD_CAT = 0.08, 0.10


def market(rng):
    mean = rng.uniform(5, 30, C)                       # EUR M per category
    price = rng.uniform(0.96, 1.04, (C, S))            # price index before discount
    ref = mean.sum() / S
    thr = np.zeros((S, K))
    thr[:, 1:] = ref * np.array([0.7, 1.1, 1.6]) * rng.uniform(0.8, 1.2, (S, 1))
    rate = np.zeros((S, K))
    rate[:, 0] = rng.uniform(0.00, 0.02, S)
    rate[:, 1:] = rate[:, [0]] + np.cumsum(rng.uniform(0.01, 0.03, (S, K - 1)), axis=1)
    return mean, price, thr, rate


def volumes(rng, mean, n):
    common = rng.normal(0, SD_COMMON, (n, 1))
    return mean * np.clip(1 + common + rng.normal(0, SD_CAT, (n, C)), 0.4, None)


def net_cost(x, vol, price, thr, rate):
    spend = vol @ (price * x)                          # (scenarios, suppliers)
    tier = (spend[:, :, None] >= thr[None] - 1e-7).sum(2) - 1
    return (spend * (1 - rate[np.arange(S), tier])).sum(1)   # discount on the whole volume


def simple_rule(price, rate):
    x = np.zeros((C, S))
    order = np.argsort(price * (1 - rate[:, -1]), axis=1)
    x[np.arange(C), order[:, 0]] = MAX_SHARE
    x[np.arange(C), order[:, 1]] = 1 - MAX_SHARE
    return x


def optimise(vol, price, thr, rate):
    W, nx, ny = len(vol), C * S, len(vol) * S * K
    n = nx + 2 * ny
    ix = lambda c, s: c * S + s
    iy = lambda w, s, k: nx + (w * S + s) * K + k
    iz = lambda w, s, k: nx + ny + (w * S + s) * K + k
    big = vol.sum(1).max() * price.max() * 1.01
    cost = np.zeros(n)
    A = lil_matrix((C + W * S * (2 + 2 * K), n))
    lo, hi, r = [], [], 0
    for c in range(C):
        for s in range(S):
            A[r, ix(c, s)] = 1
        lo.append(1); hi.append(1); r += 1
    for w in range(W):
        for s in range(S):
            for k in range(K):
                A[r, iy(w, s, k)] = 1
                cost[iy(w, s, k)] = (1 - rate[s, k]) / W
            for c in range(C):
                A[r, ix(c, s)] = -vol[w, c] * price[c, s]
            lo.append(0); hi.append(0); r += 1
            for k in range(K):
                A[r, iz(w, s, k)] = 1
            lo.append(1); hi.append(1); r += 1
            for k in range(K):
                A[r, iy(w, s, k)] = 1; A[r, iz(w, s, k)] = -big
                lo.append(-np.inf); hi.append(0); r += 1
                A[r, iy(w, s, k)] = 1; A[r, iz(w, s, k)] = -thr[s, k]
                lo.append(0); hi.append(np.inf); r += 1
    ub = np.concatenate([np.full(nx, MAX_SHARE), np.full(ny, big), np.ones(ny)])
    integ = np.concatenate([np.zeros(nx + ny), np.ones(ny)])
    res = milp(cost, constraints=LinearConstraint(A.tocsr(), lo, hi), bounds=Bounds(0, ub),
               integrality=integ, options={"time_limit": 25, "mip_rel_gap": 5e-4})
    if res.x is None:
        raise RuntimeError(res.message)
    x = np.clip(res.x[:nx].reshape(C, S), 0, None)
    return x / x.sum(1, keepdims=True), res.fun, res.mip_gap


rows = []
for seed in range(int(sys.argv[1]) if len(sys.argv) > 1 else 20):
    rng = np.random.default_rng(seed)
    mean, price, thr, rate = market(rng)
    train, test = volumes(rng, mean, W_TRAIN), volumes(rng, mean, W_TEST)
    p = (price, thr, rate)
    xa = simple_rule(price, rate)
    xb, promised, _ = optimise(mean[None], *p)
    xc, _, gap = optimise(train, *p)
    a, b, c = (net_cost(x, test, *p) for x in (xa, xb, xc))
    q = lambda v: np.sort(v)[-W_TEST // 10:].mean()    # average cost of the 10% worst cases
    rows.append(dict(marche=seed, volume=mean.sum(), A=a.mean(), B=b.mean(), C=c.mean(), B_promis=promised,
                     A_pire=q(a), B_pire=q(b), C_pire=q(c), gap_C=gap))
    print(seed, "ok", flush=True)

d = pd.DataFrame(rows)
d["gain_promis_B_%"] = 100 * (d.A - d.B_promis) / d.A
d["gain_reel_B_%"] = 100 * (d.A - d.B) / d.A
d["gain_reel_C_%"] = 100 * (d.A - d.C) / d.A
d["C_vs_B_%"] = 100 * (d.B - d.C) / d.B
d.to_csv("resultats_prototype.csv", index=False)
cols = ["gain_promis_B_%", "gain_reel_B_%", "gain_reel_C_%", "C_vs_B_%", "gap_C"]
print(d[cols].describe().round(3).to_string())
boot = np.random.default_rng(0)
for col in cols[:4]:
    m = [boot.choice(d[col], len(d)).mean() for _ in range(5000)]
    print(col, "mean", round(d[col].mean(), 2), "95% CI", np.percentile(m, [2.5, 97.5]).round(2))
print("C better than B:", (d.C < d.B).sum(), "/", len(d), "| B worse than A:", (d.B > d.A).sum())
