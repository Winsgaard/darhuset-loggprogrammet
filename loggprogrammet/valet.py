"""Fönstret efter en wipe: dödsfallen och fasbytena i ordning, och raidledaren klickar på det där
pullen var förlorad. Ett fasbyte betyder att wipen började när fasen började.

Det lägger sig överst i nedre högra hörnet, så att det syns över spelet i fönsterläge utan ram.
Det tar inte fokus från spelet av sig självt. Väljs inget inom två minuter, eller stängs fönstret,
gäller sajtens egen uträkning av wipen.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable

from loggprogrammet.faser import Fas
from loggprogrammet.loggrader import Dod
from loggprogrammet.pullar import Pull, kort_namn

SEKUNDER = 120
PER_SPALT = 12
KANT = 24


class Valet:
    def __init__(self, rot: tk.Tk, pull: Pull, klart: Callable[[Pull, Dod | Fas | None], None]) -> None:
        self.pull, self._klart, self._kvar = pull, klart, SEKUNDER
        self.f = f = tk.Toplevel(rot)
        f.title(f"{pull.boss} {pull.svarighetsgrad}")
        f.attributes("-topmost", True)
        f.resizable(False, False)
        f.protocol("WM_DELETE_WINDOW", lambda: self._val(None))

        tk.Label(
            f, text=f"{pull.boss} · {pull.svarighetsgrad} · Wipe {pull.langd}",
            font=("Segoe UI", 11, "bold"),
        ).grid(row=0, column=0, columnspan=99, sticky="w", padx=10, pady=(8, 4))

        for i, h in enumerate(pull.i_ordning()):
            # Fasbytet står i fetstil, så att det syns som ett streck mellan dödsfallen.
            fas = isinstance(h, Fas)
            tk.Button(
                f, text=f"{pull.in_i_pullen(h)}   {h.namn if fas else kort_namn(h.namn)}", anchor="w",
                width=22, font=("Segoe UI", 10, "bold") if fas else ("Segoe UI", 10),
                command=lambda h=h: self._val(h),
            ).grid(row=1 + i % PER_SPALT, column=i // PER_SPALT, sticky="we", padx=4, pady=1)
        if not pull.i_ordning():
            tk.Label(f, text="No deaths", font=("Segoe UI", 10)).grid(row=1, column=0, padx=10)

        self._nedrakning = tk.Label(f, font=("Segoe UI", 9), fg="#777")
        self._nedrakning.grid(row=PER_SPALT + 2, column=0, columnspan=99, sticky="e", padx=10,
                              pady=(4, 8))
        self._ticka()
        self._lagg_i_hornet()

    def _lagg_i_hornet(self) -> None:
        f = self.f
        f.update_idletasks()
        x = f.winfo_screenwidth() - f.winfo_reqwidth() - KANT
        y = f.winfo_screenheight() - f.winfo_reqheight() - KANT * 3
        f.geometry(f"+{max(0, x)}+{max(0, y)}")

    def _ticka(self) -> None:
        if self._kvar <= 0:
            self._val(None)
            return
        self._nedrakning.config(text=f"{self._kvar // 60}:{self._kvar % 60:02d}")
        self._kvar -= 1
        self._efter = self.f.after(1000, self._ticka)

    def _val(self, d: Dod | Fas | None) -> None:
        if not self.f.winfo_exists():
            return
        self.f.after_cancel(self._efter)
        self.f.destroy()
        self._klart(self.pull, d)
