"""Sajten: nyckeln och wipen programmet skickar till darhuset.app.

Programmet pratar med sajten bara när något hänt: när en nyckel klistrats in, och när
raidledaren valt var en wipe började. Nyckeln skapar admin under Admin → System på sajten, och
den visas upp vid varje fråga. Utan rätt nyckel tar sajten inte emot något.

Sajten hittar pullen på starttiden och dödsfallet på namnet och tiden in i pullen, så tiderna
skickas som de står i loggen: datorns egen klocka, med datorns tidszon. Se `darhuset-hub`,
`src/darhuset/loggprogrammet.py`.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request

from loggprogrammet.faser import Fas
from loggprogrammet.loggrader import Dod
from loggprogrammet.pullar import Pull
from loggprogrammet.version import VERSION

ADRESS = "https://darhuset.app/loggprogrammet/"
SEKUNDER = 15

# Sajtens svar som det står på pullens rad.
BESKED = {
    "applied": "on site",
    "waiting": "saved, waits for the log",
    "unmatched": "site found no such death",
}


class FelNyckel(Exception):
    """Sajten känner inte igen nyckeln."""


def innehall(pull: Pull, val: Dod | Fas) -> dict:
    """Wipen som sajten vill ha den."""
    return {
        "boss": pull.boss,
        "boss_id": pull.boss_id,
        "difficulty": pull.svarighet,
        "start": pull.start.astimezone().isoformat(),
        "end": pull.slut.astimezone().isoformat(),
        "choice": {
            "kind": "phase" if isinstance(val, Fas) else "death",
            "ms": max(0, round((val.tid - pull.start).total_seconds() * 1000)),
            "name": val.namn,
        },
    }


def _fraga(metod: str, vag: str, nyckel: str, data: dict | None = None) -> dict:
    fraga = urllib.request.Request(
        ADRESS + vag,
        data=json.dumps(data).encode() if data is not None else None,
        method=metod,
        headers={
            "Authorization": f"Bearer {nyckel}",
            "Content-Type": "application/json",
            "User-Agent": f"Darhuset-Loggprogrammet/{VERSION}",
        },
    )
    try:
        with urllib.request.urlopen(fraga, timeout=SEKUNDER) as svar:
            return json.loads(svar.read() or b"{}")
    except urllib.error.HTTPError as fel:
        if fel.code == 401:
            raise FelNyckel("wrong site key") from fel
        raise


def prova(nyckel: str) -> None:
    """Kastar FelNyckel när sajten inte känner igen nyckeln."""
    _fraga("GET", "key", nyckel)


def skicka(nyckel: str, pull: Pull, val: Dod | Fas) -> str:
    """Skickar wipen och svarar med beskedet för pullens rad."""
    svar = _fraga("POST", "wipe", nyckel, innehall(pull, val))
    return BESKED.get(str(svar.get("status")), "sent")
