"""Wiperna som ska till sajten. Var och en skickas i en egen tråd, så att fönstret och följaren inte
står still under tiden, och beskedet hamnar på pullens rad: att det skickas, vad sajten svarade,
eller varför det inte kom fram.

En wipe som inte kom fram skickas igen nästa gång något kommer fram, eller när en nyckel sparats.
Programmet frågar alltså aldrig sajten med jämna mellanrum.
"""

from __future__ import annotations

import threading
import tkinter as tk
from collections.abc import Callable
from dataclasses import dataclass

from loggprogrammet import installningar, sajten
from loggprogrammet.faser import Fas
from loggprogrammet.loggrader import Dod
from loggprogrammet.pullar import Pull


@dataclass(eq=False)
class Rad:
    """En rad i fönstrets lista: pullen, och vad sajten sagt om den."""

    text: str
    sajt: str = ""

    def __str__(self) -> str:
        return f"{self.text} · {self.sajt}" if self.sajt else self.text


class Sandningen:
    def __init__(self, rot: tk.Tk, rita: Callable[[Rad], None]) -> None:
        self.rot, self._rita = rot, rita
        self.osanda: list[tuple[Pull, Dod | Fas, Rad]] = []

    def skicka(self, pull: Pull, val: Dod | Fas, rad: Rad) -> None:
        nyckel = installningar.nyckel()
        if not nyckel:
            self._klart(pull, val, rad, None, "not sent: no site key")
            return
        rad.sajt = "sending…"
        self._rita(rad)
        threading.Thread(target=self._trad, args=(nyckel, pull, val, rad), daemon=True).start()

    def _trad(self, nyckel: str, pull: Pull, val: Dod | Fas, rad: Rad) -> None:
        try:
            besked = sajten.skicka(nyckel, pull, val)
        except sajten.FelNyckel:
            self.rot.after(0, self._klart, pull, val, rad, None, "not sent: wrong site key")
        except Exception as fel:
            self.rot.after(0, self._klart, pull, val, rad, None, f"not sent: {fel}")
        else:
            self.rot.after(0, self._klart, pull, val, rad, besked, None)

    def _klart(self, pull: Pull, val: Dod | Fas, rad: Rad, besked: str | None, fel: str | None) -> None:
        rad.sajt = besked or fel or ""
        self._rita(rad)
        if fel:
            self.osanda.append((pull, val, rad))
        else:
            self.igen()

    def igen(self) -> None:
        """Skickar det som inte kom fram förut."""
        vantande, self.osanda = self.osanda, []
        for pull, val, rad in vantande:
            self.skicka(pull, val, rad)
