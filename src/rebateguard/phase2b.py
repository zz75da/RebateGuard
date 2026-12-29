"""Phase 2B après l'étiquette : plafond, gains 2009-2012, sensibilités et contrôles B. Jamais 2013-2014.

Le verdict vient du plafond seul. Tout le reste est « exploratoire, après verdict », dans un dossier à part.

python -m rebateguard.phase2b [plafond | gains | sensibilites | controles]
"""
import subprocess
import sys
import time

import numpy as np

from rebateguard import calcul, etude
from rebateguard import donnees as dn
from rebateguard import reglages as rg


def etiquette(nom="protocole-v1"):
    """Refuse de calculer un gain sur volumes réels tant que le protocole n'est pas figé."""
    r = subprocess.run(["git", "tag", "--merged", "HEAD", "--list", nom], cwd=dn.RACINE, capture_output=True, text=True,
                       check=True)
    if not r.stdout.strip():
        raise SystemExit(f"Étiquette {nom} absente : aucun gain n'est calculé.")


def principal(x, p):
    cas = etude.construire(x, rg.ANNEES, p)
    return cas, etude.decider(cas, etude.GRILLES, calcul.PRINCIPAL)


def plafond(x, p):
    t = rg.ecrire(etude.plafonds(etude.construire(x, rg.ANNEES, p), etude.GRILLES), "plafonds")
    print(t.round(3).to_string())


def gains(x, p):
    cas, d = principal(x, p)
    m = rg.ecrire(etude.mesurer(cas, d), "mesures")
    rg.ecrire(etude.gains(m), "gains")
    rg.ecrire(etude.gains(m, "B"), "gains_contre_B")
    print(etude.gains(m).round(3).to_string())


def sensibilites(x, p):
    cas, d = principal(x, p)
    t = etude.pd.concat([etude.prix_estimes(cas, d), etude.sensibilites(
        dn.rattacher(dn.charger()), rg.ANNEES, p, derniere_annee=dn.ANNEE_MAX)], ignore_index=True)
    rg.ecrire(t, "sensibilites")
    print(t[t.strategie == "C"][["sensibilite", "annee", "gain_M$", "gain_%", "ecart_solveur_%"]].round(3).to_string())


def controles(x, p):
    cas, d = principal(x, p)
    parfaite = rg.ecrire(etude.decision_parfaite(cas, d), "controle_8a")
    print(parfaite.round(3).to_string())
    dec = rg.ecrire(etude.decomposer(cas, d), "decomposition")
    s = dec.groupby(["annee", "grille"]).agg(somme=("gain", "sum"), total=("total", "first"), cout=("cout", "first"))
    print("8b, plus grand écart en % du coût :", (100 * (s.somme - s.total).abs() / s.cout).max())
    if not parfaite.ok.all() or not np.allclose(s.somme, s.total, atol=1e-4 * s.cout.min()):
        raise SystemExit("BLOCAGE : contrôle 8 échoué")
    print(rg.ecrire(etude.retraits(x, cas, d, p), "controle_9a").round(3).to_string())
    print(rg.ecrire(etude.reechantillonner(x, cas, d, p), "controle_9b").round(3).to_string())


if __name__ == "__main__":
    etiquette()
    debut = time.time()
    if sys.argv[1] != "plafond":
        rg.SORTIE = rg.SORTIE / "exploratoire"
    {"plafond": plafond, "gains": gains, "sensibilites": sensibilites, "controles": controles}[sys.argv[1]](
        rg.lignes(), rg.parametres())
    print(f"{time.time() - debut:.0f} s")
