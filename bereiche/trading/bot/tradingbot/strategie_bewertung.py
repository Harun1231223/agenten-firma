"""Bot-Agent Chancen-Bewerter: Kostenhuerde, Erwartung je Setup und Marktphase, Rangfolge.

1. Kostenhuerde: Ein Trade lohnt nur, wenn die Rundreise-Kosten (2 Gebuehren, 2 x Slippage, Abgaben) hoechstens
   `max_kostenanteil` der erwarteten Bewegung fressen. Bei 5.000 $ Kapital dominieren die Mindestgebuehren
   (KRITERIEN Abschnitt 2), deshalb filtert diese Regel vor allem kleine Bewegungen in ruhigen Aktien heraus.
2. Chancen-Tabelle: Trefferquote und mittleres Ergebnis (in R = Vielfachen des geplanten Risikos, nach Kosten)
   je (Setup, Marktphase), gebaut NUR aus Trades des Einstell-Fensters (Walk-Forward), danach eingefroren.
   Geschrumpft Richtung 0 (n / (n + n0)), damit wenige Trades keine grosse Erwartung erzeugen.

Die Kostenwerte sind eine KOPIE der Annahmen aus KRITERIEN Abschnitt 2 (die Strategie darf konstanten.py nicht
importieren). Ein Test haelt sie gleich mit konstanten.py; die Zeitmaschine soll die Werte von dort uebergeben.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Iterable, Mapping


@dataclass(frozen=True)
class KostenAnnahme:
    gebuehr_pro_aktie: float = 0.005
    gebuehr_min: float = 1.0
    gebuehr_max_anteil: float = 0.01
    slippage_bp: float = 5.0          # Swing 5, Daytrading 10 (Stresstest: doppelt)
    regulatorisch_verkauf: float = 0.0001

    def gebuehr(self, menge: int, wert: float) -> float:
        # gleiche Formel wie der Simulator: Mindestgebuehr gewinnt
        return max(self.gebuehr_min, min(menge * self.gebuehr_pro_aktie, self.gebuehr_max_anteil * wert))

    def rundreise_anteil(self, kurs: float, positionswert: float) -> float:
        """Kosten einer Rundreise in Anteilen des Positionswerts."""
        if kurs <= 0 or positionswert <= 0:
            return math.inf
        menge = max(1, int(positionswert // kurs))
        wert = menge * kurs
        return (2 * self.gebuehr(menge, wert)) / wert + 2 * self.slippage_bp / 10000 + self.regulatorisch_verkauf


RUECKFALL_POSITIONSWERT = 1000.0      # ohne Kontext: 20 % von 5.000 $ Paper-Kapital (vorsichtig klein)


def schaetze_positionswert(kurs: float, stop_abstand: float, atr: float, kapital: float | None,
                           risiko_pro_trade: float | None, max_positionsanteil: float | None) -> float:
    """Wie das Risiko-Modul die Groesse rechnet: Kapital x Risiko / max(Stop-Abstand, 1 x ATR), gedeckelt."""
    if not kapital or not risiko_pro_trade or not max_positionsanteil or kurs <= 0:
        return RUECKFALL_POSITIONSWERT
    abstand = max(stop_abstand, atr)
    if abstand <= 0:
        return RUECKFALL_POSITIONSWERT
    return min(kapital * risiko_pro_trade / abstand * kurs, kapital * max_positionsanteil)


def kosten_ok(kosten_anteil: float, erwartete_bewegung_anteil: float, max_kostenanteil: float) -> bool:
    if max_kostenanteil <= 0:
        return True                   # Huerde ausgeschaltet (nur in registrierter Variante erlaubt)
    return erwartete_bewegung_anteil > 0 and kosten_anteil <= max_kostenanteil * erwartete_bewegung_anteil


@dataclass(frozen=True)
class ChancenTabelle:
    """(setup, phase) -> (Anzahl, Summe R, Anzahl Gewinner). Nur aus Einstell-Fenster-Trades bauen."""
    eintraege: Mapping[tuple[str, str], tuple[int, float, int]] = field(default_factory=dict)
    n0: int = 30

    @classmethod
    def aus_trades(cls, trades: Iterable[tuple[str, str, float]], n0: int = 30) -> "ChancenTabelle":
        """trades: (setup, phase beim Einstieg, Ergebnis in R nach Kosten)."""
        e: dict[tuple[str, str], list] = {}
        for setup, phase, r in trades:
            if not isinstance(r, (int, float)) or not math.isfinite(r):
                continue
            x = e.setdefault((setup, phase), [0, 0.0, 0])
            x[0] += 1
            x[1] += r
            x[2] += 1 if r > 0 else 0
        return cls(MappingProxyType({k: (v[0], v[1], v[2]) for k, v in e.items()}), n0)

    def anzahl(self, setup: str, phase: str) -> int:
        return self.eintraege.get((setup, phase), (0, 0.0, 0))[0]

    def erwartung(self, setup: str, phase: str) -> float:
        """Geschrumpfte mittlere Erwartung in R: Summe / (n + n0). Unbekannt = 0."""
        n, summe, _ = self.eintraege.get((setup, phase), (0, 0.0, 0))
        return summe / (n + self.n0)

    def trefferquote(self, setup: str, phase: str) -> float | None:
        n, _, g = self.eintraege.get((setup, phase), (0, 0.0, 0))
        return g / n if n else None

    def veto(self, setup: str, phase: str) -> bool:
        """Genug Trades (>= n0) und Erwartung nicht positiv: dieses Setup in dieser Phase nicht handeln."""
        return self.anzahl(setup, phase) >= self.n0 and self.erwartung(setup, phase) <= 0


@dataclass(frozen=True)
class Kandidat:
    symbol: str
    setup: str
    score: float                       # setup-intern, hoeher = besser
    kurs: float
    stop: float
    atr: float
    kosten_anteil: float
    erwartete_bewegung: float          # Anteil des Kurses
    werte: dict
    begruendung: str


def rangfolge(kandidaten: list[Kandidat], phase: str, tabelle: ChancenTabelle | None,
              setup_reihenfolge: tuple[str, ...]) -> list[tuple[Kandidat, float | None]]:
    """Sortiert: mit Tabelle nach geschrumpfter Erwartung (Vetos fallen raus), dann Score; ohne Tabelle nach
    Setup-Reihenfolge der Variante, dann Score. Gleichstand: Symbol (deterministisch)."""
    aus = []
    for k in kandidaten:
        e = None
        if tabelle is not None:
            if tabelle.veto(k.setup, phase):
                continue
            e = tabelle.erwartung(k.setup, phase)
        aus.append((k, e))

    def schluessel(x):
        k, e = x
        prio = setup_reihenfolge.index(k.setup) if k.setup in setup_reihenfolge else len(setup_reihenfolge)
        if tabelle is not None:
            return (-(e or 0.0), -k.score, k.symbol)
        return (prio, -k.score, k.symbol)

    return sorted(aus, key=schluessel)
