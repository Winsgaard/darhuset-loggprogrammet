"""Fasbytena: när en ny fas börjar, räknat från bossens början.

**Fasbytena är tidsstyrda.** Stridsloggen har ingen rad för ett fasbyte, och vid Ula'teks P3 står
ingenting från bossen alls i loggen — bara tiden. Varje fas börjar därför på en fast tid efter
`ENCOUNTER_START`, och programmet behöver inte läsa fler rader än förut.

Tiderna är Warcraft Logs fasbyten i guildets loggade pullar, som sajtens rådata visar dem
(`/analys/{kod}/{pull}/radata?fran=&till=`): på Mythic skilde de högst en tiondels sekund i 66
pullar. En boss eller svårighetsgrad som inte står här får inga fasknappar, hellre än gissade.

Faserna heter som på comms och på sajten: P1, P2, I1, P3. P1 börjar med pullen och har ingen rad.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

# (bossens id, svårighetsgrad) → (sekunder från bossens början, fasen). Id:t är det som står i
# ENCOUNTER_START; 16 är Mythic.
FASBYTEN: dict[tuple[int, int], tuple[tuple[float, str], ...]] = {
    # Ula'tek, Mythic.
    (3492, 16): ((174.1, "P2"), (319.0, "I1"), (374.05, "P3")),
}


@dataclass(frozen=True)
class Fas:
    """En fas börjar, som P2 eller I1."""

    tid: datetime
    namn: str
