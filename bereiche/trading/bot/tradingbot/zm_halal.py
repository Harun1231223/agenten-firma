"""Zeitmaschine: Halal-Historie fuer Laeufe.

ECHTE Halal-Historie = `HalalHistorie` aus EDGAR-Einreichungen mit Einreichungsdatum (halal.py, edgar.py). Der Abruf braucht den
SEC-User-Agent (bot/.env, SEC_USER_AGENT), den Harun noch nicht eingetragen hat (Stand 2026-12-15: Platzhalter). Bis dahin
gibt es KEINE echte Historie: Ein T1-Lauf auf Abschnitt B ohne sie waere wertlos, `laden` meldet das ehrlich.

Dateiformat fuer den spaeteren EDGAR-Zwischenspeicher (JSON-Liste, eine Zeile je Einreichung), Ablage ausserhalb des Repos:
  {"symbol": "AAPL", "branche": "...", "sic": "3571", "zinsschulden": 1.0, "zinsanlagen": 1.0, "marktkap": [1.0, 2.0],
   "umsatz": 1.0, "unerlaubte_einnahmen": 0.0, "veroeffentlicht": "2016-10-26"}

`test_historie` ist NUR fuer Funktionstests: es traegt fuer die gegebenen Symbole alle 60 Tage eine "erlaubt"-Einreichung
ein. Das ist keine Halal-Pruefung. Laeufe damit sind im Bericht als "Halal: Testdaten" zu kennzeichnen.
"""
from __future__ import annotations

import json
from datetime import date, timedelta

from .halal import Fundamentaldaten, HalalHistorie


class HalalDatenFehler(Exception):
    pass


def laden(pfad) -> HalalHistorie:
    try:
        with open(pfad, encoding="utf-8") as f:
            zeilen = json.load(f)
    except FileNotFoundError:
        raise HalalDatenFehler("Halal-Historie fehlt: EDGAR-Abruf braucht SEC_USER_AGENT in bot/.env (Harun)") from None
    except Exception as e:
        raise HalalDatenFehler(f"Halal-Historie nicht lesbar: {type(e).__name__}") from None
    daten = []
    for z in zeilen:
        try:
            daten.append(Fundamentaldaten(
                symbol=z["symbol"], branche=z.get("branche"), zinsschulden=z.get("zinsschulden"),
                zinsanlagen=z.get("zinsanlagen"), marktkap=list(z.get("marktkap") or []), umsatz=z.get("umsatz"),
                unerlaubte_einnahmen=z.get("unerlaubte_einnahmen"),
                veroeffentlicht=date.fromisoformat(z["veroeffentlicht"]), sic=z.get("sic")))
        except (KeyError, ValueError, TypeError) as e:
            raise HalalDatenFehler(f"ungueltige Zeile {z!r}: {type(e).__name__}") from None
    return HalalHistorie(daten)


def test_historie(symbole, von: date, bis: date, sic: str = "7372") -> HalalHistorie:
    """NUR fuer Funktionstests (siehe Modul-Docstring)."""
    daten, t = [], von - timedelta(days=30)
    while t <= bis:
        for s in symbole:
            daten.append(Fundamentaldaten(s, "Prepackaged Software", 0.0, 0.0, [1e10], 1e9, 0.0, t, sic))
        t += timedelta(days=60)
    return HalalHistorie(daten)
test_historie.__test__ = False       # kein pytest-Test
