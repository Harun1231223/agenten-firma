"""Marktkapitalisierung fuer das Halal-Screening (R2): Kurs x Aktienzahl, ohne Look-Ahead.

Offene Frage an Harun: Stichtag oder 36-Monats-Mittel? Bis zur Entscheidung liefert `marktkap_werte` BEIDE Werte,
`halal.bewerte` nimmt davon den KLEINSTEN (= strengere Quote Schulden / Marktkap.). Fehlt einer der beiden Werte
(zu wenig Kurshistorie oder keine Aktienzahl), gibt es GAR KEINEN Wert zurueck: Status "unbekannt" = nicht erlaubt.
Ein einzelner Wert allein waere nicht sicher strenger.

Aktienzahl: Deckblatt-Angabe der Einreichung (XBRL `dei:EntityCommonStockSharesOutstanding`, mit `filed`).
Es zaehlt je Datum die juengste Angabe mit Einreichungsdatum <= Datum.
Kurse: Tagesschlusskurse (Datum, Kurs); je Datum der letzte Schluss <= Datum, hoechstens 7 Tage alt.
Das 36-Monats-Mittel ist der Durchschnitt der 36 Monatsend-Werte (Kurs x damals bekannte Aktienzahl) vor dem Stichtag;
es braucht mindestens 30 von 36 Werten.

Splits (Befund 2026-12-16): Die Kurse der Zeitmaschine sind ROH (nicht split-bereinigt). Die Aktienzahl einer Einreichung
steht auf der Basis ihres Einreichungsdatums (GAAP: Splits bis zur Einreichung sind darin schon beruecksichtigt). Liegt zwischen
Einreichung und Kursdatum ein Split (Ex-Datum), passen Aktienzahl und Rohkurs nicht zusammen: die Marktkapitalisierung waere
um den Splitfaktor zu klein (AAPL 4:1 am 2020-08-31: bis zur naechsten Einreichung Faktor 4 zu klein) bzw. bei Reverse-Splits
zu gross. Deshalb gibt es den Parameter `splits` (Liste (Ex-Datum, Faktor), Faktor = Stueckzahl-Vervielfacher, 4:1 = 4):
die Aktienzahl wird mit allen Splits multipliziert, deren Ex-Datum NACH der Einreichung und AM ODER VOR dem Kursdatum liegt.
Es zaehlen nur Splits mit Ex-Datum <= Kursdatum <= Stichtag, also kein Look-Ahead. Ohne `splits` rechnet die Funktion wie bisher.
"""
from __future__ import annotations

import bisect
import math
from datetime import date, timedelta

from .halal import Fundamentaldaten

MAX_KURS_ALTER_TAGE = 7
MIN_MONATE = 30
MONATE = 36


def parse_aktienzahlen(j: dict) -> list[tuple[date, float]]:
    """(Einreichungsdatum, Aktienzahl) aus companyfacts (dei:EntityCommonStockSharesOutstanding), aufsteigend."""
    punkte = j.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}) \
        .get("shares", [])
    aus = {}
    for p in punkte:
        try:
            filed = date.fromisoformat(p["filed"])
            val = float(p["val"])
        except (KeyError, ValueError, TypeError):
            continue
        if val > 0 and math.isfinite(val):
            aus[(filed, p.get("accn", ""))] = val
    return sorted(((k[0], v) for k, v in aus.items()), key=lambda x: x[0])


def parse_aktienzahlen_voll(j: dict, fallback: bool = True) -> tuple[list[tuple[date, float]], list[tuple[date, float]]]:
    """(dei-Liste, Ersatz-Liste). dei = Deckblatt-Angabe (wie `parse_aktienzahlen`). Ersatz = us-gaap
    `CommonStockSharesOutstanding` zum Berichtsende (juengster Stichtag je Einreichung), NUR fuer Einreichungen ohne
    Deckblatt-Angabe (Firmen mit mehreren Aktiengattungen haben in companyfacts keine dei-Zahl, z. B. Alphabet).
    Beide mit Einreichungsdatum. Mit fallback=False ist die Ersatz-Liste leer."""
    dei: dict[str, tuple[date, float]] = {}
    punkte = j.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}) \
        .get("shares", [])
    for p in punkte:
        try:
            filed, val = date.fromisoformat(p["filed"]), float(p["val"])
        except (KeyError, ValueError, TypeError):
            continue
        if val > 0 and math.isfinite(val):
            dei[p.get("accn") or filed.isoformat()] = (filed, val)
    ersatz: dict[str, tuple[str, date, float]] = {}
    if fallback:
        gaap = j.get("facts", {}).get("us-gaap", {}).get("CommonStockSharesOutstanding", {}).get("units", {}) \
            .get("shares", [])
        for p in gaap:
            try:
                filed, val, ende = date.fromisoformat(p["filed"]), float(p["val"]), p["end"]
                accn = p["accn"]
            except (KeyError, ValueError, TypeError):
                continue
            if p.get("form") not in ("10-K", "10-Q", "10-K/A", "10-Q/A") or accn in dei:
                continue
            if val > 0 and math.isfinite(val) and (accn not in ersatz or ende > ersatz[accn][0]):
                ersatz[accn] = (ende, filed, val)
    return (sorted(dei.values(), key=lambda x: x[0]), sorted(((f, v) for _, f, v in ersatz.values()), key=lambda x: x[0]))


