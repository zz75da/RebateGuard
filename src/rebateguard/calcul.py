"""Runs the optimisations in parallel, with a cache keyed on the exact content of the inputs."""
import hashlib
import os
import pickle
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from rebateguard import donnees as dn
from rebateguard import modele as mo

CACHE = dn.RACINE / "outputs" / "cache"
PROCESSUS = min(8, max(1, (os.cpu_count() or 2) - 4))
GRILLES = {"prudente": [0, 0.01, 0.02, 0.03], "centrale": [0, 0.02, 0.03, 0.05], "forte": [0, 0.04, 0.07, 0.10],
           "témoin": [0, 0, 0, 0]}
PRINCIPAL = {"ecart": 1e-3, "temps": 1200}
SENSIBILITE = {"ecart": 2.5e-3, "temps": 300}


def _executer(tache):
    args, options = tache
    h = hashlib.sha256((dn.RACINE / "src" / "rebateguard" / "modele.py").read_bytes())
    for a in args:
        a = np.asarray(a, float)
        h.update(str(a.shape).encode() + a.tobytes())
    h.update(repr(sorted((k, v) for k, v in options.items() if k != "departs")).encode())
    for a in options.get("departs", ()):
        h.update(np.asarray(a, float).tobytes())
    fichier = CACHE / f"{h.hexdigest()[:32]}.pkl"
    if fichier.exists():
        return pickle.loads(fichier.read_bytes())
    r = mo.optimiser(*args, **options)
    CACHE.mkdir(parents=True, exist_ok=True)
    fichier.write_bytes(pickle.dumps(r))
    return r


def lancer(taches):
    """`taches`: list of (arguments, options) for `modele.optimiser`. Results come back in the same order."""
    if len(taches) <= 1 or PROCESSUS <= 1:
        return [_executer(t) for t in taches]
    with ProcessPoolExecutor(PROCESSUS) as pool:
        return list(pool.map(_executer, taches))
