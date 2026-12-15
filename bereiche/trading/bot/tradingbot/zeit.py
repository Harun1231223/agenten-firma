"""Zeit in US-Ostkueste (ET) ohne externe Pakete (Windows hat keine tz-Datenbank).

US-Sommerzeit: 2. Sonntag im Maerz 2:00 bis 1. Sonntag im November 2:00 (lokal).
Das ist unabhaengig von Europas Umstellung (KRITERIEN S7: versetzte Wochen).
Alle Zeitstempel im Bot sind timezone-aware (UTC) oder werden hier so behandelt.
"""
from __future__ import annotations

import functools
from datetime import date, datetime, time, timedelta, timezone

from .konstanten import BOERSE_OEFFNUNG_ET, BOERSE_SCHLUSS_ET, DAYTRADING_SCHLUSS_ET


@functools.lru_cache(maxsize=None)
def _nth_weekday(jahr: int, monat: int, wochentag: int, n: int) -> date:
    d = date(jahr, monat, 1)
    d += timedelta(days=(wochentag - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


@functools.lru_cache(maxsize=None)
def _last_weekday(jahr: int, monat: int, wochentag: int) -> date:
    d = date(jahr + (monat == 12), monat % 12 + 1, 1) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() - wochentag) % 7)


@functools.lru_cache(maxsize=None)
def _dst_grenzen(j: int) -> tuple[datetime, datetime]:
    beginn = datetime.combine(_nth_weekday(j, 3, 6, 2), time(7), tzinfo=timezone.utc)   # 2:00 EST = 7:00 UTC
    ende = datetime.combine(_nth_weekday(j, 11, 6, 1), time(6), tzinfo=timezone.utc)    # 2:00 EDT = 6:00 UTC
    return beginn, ende


def et_offset_stunden(utc: datetime) -> int:
    """-4 (EDT) oder -5 (EST) fuer einen UTC-Zeitpunkt."""
    utc = utc.astimezone(timezone.utc)
    beginn, ende = _dst_grenzen(utc.year)
    return -4 if beginn <= utc < ende else -5


def ist_aware(zeit: datetime) -> bool:
    return zeit.tzinfo is not None and zeit.utcoffset() is not None


def zu_et(zeit: datetime) -> datetime:
    """Gibt naive ET-Wanduhrzeit zurueck. Naive Eingaben sind verboten (M11): ValueError."""
    if not ist_aware(zeit):
        raise ValueError("Zeitstempel ohne Zeitzone sind nicht erlaubt")
    off = et_offset_stunden(zeit)
    return (zeit.astimezone(timezone.utc) + timedelta(hours=off)).replace(tzinfo=None)


def von_et(et_naiv: datetime) -> datetime:
    """ET-Wanduhrzeit (naiv) -> UTC (aware)."""
    for off in (-4, -5):
        kand = (et_naiv - timedelta(hours=off)).replace(tzinfo=timezone.utc)
        if et_offset_stunden(kand) == off:
            return kand
    return (et_naiv + timedelta(hours=5)).replace(tzinfo=timezone.utc)


def _ostern(jahr: int) -> date:
    a, b, c = jahr % 19, jahr // 100, jahr % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    monat = (h + l - 7 * m + 114) // 31
    tag = (h + l - 7 * m + 114) % 31 + 1
    return date(jahr, monat, tag)


def _beobachtet(d: date) -> date:
    if d.weekday() == 5:
        return d - timedelta(days=1)
    if d.weekday() == 6:
        return d + timedelta(days=1)
    return d


