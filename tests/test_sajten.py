"""Det programmet skickar till sajten, och hur en fel nyckel och ett svar tolkas.

Frågan över nätet provas inte mot den riktiga sajten här; sajtens egna prov tar emot samma innehåll.
"""

from __future__ import annotations

import io
import json
import urllib.error
from datetime import datetime, timedelta, timezone

import pytest

from loggprogrammet import sajten
from loggprogrammet.faser import Fas
from loggprogrammet.loggrader import Dod
from loggprogrammet.pullar import Pull

START = datetime(2026, 12, 9, 20, 14, 3, 123400)


def _pull(start: datetime = START) -> Pull:
    return Pull(3492, "Ula'tek", 16, start, start + timedelta(minutes=5), False)


def test_dodsfallet_skickas_med_tiden_in_i_pullen() -> None:
    kalle = Dod(START + timedelta(seconds=151, microseconds=376600), "Player-1305-0ABCDEF0", "Kalle-Kazzak")
    data = sajten.innehall(_pull(), kalle)
    assert data["choice"] == {"kind": "death", "ms": 151_377, "name": "Kalle-Kazzak"}
    assert (data["boss"], data["boss_id"], data["difficulty"]) == ("Ula'tek", 3492, 16)
    # Datorns klocka med datorns tidszon, så att sajten kan räkna om den.
    start = datetime.fromisoformat(data["start"])
    assert start.tzinfo is not None and start.replace(tzinfo=None) == START
    assert datetime.fromisoformat(data["end"]) - start == timedelta(minutes=5)


def test_fasbytet_skickas_som_fas() -> None:
    data = sajten.innehall(_pull(), Fas(START + timedelta(seconds=174.1), "P2"))
    assert data["choice"] == {"kind": "phase", "ms": 174_100, "name": "P2"}


def test_en_tid_med_tidszon_behaller_den() -> None:
    utc = START.replace(tzinfo=timezone.utc)
    data = sajten.innehall(_pull(utc), Fas(utc + timedelta(seconds=1), "P2"))
    assert datetime.fromisoformat(data["start"]) == utc


class _Svar(io.BytesIO):
    def __enter__(self) -> _Svar:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


def test_sajtens_svar_blir_raden(monkeypatch: pytest.MonkeyPatch) -> None:
    skickat = {}

    def urlopen(fraga, timeout):  # noqa: ANN001
        skickat["adress"], skickat["nyckel"] = fraga.full_url, fraga.get_header("Authorization")
        skickat["data"] = json.loads(fraga.data)
        return _Svar(b'{"status": "applied", "pull": "/analys/abc/3"}')

    monkeypatch.setattr(sajten.urllib.request, "urlopen", urlopen)
    besked = sajten.skicka("hemlig", _pull(), Fas(START + timedelta(seconds=1), "P2"))
    assert besked == "on site"
    assert skickat["adress"] == "https://darhuset.app/loggprogrammet/wipe"
    assert skickat["nyckel"] == "Bearer hemlig"
    assert skickat["data"]["choice"]["name"] == "P2"


def test_fel_nyckel(monkeypatch: pytest.MonkeyPatch) -> None:
    def urlopen(fraga, timeout):  # noqa: ANN001
        raise urllib.error.HTTPError(fraga.full_url, 401, "Unauthorized", {}, None)

    monkeypatch.setattr(sajten.urllib.request, "urlopen", urlopen)
    with pytest.raises(sajten.FelNyckel):
        sajten.prova("gissad")
