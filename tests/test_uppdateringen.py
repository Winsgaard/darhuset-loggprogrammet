"""Uppdateringen: versionsfilen läses, och den nya filen tar den gamlas plats bara när summan stämmer.

Nedladdningen över nätet och omstarten provas inte här; de kan bara provas med en byggd .exe.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from loggprogrammet.uppdateringen import Senaste, byt_ut, stada, tolka

SUMMA = "a" * 64


def test_versionsfilen_las() -> None:
    assert tolka(f"9c1f056\n{SUMMA.upper()}\n") == Senaste("9c1f056", SUMMA)


@pytest.mark.parametrize("text", ["", "9c1f056\n", f"9c1f056\n{SUMMA}\nextra\n", "9c1f056\nkort\n"])
def test_trasig_versionsfil_avvisas(text: str) -> None:
    with pytest.raises(ValueError):
        tolka(text)


def _exe(mapp: Path) -> Path:
    exe = mapp / "Loggprogrammet.exe"
    exe.write_bytes(b"gammal")
    return exe


def test_ny_fil_tar_platsen(tmp_path: Path) -> None:
    exe = _exe(tmp_path)
    byt_ut(exe, b"ny", hashlib.sha256(b"ny").hexdigest())
    assert exe.read_bytes() == b"ny"
    assert (tmp_path / "Loggprogrammet.exe.gammal").read_bytes() == b"gammal"
    assert not (tmp_path / "Loggprogrammet.exe.ny").exists()


def test_fel_summa_rör_ingenting(tmp_path: Path) -> None:
    exe = _exe(tmp_path)
    with pytest.raises(ValueError):
        byt_ut(exe, b"halv", hashlib.sha256(b"hel").hexdigest())
    assert exe.read_bytes() == b"gammal"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["Loggprogrammet.exe"]


def test_ett_andra_byte_efter_det_forsta(tmp_path: Path) -> None:
    """Den förra gamla filen ligger kvar om programmet inte hunnit städa; bytet ska gå ändå."""
    exe = _exe(tmp_path)
    byt_ut(exe, b"ett", hashlib.sha256(b"ett").hexdigest())
    byt_ut(exe, b"tva", hashlib.sha256(b"tva").hexdigest())
    assert exe.read_bytes() == b"tva"
    assert (tmp_path / "Loggprogrammet.exe.gammal").read_bytes() == b"ett"


def test_stadningen(tmp_path: Path) -> None:
    exe = _exe(tmp_path)
    (tmp_path / "Loggprogrammet.exe.gammal").write_bytes(b"x")
    (tmp_path / "Loggprogrammet.exe.ny").write_bytes(b"y")
    stada(exe)
    stada(exe)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["Loggprogrammet.exe"]
