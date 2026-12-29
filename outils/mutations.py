"""Check 5: plants errors one by one in a temporary copy. Each one must make a test fail.

The copy has no data, so only the synthetic tests run. The project folder is never modified.
In the copy, the solver is limited to 10 seconds: an error can stop it from converging.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
LIMITE = """import functools
from rebateguard import modele as mo
_origine = mo.optimiser


@functools.wraps(_origine)
def _limite(*args, **options):
    return _origine(*args, **{**options, "temps": 10})


mo.optimiser = _limite
"""
FICHIERS = ("test_phase1.py", "test_phase2a.py", "test_etude.py", "test_controles.py", "test_modele.py")
MUTATIONS = {
    "none (control)": None,
    "threshold shifted by 1%": ("modele", ">= seuils * (1 - TOLERANCE)", ">= seuils * 1.01"),
    "discount on the bracket only": (
        "modele", "return cumul * np.asarray(taux)[palier(cumul, seuils)]",
        "return np.maximum(cumul - seuils[:, 0], 0) * np.asarray(taux)[palier(cumul, seuils)]"),
    "year N data used": ("reglages", "pr.preparer(x[x.annee < annee], annee,",

                                      "pr.preparer(x[x.annee <= annee].assign(annee=lambda z: z.annee.clip(upper=annee - 1)), annee,"),
    "year N prices in the decision": (
        "reglages", "    k = mo.relever(",
        "    pb.prix = pr.realite(x[x.annee < annee], x[x.annee == annee], pb)['prix']\n    k = mo.relever("),
    "duplicated join": ("donnees", "return d.assign(groupe=", "d = pd.concat([d, d.head(3)])\n    return d.assign(groupe="),
    "lines counted twice": ("preparation", "    par = x.groupby(", "    x = pd.concat([x, x.head(5)])\n    par = x.groupby("),
    "capacity ignored at execution": ("modele", "np.maximum(base + arbitrable - capacite, 0.0)", "0 * arbitrable"),
    "capacity ignored in the decision": ("modele", "np.asarray(capacite, float) * echelle",
                                      "np.full(len(seuils), np.inf)"),
    "wrong pack size": ("donnees", '["description", "dosage", "forme", "unites_par_pack"]',
                                '["description", "dosage", "forme"]'),
    "ceiling 1 decided at purchase prices": ("etude", "((1, c.pb.prix), (2, c.reel[\"prix\"]))",
                                       "((1, c.reel[\"prix\"]), (2, c.reel[\"prix\"]))"),
    "ceiling decided with planned volumes": (
        "etude", "        v, b = c.reel[\"volume\"], c.reel[\"base\"]\n",
        "        v, b = c.pb.volumes.mean(0), c.pb.base.mean(0)\n"),
    "ceiling capacities ignored": ("etude", "calcul.GRILLES[g], c.capacite * (1 + 0.1 * k)),",
                                      "calcul.GRILLES[g], c.capacite * 100),"),
    "saving in % multiplied by 3": ("etude", '"gain_%": 100 * (1 - t.net / t.net_A)', '"gain_%": 300 * (1 - t.net / t.net_A)'),
    "decision carried out on planned volumes": ("etude", "ev.evaluer(x, c.reel[\"volume\"],",
                                                 "ev.evaluer(x, c.pb.volumes.mean(0),"),
    "maximum share ignored": ("modele", "np.where(admis, float(part_max), 0.0)", "np.where(admis, 1.0, 0.0)"),
    "scenarios not re-centred": ("preparation", "return centrer(np.maximum(1 + largeur * (centrer(r) - 1), 0.0))",
                                "return r"),
}


def essayer(nom):
    m = MUTATIONS[nom]
    with tempfile.TemporaryDirectory() as t:
        for dossier in ("src", "tests"):
            shutil.copytree(RACINE / dossier, Path(t, dossier), ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
        shutil.copy(RACINE / "pyproject.toml", t)
        Path(t, "tests", "conftest.py").write_text(LIMITE, encoding="utf-8")
        if m:
            f = Path(t, "src", "rebateguard", f"{m[0]}.py")
            s = f.read_text(encoding="utf-8")
            if s.count(m[1]) != 1:
                return nom, "ERROR: text to change not found", ""
            f.write_text(s.replace(m[1], m[2]), encoding="utf-8")
        env = {**os.environ, "PYTHONPATH": str(Path(t, "src")), "PYTHONIOENCODING": "utf-8"}
        def lancer(*args):
            return subprocess.run([sys.executable, *args], cwd=t, env=env, check=False, capture_output=True, text=True,
                                  encoding="utf-8")
        if str(Path(t).resolve()) not in lancer("-c", "import rebateguard; print(rebateguard.__file__)").stdout:
            return nom, "ERROR: the copy isn't being used", ""
        r = lancer("-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", *(f"tests/{f}" for f in FICHIERS))
    echec = re.findall(r"^(?:FAILED|ERROR) tests[\\/]\S+?::(\S+)", r.stdout, re.MULTILINE)
    return nom, "caught" if r.returncode == 1 else "not caught" if r.returncode == 0 else "ERROR", " ".join(echec)


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        r = []
        for x in pool.map(essayer, [n for n in MUTATIONS if not sys.argv[1:] or n in sys.argv[1:]]):
            print(" | ".join(x), flush=True)
            r.append(x)
    raise SystemExit(any(x[1] != ("not caught" if x[0].startswith("none") else "caught") for x in r))
