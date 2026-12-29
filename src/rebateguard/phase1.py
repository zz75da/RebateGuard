"""Phase 1, already run. The checks read every year: don't run it again before phase 2C."""
import pandas as pd

from rebateguard import analyses as an
from rebateguard import donnees as dn

SORTIE = dn.RACINE / "outputs" / "phase1"


def main():
    SORTIE.mkdir(parents=True, exist_ok=True)

    def ecrire(t, nom):
        t.to_csv(SORTIE / f"{nom}.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
        return t

    d = dn.charger(annee_max=None)
    mesures = dn.mesurer_reperes(d)
    reperes = ecrire(pd.DataFrame([{"controle": k, "attendu": v, "mesure": mesures[k], "ok": mesures[k] == v}
                                   for k, v in dn.REPERES.items()]), "reperes")
    if not reperes.ok.all():
        raise SystemExit(f"Doesn't match the reference figures, stopping:\n{reperes[~reperes.ok]}")
    journal, signalees = dn.controler(d)
    ecrire(journal, "journal_anomalies")
    ecrire(signalees, "lignes_signalees")
    d = dn.rattacher(d)
    ecrire(d, "achats_propres")
    if len(d) != dn.REPERES["lignes"]:
        raise SystemExit("Some lines were lost")

    d = an.limiter(d)  # nothing below this line sees 2013 or later
    m = an.marquer(d)
    v = m.groupby("fournisseur").valeur.agg(["size", "sum"])
    f = pd.read_csv(dn.REFERENCE / "fournisseurs.csv", sep=";", encoding="utf-8-sig")
    f["lignes_jusqu_2012"] = f.nom_origine.map(v["size"]).fillna(0).astype(int)
    f["valeur_USD_jusqu_2012"] = f.nom_origine.map(v["sum"]).fillna(0).round(2)
    ordre = {"faible": 0, "moyenne": 1, "élevée": 2}
    f = f.sort_values(["confiance", "valeur_USD_jusqu_2012"], key=lambda s: s.map(ordre) if s.name == "confiance" else -s)
    ecrire(f, "fournisseurs_a_relire")
    ecrire(an.cascade(d, m), "cascade")
    arb = m[m.arbitrable]
    ecrire(an.parts(m), "parts_fournisseurs")
    ecrire(an.concentration(m, "groupe"), "concentration_fournisseurs")
    ecrire(an.concentration(arb, "produit"), "concentration_produits_arbitrables")
    ecrire(an.concentration(arb, "fabricant"), "concentration_fabricants_arbitrables")
    ecrire(an.parts(arb, "produit"), "parts_produits_arbitrables")
    ecrire(an.ecarts_prix(m), "ecarts_prix")
    pvm = ecrire(an.prix_volume_mix(m), "prix_volume_mix")
    # Same calculation without distributors: isolates price drops caused by the change of channel
    ecrire(an.prix_volume_mix(m[m.type_fournisseur.ne("distributeur")]), "prix_volume_mix_hors_distributeurs")
    ecrire(an.prix_direct_rdc(d), "prix_direct_rdc")
    print(f"Reference figures: {reperes.ok.sum()}/{len(reperes)} | largest price-volume-mix residual: ${pvm.residu.abs().max():.6f}")
    print(f"Results: {SORTIE}")


if __name__ == "__main__":
    main()
