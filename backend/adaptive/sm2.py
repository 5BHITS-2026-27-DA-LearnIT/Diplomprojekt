"""SM-2 nach Wozniak (1990), wie in der Vorfeldanalyse (Moldovan) beschrieben.

Reine Rechenfunktion ohne Datenbank: Aus dem bisherigen Zustand einer
Karte und der Bewertung q (0 bis 5) wird der neue Zustand berechnet.

- Startwert des Easiness-Factors: 2,5, Untergrenze 1,3.
- EF wird nach jeder Bewertung angepasst:
  EF' = EF + (0,1 - (5 - q) * (0,08 + (5 - q) * 0,02))
- Bei q < 3 beginnt die Karte von vorne (Intervall 1 Tag).
- Sonst: 1. Intervall 1 Tag, 2. Intervall 6 Tage, danach I(n) = I(n-1) * EF,
  aufgerundet auf ganze Tage.
"""

import math
from dataclasses import asdict, dataclass

ALGORITHM = 'sm2'
QUALITY_MIN = 0
QUALITY_MAX = 5
EF_START = 2.5
EF_MIN = 1.3


@dataclass(frozen=True)
class SM2State:
    easiness: float = EF_START   # Easiness-Factor EF
    interval: int = 0            # Tage bis zur nächsten Wiederholung
    repetitions: int = 0         # erfolgreiche Wiederholungen in Folge

    @classmethod
    def from_params(cls, params):
        """Liest den Zustand aus ReviewState.params (JSON)."""
        if not params:
            return cls()
        return cls(
            easiness=float(params.get('easiness', EF_START)),
            interval=int(params.get('interval', 0)),
            repetitions=int(params.get('repetitions', 0)),
        )

    def to_params(self):
        return asdict(self)


def review(state: SM2State, quality: int) -> SM2State:
    """Berechnet den neuen Zustand nach einer Bewertung ``quality`` (0-5)."""
    if not isinstance(quality, int) or not QUALITY_MIN <= quality <= QUALITY_MAX:
        raise ValueError(f'Bewertung muss zwischen {QUALITY_MIN} und {QUALITY_MAX} liegen.')

    distance = 5 - quality
    easiness = state.easiness + (0.1 - distance * (0.08 + distance * 0.02))
    easiness = max(EF_MIN, round(easiness, 4))

    if quality < 3:
        return SM2State(easiness=easiness, interval=1, repetitions=0)

    repetitions = state.repetitions + 1
    if repetitions == 1:
        interval = 1
    elif repetitions == 2:
        interval = 6
    else:
        interval = math.ceil(state.interval * easiness)
    return SM2State(easiness=easiness, interval=interval, repetitions=repetitions)
