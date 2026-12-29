"""One-off final test on 2013-2014 (phase 2C). DO NOT RUN without explicit approval.

python -m rebateguard.test_final --lancer-le-test-final-unique
"""
import hashlib
import json
import subprocess
import sys
from datetime import datetime

from rebateguard import calcul, etude
from rebateguard import donnees as dn
from rebateguard import preparation as pr
from rebateguard import reglages as rg

OPTION = "--lancer-le-test-final-unique"
ANNEES = (2013, 2014)
VERROU = dn.RACINE / "outputs" / "phase2c" / "verrou.json"


def _git(*args):
    return subprocess.run(["git", *args], cwd=dn.RACINE, capture_output=True, text=True, check=True).stdout.strip()


def verrouiller(arguments, verrou=VERROU, git=_git):
    """Every check happens before any data is read."""
    if arguments != [OPTION]:
        raise SystemExit(f"Final test not run: the {OPTION} option is required.")
    if verrou.exists():
        raise SystemExit("Final test already run: it can't be run twice.")
    if not git("tag", "--merged", "HEAD", "--list", "protocole-v1"):
        raise SystemExit("Tag protocole-v1 is missing.")
    if git("status", "--porcelain"):
        raise SystemExit("There are uncommitted changes in Git.")
    verrou.parent.mkdir(parents=True, exist_ok=True)
    with verrou.open("x", encoding="utf-8") as f:
        json.dump({"date": datetime.now().isoformat(timespec="seconds"), "commit": git("rev-parse", "HEAD"),
                   "donnees_sha256": hashlib.sha256(dn.BRUT.read_bytes()).hexdigest()}, f, indent=2)


def executer():
    p = rg.parametres()
    complet = dn.rattacher(dn.charger(annee_max=2015))
    x = pr.lignes_utiles(complet[complet.annee <= max(ANNEES)])
    cas = etude.construire(x, ANNEES, p)
    d = etude.decider(cas, etude.GRILLES, calcul.PRINCIPAL)
    m = etude.mesurer(cas, d)
    rg.SORTIE = VERROU.parent
    rg.ecrire(m, "mesures")
    rg.ecrire(etude.gains(m), "gains")
    rg.ecrire(etude.gains(m, "B"), "gains_contre_B")
    rg.ecrire(etude.plafonds(cas, etude.GRILLES), "plafonds")
    rg.ecrire(etude.prix_estimes(cas, d), "sensibilite_prix")
    # Only the "6 months" sensitivity reads the warehouse lines from January to June 2015
    juin = complet[(complet.annee <= 2014) | (~complet.direct & (complet.date_livraison < "2015-07-01"))]
    rg.ecrire(etude.sensibilites(juin, ANNEES, p, derniere_annee=2015), "sensibilites")


if __name__ == "__main__":
    verrouiller(sys.argv[1:])
    executer()
