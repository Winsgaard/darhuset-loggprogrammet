"""Uppdateringen: versionsfilen läses, och setup-filen sparas bara när summan stämmer.

Nedladdningen över nätet och den tysta installationen provas inte här; de kan bara provas på
Windows med en byggd setup-fil.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from loggprogrammet.uppdateringen import SETUP, Senaste, spara, tolka

SUMMA = "a" * 64


def test_versionsfilen_las() -> None:
    assert tolka(f"9c1f056\n{SUMMA.upper()}\n") == Senaste("9c1f056", SUMMA)


@pytest.mark.parametrize("text", ["", "9c1f056\n", f"9c1f056\n{SUMMA}\nextra\n", "9c1f056\nkort\n"])
def test_trasig_versionsfil_avvisas(text: str) -> None:
    with pytest.raises(ValueError):
        tolka(text)


def test_setup_sparas(tmp_path: Path) -> None:
    fil = spara(tmp_path, b"setup", hashlib.sha256(b"setup").hexdigest())
    assert fil == tmp_path / SETUP
    assert fil.read_bytes() == b"setup"


def test_fel_summa_sparar_ingenting(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        spara(tmp_path, b"halv", hashlib.sha256(b"hel").hexdigest())
    assert list(tmp_path.iterdir()) == []


def test_en_gammal_setup_skrivs_over(tmp_path: Path) -> None:
    (tmp_path / SETUP).write_bytes(b"forra")
    spara(tmp_path, b"nya", hashlib.sha256(b"nya").hexdigest())
    assert (tmp_path / SETUP).read_bytes() == b"nya"
