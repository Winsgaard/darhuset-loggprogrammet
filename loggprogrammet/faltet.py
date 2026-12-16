"""Ögonen vid klockan, i meddelandefältet, och som programmets ikon.

Minimeras fönstret försvinner det ur aktivitetsfältet och finns kvar som ögonen vid klockan. Ett
klick på dem tar fram fönstret igen; högerklick ger Show och Quit. Valfönstret efter en wipe
öppnas som vanligt fast huvudfönstret är gömt.

pystray kör ikonen i en egen tråd. Det den gör med fönstret läggs tillbaka i tkinters tråd med
after(), som programmets andra trådar gör.
"""

from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path

# Ögonen ur Dårhusets logotyp, ritade ur sajtens favicon.svg.
IKON = Path(__file__).with_name("ogonen.ico")


def satt_ikon(rot: tk.Tk) -> None:
    """Ögonen i namnlisten och aktivitetsfältet, för alla programmets fönster."""
    try:
        rot.iconbitmap(default=str(IKON))
    except tk.TclError:
        pass  # Bara Windows läser .ico.


class Faltet:
    def __init__(self, rot: tk.Tk) -> None:
        self.rot = rot
        self.ikon = None
        try:
            import pystray
            from PIL import Image
        except ImportError:
            return  # Körs det från källkoden utan pystray minimeras fönstret som vanligt.
        meny = pystray.Menu(
            pystray.MenuItem("Show", self._visa, default=True),
            pystray.MenuItem("Quit", self._avsluta),
        )
        self.ikon = pystray.Icon("WipeCall", Image.open(IKON), "WipeCall", meny)
        threading.Thread(target=self.ikon.run, daemon=True).start()
        rot.bind("<Unmap>", self._minimerat, add="+")

    def _minimerat(self, e: tk.Event) -> None:
        if e.widget is self.rot and self.rot.state() == "iconic":
            self.rot.withdraw()

    def _visa(self, *_: object) -> None:
        self.rot.after(0, self.visa)

    def visa(self) -> None:
        self.rot.deiconify()
        self.rot.lift()
        self.rot.focus_force()

    def _avsluta(self, *_: object) -> None:
        self.rot.after(0, self.rot.destroy)

    def stang(self) -> None:
        """Tar bort ögonen vid klockan när programmet slutar, annars står de kvar tills musen når dem."""
        if self.ikon is not None:
            self.ikon.stop()
