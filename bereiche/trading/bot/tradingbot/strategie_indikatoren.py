"""Indikatoren der Strategie (nur Standardbibliothek, nur abgeschlossene Balken).

Alle Funktionen schauen nur nach hinten und nutzen FESTE Rueckblick-Laengen. Damit haengt ein Wert nicht davon ab,
wie viel Historie die Zeitmaschine mitgibt (Zeitreise-Test: gleiche Entscheidung mit Daten bis D und mit allen Daten).

Tagesbalken: Beginn des Tages in ET (wie Alpaca, 00:00 ET). Ein Tagesbalken des Tages D gilt erst ab Boersenschluss
D (16:00 ET, an Halbtagen 13:00) als abgeschlossen. Minutenbalken gelten ab zeit + dauer als abgeschlossen.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from .daten import Balken
from .zeit import schluss_et, zu_et

RSI_VORLAUF = 100        # feste Laenge fuer die Wilder-Glaettung des RSI


@dataclass(frozen=True)
class Tag:
    tag: date
    eroeffnung: float
    hoch: float
    tief: float
    schluss: float
    volumen: float
    umsatz: float        # Stueck x Kurs (bei Minuten: Summe je Minute, bei Tagesbalken: Volumen x Schluss)


def _tag_fertig(d: date, jetzt_et: datetime) -> bool:
    return d < jetzt_et.date() or (d == jetzt_et.date() and jetzt_et.time() >= time(*schluss_et(d)))


def ist_abgeschlossen(b: Balken, jetzt: datetime) -> bool:
    if b.dauer_min >= 1440:
        return _tag_fertig(zu_et(b.zeit).date(), zu_et(jetzt))
    return b.zeit + timedelta(minutes=b.dauer_min) <= jetzt


def abgeschlossene_tage(balken: list[Balken], jetzt: datetime, max_tage: int | None = None,
                        vor_tag: date | None = None) -> list[Tag]:
    """Tageswerte aus abgeschlossenen Balken (Tagesbalken direkt, Minutenbalken zusammengefasst), aufsteigend.
    `vor_tag`: nur Tage VOR diesem Tag (Daytrading: Tageswerte nur vom Vortag). Erwartet aufsteigend sortierte Balken.
    Gibt es fuer einen Tag einen Tagesbalken, gilt dieser (nicht die Minuten)."""
    j = zu_et(jetzt)
    tage: dict[date, list] = {}
    for b in reversed(balken):
        d = zu_et(b.zeit).date()
        if (vor_tag is not None and d >= vor_tag) or not _tag_fertig(d, j):
            continue
        if b.dauer_min < 1440 and b.zeit + timedelta(minutes=b.dauer_min) > jetzt:
            continue
        taeglich = b.dauer_min >= 1440
        e = tage.get(d)
        if e is None:
            if max_tage is not None and len(tage) >= max_tage:
                break
            tage[d] = [b.eroeffnung, b.hoch, b.tief, b.schluss, b.volumen, b.volumen * b.schluss, taeglich]
        elif taeglich and not e[6]:
            tage[d] = [b.eroeffnung, b.hoch, b.tief, b.schluss, b.volumen, b.volumen * b.schluss, True]
        elif not taeglich and not e[6]:
            # rueckwaerts: dieser Balken ist frueher, also neue Eroeffnung; Schluss bleibt der spaeteste
            e[0] = b.eroeffnung
            e[1] = max(e[1], b.hoch)
            e[2] = min(e[2], b.tief)
            e[4] += b.volumen
            e[5] += b.volumen * b.schluss
    return [Tag(d, *tage[d][:6]) for d in sorted(tage)]


def heutige_minuten(balken: list[Balken], jetzt: datetime) -> list[Balken]:
    """Abgeschlossene Minutenbalken des laufenden ET-Tages, aufsteigend."""
    heute = zu_et(jetzt).date()
    aus: list[Balken] = []
    for b in reversed(balken):
        d = zu_et(b.zeit).date()
        if d > heute:
            continue
        if d < heute:
            break
        if b.dauer_min >= 1440:
            continue
        if b.zeit + timedelta(minutes=b.dauer_min) <= jetzt:
            aus.append(b)
    aus.reverse()
    return aus


def sma(werte: list[float], n: int) -> float | None:
    if n <= 0 or len(werte) < n:
        return None
    return sum(werte[-n:]) / n


def atr(tage: list[Tag], n: int = 14) -> float | None:
    """Durchschnitt der True Range der letzten n Tage (gleiche Definition wie markt.py der Engine)."""
    if len(tage) < n + 1:
        return None
    tr = [max(t.hoch - t.tief, abs(t.hoch - v.schluss), abs(t.tief - v.schluss))
          for v, t in zip(tage[-n - 1:-1], tage[-n:])]
    return sum(tr) / n


def rsi(schluss: list[float], n: int = 2) -> float | None:
    """RSI nach Wilder ueber feste RSI_VORLAUF Schlusskurse (unabhaengig von der Laenge der Historie)."""
    werte = schluss[-RSI_VORLAUF:]
    if len(werte) < n + 1:
        return None
    diffs = [b - a for a, b in zip(werte[:-1], werte[1:])]
    gew = sum(max(d, 0.0) for d in diffs[:n]) / n
    verl = sum(max(-d, 0.0) for d in diffs[:n]) / n
    for d in diffs[n:]:
        gew = (gew * (n - 1) + max(d, 0.0)) / n
        verl = (verl * (n - 1) + max(-d, 0.0)) / n
    if verl == 0:
        return 100.0 if gew > 0 else 50.0
    return 100.0 - 100.0 / (1.0 + gew / verl)


def volatilitaet(schluss: list[float], n: int = 20) -> float | None:
    """Realisierte Schwankung pro Jahr: Standardabweichung der n letzten Log-Renditen x Wurzel(252)."""
    if len(schluss) < n + 1 or any(x <= 0 for x in schluss[-n - 1:]):
        return None
    r = [math.log(b / a) for a, b in zip(schluss[-n - 1:-1], schluss[-n:])]
    m = sum(r) / n
    var = sum((x - m) ** 2 for x in r) / (n - 1)
    return math.sqrt(var) * math.sqrt(252)


def umsatz_schnitt(tage: list[Tag], n: int = 20) -> float | None:
    if len(tage) < n:
        return None
    return sum(t.umsatz for t in tage[-n:]) / n
