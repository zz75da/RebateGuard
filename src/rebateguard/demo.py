"""Démonstration sans donnée réelle, sans Excel et sans Power BI : python -m rebateguard.demo"""

import pandas as pd

from rebateguard import analyses as an
from rebateguard import powerbi as pb
from rebateguard import simulateur as sim

DECALAGE = 15  # les années inventées (2021-2024) sont ramenées avant 2013 : la fonction refuse toute année ultérieure


def effets():
    """Prix-volume-mix des achats inventés de demo/powerbi, par année."""
    liv, prod = (pd.read_csv(pb.DOSSIERS["demo"] / f"{n}.csv", keep_default_na=False) for n in ("livraisons", "produits"))
    x = pd.DataFrame({"annee": liv.DateLivraison.str[:4].astype(int) - DECALAGE, "produit": liv.CleProduit,
                      "sous_classe": liv.CleProduit.map(prod.set_index("CleProduit").SousClasse), "quantite": liv.Quantite,
                      "valeur": liv.Valeur, "prix_symbolique": liv.PrixValide == 0})
    t = an.prix_volume_mix(x).groupby("annee")[["prix", "volume", "mix", "nouveaux", "arretes", "symbolique", "ecart"]].sum()
    return t.rename(index=lambda a: a + DECALAGE)


def main():
    r = sim.calculer(sim.EXEMPLE)
    print("ALL FIGURES BELOW ARE INVENTED (SIMULATED)\n")
    print("1. Is this discount tier worth aiming for?")
    print(f"   Answer: {'Yes' if r['reponse'] == sim.OUI else r['reponse']} | average gain ${r['gain_moyen']:,.0f} | "
          f"minimum discount to negotiate {100 * r['remise_min']:.2f}% | worst case ${r['pire']:,.0f}\n")
    print("2. Why did purchases change? (US$)")
    t = effets().round(0).astype(int)
    t.columns = ["price", "volume", "mix", "new", "stopped", "symbolic", "total"]
    print(t.rename_axis("year").to_string())


if __name__ == "__main__":
    main()
