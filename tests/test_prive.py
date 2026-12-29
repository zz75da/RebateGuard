"""What must never show up in a public file: personal folders, real e-mail addresses, the user name and private words.

More private words can go in data/private_words.txt, which Git ignores: writing them here would publish them.
"""
import getpass
import re
import subprocess
from hashlib import sha256

import pytest
from pptx import Presentation

from rebateguard import donnees as dn

# The author's full name may appear in three places only, on these exact lines. Fingerprints, so the name isn't written here too.
SIGNATURES = {"LICENSE": "d35b278f1988b80e8a475a92003b4b5c29d6071a78a35a599d6945d1d1606746",
              "README.md": "c86bd79d2795d10d517ff752d27f809a076f05bb775f6f2e3ac09cc50c8be8e5",
              "slides/rebateguard.pptx": "5174e94719c2fe38779bd9d937b0b8717824bf537d4e1b84e2e5b37de90aa171"}
MOTS = dn.RACINE / "data" / "private_words.txt"
CHIFFRES = dn.RACINE / "data" / "private_numbers.txt"
FABRICANTS = re.compile("Aurobindo|Cipla|Emcure|Hetero|Matrix|Mylan|Ranbaxy|Strides", re.IGNORECASE)
# Simulated gaps between two strategies, and yearly totals for all manufacturers: they don't give anyone's purchases
APPROUVES = {"16.9", "4.6", "13.5", "2.1", "3.82", "2.48", "20.6", "134.25", "134.23", "5.31", "6.37", "151.7", "136.3"}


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


def _textes():
    """{file: text} for every text file in Git, plus the slides and their notes."""
    try:
        noms = subprocess.check_output(["git", "ls-files", "-z"], cwd=dn.RACINE, stderr=subprocess.DEVNULL).decode().split("\0")
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a Git copy")
    contenus = {f: (dn.RACINE / f).read_bytes() for f in noms if f and (dn.RACINE / f).exists()}
    r = {f: b.decode("utf-8", "replace") for f, b in contenus.items() if b"\0" not in b}
    for f in (f for f in contenus if f.endswith(".pptx")):
        slides = Presentation(dn.RACINE / f).slides
        r[f] = "\n".join([x.text_frame.text for s in slides for x in s.shapes if x.has_text_frame]
                         + [s.notes_slide.notes_text_frame.text for s in slides])
    assert len(r) > 50
    return r


def _montants_non_approuves(ligne):
    if not FABRICANTS.search(ligne):
        return []
    # Percentages and multiples ("1.3 to 1.4 times", "× 1.0 / 1.2 / 1.5") aren't amounts
    sans_pourcents = re.sub(r"[-+]?\d+(\.\d+)?( (to|and) [-+]?\d+(\.\d+)?)?(%| percent| times)|× [\d.]+( / [\d.]+)*", "", ligne)
    return [m for m in re.findall(r"\$ ?\d[\d,]*(?:\.\d+)?|(?<![\d.])\d+\.\d+", sans_pourcents) if m.strip("$ ") not in APPROUVES]


def test_le_motif_trouve_ce_qu_il_doit():
    assert all(MOTIF.search(x) for x in FAUX)
    assert not MOTIF.search("C:\\RebateGuard pays01@exemple.test")


def test_nom_accepte_a_trois_endroits_seulement():
    textes = _textes()
    signees = {c: next(li for li in textes[c].splitlines() if _signature(li, c)) for c in SIGNATURES}
    for chemin, ligne in signees.items():
        assert not chercher(ligne, chemin)
        for faux in FAUX:
            assert chercher(f"{ligne}\n{faux}", chemin) and chercher(f"{ligne} {faux}", chemin), "next to the name"
        for ailleurs in ("docs/quality.md", "docs/" + chemin, *(set(SIGNATURES) - {chemin})):
            assert chercher(ligne, ailleurs)
        assert chercher(f"{ligne}\n{ligne}", chemin)


def test_aucun_fichier_versionne_ne_contient_d_info_privee():
    """Every text file in Git. The workbook, slides and Power BI files are binary or have their own tests."""
    assert [f for f, texte in _textes().items() if chercher(texte, f)] == []


def test_aucun_montant_a_cote_d_un_fabricant():
    """Documents and slides: a line that names a real manufacturer may only carry the amounts approved below."""
    bons = _montants_non_approuves("Gains at Mylan (+13.5), 0.59% without Hetero, from -0.07 to -0.60% without Strides")
    assert bons == [] and _montants_non_approuves("| Mylan | 12.34 |") and _montants_non_approuves("Cipla sold $9M")
    trouves = {}
    for f, texte in _textes().items():
        if f.endswith((".md", ".pptx")):
            for li in texte.splitlines():
                if m := _montants_non_approuves(li):
                    trouves.setdefault(f, []).append(m)
    assert trouves == {}


@pytest.mark.skipif(not CHIFFRES.exists(), reason="my list of removed figures isn't here")
def test_aucun_chiffre_retire_ne_revient():
    """The exact figures taken out before publication. The list stays on my PC: writing it here would publish it."""
    chiffres = [re.escape(c).replace(r"\.", "[.,]") for c in CHIFFRES.read_text(encoding="utf-8").split()]
    motif = re.compile(r"(?<![\d.,:])(" + "|".join(chiffres) + r")(?!\d|[.,]\d)")
    assert len(chiffres) > 40 and all(motif.search(f"| {c} |") and not motif.search(f"9{c}5") for c in CHIFFRES.read_text(encoding="utf-8").split())
    assert [f for f, texte in _textes().items() if f.endswith((".md", ".pptx", ".py")) and motif.search(texte)] == []
