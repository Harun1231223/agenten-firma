"""Schnittstelle fuer die Strategie (geschrieben vom trading-quant, Stand T1, 2026-12-15).

Vertrag:
- Die Strategie bekommt NUR Daten bis zum Zeitpunkt `jetzt` und liefert Signale. Sie filtert selbst noch einmal
  alle Balken heraus, die zu `jetzt` nicht abgeschlossen sind (zweite Sicherung gegen Look-Ahead).
- Sie hat keinen Zugriff auf Konto, Simulator, Journal oder Limits. Positionsgroesse und Freigabe entscheidet das
  Risiko-Modul (Vetorecht). `Signal.risiko_faktor` (0..1) kann das erlaubte Risiko nur SENKEN, nie erhoehen.
- Was sie ueber den Zustand wissen darf, bekommt sie im `Kontext` (offene Positionen, vorab erlaubte Symbole,
  freie Plaetze). Der Kontext wird von der Zeitmaschine bzw. dem Paper-Lauf gebaut, nicht von der Strategie.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime
from typing import Mapping, Protocol

from .daten import Balken


@dataclass(frozen=True)
class Signal:
    symbol: str
    richtung: str                  # "kauf" | "verkauf"
    stop: float | None = None      # Kauf: Stop-Kurs unter dem Einstieg (Pflicht fuer Kaeufe)
    atr: float | None = None       # Kauf: ATR, mit der die Strategie gerechnet hat (Risiko nimmt den groesseren Wert)
    begruendung: str = ""          # ein Satz fuer Journal und Melder
    werte: dict = field(default_factory=dict)   # alle Signalwerte fuers Journal
    kurs: float | None = None      # letzter abgeschlossener Kurs (Referenzkurs der Order)
    risiko_faktor: float = 1.0     # 0..1, Marktphase x Nachrichten. Nur senkend
    setup: str = ""                # z. B. "ruecksetzer", "ausbruch", "orb"
    rang: int | None = None        # 1 = beste Chance in diesem Aufruf

    def __post_init__(self):
        if self.richtung not in ("kauf", "verkauf"):
            raise ValueError(f"Richtung {self.richtung!r} unbekannt")
        f = self.risiko_faktor
        if not isinstance(f, (int, float)) or isinstance(f, bool) or not math.isfinite(f) or not 0.0 <= f <= 1.0:
            raise ValueError("risiko_faktor muss zwischen 0 und 1 liegen (kann Risiko nur senken)")
        if self.richtung == "kauf" and self.stop is not None and self.kurs is not None and not self.stop < self.kurs:
            raise ValueError("Kauf-Stop muss unter dem Kurs liegen")


@dataclass(frozen=True)
class PositionsSicht:
    """Nur-Lese-Sicht auf eine offene Position (baut die Zeitmaschine aus Konto und Fuell-Log)."""
    symbol: str
    menge: int
    einstiegskurs: float
    einstiegszeit: datetime        # Zeit der Kauf-Fuellung (aware)
    stop: float | None = None
    setup: str = ""                # Setup aus dem Kauf-Signal (fuer die passende Ausstiegsregel)


@dataclass(frozen=True)
class Kontext:
    positionen: Mapping[str, PositionsSicht] = field(default_factory=dict)
    handelbar: frozenset[str] | None = None       # vorab erlaubt (Halal zum Zeitpunkt, Universum). None = alle
    freie_plaetze: int | None = None              # wie viele neue Positionen das Risiko-Modul noch zulassen wuerde
    kapital: float | None = None                  # nur fuer die Kosten-Schaetzung (bleibt im Speicher)
    risiko_pro_trade: float | None = None         # wirksames Risiko pro Trade (Anteil), fuer die Kosten-Schaetzung
    max_positionsanteil: float | None = None      # Deckel der Positionsgroesse (Anteil), fuer die Kosten-Schaetzung


class Strategie(Protocol):
    name: str

    def signale(self, jetzt: datetime, historie: dict[str, list[Balken]],
                kontext: Kontext | None = None) -> list[Signal]: ...


class LeereStrategie:
    """Tut nichts. Standard, bis eine registrierte Strategie-Variante eingesetzt wird."""
    name = "leer"

    def signale(self, jetzt, historie, kontext=None):
        return []
