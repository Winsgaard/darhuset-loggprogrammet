"""Raderna tolkas, pullarna sätts ihop och följaren hittar det som tillkommit.

Raderna här är skrivna efter hur spelets stridslogg ser ut, inte kopierade ur en riktig logg.
Den första raidkvällen med programmet är provet på att formatet stämmer.
"""

from __future__ import annotations

import os
from datetime import datetime

from loggprogrammet.foljaren import LETA_VART, Foljaren, utvalda
from loggprogrammet.loggrader import Dod, Slut, Start, las
from loggprogrammet.pullar import Pullar, kort_namn

START = '12/9/2026 20:14:03.1234-1  ENCOUNTER_START,3009,"Ula\'tek",16,20,2769'
DOD_KALLE = (
    "12/9/2026 20:16:34.5000-1  UNIT_DIED,0000000000000000,nil,0x80000000,0x80000000,"
    'Player-1305-0ABCDEF0,"Kalle-Kazzak",0x512,0x0,0'
)
DOD_ADD = (
    "12/9/2026 20:16:40.0000-1  UNIT_DIED,0000000000000000,nil,0x80000000,0x80000000,"
    'Creature-0-1-2-3-4-0000,"Venomous Spawn",0xa48,0x0,0'
)
WIPE = '12/9/2026 20:19:15.0000-1  ENCOUNTER_END,3009,"Ula\'tek",16,20,0,312000'
KILL = '12/9/2026 20:19:15.0000-1  ENCOUNTER_END,3009,"Ula\'tek",16,20,1,312000'


def test_start_las() -> None:
    h = las(START, 2000)
    assert h == Start(datetime(2026, 12, 9, 20, 14, 3, 123400), 3009, "Ula'tek", 16)


def test_aldre_format_utan_ar_och_tidszon() -> None:
    h = las('12/9 20:19:15.000  ENCOUNTER_END,3009,"Ula\'tek",16,20,1', 2026)
    assert h == Slut(datetime(2026, 12, 9, 20, 19, 15), 3009, "Ula'tek", 16, True)


def test_dodsfall_las() -> None:
    h = las(DOD_KALLE, 2026)
    assert isinstance(h, Dod) and h.spelare and h.namn == "Kalle-Kazzak"
    assert not las(DOD_ADD, 2026).spelare


def test_annat_hoppas_over() -> None:
    assert las("12/9/2026 20:16:34.5000-1  SPELL_DAMAGE,Player-1,x", 2026) is None
    assert las("trasig rad med ENCOUNTER_END", 2026) is None
    assert las('12/9/2026 20:16:34.5000-1  ENCOUNTER_END,abc,"x"', 2026) is None


def handelser(*rader: str) -> list:
    pullar = Pullar()
    return [p for r in rader if (p := pullar.handelse(las(r, 2026)))]


def test_wipe_med_spelarnas_dodsfall() -> None:
    [pull] = handelser(START, DOD_KALLE, DOD_ADD, WIPE)
    assert not pull.kill
    assert [d.namn for d in pull.dodsfall] == ["Kalle-Kazzak"]
    assert pull.in_i_pullen(pull.dodsfall[0]) == "2:31"
    assert pull.langd == "5:11"
    assert pull.svarighetsgrad == "Mythic"


def test_kill() -> None:
    [pull] = handelser(START, KILL)
    assert pull.kill


def test_slut_utan_start_ger_ingen_pull() -> None:
    """Programmet startade mitt i pullen och har inte sett dess dödsfall."""
    assert handelser(DOD_KALLE, WIPE) == []


def test_dodsfall_mellan_pullar_raknas_inte() -> None:
    [pull] = handelser(DOD_KALLE, START, WIPE)
    assert pull.dodsfall == []


ULATEK = START.replace("3009", "3492")
ULATEK_SLUT = '12/9/2026 20:20:30.0000-1  ENCOUNTER_END,3492,"Ula\'tek",16,20,0,387000'
DOD_VID_P2 = DOD_KALLE.replace("20:16:34.5000", "20:16:57.2234")


def test_fasbytena_ar_fasta_tider() -> None:
    """P2 2:54, I1 5:19 och P3 6:14 på Mythic, och bara de pullen hann till."""
    [pull] = handelser(ULATEK, DOD_VID_P2, ULATEK_SLUT)
    assert [(f.namn, pull.in_i_pullen(f)) for f in pull.faser] == [("P2", "2:54"), ("I1", "5:19"), ("P3", "6:14")]
    # Kalle dog precis när P2 började: fasbytet står först.
    assert [type(h).__name__ for h in pull.i_ordning()] == ["Fas", "Dod", "Fas", "Fas"]
    [kort] = handelser(ULATEK, ULATEK_SLUT.replace("20:20:30", "20:18:00"))
    assert [f.namn for f in kort.faser] == ["P2"]


def test_inga_gissade_faser() -> None:
    """En annan boss eller svårighetsgrad har inga tider, och får inga fasknappar."""
    [annan] = handelser(START, WIPE)
    assert annan.faser == []
    heroic = handelser(ULATEK.replace(",16,", ",15,"), ULATEK_SLUT.replace(",16,", ",15,"))
    assert heroic[0].faser == []


def test_kort_namn() -> None:
    assert kort_namn("Kalle-Kazzak") == "Kalle"
    assert kort_namn("Kalle") == "Kalle"


def test_bara_de_tre_slagen_plockas_ut() -> None:
    buf = f"x SPELL_DAMAGE,1\r\n{START}\r\ny SPELL_HEAL,2\r\n{DOD_KALLE}\r\n{WIPE}\r\n".encode()
    assert utvalda(buf) == [START, DOD_KALLE, WIPE]
    assert utvalda(b"SPELL_DAMAGE\nSPELL_HEAL\n") == []


def test_foljaren_borjar_i_slutet_och_laser_det_nya(tmp_path) -> None:
    logg = tmp_path / "WoWCombatLog-120926_201403.txt"
    logg.write_bytes(f"{START}\r\n".encode())
    f = Foljaren(tmp_path)
    assert f.nya_rader() == []
    with logg.open("ab") as ut:
        ut.write(f"brus\r\n{DOD_KALLE}\r\n{WIPE[:20]}".encode())
    assert f.nya_rader() == [DOD_KALLE]
    with logg.open("ab") as ut:
        ut.write(f"{WIPE[20:]}\r\n".encode())
    assert f.nya_rader() == [WIPE]


def test_foljaren_gar_over_till_en_nyare_fil(tmp_path) -> None:
    gammal = tmp_path / "WoWCombatLog-120826_201403.txt"
    gammal.write_bytes(b"x\n")
    os.utime(gammal, (1, 1))
    f = Foljaren(tmp_path)
    f.nya_rader()
    ny = tmp_path / "WoWCombatLog-120926_201403.txt"
    ny.write_bytes(f"{START}\n".encode())
    for _ in range(LETA_VART):
        assert f.nya_rader() == []
    assert f.fil == ny
    assert f.nya_rader() == [START]


def test_foljaren_utan_logg(tmp_path) -> None:
    f = Foljaren(tmp_path)
    assert f.nya_rader() == [] and f.fil is None
    logg = tmp_path / "WoWCombatLog-1.txt"
    logg.write_bytes(b"a\n")
    for _ in range(LETA_VART):
        f.nya_rader()
    assert f.fil == logg
