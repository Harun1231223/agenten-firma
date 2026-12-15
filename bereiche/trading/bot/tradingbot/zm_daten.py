"""Zeitmaschine: Datenzugriff fuer Laeufe (Tageshistorie zum Stichtag, Minutentage). Keine Strategie, kein Netz.

Splits (KRITERIEN Abschnitt 4, Look-Ahead Kursbereinigung; STRATEGIE-T1 Abschnitt 5.1):
- Gespeichert wird ROH (unbereinigt). Die Historie, die die Strategie sieht, wird zum Stichtag RUECKWAERTS bereinigt,
  nur mit Splits, deren Ex-Datum bis dahin erreicht war (`splits_bis`). Kurs / Faktor, Volumen x Faktor (der Umsatz
  bleibt gleich). Filter auf Kursniveau (>= 5 $) und Gebuehren nutzen unbereinigte Kurse (`roh_kurs`), Renditen die
  bereinigten.
- Quelle der Split-Ereignisse: Alpaca `/v1/corporate-actions` (nur lesend), Tabelle `splits` in kurse.sqlite.
- Bekannte Grenze: Spin-offs, Sonderdividenden und Fusionen sind keine Splits und erzeugen unbereinigte Spruenge.
  `zm_qualitaet` meldet Spruenge ueber 35 % ohne Split.
"""
from __future__ import annotations

import bisect
from dataclasses import replace
from datetime import date, datetime, timedelta
from typing import Iterable

from .daten import Balken
from .zeit import von_et, zu_et
from .zm_speicher import Speicher, minute_zu_balken


class Verlauf:
    """Tagesbalken eines Symbols als wachsende, zum Stichtag bereinigte Liste (dieselbe Listenobjekt-Instanz)."""

    def __init__(self, symbol: str, roh: list[Balken], splits: list[tuple[date, float]]):
        self.symbol = symbol
        self.roh = roh
        self.tage = [zu_et(b.zeit).date() for b in roh]
        self.splits = sorted(splits)
        self.liste: list[Balken] = []
        self._n = 0
        self._k = 0

    def _faktor(self, tag: date, k: int) -> float:
        f = 1.0
        for ex, fak in self.splits[:k]:
            if ex > tag:
                f *= fak
        return f

    def stelle(self, bars_bis: date, splits_bis: date) -> list[Balken]:
        """Balken bis einschliesslich `bars_bis`, bereinigt mit Splits, deren Ex-Datum <= `splits_bis` liegt."""
        k = sum(1 for ex, _ in self.splits if ex <= splits_bis)
        if k != self._k:
            self.liste.clear()
            self._n, self._k = 0, k
        n = bisect.bisect_right(self.tage, bars_bis)
        if n < self._n:                 # Rueckwaerts (neuer Lauf auf demselben Daten-Objekt): von vorn aufbauen
            self.liste.clear()
            self._n = 0
        while self._n < n:
            b = self.roh[self._n]
            f = self._faktor(self.tage[self._n], k)
            self.liste.append(b if f == 1.0 else replace(b, eroeffnung=b.eroeffnung / f, hoch=b.hoch / f,
                                                         tief=b.tief / f, schluss=b.schluss / f, volumen=b.volumen * f))
            self._n += 1
        return self.liste

    def roh_bis(self, tag: date) -> list[Balken]:
        return self.roh[:bisect.bisect_right(self.tage, tag)]

    def roh_balken(self, tag: date) -> Balken | None:
        i = bisect.bisect_left(self.tage, tag)
        return self.roh[i] if i < len(self.tage) and self.tage[i] == tag else None


class TagMinuten:
    """Minutenbalken eines Symbols an einem Tag (Zeilen als Ganzzahlen, Balken-Objekte erst bei Bedarf)."""

    def __init__(self, symbol: str, tag: date, zeilen: list[tuple]):
        self.symbol, self.tag, self.zeilen = symbol, tag, zeilen
        self.minuten = [z[0] for z in zeilen]
        self._objs: list[Balken] | None = None

    @property
    def balken(self) -> list[Balken]:
        if self._objs is None:
            self._objs = [minute_zu_balken(self.symbol, self.tag, z) for z in self.zeilen]
        return self._objs

    def bis(self, minute_ende: int) -> list[Balken]:
        """Balken, die bis zur Minute `minute_ende` (Minute des Tages ET, exklusiv) abgeschlossen sind."""
        return self.balken[:bisect.bisect_left(self.minuten, minute_ende)]

    def zeile(self, minute: int):
        i = bisect.bisect_left(self.minuten, minute)
        return self.zeilen[i] if i < len(self.minuten) and self.minuten[i] == minute else None


class Daten:
    """Alle Kursdaten eines Laufs. `symbole` = Universum des Laufs (nur Symbole mit Tages- UND fertigen Minutendaten)."""

    def __init__(self, speicher: Speicher, symbole: Iterable[str], referenz: str = "SPY", benchmark: str = "SPUS"):
        self.sp = speicher
        self.referenz, self.benchmark = referenz.upper(), benchmark.upper()
        self.symbole = [s.upper() for s in symbole]
        splits = speicher.splits()
        alle = set(self.symbole) | {self.referenz}
        self.verlauf: dict[str, Verlauf] = {s: Verlauf(s, speicher.tage(s), splits.get(s, [])) for s in sorted(alle)}
        self.verlauf = {s: v for s, v in self.verlauf.items() if v.roh}
        self.symbole = [s for s in self.symbole if s in self.verlauf]
        self._min_cache: dict[tuple[str, date], TagMinuten | None] = {}

    def handelstage(self, von: date, bis: date) -> list[date]:
        """Tage, an denen die Referenz (SPY) einen Tagesbalken hat (tatsaechliche Handelstage laut Daten)."""
        v = self.verlauf[self.referenz]
        return [t for t in v.tage if von <= t <= bis]

    def minuten(self, symbol: str, tag: date) -> TagMinuten | None:
        k = (symbol, tag)
        if k not in self._min_cache:
            if len(self._min_cache) > 4000:
                self._min_cache.clear()
            z = self.sp.minutentag(symbol, tag)
            self._min_cache[k] = TagMinuten(symbol, tag, z) if z else None
        return self._min_cache[k]

    def benchmark_serie(self, von: date, bis: date) -> dict[date, float]:
        """SPUS-Schlusskurse mit Dividenden (adjustment=all), fuer Renditen."""
        return {zu_et(b.zeit).date(): b.schluss for b in self.sp.tage(self.benchmark, "tag_gesamt")
                if von <= zu_et(b.zeit).date() <= bis}

    def tagesbalken_roh(self, symbol: str, tag: date) -> Balken | None:
        v = self.verlauf.get(symbol)
        return v.roh_balken(tag) if v else None

    def splits_zwischen(self, symbol: str, nach: date, bis_inkl: date) -> list[float]:
        v = self.verlauf.get(symbol)
        return [f for ex, f in v.splits if nach < ex <= bis_inkl] if v else []


def tag_start_utc(tag: date) -> datetime:
    return von_et(datetime(tag.year, tag.month, tag.day))


def minute_utc(tag: date, minute: int) -> datetime:
    return tag_start_utc(tag) + timedelta(minutes=minute)
