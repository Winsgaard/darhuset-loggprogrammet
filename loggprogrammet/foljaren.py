"""Följer den nyaste stridsloggen i spelets Logs-mapp och lämnar ifrån sig de rader som spelar roll.

Spelet skriver `WoWCombatLog-<datum>_<tid>.txt` och börjar en ny fil varje gång loggningen slås på.
Programmet börjar i slutet av den nyaste filen, så att en kväll som redan pågått inte läses om, och
går över till en nyare fil från dess början när en sådan dyker upp.

**Det ska knappt synas på datorn.** En raidkväll är miljontals rader, och nästan alla är skada och
läkning. Följaren letar efter de få orden direkt i filens bytes, vilket görs i C, och gör bara de
träffade raderna till text. Resten tolkas aldrig.
"""

from __future__ import annotations

from pathlib import Path

MÖNSTER = "WoWCombatLog*.txt"
ORDEN = (b"ENCOUNTER_START,", b"ENCOUNTER_END,", b"UNIT_DIED,")
# Så mycket läses åt gången. En raidkväll med avancerad loggning är några megabyte i minuten.
BIT = 8 * 1024 * 1024
# Står filen still letas en nyare fil högst så här ofta, räknat i läsningar.
LETA_VART = 10


def utvalda(buf: bytes, orden: tuple[bytes, ...] = ORDEN) -> list[str]:
    """De hela rader i `buf` som innehåller något av orden, i filens ordning."""
    rader: dict[int, bytes] = {}
    for ord_ in orden:
        i = buf.find(ord_)
        while i != -1:
            a = buf.rfind(b"\n", 0, i) + 1
            b = buf.find(b"\n", i)
            if b == -1:
                b = len(buf)
            rader[a] = buf[a:b]
            i = buf.find(ord_, b)
    return [rader[a].decode("utf-8", errors="replace").rstrip("\r") for a in sorted(rader)]


class Foljaren:
    def __init__(self, mapp: Path) -> None:
        self.mapp = mapp
        self.fil: Path | None = None
        self._pos = 0
        self._rest = b""
        self._still = 0

    def nyaste(self) -> Path | None:
        filer = [p for p in self.mapp.glob(MÖNSTER) if p.is_file()]
        return max(filer, key=lambda p: p.stat().st_mtime, default=None)

    def _byt(self, fil: Path | None, pos: int) -> None:
        self.fil, self._pos, self._rest, self._still = fil, pos, b"", 0

    def nya_rader(self) -> list[str]:
        """Raderna som skrivits sedan förra gången. En halv rad sist väntar till nästa gång."""
        if self.fil is None:
            self._still += 1
            if self._still % LETA_VART != 1:
                return []
            fil = self.nyaste()
            if fil is not None:
                self._byt(fil, fil.stat().st_size)
            return []
        try:
            storlek = self.fil.stat().st_size
        except OSError:
            self._byt(None, 0)
            return []
        if storlek < self._pos:
            # Filen har tömts och börjat om.
            self._byt(self.fil, 0)
        if storlek == self._pos:
            self._still += 1
            if self._still % LETA_VART == 0:
                nyare = self.nyaste()
                if nyare is not None and nyare != self.fil:
                    self._byt(nyare, 0)
            return []
        self._still = 0
        with self.fil.open("rb") as f:
            f.seek(self._pos)
            data = f.read(BIT)
        self._pos += len(data)
        buf = self._rest + data
        slut = buf.rfind(b"\n") + 1
        self._rest = buf[slut:]
        return utvalda(buf[:slut])
