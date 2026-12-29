"""What must never show up in a public file: personal folders, real e-mail addresses, and private words.

The private words (names, for example) sit in data/private_words.txt, which Git ignores: writing them here would publish them.
"""
import getpass
import re

from rebateguard import donnees as dn

MOTS = dn.RACINE / "data" / "private_words.txt"
_mots = {getpass.getuser(), *(MOTS.read_text(encoding="utf-8").split() if MOTS.exists() else [])}
MOTIF = re.compile("|".join([r"users[\\/]", r"[\w.+-]+@(?!exemple\.test)[\w-]+\.[a-z]{2,}", *map(re.escape, sorted(_mots))]), re.IGNORECASE)


def test_le_motif_trouve_ce_qu_il_doit():
    assert all(MOTIF.search(x) for x in ("C:\\Users\\someone\\x", "c:/users/x", "a.b@mail.com", getpass.getuser().upper()))
    assert not MOTIF.search("C:\\RebateGuard pays01@exemple.test")
