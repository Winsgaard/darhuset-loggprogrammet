from __future__ import annotations

import struct

from loggprogrammet.faltet import IKON


def test_ogonen_finns_i_alla_storlekar_windows_ber_om() -> None:
    data = IKON.read_bytes()
    reserverat, typ, antal = struct.unpack_from("<HHH", data, 0)
    assert (reserverat, typ) == (0, 1)
    # Bredden står i en byte; 0 betyder 256.
    storlekar = {data[6 + 16 * i] or 256 for i in range(antal)}
    assert {16, 24, 32, 48, 256} <= storlekar
