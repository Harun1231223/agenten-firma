"""Not-Aus (Datei STOP) und Not-Stopp-Markierung (Drawdown 15 %).

STOP-Datei: von Harun (oder Skript) angelegt. Aktiv, solange sie existiert.
  Daytrading: alles stoppen, offene Orders stornieren, alle Positionen schliessen (KRITERIEN S9).
  Swing (Haltung Harun, Frage 4): nur neue Kaeufe stoppen, bestehende Stops bleiben.
Not-Stopp: der Bot legt eine Markierung an (NOTSTOPP.json). Neustart NUR, wenn Harun die Datei
  NEUSTART-FREIGABE anlegt. KEIN Code in diesem Paket erzeugt NEUSTART-FREIGABE (Test prueft das).
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone

from .konstanten import Variante

FREIGABE_NAME = "NEUSTART-FREIGABE"


def stop_aktiv(pfad) -> bool:
    """Bei Fehlern/fehlendem Pfad: gilt als NICHT aktiv; die Datei selbst ist die Wahrheit."""
    return bool(pfad) and os.path.exists(pfad)


def aktionen(variante: Variante) -> list[str]:
    if variante is Variante.DAYTRADING:
        return ["KEINE_NEUEN_ORDERS", "OFFENE_ORDERS_STORNIEREN", "ALLE_POSITIONEN_SCHLIESSEN"]
    return ["KEINE_NEUEN_KAEUFE", "STOPS_BLEIBEN"]


def notstopp_setzen(markierung, grund: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(markierung)), exist_ok=True)
    with open(markierung, "w", encoding="utf-8") as f:
        json.dump({"zeit": datetime.now(timezone.utc).isoformat(), "grund": grund}, f)


def notstopp_aktiv(markierung) -> bool:
    """Aktiv, solange die Markierung existiert. Aufheben nur ueber freigabe_pruefen_und_aufheben."""
    return bool(markierung) and os.path.exists(markierung)


def freigabe_pruefen_und_aufheben(markierung) -> bool:
    """Hebt den Not-Stopp nur auf, wenn Harun NEUSTART-FREIGABE neben der Markierung abgelegt hat.
    Die Freigabe-Datei wird verbraucht (geloescht). Gibt True zurueck, wenn aufgehoben."""
    if not notstopp_aktiv(markierung):
        return True
    freigabe = os.path.join(os.path.dirname(os.path.abspath(markierung)), FREIGABE_NAME)
    if os.path.exists(freigabe):
        os.remove(markierung)
        os.remove(freigabe)
        return True
    return False


# ---- Hoechststand dauerhaft speichern (M16) und Neustart-Bezugspunkt (M20, Entscheidung Harun 2026-12-15) ----
class HoechststandFehler(Exception):
    pass


def hoechststand_lesen(pfad) -> tuple[float, bool] | None:
    """(Hoechststand, Halbierung aktiv) oder None, wenn es noch keine Datei gibt.
    Eine vorhandene, aber unlesbare Datei ist ein FEHLER (HoechststandFehler): dann keine Kaeufe."""
    if not pfad or not os.path.exists(pfad):
        return None
    try:
        with open(pfad, encoding="utf-8") as f:
            j = json.load(f)
        wert = float(j["hoechststand"])
        if not (wert > 0 and wert == wert):
            raise ValueError("Hoechststand nicht positiv")
        return wert, bool(j.get("halbierung", False))
    except Exception as e:
        raise HoechststandFehler(f"Hoechststand-Datei unlesbar: {type(e).__name__}") from None


def hoechststand_schreiben(pfad, wert: float, halbierung: bool) -> None:
    """Atomar schreiben (Temp-Datei, dann ersetzen), damit ein Absturz die Datei nicht halb zurueckliesst."""
    pfad = os.path.abspath(pfad)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"hoechststand": wert, "halbierung": bool(halbierung),
                   "zeit": datetime.now(timezone.utc).isoformat()}, f)
    os.replace(tmp, pfad)


def neustart_nach_freigabe(markierung, hoechststand_pfad, kapital: float) -> bool:
    """Hebt den Not-Stopp auf, wenn Harun NEUSTART-FREIGABE abgelegt hat, und setzt den Hoechststand auf das
    Kapital beim Neustart (Entscheidung Harun 2026-12-15, M20). Gibt True zurueck, wenn der Neustart gilt."""
    if not notstopp_aktiv(markierung):
        return False
    if not freigabe_pruefen_und_aufheben(markierung):
        return False
    if hoechststand_pfad:
        hoechststand_schreiben(hoechststand_pfad, kapital, False)
    return True
