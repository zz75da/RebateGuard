"""Cost of a decision rewritten separately, in plain Python, to check the main code.

Deliberately imports no other module of the project: only the protocol's rules are shared.
"""
from collections import defaultdict
from statistics import mean, median


def _prix(lignes):
    """(product, manufacturer, year) -> average price. Distributors only if there's no other sale."""
    s = defaultdict(lambda: [0.0, 0.0])
    for r in lignes:
        if r["libre"]:
            c = s[r["produit"], r["fabricant"], r["annee"], r["type_fournisseur"] == "distributeur"]
            c[0] += r["valeur"]
            c[1] += r["quantite"]
    prix = {}
    for dist in (True, False):  # non-distributor sales overwrite the others
        prix.update({cle[:3]: v / q for cle, (v, q) in s.items() if cle[3] == dist})
    return prix


def _hausse(prix, produit, a):
    r = [v / prix[p, f, a - 1] for (p, f, b), v in prix.items() if p == produit and b == a and (p, f, a - 1) in prix]
    return median(r) if r else 1.0


def cout(lignes, annee, parts, pas, taux):
    """Net cost of `parts` {(product, manufacturer): share} in `annee`, from the raw lines in scope.

    `pas`: number of 10% capacity increases. Returns (net cost, expected products, expected manufacturers).
    """
    passe = [r for r in lignes if r["annee"] < annee]
    present = [r for r in lignes if r["annee"] == annee]
    avant = [r for r in passe if r["annee"] == annee - 1]

    # Who can sell what, and what's the forecast (last year)?
    vendeurs, prevu = defaultdict(set), defaultdict(float)
    for r in passe:
        if r["libre"]:
            vendeurs[r["produit"]].add(r["fabricant"])
    for r in avant:
        if r["libre"]:
            prevu[r["produit"]] += r["quantite"]
    produits = {p for p, f in vendeurs.items() if len(f) >= 2 and prevu[p] > 0}
    fabricants = {f for p in produits for f in vendeurs[p]}

    # Decision prices, then evaluation prices
    anciens = _prix(passe)
    recents = _prix(avant + present)
    decision, evaluation = {}, {}
    for p in produits:
        for f in vendeurs[p]:
            dernier = max(a for (q, g, a) in anciens if q == p and g == f)
            v = anciens[p, f, dernier]
            for a in range(dernier + 1, annee):
                v *= _hausse(anciens, p, a)
            decision[p, f] = v
            evaluation[p, f] = recents.get((p, f, annee), v * _hausse(recents, p, annee))

    # Thresholds and capacities
    cumul_avant = {f: sum(r["valeur"] for r in avant if r["fabricant"] == f) for f in fabricants}
    total_avant = sum(r["valeur"] for r in avant)
    depense = sum(prevu[p] * mean(decision[p, f] for f in vendeurs[p]) for p in produits)
    capacite = {f: max(1.6 * cumul_avant[f], 0.05 * depense) * (1 + 0.1 * pas) for f in fabricants}

    # Real volumes: what follows the decision, and what is copied as is
    volume, base = defaultdict(float), defaultdict(float)
    for r in present:
        if r["libre"] and r["produit"] in produits:
            volume[r["produit"]] += r["quantite"]
        elif r["fabricant"] in fabricants:
            base[r["fabricant"]] += r["valeur"]

    # Capacity overruns, at decision prices
    q = {c: volume[c[0]] * parts.get(c, 0.0) for c in decision}
    retire, place = {}, {}
    for f in fabricants:
        v = sum(q[c] * decision[c] for c in q if c[1] == f)
        trop = min(max(base[f] + v - capacite[f], 0.0), v)
        place[f] = 0.0 if trop > 0 else max(capacite[f] - base[f] - v, 0.0)
        retire.update({c: n * trop / v if v > 0 else 0.0 for c, n in q.items() if c[1] == f})
    for c in q:
        q[c] -= retire[c]
    for p in sorted(produits, key=lambda p: -sum(retire[c] * decision[c] for c in retire if c[0] == p)):
        siens = [c for c in retire if c[0] == p]
        reste = retire_p = sum(retire[c] for c in siens)
        for c in sorted(siens, key=lambda c: decision[c]):
            pris = min(reste, place[c[1]] / decision[c])
            q[c] += pris
            place[c[1]] -= pris * decision[c]
            reste -= pris
        if retire_p > 0:
            for c in siens:
                q[c] += retire[c] * reste / retire_p

    # Tiers and discounts on the whole yearly total, at evaluation prices
    net = 0.0
    for f in fabricants:
        cumul = base[f] + sum(q[c] * evaluation[c] for c in q if c[1] == f)
        reference = max(cumul_avant[f], 0.01 * total_avant)
        t = taux[0]
        for multiple, palier in ((1.0, taux[1]), (1.2, taux[2]), (1.5, taux[3])):
            if cumul >= multiple * reference * (1 - 1e-9):
                t = palier
        net += cumul * (1 - t)
    return net, produits, fabricants
