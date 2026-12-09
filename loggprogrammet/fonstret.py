"""Programmets fönster: vilken logg det följer, och kvällens pullar med vad som valdes.

Loggen läses en gång i sekunden. Det är en läsning av en fil på den egna datorn, inget anrop över
nätet: Windows säger inte pålitligt till när en fil som spelet håller öppen växer.
"""

from __future__ import annotations

import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog

from loggprogrammet import installningar
from loggprogrammet.foljaren import Foljaren
from loggprogrammet.loggrader import Dod, las
from loggprogrammet.pullar import Pull, Pullar, kort_namn
from loggprogrammet.valet import Valet

VARV_MS = 1000


class Fonstret:
    def __init__(self, rot: tk.Tk) -> None:
        self.rot = rot
        rot.title("Dårhuset log program")
        rot.minsize(420, 260)
        self.pullar = Pullar()
        self.foljaren: Foljaren | None = None

        topp = tk.Frame(rot)
        topp.pack(fill="x", padx=10, pady=(10, 4))
        self.status = tk.Label(topp, anchor="w", justify="left", font=("Segoe UI", 9))
        self.status.pack(side="left", fill="x", expand=True)
        tk.Button(topp, text="Logs folder…", command=self.valj_mapp).pack(side="right")

        self.lista = tk.Listbox(rot, font=("Segoe UI", 10), activestyle="none")
        self.lista.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        mapp = installningar.loggmapp()
        if mapp:
            self.folj(mapp)
        else:
            self.status.config(text="Choose the Logs folder in World of Warcraft\\_retail_")
        rot.after(VARV_MS, self.varv)

    def folj(self, mapp: Path) -> None:
        self.foljaren = Foljaren(mapp)
        self.pullar = Pullar()
        self.foljaren.nya_rader()
        self.visa_status()

    def valj_mapp(self) -> None:
        vald = filedialog.askdirectory(title="Logs folder")
        if vald:
            installningar.valj_loggmapp(Path(vald))
            self.folj(Path(vald))

    def visa_status(self) -> None:
        f = self.foljaren
        if f is None:
            return
        namn = f.fil.name if f.fil else "no combat log yet — type /combatlog in game"
        self.status.config(text=f"{f.mapp}\n{namn}")

    def varv(self) -> None:
        try:
            if self.foljaren is not None:
                fore = self.foljaren.fil
                år = datetime.now().year
                for rad in self.foljaren.nya_rader():
                    h = las(rad, år)
                    pull = self.pullar.handelse(h) if h else None
                    if pull:
                        self.slutade(pull)
                if self.foljaren.fil != fore:
                    self.pullar = Pullar()
                    self.visa_status()
        finally:
            self.rot.after(VARV_MS, self.varv)

    def slutade(self, pull: Pull) -> None:
        if pull.kill:
            self.skriv(pull, "Kill")
        else:
            Valet(self.rot, pull, self.valt)

    def valt(self, pull: Pull, d: Dod | None) -> None:
        if d is None:
            self.skriv(pull, "Wipe · site decides")
        else:
            self.skriv(pull, f"Wipe · cut at {pull.in_i_pullen(d)} {kort_namn(d.namn)}")

    def skriv(self, pull: Pull, vad: str) -> None:
        rad = f"{pull.slut:%H:%M}  {pull.boss} {pull.svarighetsgrad}  {pull.langd}  {vad}"
        self.lista.insert(0, rad)


def main() -> None:
    rot = tk.Tk()
    Fonstret(rot)
    rot.mainloop()
