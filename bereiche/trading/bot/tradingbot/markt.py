"""Marktdaten, die die ENGINE selbst aus den Balken berechnet (nicht der Aufrufer): ATR, 20-Tage-Volumen,
20-Tage-Umsatz, letzter Kurs. Grundlage fuer die Gegenpruefung im Risiko-Modul (M3, M12, M13).

Nur ABGESCHLOSSENE Handelstage fliessen in ATR und Volumen ein (kein Look-Ahead, "Tageswerte nur vom Vortag").
Minutenbalken werden zu Tagesbalken zusammengefasst, Tagesbalken (dauer_min >= 1440) gelten direkt.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .zeit import zu_et

ATR_TAGE = 14
VOLUMEN_TAGE = 20


@dataclass(frozen=True)
class Marktdaten:
    letzter_kurs: float | None = None
    atr: float | None = None                 # Durchschnitt der True Range der letzten ATR_TAGE Tage
    tagesvolumen_20: float | None = None     # Durchschnitt Stueck der letzten 20 Tage
    tagesumsatz_20: float | None = None      # Durchschnitt Umsatz (Stueck x Schluss) der letzten 20 Tage


@dataclass
class _Tag:
    tag: date
    hoch: float
    tief: float
    schluss: float
    volumen: float
    umsatz: float


class MarktdatenTracker:
    def __init__(self):
        self._tage: dict[str, list[_Tag]] = {}       # abgeschlossene Tage je Symbol
        self._offen: dict[str, _Tag] = {}            # laufender Tag
        self._kurs: dict[str, float] = {}

    def fuettere(self, b) -> None:
        sym = b.symbol
        self._kurs[sym] = b.schluss
        tag = zu_et(b.zeit).date()
        if b.dauer_min >= 1440:
            self._abschliessen(sym)
            self._tage.setdefault(sym, []).append(_Tag(tag, b.hoch, b.tief, b.schluss, b.volumen, b.volumen * b.schluss))
            return
        o = self._offen.get(sym)
        if o is not None and o.tag != tag:
            self._abschliessen(sym)
            o = None
        if o is None:
            self._offen[sym] = _Tag(tag, b.hoch, b.tief, b.schluss, b.volumen, b.volumen * b.schluss)
        else:
            o.hoch, o.tief, o.schluss = max(o.hoch, b.hoch), min(o.tief, b.tief), b.schluss
            o.volumen += b.volumen
            o.umsatz += b.volumen * b.schluss

    def _abschliessen(self, sym: str) -> None:
        o = self._offen.pop(sym, None)
        if o is not None:
            self._tage.setdefault(sym, []).append(o)

    def daten(self, sym: str, heute: date | None = None) -> Marktdaten:
        """Werte aus abgeschlossenen Tagen. Ist `heute` gegeben, zaehlen nur Tage davor."""
        alle = self._tage.get(sym, [])
        ende = len(alle)
        if heute is not None:                       # aufsteigend sortiert: von hinten bis zum ersten Tag vor `heute`
            while ende > 0 and alle[ende - 1].tag >= heute:
                ende -= 1
        # Es zaehlen nur die letzten Tage (ATR braucht 15, Volumen 20): kein Durchlauf ueber die ganze Historie
        tage = alle[max(0, ende - (VOLUMEN_TAGE + ATR_TAGE)):ende]
        o = self._offen.get(sym)
        if o is not None and heute is not None and o.tag < heute:
            tage = tage + [o]
        atr = None
        if len(tage) >= ATR_TAGE + 1:
            tr = []
            for vor, t in zip(tage[-ATR_TAGE - 1:-1], tage[-ATR_TAGE:]):
                tr.append(max(t.hoch - t.tief, abs(t.hoch - vor.schluss), abs(t.tief - vor.schluss)))
            atr = sum(tr) / len(tr)
        vol = umsatz = None
        if len(tage) >= VOLUMEN_TAGE:
            letzte = tage[-VOLUMEN_TAGE:]
            vol = sum(t.volumen for t in letzte) / VOLUMEN_TAGE
            umsatz = sum(t.umsatz for t in letzte) / VOLUMEN_TAGE
        return Marktdaten(self._kurs.get(sym), atr, vol, umsatz)
