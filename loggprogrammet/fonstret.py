"""Programmets fönster: vilken logg det följer, och kvällens pullar med vad som valdes.

Loggen läses en gång i sekunden. Det är en läsning av en fil på den egna datorn, inget anrop över
nätet: Windows säger inte pålitligt till när en fil som spelet håller öppen växer.

Knappen Update frågar GitHub bara när någon klickar; arbetet står i `uppdateringen.py`. Hämtningen
går i en egen tråd så att fönstret och följaren inte står still under tiden.
"""

from __future__ import annotations

import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox

from loggprogrammet import installningar, uppdateringen
from loggprogrammet.foljaren import Foljaren
from loggprogrammet.faser import Fas
from loggprogrammet.loggrader import Dod, las
from loggprogrammet.pullar import Pull, Pullar, kort_namn
from loggprogrammet.uppdateringen import Senaste
from loggprogrammet.valet import Valet
from loggprogrammet.version import VERSION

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
        self.uppdatering = tk.Button(topp, text="Update", width=11, command=self.uppdatera)
        self.uppdatering.pack(side="right", padx=(0, 6))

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

    def valt(self, pull: Pull, d: Dod | Fas | None) -> None:
        if d is None:
            self.skriv(pull, "Wipe · site decides")
        elif isinstance(d, Fas):
            self.skriv(pull, f"Wipe · cut at {pull.in_i_pullen(d)} {d.namn}")
        else:
            self.skriv(pull, f"Wipe · cut at {pull.in_i_pullen(d)} {kort_namn(d.namn)}")

    def skriv(self, pull: Pull, vad: str) -> None:
        rad = f"{pull.slut:%H:%M}  {pull.boss} {pull.svarighetsgrad}  {pull.langd}  {vad}"
        self.lista.insert(0, rad)

    def uppdatera(self) -> None:
        if not uppdateringen.installerat():
            messagebox.showinfo("Update", "Only the installed Loggprogrammet can update itself.")
            return
        self.uppdatering.config(state="disabled", text="Checking…")
        threading.Thread(target=self._kolla, daemon=True).start()

    def _kolla(self) -> None:
        try:
            senaste = uppdateringen.senaste()
        except Exception as fel:
            self.rot.after(0, self._misslyckades, fel)
            return
        self.rot.after(0, self._fraga, senaste)

    def _fraga(self, senaste: Senaste) -> None:
        if senaste.version == VERSION:
            self._knappen("Up to date")
            return
        fraga = f"Version {senaste.version} is out (this is {VERSION}). Update and restart now?"
        if not messagebox.askyesno("Update", fraga):
            self._knappen()
            return
        self.uppdatering.config(text="Downloading…")
        threading.Thread(target=self._hamta, args=(senaste,), daemon=True).start()

    def _hamta(self, senaste: Senaste) -> None:
        try:
            setup = uppdateringen.ladda_ner(senaste)
        except Exception as fel:
            self.rot.after(0, self._misslyckades, fel)
            return
        self.rot.after(0, self._installera, setup)

    def _installera(self, setup: Path) -> None:
        """Installationen stänger och startar programmet själv; det här fönstret går först."""
        try:
            uppdateringen.installera(setup)
        except OSError as fel:
            self._misslyckades(fel)
            return
        self.rot.destroy()

    def _misslyckades(self, fel: object) -> None:
        self._knappen()
        messagebox.showerror("Update", f"Could not update: {fel}")

    def _knappen(self, text: str = "Update") -> None:
        """Knappen tillbaka. Ett besked på den står kvar några sekunder, sedan står det Update igen."""
        self.uppdatering.config(state="normal", text=text)
        if text != "Update":
            self.rot.after(4000, self._knappen)


def main() -> None:
    rot = tk.Tk()
    Fonstret(rot)
    rot.mainloop()
