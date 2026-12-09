"""Raderna i spelets stridslogg som programmet bryr sig om.

Loggen har en händelse per rad: en tidsstämpel, två mellanslag och sedan fälten med kommatecken
emellan. Programmet läser bara tre slag — bossen börjar, bossen slutar och någon dör — och hoppar
över resten utan att tolka dem, för en raidkväll är miljontals rader.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from datetime import datetime

# "12/9/2026 20:14:03.1234-1  ENCOUNTER_START,..." Månaden står först. Året saknas i äldre loggar,
# och en tidszon efter sekunderna i nyare. Båda tåls; tiden är datorns egen klocka.
TIDSSTÄMPEL = re.compile(
    r"^(\d{1,2})/(\d{1,2})(?:/(\d{4}))? (\d{1,2}):(\d{2}):(\d{2})\.(\d{1,6})(?:[-+]\d+)?\s\s(.*)$"
)
SLAGEN = ("ENCOUNTER_START,", "ENCOUNTER_END,", "UNIT_DIED,")


@dataclass(frozen=True)
class Start:
    tid: datetime
    boss_id: int
    boss: str
    svarighet: int


@dataclass(frozen=True)
class Slut:
    tid: datetime
    boss_id: int
    boss: str
    svarighet: int
    kill: bool


@dataclass(frozen=True)
class Dod:
    tid: datetime
    guid: str
    namn: str

    @property
    def spelare(self) -> bool:
        """Husdjur, adds och bossen dör också i loggen. Bara spelarnas id börjar så här."""
        return self.guid.startswith("Player-")


def _tid(m: re.Match[str], år: int) -> datetime:
    månad, dag, året, tim, minut, sek, del_ = m.groups()[:7]
    return datetime(
        int(året) if året else år,
        int(månad),
        int(dag),
        int(tim),
        int(minut),
        int(sek),
        int(del_.ljust(6, "0")),
    )


def las(rad: str, år: int) -> Start | Slut | Dod | None:
    """Tolkar en rad, eller ger None om den inte är en av de tre eller inte går att läsa.

    `år` används när loggen inte skriver året själv.
    """
    if "ENCOUNTER_" not in rad and "UNIT_DIED" not in rad:
        return None
    m = TIDSSTÄMPEL.match(rad.rstrip("\r\n"))
    if not m:
        return None
    resten = m.group(8)
    if not resten.startswith(SLAGEN):
        return None
    try:
        fält = next(csv.reader([resten]))
        tid = _tid(m, år)
        slag = fält[0]
        if slag == "ENCOUNTER_START":
            return Start(tid, int(fält[1]), fält[2], int(fält[3]))
        if slag == "ENCOUNTER_END":
            return Slut(tid, int(fält[1]), fält[2], int(fält[3]), fält[5] == "1")
        return Dod(tid, fält[5], fält[6])
    except (IndexError, ValueError):
        return None
