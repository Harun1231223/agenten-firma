"""Marktkapitalisierung fuer das Halal-Screening (R2): Kurs x Aktienzahl, ohne Look-Ahead.

Offene Frage an Harun: Stichtag oder 36-Monats-Mittel? Bis zur Entscheidung liefert `marktkap_werte` BEIDE Werte,
`halal.bewerte` nimmt davon den KLEINSTEN (= strengere Quote Schulden / Marktkap.). Fehlt einer der beiden Werte
(zu wenig Kurshistorie oder keine Aktienzahl), gibt es GAR KEINEN Wert zurueck: Status "unbekannt" = nicht erlaubt.
Ein einzelner Wert allein waere nicht sicher strenger.

Aktienzahl: Deckblatt-Angabe der Einreichung (XBRL `dei:EntityCommonStockSharesOutstanding`, mit `filed`).
Es zaehlt je Datum die juengste Angabe mit Einreichungsdatum <= Datum.
Kurse: Tagesschlusskurse (Datum, Kurs); je Datum der letzte Schluss <= Datum, hoechstens 7 Tage alt.
Das 36-Monats-Mittel ist der Durchschnitt der 36 Monatsend-Werte (Kurs x damals bekannte Aktienzahl) vor dem Stichtag;
es braucht mindestens 30 von 36 Werten. Vereinfachung (dokumentiert): ungeteilt, Aktiensplits werden nicht
bereinigt; wer gesplittete Kurse nutzt, muss Kurse und Aktienzahlen auf die gleiche Basis bringen (Quelle der Kurse prueft T1).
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


def _aktien_am(aktien: list[tuple[date, float]], tag: date) -> float | None:
    i = bisect.bisect_right([a[0] for a in aktien], tag)
    return aktien[i - 1][1] if i else None


def _kurs_am(kurse: list[tuple[date, float]], tag: date) -> float | None:
    i = bisect.bisect_right([k[0] for k in kurse], tag)
    if not i:
        return None
    d, v = kurse[i - 1]
    if (tag - d).days > MAX_KURS_ALTER_TAGE or not (v > 0 and math.isfinite(v)):
        return None
    return v


def _monatsende(tag: date, zurueck: int) -> date:
    """Letzter Kalendertag des Monats, `zurueck` Monate vor dem Monat von `tag` (1 = Vormonat)."""
    j, m = tag.year, tag.month - zurueck
    while m <= 0:
        m += 12
        j -= 1
    return (date(j + (m == 12), m % 12 + 1, 1)) - timedelta(days=1)


def marktkap_werte(stichtag: date, aktien: list[tuple[date, float]], kurse: list[tuple[date, float]]) -> list[float]:
    """[Stichtagswert, 36-Monats-Mittel] oder [] wenn eines von beiden nicht berechenbar ist. Nur Daten <= Stichtag."""
    aktien = sorted(a for a in aktien if a[0] <= stichtag)
    kurse = sorted(k for k in kurse if k[0] <= stichtag)
    a0, k0 = _aktien_am(aktien, stichtag), _kurs_am(kurse, stichtag)
    if a0 is None or k0 is None:
        return []
    punkte = []
    for n in range(1, MONATE + 1):
        t = _monatsende(stichtag, n)
        a, k = _aktien_am(aktien, t), _kurs_am(kurse, t)
        if a is not None and k is not None:
            punkte.append(a * k)
    if len(punkte) < MIN_MONATE:
        return []
    return [a0 * k0, sum(punkte) / len(punkte)]


def mit_marktkap_aus_kursen(d: Fundamentaldaten, aktien: list[tuple[date, float]],
                            kurse: list[tuple[date, float]]) -> Fundamentaldaten:
    """Ergaenzt `marktkap` zum Einreichungsdatum der Kennzahlen (Stichtag = veroeffentlicht). Ohne Datum: leer."""
    from dataclasses import replace
    if d.veroeffentlicht is None:
        return replace(d, marktkap=[])
    return replace(d, marktkap=marktkap_werte(d.veroeffentlicht, aktien, kurse))
