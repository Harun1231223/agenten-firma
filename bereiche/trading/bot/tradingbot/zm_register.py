"""Zeitmaschine: Zugriffsschutz fuer die Datenabschnitte und Varianten-Register (KRITERIEN Abschnitt 4).

Abschnitte (KRITERIEN):  A 2016-01 bis 2019-12 (frei)  |  B 2020-01 bis 2024-12 (Walk-Forward, nur registrierte Varianten,
hoechstens 20 je Haltedauer)  |  C Tresor 2025-01 bis 2026-11 (genau ein Versuch je Haltedauer).

Ein Lauf, der Tage ab 2020-01-01 beruehrt, braucht eine `Freigabe`. Freigaben erzeugt nur das Register:
- `freigabe_b`: Fingerabdruck im Register UND passt zum Code UND weniger als 20 ausgewertete Varianten dieser Haltedauer.
  Ist die Variante schon ausgewertet, gibt es eine Freigabe NUR mit einem vorherigen Register-Eintrag "Wiederholung + Grund"
  (`wiederholung_vormerken`), einmal je Eintrag (Z6). Der Abbruch kommt VOR dem Rechnen.
- Der B-Eintrag haelt die Lauf-Einstellungen fest: Pruefsumme der Halal-Datei, Symbolliste, Pruefsumme des Kalenders, Commit
  (`lauf_einstellungen`). Wiederholungen ueberschreiben das erste Ergebnis nie, sie stehen unter `wiederholungen`.
- `freigabe_tresor`: Variante auf B ausgewertet UND tresor_versuche == 0 UND ausdrueckliche Bestaetigung. Der Versuch
  wird VOR dem Lauf als verbraucht eingetragen (ein Absturz gibt ihn nicht zurueck).
Das ist ein Schutz gegen Versehen, kein Schutz gegen Absicht: Wer den Quelltext aendert, kann ihn umgehen. Deshalb prueft
der risiko-manager das Register und die Dateien im Repo.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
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


LAUF_FELDER = ("halal_sha256", "symbole", "symbole_sha256", "kalender_sha256", "commit")


def sha256_datei(pfad) -> str:
    h = hashlib.sha256()
    with open(pfad, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def lauf_einstellungen(halal_datei, symbole, kalender_datei, repo=None) -> dict:
    """Was einen B-Lauf bestimmt (Z6): Halal-Datei (SHA-256), Symbolliste (sortiert, mit SHA-256), Kalender (SHA-256),
    Code-Stand (Commit; `arbeitsstand_sauber` False = es gibt uncommittete Aenderungen im Repo, dann ist der Commit
    nicht der ganze Code-Stand)."""
    syms = sorted(symbole)
    repo = repo or Path(__file__).resolve().parents[4]
    commit, sauber = "unbekannt", False
    try:
        commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True,
                                timeout=30, check=True).stdout.strip()
        status = subprocess.run(["git", "-C", str(repo), "status", "--porcelain", "--", "bereiche/trading/bot"],
                                capture_output=True, text=True, timeout=60, check=True).stdout.strip()
        sauber = not status
    except Exception:
        pass
    return {"halal_sha256": sha256_datei(halal_datei), "symbole": syms,
            "symbole_sha256": hashlib.sha256("\n".join(syms).encode()).hexdigest(),
            "kalender_sha256": sha256_datei(kalender_datei), "commit": commit, "arbeitsstand_sauber": sauber}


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

    def wiederholung_vormerken(self, vid: str, grund: str, datum: str) -> None:
        """Z6: Eintrag "Wiederholung + Grund" VOR dem Lauf. Gilt fuer genau einen weiteren Lauf der schon ausgewerteten
        Variante. Das erste B-Ergebnis bleibt unveraendert."""
        e = self.eintrag(vid)
        if not e.get("ausgewertet_b"):
            raise RegisterFehler(f"{vid}: noch nicht auf B ausgewertet, eine Wiederholung gibt es nicht")
        if not (grund or "").strip():
            raise RegisterFehler("Wiederholung braucht einen Grund")
        e.setdefault("wiederholungen", []).append({"datum": datum, "grund": grund.strip(), "genutzt": None})
        self._speichern()

    def _offene_wiederholung(self, e: dict) -> dict | None:
        return next((w for w in e.get("wiederholungen", []) if not w.get("genutzt")), None)

    def freigabe_b(self, variante) -> Freigabe:
        e = self._pruefe(variante)
        if e.get("ausgewertet_b") and self._offene_wiederholung(e) is None:
            raise RegisterFehler(f"{variante.id}: B ist schon ausgewertet ({e['ausgewertet_b']}). Eine Wiederholung "
                                 "braucht vorher den Register-Eintrag 'Wiederholung + Grund' (wiederholung_vormerken)")
        limit = self.daten["hoechstzahl"][e["haltedauer"]]
        if not e.get("ausgewertet_b") and self.anzahl_ausgewertet(e["haltedauer"]) >= limit:
            raise RegisterFehler(f"Hoechstzahl {limit} ausgewerteter Varianten ({e['haltedauer']}) erreicht")
        return Freigabe(variante.id, "B", e["fingerabdruck"])

    def b_eintragen(self, variante, datum: str, ergebnis: dict, lauf: dict) -> None:
        """Traegt die Auswertung auf B ein (vor jeder weiteren Variante) samt Lauf-Einstellungen (`lauf_einstellungen`,
        Pflicht). Ein zweiter Eintrag ueberschreibt NICHT: eine Wiederholung braucht den vorherigen Eintrag
        'Wiederholung + Grund' und wird unter `wiederholungen` abgelegt."""
        e = self._pruefe(variante)
        fehlt = [k for k in LAUF_FELDER if not (lauf or {}).get(k)]
        if fehlt:
            raise RegisterFehler(f"{variante.id}: Lauf-Einstellungen unvollstaendig, es fehlt {fehlt}")
        if e.get("ausgewertet_b"):
            w = self._offene_wiederholung(e)
            if w is None:
                raise RegisterFehler(f"{variante.id}: B ist schon ausgewertet ({e['ausgewertet_b']}), kein Ueberschreiben "
                                     "ohne vorherigen Eintrag 'Wiederholung + Grund'")
            w.update({"genutzt": datum, "ergebnis_b": ergebnis, "lauf_b": lauf})
        else:
            e["ausgewertet_b"] = datum
            e["ergebnis_b"] = ergebnis
            e["lauf_b"] = lauf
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
