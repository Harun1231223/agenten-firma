"""Waechter: Datenfehler (S10), Verbindung (S11), ungewoehnlicher Verlust (S12).
Gibt Pausen-Gruende zurueck. Folge im Bot: keine neuen Kaeufe + Meldung. Schwellen in konstanten.py.
"""
from __future__ import annotations

from datetime import datetime, timedelta

from .daten import Balken
from .konstanten import (AUSREISSER_SPRUNG, BALKEN_LUECKE_MINUTEN, EINZELVERLUST_FAKTOR, KONTO_ABWEICHUNG,
                         KURS_VERALTET_SEKUNDEN, LIMITS, SCHNELLVERLUST_ANTEIL, SCHNELLVERLUST_MINUTEN,
                         VERBINDUNG_WEG_SEKUNDEN, Variante)


def pruefe_balken(balken: list[Balken], jetzt: datetime, gehalten: bool = True,
                  bestaetigung: dict[datetime, float] | None = None) -> list[str]:
    """Pruefung einer Minutenreihe eines Symbols innerhalb EINER Handelssitzung (keine Nachtluecken uebergeben). Gibt Fehlergruende zurueck (leer = ok)."""
    fehler: list[str] = []
    if not balken:
        return ["keine Daten"]
    for b in balken:
        if min(b.eroeffnung, b.hoch, b.tief, b.schluss) <= 0:
            fehler.append("Kurs <= 0")
            break
    for a, b in zip(balken, balken[1:]):
        if b.zeit <= a.zeit:
            fehler.append("falsche Zeitreihenfolge")
            break
    for a, b in zip(balken, balken[1:]):
        if b.zeit > a.zeit and (b.zeit - a.zeit - timedelta(minutes=a.dauer_min)) > timedelta(minutes=BALKEN_LUECKE_MINUTEN):
            fehler.append("Datenluecke > 3 Min")
            break
    for a, b in zip(balken, balken[1:]):
        if a.schluss > 0 and abs(b.schluss / a.schluss - 1) > AUSREISSER_SPRUNG:
            if not (bestaetigung and b.zeit in bestaetigung
                    and abs(bestaetigung[b.zeit] / a.schluss - 1) > AUSREISSER_SPRUNG):
                fehler.append("Ausreisser > 8 % ohne Bestaetigung")
                break
    if gehalten and (jetzt - balken[-1].zeit - timedelta(minutes=balken[-1].dauer_min)).total_seconds() > KURS_VERALTET_SEKUNDEN:
        fehler.append("Kurs veraltet")
    return fehler


class VerbindungsWaechter:
    def __init__(self):
        self.zuletzt_ok: datetime | None = None
        self.abgleich_noetig = False

    def ok(self, jetzt: datetime) -> None:
        if self.zuletzt_ok and (jetzt - self.zuletzt_ok).total_seconds() > VERBINDUNG_WEG_SEKUNDEN:
            self.abgleich_noetig = True      # nach Wiederverbindung zuerst Abgleich (S11)
        self.zuletzt_ok = jetzt

    def abgleich_erledigt(self) -> None:
        self.abgleich_noetig = False

    def gruende(self, jetzt: datetime) -> list[str]:
        g = []
        if self.zuletzt_ok is None or (jetzt - self.zuletzt_ok).total_seconds() > VERBINDUNG_WEG_SEKUNDEN:
            g.append("Verbindung > 60 s weg")
        if self.abgleich_noetig:
            g.append("Positionsabgleich nach Wiederverbindung ausstehend")
        return g


class VerlustWaechter:
    def __init__(self, variante: Variante):
        self.variante = variante
        self._verluste: list[tuple[datetime, float]] = []

    def verlust_melden(self, zeit: datetime, anteil_kapital: float) -> None:
        self._verluste.append((zeit, anteil_kapital))

    def gruende(self, jetzt: datetime) -> list[str]:
        grenze = LIMITS[self.variante].tagesverlust * SCHNELLVERLUST_ANTEIL
        s = sum(v for t, v in self._verluste if jetzt - t <= timedelta(minutes=SCHNELLVERLUST_MINUTEN))
        return [f"Schnellverlust {s:.2%} in {SCHNELLVERLUST_MINUTEN} Min"] if s >= grenze else []


def pruefe_einzelverlust(verlust_anteil: float, geplantes_risiko: float) -> list[str]:
    if verlust_anteil > EINZELVERLUST_FAKTOR * geplantes_risiko:
        return ["Einzelverlust > 2 x geplantes Risiko"]
    return []


def pruefe_abgleich(journal_kapital: float, broker_kapital: float, journal_pos: dict[str, int],
                    broker_pos: dict[str, int]) -> list[str]:
    g = []
    if broker_kapital > 0 and abs(journal_kapital / broker_kapital - 1) > KONTO_ABWEICHUNG:
        g.append("Kontostand weicht > 0,5 % ab")
    if journal_pos != broker_pos:
        g.append("Positionen weichen ab")
    return g
