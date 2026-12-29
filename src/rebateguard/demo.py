"""Demo without real data, Excel or Power BI: python -m rebateguard.demo"""

import pandas as pd

from rebateguard import analyses as an
from rebateguard import extrait
from rebateguard import powerbi as pb
from rebateguard import simulateur as sim

DECALAGE = 15  # the made-up years (2021-2024) are shifted before 2013, because the function rejects anything later


def effets():
    """Price-volume-mix of the made-up purchases in demo/powerbi, by year."""
    liv, prod = (pd.read_csv(pb.DOSSIERS["demo"] / f"{n}.csv", keep_default_na=False) for n in ("livraisons", "produits"))
    x = pd.DataFrame({"annee": liv.DateLivraison.str[:4].astype(int) - DECALAGE, "produit": liv.CleProduit,
                      "sous_classe": liv.CleProduit.map(prod.set_index("CleProduit").SousClasse), "quantite": liv.Quantite,
                      "valeur": liv.Valeur, "prix_symbolique": liv.PrixValide == 0})
    t = an.prix_volume_mix(x).groupby("annee")[["prix", "volume", "mix", "nouveaux", "arretes", "symbolique", "ecart"]].sum()
    return t.rename(index=lambda a: a + DECALAGE)


def main():
    r = sim.calculer(sim.EXEMPLE)
    print("Heads up: every figure below is made up (SIMULATED)\n")
    print("1. Is this discount tier worth chasing?")
    print(f"   Answer: {r['reponse']} | average gain ${r['gain_moyen']:,.0f} | "
          f"minimum discount to negotiate {100 * r['remise_min']:.2f}% | worst case -${-r['pire']:,.0f}\n")
    print("2. Why did purchases change? (US$)")
    t = effets().round(0).astype(int)
    t.columns = ["price", "volume", "mix", "new", "stopped", "symbolic", "total"]
    print(t.rename_axis("year").to_string())
    print("\n3. Twenty made-up lines you can check by hand (demo/extract)")
    t = extrait.comparer()
    print(t[["expected", "code", "same"]].rename(columns={"expected": "by hand"}).to_string(
        float_format=lambda v: f"{v:,.3f}".rstrip("0").rstrip(".")))
    print(f"   {t.same.sum()} of {len(t)} match")


if __name__ == "__main__":
    main()
