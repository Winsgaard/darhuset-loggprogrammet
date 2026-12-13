"""Knappen Update: programmet hämtar den senaste installationen från GitHub och kör den tyst.

Inget kollas av sig självt, bara när någon klickar. Releasen `senaste` bär två filer:
`Loggprogrammet-setup.exe` och `version.txt`, med versionen på första raden och setup-filens
SHA-256 på andra. Stämmer inte summan körs inget — en halv nedladdning är värre än ingen.

Setup-filen sparas i Windows tillfälliga mapp och läses in en gång till innan den körs. Har
Windows tagit bort den under tiden märks det där, och programmet säger det i stället för att
starta något som inte finns. Själva bytet gör installationen: den stänger programmet, lägger de
nya filerna och startar det igen. Se installation.iss.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import tempfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path

RELEASE = "https://github.com/Winsgaard/darhuset-loggprogrammet/releases/download/senaste/"
SETUP = "Loggprogrammet-setup.exe"
SEKUNDER = 60
TYST = ["/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CLOSEAPPLICATIONS", "/FORCECLOSEAPPLICATIONS"]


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


def installerat() -> bool:
    """Sant när det är det byggda programmet som körs, inte källkoden."""
    return bool(getattr(sys, "frozen", False))


def spara(mapp: Path, innehall: bytes, sha256: str) -> Path:
    """Sparar setup-filen och läser den igen. Stämmer något inte finns ingen fil kvar."""
    if hashlib.sha256(innehall).hexdigest() != sha256:
        raise ValueError("The download did not match. GitHub may be mid-build; try again in a minute.")
    fil = mapp / SETUP
    fil.write_bytes(innehall)
    try:
        tillbaka = fil.read_bytes()
    except OSError as fel:
        raise OSError("Windows removed the downloaded update before it could run.") from fel
    if hashlib.sha256(tillbaka).hexdigest() != sha256:
        fil.unlink(missing_ok=True)
        raise ValueError("The saved update was changed on disk. Nothing was installed.")
    return fil


def ladda_ner(senaste: Senaste) -> Path:
    return spara(Path(tempfile.gettempdir()), _hamta(SETUP), senaste.sha256)


def installera(setup: Path) -> None:
    """Startar installationen tyst. Programmet ska stänga sig direkt efteråt."""
    miljo = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
    subprocess.Popen([str(setup), *TYST], env=miljo, close_fds=True)
