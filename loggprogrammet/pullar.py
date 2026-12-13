"""Pullen som pågår: från bossens början till dess slut, med spelarna som dog under tiden och
fasbytena den hann till."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from loggprogrammet.faser import FASBYTEN, Fas
from loggprogrammet.loggrader import Dod, Slut, Start

SVARIGHETER = {14: "Normal", 15: "Heroic", 16: "Mythic", 17: "LFR"}


def klocka(sekunder: float) -> str:
    """Tiden in i pullen som 2:31."""
    s = max(0, int(sekunder))
    return f"{s // 60}:{s % 60:02d}"


@dataclass
class Pull:
    boss_id: int
    boss: str
    svarighet: int
    start: datetime
    slut: datetime
    kill: bool
    dodsfall: list[Dod] = field(default_factory=list)

    @property
    def svarighetsgrad(self) -> str:
        return SVARIGHETER.get(self.svarighet, str(self.svarighet))

    @property
    def langd(self) -> str:
        return klocka((self.slut - self.start).total_seconds())

    @property
    def faser(self) -> list[Fas]:
        """Fasbytena pullen hann till. De är fasta tider från bossens början, se `faser.py`."""
        byten = [Fas(self.start + timedelta(seconds=s), namn) for s, namn in FASBYTEN.get((self.boss_id, self.svarighet), ())]
        return [f for f in byten if f.tid < self.slut]

    def in_i_pullen(self, h: Dod | Fas) -> str:
        return klocka((h.tid - self.start).total_seconds())

    def i_ordning(self) -> list[Dod | Fas]:
        """Dödsfallen och fasbytena i tidsordning. Ett fasbyte går före ett dödsfall i samma
        ögonblick: den som dör när fasen börjar dör i den."""
        return sorted([*self.dodsfall, *self.faser], key=lambda h: (h.tid, isinstance(h, Dod)))


def kort_namn(namn: str) -> str:
    """"Kalle-Kazzak" blir "Kalle". Realmen står med i loggen, men alla vet vem Kalle är."""
    return namn.split("-", 1)[0]


class Pullar:
    """Läser händelserna i tur och ordning och lämnar ifrån sig varje pull när den slutat."""

    def __init__(self) -> None:
        self._start: Start | None = None
        self._dodsfall: list[Dod] = []

    @property
    def pagar(self) -> bool:
        return self._start is not None

    def handelse(self, h: Start | Slut | Dod) -> Pull | None:
        if isinstance(h, Start):
            self._start, self._dodsfall = h, []
            return None
        if isinstance(h, Dod):
            if self._start is not None and h.spelare:
                self._dodsfall.append(h)
            return None
        start, dodsfall = self._start, self._dodsfall
        self._start, self._dodsfall = None, []
        # Ett slut utan sin början: programmet startade mitt i pullen, och dödsfallen före det
        # har det aldrig sett. En halv lista är sämre än ingen.
        if start is None or start.boss_id != h.boss_id:
            return None
        return Pull(h.boss_id, h.boss, h.svarighet, start.tid, h.tid, h.kill, dodsfall)