def _aktien_am(aktien: list[tuple[date, float]], tag: date, daten: list[date] | None = None) -> tuple[date, float] | None:
    """(Einreichungsdatum, Aktienzahl) der juengsten Angabe <= tag. `daten` = vorberechnete Datumsliste (Geschwindigkeit)."""
    i = bisect.bisect_right(daten if daten is not None else [a[0] for a in aktien], tag)
    return (aktien[i - 1][0], aktien[i - 1][1]) if i else None


def _kurs_am(kurse: list[tuple[date, float]], tag: date, daten: list[date] | None = None) -> tuple[date, float] | None:
    """(Kursdatum, Kurs) des letzten Schlusses <= tag, hoechstens 7 Tage alt. `daten` = vorberechnete Datumsliste."""
    i = bisect.bisect_right(daten if daten is not None else [k[0] for k in kurse], tag)
    if not i:
        return None
    d, v = kurse[i - 1]
    if (tag - d).days > MAX_KURS_ALTER_TAGE or not (v > 0 and math.isfinite(v)):
        return None
    return d, v


def _kap(aktie, kurs, splits) -> float:
    """Aktienzahl x Rohkurs, Aktienzahl auf die Basis des Kursdatums gebracht (Splits nach der Einreichung, Ex-Datum <= Kursdatum)."""
    filed, zahl = aktie
    kdatum, k = kurs
    for ex, f in splits or ():
        if filed < ex <= kdatum:
            zahl *= f
    return zahl * k


def _monatsende(tag: date, zurueck: int) -> date:
    """Letzter Kalendertag des Monats, `zurueck` Monate vor dem Monat von `tag` (1 = Vormonat)."""
    j, m = tag.year, tag.month - zurueck
    while m <= 0:
        m += 12
        j -= 1
    return (date(j + (m == 12), m % 12 + 1, 1)) - timedelta(days=1)


def marktkap_werte(stichtag: date, aktien: list[tuple[date, float]], kurse: list[tuple[date, float]],
                   splits: list[tuple[date, float]] | None = None) -> list[float]:
    """[Stichtagswert, 36-Monats-Mittel] oder [] wenn eines von beiden nicht berechenbar ist. Nur Daten <= Stichtag.
    `splits`: siehe Modul-Docstring (Ex-Datum, Faktor); nur Splits mit Ex-Datum <= Stichtag werden beachtet."""
    aktien = sorted(a for a in aktien if a[0] <= stichtag)
    kurse = sorted(k for k in kurse if k[0] <= stichtag)
    splits = [(e, f) for e, f in (splits or ()) if e <= stichtag and f > 0]
    ad, kd = [a[0] for a in aktien], [k[0] for k in kurse]
    a0, k0 = _aktien_am(aktien, stichtag, ad), _kurs_am(kurse, stichtag, kd)
    if a0 is None or k0 is None:
        return []
    punkte = []
    for n in range(1, MONATE + 1):
        t = _monatsende(stichtag, n)
        a, k = _aktien_am(aktien, t, ad), _kurs_am(kurse, t, kd)
        if a is not None and k is not None:
            punkte.append(_kap(a, k, splits))
    if len(punkte) < MIN_MONATE:
        return []
    return [_kap(a0, k0, splits), sum(punkte) / len(punkte)]


def mit_marktkap_aus_kursen(d: Fundamentaldaten, aktien: list[tuple[date, float]],
                            kurse: list[tuple[date, float]], splits: list[tuple[date, float]] | None = None
                            ) -> Fundamentaldaten:
    """Ergaenzt `marktkap` zum Einreichungsdatum der Kennzahlen (Stichtag = veroeffentlicht). Ohne Datum: leer."""
    from dataclasses import replace
    if d.veroeffentlicht is None:
        return replace(d, marktkap=[])
    return replace(d, marktkap=marktkap_werte(d.veroeffentlicht, aktien, kurse, splits))
