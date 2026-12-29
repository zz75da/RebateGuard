"""The simulator's reference calculation, written separately from the workbook. No Excel formula is read here."""

import copy

# Public example, entirely made up
EXEMPLE = {
    "nom_f": "Alpha", "nom_c": "Beta", "prix_f": 10.0, "prix_c": 9.7, "nature_f": "Firm", "nature_c": "Firm",
    "volume": 90000, "deplace": 15000,
    "paliers": [(800000, 0.02), (1000000, 0.03)], "vise": 2,
    "volumes": [(-0.10, 0.25), (0.0, 0.50), (0.10, 0.25)], "prix": [(-0.03, 0.30), (0.0, 0.50), (0.02, 0.20)],
}
# Assumed spread around an estimated price. The public file has no measurement taken from the real deliveries
ECART = 0.20
OUI, NON, INCERTAIN = "Yes", "No", "Not enough to decide: get a quote"
AUTRE = "No for this tier, but the move pays off for another reason"
NIVEAUX = 11


def cas(**changements):
    return {**copy.deepcopy(EXEMPLE), **changements}


def palier(achats, paliers):
    """Number and rate of the highest tier reached. Landing exactly on the threshold counts as reaching it."""
    n, taux = 0, 0.0
    for i, (seuil, t) in enumerate(paliers, 1):
        if achats >= seuil:
            n, taux = i, t
    return n, taux


def fourchette(prix, nature):
    return (prix * (1 - ECART), prix * (1 + ECART)) if nature == "Estimated" else (prix, prix)


def neuf_cas(e, prix_f, prix_c):
    lignes = []
    for dv, pv in e["volumes"]:
        for dp, pp in e["prix"]:
            sans = round(e["volume"] * (1 + dv) * prix_f * (1 + dp), 2)
            avec = round((e["volume"] * (1 + dv) + e["deplace"]) * prix_f * (1 + dp), 2)
            chez_c = round(e["deplace"] * prix_c * (1 + dp), 2)
            (ns, ts), (na, ta) = palier(sans, e["paliers"]), palier(avec, e["paliers"])
            net_sans, net_avec = sans - sans * ts + chez_c, avec - avec * ta
            lignes.append({"proba": pv * pp, "sans": sans, "palier_sans": ns, "net_sans": net_sans, "avec": avec,
                           "palier_avec": na, "net_avec": net_avec, "gain": net_sans - net_avec,
                           # Gain from the change of rate, then gain on the units moved at the rate already earned
                           "part_palier": avec * (ta - ts), "part_prix": chez_c - (avec - sans) * (1 - ts)})
    return lignes


def origine_du_gain(z, vise):
    if z["gain"] < -0.005:
        return "Loss"
    if z["gain"] <= 0.005:
        return "No effect"
    if z["part_palier"] <= z["part_prix"]:
        return "Price gap"
    if z["palier_avec"] < vise:
        return "Lower tier kept"
    return "Target tier" if z["palier_sans"] < vise else "Higher tier"


def prix_equilibre(lignes, e):
    """Competitor price that cancels the gain, if nothing else changes."""
    if not e["deplace"]:
        return None
    variation = [1 + dp for _ in e["volumes"] for dp, _ in e["prix"]]
    if len(lignes) == 1:
        variation = [1.0]
    unites = e["deplace"] * sum(z["proba"] * v for z, v in zip(lignes, variation, strict=True))
    return e["prix_c"] - moyenne(lignes, "gain") / unites


def moyenne(lignes, cle):
    return sum(z["proba"] * z[cle] for z in lignes)


def chance(lignes, cle, vise):
    return sum(z["proba"] for z in lignes if z[cle] >= vise)


def remise_nulle(lignes, e):
    """Target tier rate that cancels the gain. None if the effort doesn't put more purchases in that tier."""
    taux = e["paliers"][e["vise"] - 1][1]
    base = sum(z["proba"] * ((z["palier_avec"] == e["vise"]) * z["avec"] - (z["palier_sans"] == e["vise"]) * z["sans"])
               for z in lignes)
    return None if base <= 0 else taux - moyenne(lignes, "gain") / base


def calculer(e):
    lignes = neuf_cas(e, e["prix_f"], e["prix_c"])
    (fb, fh), (cb, ch) = fourchette(e["prix_f"], e["nature_f"]), fourchette(e["prix_c"], e["nature_c"])
    pires, mieux, gains = [], [], []
    for i in range(NIVEAUX):
        pf = fb + (fh - fb) * i / (NIVEAUX - 1)
        for pc, verdicts in ((cb, pires), (ch, mieux)):
            z = neuf_cas(e, pf, pc)
            g = round(moyenne(z, "gain"), 2)
            gains.append(g)
            verdicts.append(g > 0 and chance(z, "palier_avec", e["vise"]) - chance(z, "palier_sans", e["vise"]) > 1e-9)
    centre = [{**lignes[4], "proba": 1.0}]
    if all(pires):
        reponse = OUI
    elif any(mieux):
        reponse = INCERTAIN
    else:
        reponse = AUTRE if min(gains) > 0 else NON
    return {"reponse": reponse, "lignes": lignes, "equilibre_c": prix_equilibre(lignes, e),
            "equilibre_c_centre": prix_equilibre(centre, e),
            "gain_moyen": moyenne(lignes, "gain"), "pire": min(z["gain"] for z in lignes),
            "chance_avec": chance(lignes, "palier_avec", e["vise"]),
            "chance_sans": chance(lignes, "palier_sans", e["vise"]),
            "gain_bas": min(gains), "gain_haut": max(gains), "remise_min": remise_nulle(lignes, e),
            "remise_min_centre": remise_nulle(centre, e), "centre_sans": lignes[4]["net_sans"],
            "centre_avec": lignes[4]["net_avec"], "centre_gain": lignes[4]["gain"]}
