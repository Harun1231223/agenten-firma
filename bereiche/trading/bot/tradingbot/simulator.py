"""Paper-Simulator mit Kostenmodell (KRITERIEN Abschnitt 2) und T+1-Abwicklung.

- Nur GeprueftOrder (vom Risiko-Modul) wird akzeptiert.
- Ausfuehrung frueheestens zum Eroeffnungskurs des NAECHSTEN Balkens + Slippage.
- Stop-Order: beruehrt ein Balken den Stop, wird zur Eroeffnung des NAECHSTEN Balkens gefuellt, und zwar zum
  schlechteren Wert aus Stop-Kurs und dieser Eroeffnung, plus Slippage (KRITERIEN Abschnitt 2, M15).
- Ergebnis je Verkauf enthaelt BEIDE Gebuehren (M14).
- Eine nicht gedeckte oder bei der Fuellung abgelehnte Order verschwindet nicht still: sie steht in `verworfen` (M22).
- Kaeufe nur aus abgerechnetem Bargeld; Verkaufserloese kommen als unabgerechnet und werden am
  naechsten Handelstag frei. Keine Zinsen.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Callable

from .daten import Balken
from .konstanten import (GEBUEHR_MAX_ANTEIL, GEBUEHR_MIN, GEBUEHR_PRO_AKTIE, LIMITS, REGULATORISCH_VERKAUF,
                         Variante)
from .risiko import GeprueftOrder, Position
from .zeit import naechster_handelstag, zu_et


class SimulatorFehler(Exception):
    pass


def gebuehr(menge: int, wert: float) -> float:
    """IBKR Fixed: 0,005 $/Aktie, mind. 1 $, hoechstens 1 % des Werts. Mindestgebuehr gewinnt
    (strengere Auslegung bei Konflikt zwischen Min und Max, siehe README)."""
    return max(GEBUEHR_MIN, min(menge * GEBUEHR_PRO_AKTIE, GEBUEHR_MAX_ANTEIL * wert))


def regulatorisch(verkaufswert: float) -> float:
    return REGULATORISCH_VERKAUF * verkaufswert


@dataclass
class Fuellung:
    zeit: datetime
    symbol: str
    richtung: str
    menge: int
    preis: float
    gebuehr: float
    slippage_bp: float
    grund: str                    # "order" | "stop" | "notaus" | "schluss"
    geprueft: GeprueftOrder | None
    ergebnis: float | None = None  # realisierter Gewinn bei Verkauf (nach Kosten)


@dataclass
class PaperKonto:
    startkapital: float
    variante: Variante
    slippage_faktor: float = 1.0          # 2.0 = Stresstest
    abgerechnet: float = field(init=False)
    unabgerechnet: list[tuple[date, float]] = field(default_factory=list)
    positionen: dict[str, Position] = field(default_factory=dict)
    offene_orders: list[GeprueftOrder] = field(default_factory=list)
    fuellungen: list[Fuellung] = field(default_factory=list)
    verworfen: list[tuple[GeprueftOrder, str]] = field(default_factory=list)   # (Order, Grund), vom Bot ins Journal

    def __post_init__(self):
        self.abgerechnet = float(self.startkapital)

    # ---- Konto ----
    @property
    def slippage_bp(self) -> float:
        return LIMITS[self.variante].slippage_bp * self.slippage_faktor

    def kapital(self, kurse: dict[str, float] | None = None) -> float:
        wert = sum(p.menge * (kurse or {}).get(s, p.letzter_kurs) for s, p in self.positionen.items())
        return self.abgerechnet + sum(b for _, b in self.unabgerechnet) + wert

    def tag_abschluss(self, tag: date) -> None:
        """Gibt Erloese frei, deren Abwicklungstag erreicht ist."""
        rest = []
        for d, b in self.unabgerechnet:
            if d <= tag:
                self.abgerechnet += b
            else:
                rest.append((d, b))
        self.unabgerechnet = rest

    # ---- Orders ----
    def einreichen(self, g: GeprueftOrder) -> None:
        if not isinstance(g, GeprueftOrder):
            raise SimulatorFehler("Nur vom Risiko-Modul geprueftes Order erlaubt")
        self.offene_orders.append(g)

    def alle_orders_stornieren(self) -> int:
        n = len(self.offene_orders)
        self.offene_orders.clear()
        return n

    def bar_verarbeiten(self, b: Balken,
                        pruefer: Callable[[GeprueftOrder, Balken], "GeprueftOrder | str"] | None = None) -> list[Fuellung]:
        """Reihenfolge je Balken: (1) im Balken davor ausgeloester Stop zur Eroeffnung, (2) eingereichte Orders
        zur Eroeffnung, (3) Pruefung, ob dieser Balken den Stop beruehrt (Fuellung im naechsten Balken).
        Orders, deren Entscheidungszeit >= Balkenbeginn liegt, werden NICHT gefuellt (kein Look-Ahead).
        `pruefer` (vom Bot) wiederholt die Risiko-Pruefung zum Fuellzeitpunkt und gibt eine neue GeprueftOrder
        oder einen Ablehnungsgrund zurueck; abgelehnte Orders landen in `verworfen`."""
        aus: list[Fuellung] = []
        pos = self.positionen.get(b.symbol)
        if pos and pos.stop_ausgeloest and pos.stop is not None:
            f = self._verkaufe_position(b.symbol, min(pos.stop, b.eroeffnung), b.zeit, "stop")   # schlechterer Wert
            if f:
                aus.append(f)
        rest = []
        for g in self.offene_orders:
            if g.order.symbol != b.symbol or g.order.zeit >= b.zeit:
                rest.append(g)
                continue
            if pruefer is not None:
                erg = pruefer(g, b)
                if isinstance(erg, str):
                    self.verworfen.append((g, erg))
                    continue
                g = erg
            f = self._fuelle(g, b.eroeffnung, b.zeit, "order")
            if f:
                aus.append(f)
            else:
                self.verworfen.append((g, "nicht ausgefuehrt: Kaufpreis plus Gebuehr uebersteigt abgerechnetes Bargeld oder kein Bestand"))
        self.offene_orders = rest
        pos = self.positionen.get(b.symbol)
        if pos:
            pos.letzter_kurs = b.schluss
            if pos.stop is not None and b.tief <= pos.stop:
                pos.stop_ausgeloest = True
        return aus

    def _slip(self, preis: float, richtung: str) -> float:
        s = self.slippage_bp / 10000
        return preis * (1 + s) if richtung == "kauf" else preis * (1 - s)

    def _fuelle(self, g: GeprueftOrder, eroeffnung: float, zeit: datetime, grund: str) -> Fuellung | None:
        o = g.order
        preis = round(self._slip(eroeffnung, o.richtung), 4)
        wert = preis * o.menge
        geb = gebuehr(o.menge, wert)
        if o.richtung == "kauf":
            kosten = wert + geb
            if kosten > self.abgerechnet:       # nie mit nicht abgerechnetem Geld (kein Margin)
                return None
            self.abgerechnet -= kosten
            pos = self.positionen.get(o.symbol)
            if pos:
                neu = pos.menge + o.menge
                pos.einstieg = (pos.einstieg * pos.menge + preis * o.menge) / neu
                pos.menge = neu
                pos.risiko_anteil += g.geplantes_risiko_pct
                pos.kaufgebuehr += geb
                if pos.stop is None:
                    pos.stop = o.stop          # N3: die Position behaelt sonst ihren (tieferen) Stop
            else:
                self.positionen[o.symbol] = Position(o.symbol, o.menge, preis, o.stop, g.geplantes_risiko_pct, preis,
                                                     kaufgebuehr=geb)
            f = Fuellung(zeit, o.symbol, "kauf", o.menge, preis, geb, self.slippage_bp, grund, g)
        else:
            return self._verkaufe_position(o.symbol, eroeffnung, zeit, grund, o.menge, g)
        self.fuellungen.append(f)
        return f

    def _verkaufe_position(self, symbol: str, basis: float, zeit: datetime, grund: str,
                           menge: int | None = None, g: GeprueftOrder | None = None) -> Fuellung | None:
        pos = self.positionen.get(symbol)
        if not pos:
            return None
        menge = min(menge or pos.menge, pos.menge)       # nie mehr als Bestand
        preis = round(self._slip(basis, "verkauf"), 4)
        wert = preis * menge
        geb = gebuehr(menge, wert) + regulatorisch(wert)
        netto = wert - geb
        kauf_anteil = pos.kaufgebuehr * menge / pos.menge       # anteilige Kaufgebuehr (M14)
        ergebnis = netto - pos.einstieg * menge - kauf_anteil
        pos.kaufgebuehr -= kauf_anteil
        # Abwicklung T+1: Erloes erst am naechsten Handelstag verfuegbar
        self.unabgerechnet.append((naechster_handelstag(zu_et(zeit).date()), netto))
        pos.menge -= menge
        if pos.menge == 0:
            del self.positionen[symbol]
        else:
            pos.risiko_anteil *= pos.menge / (pos.menge + menge)
        f = Fuellung(zeit, symbol, "verkauf", menge, preis, geb, self.slippage_bp, grund, g, ergebnis)
        self.fuellungen.append(f)
        return f

    def alles_schliessen(self, kurse: dict[str, float], zeit: datetime, grund: str = "notaus") -> list[Fuellung]:
        """Not-Aus Daytrading: Orders stornieren, alle Positionen zum letzten Kurs schliessen."""
        self.alle_orders_stornieren()
        aus = []
        for s in list(self.positionen):
            f = self._verkaufe_position(s, kurse.get(s, self.positionen[s].letzter_kurs), zeit, grund)
            if f:
                aus.append(f)
        return aus
