"""What must never show up in a public file: personal folders, real e-mail addresses, the user name and private words.

More private words can go in data/private_words.txt, which Git ignores: writing them here would publish them.
"""
import getpass
import re
import subprocess
from hashlib import sha256

import pytest

from rebateguard import donnees as dn

# The author's full name may appear in two places only, on these exact lines. Fingerprints, so the name isn't a third time here.
SIGNATURES = {"LICENSE": "d35b278f1988b80e8a475a92003b4b5c29d6071a78a35a599d6945d1d1606746",
              "README.md": "c86bd79d2795d10d517ff752d27f809a076f05bb775f6f2e3ac09cc50c8be8e5"}
MOTS = dn.RACINE / "data" / "private_words.txt"


def _lignes(chemin):
    return (dn.RACINE / chemin).read_text(encoding="utf-8").splitlines()


def _signature(ligne, chemin):
    return SIGNATURES.get(chemin) == sha256(ligne.encode()).hexdigest()


LIGNE = next(li for li in _lignes("LICENSE") if _signature(li, "LICENSE"))
NOM = LIGNE.split("2026 ")[1]
_mots = {getpass.getuser(), *NOM.split(), *(MOTS.read_text(encoding="utf-8").split() if MOTS.exists() else [])}
MOTIF = re.compile("|".join([r"users[\\/]", r"[\w.+-]+@(?!exemple\.test)[\w-]+\.[a-z]{2,}", *map(re.escape, sorted(_mots))]), re.IGNORECASE)
FAUX = ("C:\\Users" + "\\someone\\x", "c:/users" + "/x", "a.b" + "@mail.com", getpass.getuser().upper(), NOM.split()[0].lower())


def chercher(texte, chemin=""):
    """First private thing found in a file, or None. The signed line is let through once, nothing else."""
    lignes = texte.splitlines()
    signees = [i for i, li in enumerate(lignes) if _signature(li, chemin)]
    return MOTIF.search("\n".join(li for i, li in enumerate(lignes) if i not in signees[:1]))


def test_le_motif_trouve_ce_qu_il_doit():
    assert all(MOTIF.search(x) for x in FAUX)
    assert not MOTIF.search("C:\\RebateGuard pays01@exemple.test")


def test_nom_accepte_a_deux_endroits_seulement():
    signees = {c: next(li for li in _lignes(c) if _signature(li, c)) for c in SIGNATURES}
    for chemin, ligne in signees.items():
        assert not chercher(ligne, chemin)
        for faux in FAUX:
            assert chercher(f"{ligne}\n{faux}", chemin) and chercher(f"{ligne} {faux}", chemin), "next to the name"
        for ailleurs in ("docs/quality.md", "docs/" + chemin, *(set(SIGNATURES) - {chemin})):
            assert chercher(ligne, ailleurs)
        assert chercher(f"{ligne}\n{ligne}", chemin)


def test_aucun_fichier_versionne_ne_contient_d_info_privee():
    """Every text file in Git. The workbook, slides and Power BI files are binary or have their own tests."""
    try:
        noms = subprocess.check_output(["git", "ls-files", "-z"], cwd=dn.RACINE, stderr=subprocess.DEVNULL).decode().split("\0")
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a Git copy")
    contenus = {f: (dn.RACINE / f).read_bytes() for f in noms if f and (dn.RACINE / f).exists()}
    assert len(contenus) > 50
    trouves = [f for f, b in contenus.items() if b"\0" not in b and chercher(b.decode("utf-8", "replace"), f)]
    assert trouves == []