@functools.lru_cache(maxsize=None)
def boersenfeiertage(jahr: int) -> frozenset[date]:
    f = {
        *([_beobachtet(date(jahr, 1, 1))] if date(jahr, 1, 1).weekday() != 5 else []),  # Sa: Boerse offen
        _nth_weekday(jahr, 1, 0, 3),                  # MLK
        _nth_weekday(jahr, 2, 0, 3),                  # Presidents
        _ostern(jahr) - timedelta(days=2),            # Karfreitag
        _last_weekday(jahr, 5, 0),                    # Memorial
        _beobachtet(date(jahr, 7, 4)),
        _nth_weekday(jahr, 9, 0, 1),                  # Labor
        _nth_weekday(jahr, 11, 3, 4),                 # Thanksgiving
        _beobachtet(date(jahr, 12, 25)),
    }
    if jahr >= 2022:
        f.add(_beobachtet(date(jahr, 6, 19)))
    return frozenset(f)


# Sonderschliessungen (keine Feiertage nach Regel): Staatstrauer, Anschlaege, Sturm. Quelle: NYSE-Mitteilungen,
# Liste ab 2000, Stand 2026-12. Nicht belegt fuer Jahre davor. Neue Sonderschliessungen von Hand nachtragen.
SONDERSCHLIESSUNGEN = frozenset({
    date(2001, 9, 11), date(2001, 9, 12), date(2001, 9, 13), date(2001, 9, 14),   # 11. September
    date(2004, 6, 11),    # Reagan
    date(2007, 1, 2),     # Ford
    date(2012, 10, 29), date(2012, 10, 30),   # Sturm Sandy
    date(2018, 12, 5),    # Bush senior
    date(2025, 1, 9),     # Carter
})


@functools.lru_cache(maxsize=None)
def halbtage(jahr: int) -> frozenset[date]:
    """Handelstage mit Schluss 13:00 ET: Tag nach Thanksgiving, 24.12. und 3.7., jeweils nur an Handelstagen
    (3.7. nur, wenn der 4.7. ein Wochentag ist, 24.12. nur, wenn der 25.12. ein Wochentag ist)."""
    h = {_nth_weekday(jahr, 11, 3, 4) + timedelta(days=1)}
    j3, j4 = date(jahr, 7, 3), date(jahr, 7, 4)
    if j3.weekday() < 5 and j4.weekday() < 5:
        h.add(j3)
    d24, d25 = date(jahr, 12, 24), date(jahr, 12, 25)
    if d24.weekday() < 5 and d25.weekday() < 5:
        h.add(d24)
    return frozenset(d for d in h if d.weekday() < 5 and d not in boersenfeiertage(jahr))


def ist_handelstag(d: date) -> bool:
    return d.weekday() < 5 and d not in boersenfeiertage(d.year) and d not in SONDERSCHLIESSUNGEN


def schluss_et(d: date) -> tuple[int, int]:
    """Boersenschluss in ET fuer diesen Tag: 13:00 an Halbtagen, sonst 16:00."""
    return (13, 0) if d in halbtage(d.year) else BOERSE_SCHLUSS_ET


def daytrading_schluss_et(d: date) -> tuple[int, int]:
    """Zwangsschluss Daytrading: 10 Minuten vor Boersenschluss (15:50, an Halbtagen 12:50)."""
    differenz = (BOERSE_SCHLUSS_ET[0] * 60 + BOERSE_SCHLUSS_ET[1]) - (DAYTRADING_SCHLUSS_ET[0] * 60 + DAYTRADING_SCHLUSS_ET[1])
    s = schluss_et(d)
    m = s[0] * 60 + s[1] - differenz
    return (m // 60, m % 60)


def naechster_handelstag(d: date) -> date:
    n = d + timedelta(days=1)
    while not ist_handelstag(n):
        n += timedelta(days=1)
    return n


def vorheriger_handelstag(d: date) -> date:
    n = d - timedelta(days=1)
    while not ist_handelstag(n):
        n -= timedelta(days=1)
    return n


def ist_regulaere_handelszeit(zeit: datetime) -> bool:
    et = zu_et(zeit)
    if not ist_handelstag(et.date()):
        return False
    t = et.time()
    return time(*BOERSE_OEFFNUNG_ET) <= t < time(*schluss_et(et.date()))
