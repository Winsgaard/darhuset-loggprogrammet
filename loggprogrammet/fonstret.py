"""Programmets fönster: vilken logg det följer, och kvällens pullar med vad som valdes.

Loggen läses en gång i sekunden. Det är en läsning av en fil på den egna datorn, inget anrop över
nätet: Windows säger inte pålitligt till när en fil som spelet håller öppen växer.

Knappen Update frågar GitHub bara när någon klickar; arbetet står i `uppdateringen.py`. Hämtningen
går i en egen tråd så att fönstret och följaren inte står still under tiden.

Valet efter en wipe skickas till sajten (`sandningen.py`), och vad sajten svarade står sist på
pullens rad. Nyckeln klistras in med Site key och provas mot sajten direkt.
"""

from __future__ import annotations

import sys
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog

from loggprogrammet import installningar, sajten, uppdateringen
from loggprogrammet.faltet import Faltet, satt_ikon
from loggprogrammet.foljaren import Foljaren
from loggprogrammet.faser import Fas
from loggprogrammet.loggrader import Dod, las
from loggprogrammet.pullar import Pull, Pullar, kort_namn
from loggprogrammet.sandningen import Rad, Sandningen
from loggprogrammet.uppdateringen import Senaste
from loggprogrammet.valet import Valet
from loggprogrammet.version import VERSION

VARV_MS = 1000
GOMD = "--hidden"


class Fonstret:
    def __init__(self, rot: tk.Tk) -> None:
        self.rot = rot
        rot.title("WipeCall")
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

        sajt = tk.Frame(rot)
        sajt.pack(fill="x", padx=10, pady=(0, 6))
        self.sajt = tk.Label(sajt, anchor="w", font=("Segoe UI", 9))
        self.sajt.pack(side="left", fill="x", expand=True)
        tk.Button(sajt, text="Site key…", command=self.ny_nyckel).pack(side="right")
        self.sajt.config(text="Site: key saved" if installningar.nyckel() else "Site: no key")

        self.lista = tk.Listbox(rot, font=("Segoe UI", 10), activestyle="none")
        self.lista.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.rader: list[Rad] = []
        self.sandningen = Sandningen(rot, self.rita)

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
            return
        namn = d.namn if isinstance(d, Fas) else kort_namn(d.namn)
        rad = self.skriv(pull, f"Wipe · cut at {pull.in_i_pullen(d)} {namn}")
        self.sandningen.skicka(pull, d, rad)

    def skriv(self, pull: Pull, vad: str) -> Rad:
        rad = Rad(f"{pull.slut:%H:%M}  {pull.boss} {pull.svarighetsgrad}  {pull.langd}  {vad}")
        self.rader.insert(0, rad)
        self.lista.insert(0, str(rad))
        return rad

    def rita(self, rad: Rad) -> None:
        """Skriver om en rad när sajten svarat."""
        i = self.rader.index(rad)
        self.lista.delete(i)
        self.lista.insert(i, str(rad))

    def ny_nyckel(self) -> None:
        nyckel = simpledialog.askstring("Site key", "Key from darhuset.app, Admin → System:", parent=self.rot)
        if not nyckel or not nyckel.strip():
            return
        installningar.spara_nyckel(nyckel.strip())
        self.sajt.config(text="Site: checking…")
        threading.Thread(target=self._prova, args=(nyckel.strip(),), daemon=True).start()

    def _prova(self, nyckel: str) -> None:
        try:
            sajten.prova(nyckel)
        except sajten.FelNyckel:
            self.rot.after(0, self.sajt.config, {"text": "Site: wrong key"})
        except Exception as fel:
            self.rot.after(0, self.sajt.config, {"text": f"Site: not reached ({fel})"})
        else:
            self.rot.after(0, self._ansluten)

    def _ansluten(self) -> None:
        self.sajt.config(text="Site: connected")
        self.sandningen.igen()

    def uppdatera(self) -> None:
        if not uppdateringen.installerat():
            messagebox.showinfo("Update", "Only the installed WipeCall can update itself.")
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
    satt_ikon(rot)
    faltet = Faltet(rot)
    Fonstret(rot)
    # Genvägen som startar programmet vid inloggningen ber om det. Utan ögonen vid klockan vore
    # fönstret inte att hitta, så då visas det ändå.
    if GOMD in sys.argv and faltet.ikon is not None:
        rot.withdraw()
    try:
        rot.mainloop()
    finally:
        faltet.stang()
