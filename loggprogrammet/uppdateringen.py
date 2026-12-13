"""Knappen Update: programmet hämtar den senaste byggda versionen från GitHub och byter ut sig själv.

Inget kollas av sig självt, bara när någon klickar. Releasen `senaste` bär två filer: själva
.exe-filen och `version.txt`, med versionen på första raden och .exe-filens SHA-256 på andra.
Stämmer inte summan läggs inget in — en halv nedladdning är värre än ingen.

Windows låter inte ett program som kör skriva över sin egen fil, men det får byta namn på den.
Den gamla blir därför `Loggprogrammet.exe.gammal`, den nya tar dess plats, och den gamla tas bort
nästa gång programmet startar.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

RELEASE = "https://github.com/Winsgaard/darhuset-loggprogrammet/releases/download/senaste/"
EXE = "Loggprogrammet.exe"
SEKUNDER = 60


@dataclass(frozen=True)
class Senaste:
    version: str
    sha256: str


def tolka(text: str) -> Senaste:
    delar = text.split()
    if len(delar) != 2 or len(delar[1]) != 64:
        raise ValueError("version.txt on GitHub looks wrong")
    return Senaste(delar[0], delar[1].lower())


def _hamta(namn: str) -> bytes:
    with urllib.request.urlopen(RELEASE + namn, timeout=SEKUNDER) as svar:
        return svar.read()


def senaste() -> Senaste:
    return tolka(_hamta("version.txt").decode("ascii"))


def ladda_ner() -> bytes:
    return _hamta(EXE)


def var_jag_ligger() -> Path | None:
    """Den .exe-fil som körs, eller None när programmet körs från källkoden."""
    return Path(sys.executable) if getattr(sys, "frozen", False) else None


def _gammal(exe: Path) -> Path:
    return exe.with_name(exe.name + ".gammal")


def _ny(exe: Path) -> Path:
    return exe.with_name(exe.name + ".ny")


def byt_ut(exe: Path, innehall: bytes, sha256: str) -> None:
    """Lägger den nya filen där den gamla låg. Går något snett ligger den gamla kvar."""
    if hashlib.sha256(innehall).hexdigest() != sha256:
        raise ValueError("The download did not match. GitHub may be mid-build; try again in a minute.")
    ny, gammal = _ny(exe), _gammal(exe)
    ny.write_bytes(innehall)
    gammal.unlink(missing_ok=True)
    exe.rename(gammal)
    try:
        ny.rename(exe)
    except OSError:
        gammal.rename(exe)
        raise


def stada(exe: Path) -> None:
    """Tar bort det förra bytet lämnade. Kör den gamla fortfarande får det vänta till nästa start."""
    for rest in (_gammal(exe), _ny(exe)):
        try:
            rest.unlink(missing_ok=True)
        except OSError:
            pass


def starta(exe: Path) -> None:
    """Startar den nya filen som ett eget program, inte som en del av det som stänger."""
    miljo = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
    subprocess.Popen([str(exe)], env=miljo, close_fds=True)
