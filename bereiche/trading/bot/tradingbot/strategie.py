"""Platzhalter-Schnittstelle fuer die Strategie. Die Logik schreibt der trading-quant, nicht der Entwickler.

Vertrag: Die Strategie bekommt NUR Daten bis zum Zeitpunkt `jetzt` (abgeschlossene Balken) und liefert
Signale. Sie hat keinen Zugriff auf Konto, Simulator oder Journal. Positionsgroesse und Freigabe entscheidet
das Risiko-Modul (Vetorecht).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol

from .daten import Balken


@dataclass(frozen=True)
class Signal:
    symbol: str
    richtung: str                  # "kauf" | "verkauf"
    stop: float | None = None
    atr: float | None = None
    begruendung: str = ""
    werte: dict = field(default_factory=dict)


class Strategie(Protocol):
    name: str

    def signale(self, jetzt: datetime, historie: dict[str, list[Balken]]) -> list[Signal]: ...


class LeereStrategie:
    """Tut nichts. Standard, bis der trading-quant eine Strategie einsetzt."""
    name = "leer"

    def signale(self, jetzt, historie):
        return []
