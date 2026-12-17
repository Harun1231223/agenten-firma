"""Paper-Probelauf: Terminkalender (FOMC, CPI, Arbeitsmarkt) ueber das Ende der Zeitmaschinen-Datei hinaus.

Die Zeitmaschinen-Datei `D:\\Firma\\trading-daten\\terminkalender.json` endet am 2026-11-30 und bleibt unveraendert. Die
Erweiterung fuer 2026-12 bis 2027-12 stammt aus amtlichen, oeffentlich lesbaren Quellen (Abruf 2026-12-17):
- FOMC: https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm (Tag der Zinsentscheidung = zweiter Sitzungstag).
  Die Sitzungen 2027 sind dort als "tentative" (vorlaeufig) gekennzeichnet; bis zur Bestaetigung der Fed gelten sie so.
- CPI und Arbeitsmarkt (Employment Situation): https://www.bls.gov/schedule/2026/home.htm und .../2027/home.htm
Unangekuendigte Fed-Sonderaktionen kann kein Kalender vorhersagen (der Bot erkennt nur Kursschocks, STRATEGIE-T1 3.2).
Gilt ein Tag nicht als abgedeckt, blockiert das Risiko-Modul jeden Kauf (R4): nichts wird erfunden.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from .risiko import Kalender

BASIS_DATEI = Path(r"D:\Firma\trading-daten\terminkalender.json")
ERWEITERUNG_BIS = date(2027, 12, 31)
QUELLE_ERWEITERUNG = ("FOMC federalreserve.gov/monetarypolicy/fomccalendars.htm (2027 vorlaeufig); CPI und Arbeitsmarkt "
                      "bls.gov/schedule/2026/home.htm und 2027/home.htm; Abruf 2026-12-17")
ERWEITERUNG = {
    "FOMC": ["2026-12-09", "2027-01-27", "2027-03-17", "2027-04-28", "2027-06-09", "2027-07-28", "2027-09-15",
             "2027-10-27", "2027-11-17"],
    "CPI": ["2026-12-10", "2027-01-13", "2027-02-11", "2027-03-10", "2027-04-13", "2027-05-12", "2027-06-10",
            "2027-07-14", "2027-08-11", "2027-09-14", "2027-10-14", "2027-11-10", "2027-12-10"],
    "ARBEITSMARKT": ["2026-12-04", "2027-01-08", "2027-02-05", "2027-03-05", "2027-04-02", "2027-05-07", "2027-06-04",
                     "2027-07-02", "2027-08-06", "2027-09-03", "2027-10-08", "2027-11-05", "2027-12-03"],
}


def lade(basis_datei: Path = BASIS_DATEI, erweiterung: dict | None = None, bis: date = ERWEITERUNG_BIS) -> Kalender:
    """Zeitmaschinen-Kalender plus Erweiterung. Faellt die Basisdatei aus, wirft `Kalender.laden` (KalenderFehler)."""
    k = Kalender.laden(basis_datei)
    termine = {t: set(a) for t, a in k.termine.items()}
    for art, tage in (ERWEITERUNG if erweiterung is None else erweiterung).items():
        for t in tage:
            d = date.fromisoformat(t)
            if d <= k.abdeckung[1]:
                continue
            termine.setdefault(d, set()).add(art)
    return Kalender(termine, (k.abdeckung[0], bis), (k.quelle + " | Erweiterung: " + QUELLE_ERWEITERUNG),
                    dict(k.bekanntgabe))


def reichweite_hinweis(k: Kalender, heute: date, schwelle_tage: int = 45) -> str | None:
    if k.abdeckung is None:
        return "Kalender ohne Abdeckung"
    rest = (k.abdeckung[1] - heute).days
    if rest < 0:
        return f"Terminkalender endet am {k.abdeckung[1]}: keine Kaeufe mehr, bis er ergaenzt ist"
    if rest < schwelle_tage:
        return f"Terminkalender endet am {k.abdeckung[1]} (noch {rest} Tage): bald ergaenzen"
    return None
