"""Var spelets loggar ligger, och var programmet sparar det det ska komma ihåg."""

from __future__ import annotations

import json
import os
from pathlib import Path

# Där spelet hamnar om ingen valt något annat vid installationen.
VANLIGA = [
    Path(r"C:\Program Files (x86)\World of Warcraft\_retail_\Logs"),
    Path(r"C:\Program Files\World of Warcraft\_retail_\Logs"),
    Path(r"D:\World of Warcraft\_retail_\Logs"),
    Path(r"D:\Program Files (x86)\World of Warcraft\_retail_\Logs"),
]


def fil() -> Path:
    appdata = os.environ.get("APPDATA")
    bas = Path(appdata) / "Darhuset" if appdata else Path.home() / ".darhuset"
    return bas / "loggprogrammet.json"


def las() -> dict:
    try:
        return json.loads(fil().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def spara(värden: dict) -> None:
    f = fil()
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(värden, ensure_ascii=False, indent=2), encoding="utf-8")


def loggmapp() -> Path | None:
    """Den mapp som valts förut, annars den första vanliga som finns."""
    vald = las().get("loggmapp")
    if vald and Path(vald).is_dir():
        return Path(vald)
    return next((p for p in VANLIGA if p.is_dir()), None)


def valj_loggmapp(mapp: Path) -> None:
    värden = las()
    värden["loggmapp"] = str(mapp)
    spara(värden)


def nyckel() -> str | None:
    """Nyckeln mot sajten. Den finns bara här på datorn, aldrig i repot."""
    return las().get("nyckel") or None


def spara_nyckel(värde: str) -> None:
    värden = las()
    värden["nyckel"] = värde
    spara(värden)
