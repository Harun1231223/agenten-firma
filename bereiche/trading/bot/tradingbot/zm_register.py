"""Zeitmaschine: Zugriffsschutz fuer die Datenabschnitte und Varianten-Register (KRITERIEN Abschnitt 4).

Abschnitte (KRITERIEN):  A 2016-01 bis 2019-12 (frei)  |  B 2020-01 bis 2024-12 (Walk-Forward, nur registrierte Varianten,
hoechstens 20 je Haltedauer)  |  C Tresor 2025-01 bis 2026-11 (genau ein Versuch je Haltedauer).

Ein Lauf, der Tage ab 2020-01-01 beruehrt, braucht eine `Freigabe`. Freigaben erzeugt nur das Register:
- `freigabe_b`: Fingerabdruck im Register UND passt zum Code UND weniger als 20 ausgewertete Varianten dieser Haltedauer
  (oder die Variante ist schon ausgewertet: Wiederholung desselben Codes zaehlt nicht doppelt).
- `freigabe_tresor`: Variante auf B ausgewertet UND tresor_versuche == 0 UND ausdrueckliche Bestaetigung. Der Versuch
  wird VOR dem Lauf als verbraucht eingetragen (ein Absturz gibt ihn nicht zurueck).
Das ist ein Schutz gegen Versehen, kein Schutz gegen Absicht: Wer den Quelltext aendert, kann ihn umgehen. Deshalb prueft
der risiko-manager das Register und die Dateien im Repo.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

A_ENDE = date(2019, 12, 31)
B_VON, B_ENDE = date(2020, 1, 1), date(2024, 12, 31)
C_VON, C_ENDE = date(2025, 1, 1), date(2026, 11, 30)
TRESOR_BESTAETIGUNG = "TRESOR-EINMAL-NACH-PRUEFUNG-DURCH-RISIKO-MANAGER"
REGISTER_STANDARD = Path(__file__).resolve().parents[2] / "varianten-register.json"


class RegisterFehler(Exception):
    pass


@dataclass(frozen=True)
class Freigabe:
    variante_id: str
    abschnitt: str                  # "B" | "C"
    fingerabdruck: str


def pruefe_zugriff(von: date, bis: date, freigabe: Freigabe | None, variante_id: str | None = None) -> None:
    """Wirft RegisterFehler, wenn der Zeitraum geschuetzte Abschnitte beruehrt und keine passende Freigabe vorliegt."""
    if bis <= A_ENDE:
        return
    if bis > C_ENDE:
        raise RegisterFehler(f"Zeitraum endet nach {C_ENDE}: ausserhalb der Datenbasis")
    if freigabe is None:
        raise RegisterFehler("Zeitraum beruehrt Abschnitt B/C: nur mit Freigabe des Registers")
    if variante_id is not None and freigabe.variante_id != variante_id:
        raise RegisterFehler("Freigabe gehoert zu einer anderen Variante")
    if bis > B_ENDE and freigabe.abschnitt != "C":
        raise RegisterFehler("Zeitraum beruehrt den Tresor (Abschnitt C): nur mit Tresor-Freigabe")


class Register:
    def __init__(self, pfad: str | Path = REGISTER_STANDARD):
        self.pfad = Path(pfad)
        self.daten = json.loads(self.pfad.read_text(encoding="utf-8"))

    def _speichern(self) -> None:
        tmp = self.pfad.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.daten, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(tmp, self.pfad)

    def eintrag(self, vid: str) -> dict:
        for v in self.daten["varianten"]:
            if v["id"] == vid:
                return v
        raise RegisterFehler(f"Variante {vid} steht nicht im Register: keine Auswertung auf Abschnitt B")

    def anzahl_ausgewertet(self, haltedauer: str) -> int:
        return sum(1 for v in self.daten["varianten"] if v["haltedauer"] == haltedauer and v.get("ausgewertet_b"))

    def _pruefe(self, variante) -> dict:
        e = self.eintrag(variante.id)
        if e["fingerabdruck"] != variante.fingerabdruck():
            raise RegisterFehler(f"{variante.id}: Fingerabdruck stimmt nicht mit dem Register ueberein "
                                 "(Regeln geaendert = neue Variante, neu registrieren)")
        return e

    def freigabe_b(self, variante) -> Freigabe:
        e = self._pruefe(variante)
        limit = self.daten["hoechstzahl"][e["haltedauer"]]
        if not e.get("ausgewertet_b") and self.anzahl_ausgewertet(e["haltedauer"]) >= limit:
            raise RegisterFehler(f"Hoechstzahl {limit} ausgewerteter Varianten ({e['haltedauer']}) erreicht")
        return Freigabe(variante.id, "B", e["fingerabdruck"])

    def b_eintragen(self, variante, datum: str, ergebnis: dict) -> None:
        """Traegt die Auswertung auf B ein (vor jeder weiteren Variante). Ein zweiter Eintrag ueberschreibt NICHT."""
        e = self._pruefe(variante)
        if e.get("ausgewertet_b"):
            raise RegisterFehler(f"{variante.id}: B ist schon ausgewertet ({e['ausgewertet_b']}), kein Ueberschreiben")
        e["ausgewertet_b"] = datum
        e["ergebnis_b"] = ergebnis
        self._speichern()

    def freigabe_tresor(self, variante, bestaetigung: str, datum: str) -> Freigabe:
        e = self._pruefe(variante)
        if bestaetigung != TRESOR_BESTAETIGUNG:
            raise RegisterFehler("Tresor-Bestaetigung fehlt oder falsch")
        if not e.get("ausgewertet_b"):
            raise RegisterFehler(f"{variante.id}: Tresor erst nach der Auswertung auf B")
        if self.daten["tresor_versuche"][e["haltedauer"]] != 0:
            raise RegisterFehler(f"Tresor fuer {e['haltedauer']} ist verbraucht (1 Versuch je Haltedauer)")
        self.daten["tresor_versuche"][e["haltedauer"]] = 1
        e["tresor"] = {"datum": datum, "stand": "Versuch verbraucht, Lauf gestartet"}
        self._speichern()
        return Freigabe(variante.id, "C", e["fingerabdruck"])

    def tresor_eintragen(self, variante, ergebnis: dict) -> None:
        e = self._pruefe(variante)
        e["tresor"] = {**(e.get("tresor") or {}), **ergebnis, "stand": "ausgewertet"}
        self._speichern()

    def a_ansicht_eintragen(self, datum: str, wer: str, was: str) -> None:
        self.daten.setdefault("abschnitt_a_ansichten", []).append({"datum": datum, "wer": wer, "was": was})
        self._speichern()
