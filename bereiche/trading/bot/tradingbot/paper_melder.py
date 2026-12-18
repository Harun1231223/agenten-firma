"""Handy-Meldungen (ntfy) des Paper-Probelaufs S04/S05. Verhalten wie live, aber jede Nachricht traegt "Paper S04"/"Paper S05".

Regeln (Entscheidung Harun 2026-12-14, "Meldungen ohne Kontodaten"): KEINE Dollarbetraege, kein Kontostand, keine Summen aus
Stueckzahl x Preis. Erlaubt: Aktie, Kauf/Verkauf, Menge, Kurs je Aktie (nur Zahl), Grund, Ergebnis in Prozent, Anzahl offener
Positionen, Abstand zum Not-Stopp in Prozentpunkten, Warnungen. Jede Nachricht geht durch `melder.nachricht_sauber` (nicht gelockert);
was dort durchfaellt, wird NICHT gesendet, nur lokal geloggt.

Das Topic kommt nur aus bot/.env (NTFY_TOPIC) und wird nie ausgegeben, geloggt oder gespeichert. Ein Sendefehler stoert den Lauf nie:
Eintrag ins melder.log (nur Fehlerklasse, nie URL), Nachricht bleibt in der Warteschlange und wird beim naechsten Start nachgesendet.
Doppelte Meldungen verhindert ein Schluessel je Nachricht (Datei `meldungen.json` im Paper-Ordner).
Unter pytest wird nie echt gesendet (Standard-Sender verweigert), Tests nutzen einen Fake-Sender.
"""
from __future__ import annotations

import json
import os
import re
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Callable

from .daten import lade_env
from .konstanten import MAX_DRAWDOWN_NOTSTOPP, NTFY_TOPIC_MIN_LAENGE
from .melder import nachricht_sauber

BASIS_URL = "https://ntfy.sh"
MAX_SCHLUESSEL = 5000
MAX_TEXT = 3500
_TOPIC_OK = re.compile(r"^[A-Za-z0-9_-]+$")

# Sender: (topic, titel, text, prioritaet, tags) -> None, wirft bei Fehlern
Sender = Callable[[str, str, str, str, str], None]


def _ascii(s: str) -> str:
    return s.encode("ascii", "replace").decode("ascii")


def ntfy_senden(topic: str, titel: str, text: str, prio: str, tags: str) -> None:
    if "PYTEST_CURRENT_TEST" in os.environ:
        raise RuntimeError("echtes Senden unter pytest gesperrt")
    if not _TOPIC_OK.match(topic):
        raise ValueError("Topic ungueltig")
    req = urllib.request.Request(f"{BASIS_URL}/{topic}", data=text.encode("utf-8"), method="POST")
    req.add_header("Title", _ascii(titel))
    req.add_header("Priority", prio)
    if tags:
        req.add_header("Tags", _ascii(tags))
    urllib.request.urlopen(req, timeout=10).close()


class PaperMeldungen:
    def __init__(self, basis: Path, env_pfad: Path, sender: Sender | None = None, topic: str | None = None):
        self.basis, self.env_pfad = Path(basis), Path(env_pfad)
        self._sender = sender or ntfy_senden
        self._topic_fest = topic
        self.datei = self.basis / "meldungen.json"

    # ---- Topic (nie ausgeben)
    def _topic(self) -> str | None:
        t = self._topic_fest if self._topic_fest is not None else lade_env(self.env_pfad).get("NTFY_TOPIC")
        return t if t and len(t) >= NTFY_TOPIC_MIN_LAENGE else None

    def aktiv(self) -> bool:
        return self._topic() is not None

    # ---- Log und Zustand
    def _log(self, text: str, konto: str | None = None) -> None:
        zeile = f"{datetime.now():%Y-%m-%d %H:%M:%S} {text}\n"
        pfade = [self.basis / "melder.log"]
        if konto:
            pfade.append(self.basis / "konten" / konto / "melder.log")
        for p in pfade:
            try:
                p.parent.mkdir(parents=True, exist_ok=True)
                with open(p, "a", encoding="utf-8") as f:
                    f.write(zeile)
            except OSError:
                pass

    def _laden(self) -> dict:
        try:
            d = json.loads(self.datei.read_text(encoding="utf-8"))
            return {"gesendet": list(d.get("gesendet", [])), "offen": list(d.get("offen", []))}
        except (OSError, ValueError):
            return {"gesendet": [], "offen": []}

    def _speichern(self, st: dict) -> None:
        st["gesendet"] = st["gesendet"][-MAX_SCHLUESSEL:]
        try:
            self.basis.mkdir(parents=True, exist_ok=True)
            tmp = Path(str(self.datei) + ".tmp")
            tmp.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, self.datei)
        except OSError:
            pass

    # ---- Senden
    def senden(self, key: str, titel: str, text: str, prio: str = "default", tags: str = "", konto: str | None = None) -> bool:
        """Nie eine Ausnahme nach aussen. True nur, wenn tatsaechlich gesendet wurde."""
        try:
            return self._senden(key, titel, text[:MAX_TEXT], prio, tags, konto)
        except Exception as e:
            self._log(f"Melder-Fehler intern: {type(e).__name__}", konto)
            return False

    def _senden(self, key, titel, text, prio, tags, konto) -> bool:
        st = self._laden()
        if key in st["gesendet"]:
            return False                                        # Doppelstart: nichts doppelt
        if not (nachricht_sauber(text) and nachricht_sauber(titel)):
            self._log(f"[NICHT GESENDET: unsaubere Nachricht] {key}", konto)
            st["gesendet"].append(key)
            self._speichern(st)
            return False
        self._log(f"{titel}: {text}", konto)
        topic = self._topic()
        if not topic:
            self._log("Kein Topic gesetzt: nicht gesendet", konto)
            return False
        eintrag = {"key": key, "titel": titel, "text": text, "prio": prio, "tags": tags, "konto": konto}
        try:
            self._sender(topic, titel, text, prio, tags)
        except Exception as e:
            self._log(f"Senden fehlgeschlagen ({type(e).__name__}), bleibt in der Warteschlange", konto)
            if not any(o["key"] == key for o in st["offen"]):
                st["offen"].append(eintrag)
            self._speichern(st)
            return False
        st["offen"] = [o for o in st["offen"] if o["key"] != key]
        st["gesendet"].append(key)
        self._speichern(st)
        return True

    def nachsenden(self) -> int:
        """Sendet in frueheren Laeufen gescheiterte Meldungen erneut (ein Fehler bricht ab, ohne den Lauf zu stoeren)."""
        n = 0
        try:
            for o in list(self._laden()["offen"]):
                if not self.senden(o["key"], o["titel"], o["text"], o["prio"], o["tags"], o.get("konto")):
                    break
                n += 1
        except Exception as e:
            self._log(f"Nachsenden fehlgeschlagen: {type(e).__name__}")
        return n

    def testmeldung(self, jetzt: datetime | None = None) -> bool:
        jetzt = jetzt or datetime.now()
        return self.senden(f"test|{jetzt.isoformat()}", "Paper-Probelauf", "Paper-Probelauf: Meldungen aktiv",
                           "default", "white_check_mark")


# ---------------------------------------------------------------------------------------------- Texte (reine Funktionen)
def titel_konto(vid: str, art: str) -> str:
    return f"Paper {vid} - {art}"


def _pct(x: float) -> str:
    return f"{x:+.2f} %"


def text_trade(r: dict) -> str:
    """r: richtung, symbol, menge, preis, grund, pct (nur Verkauf), nachgeholt."""
    kopf = "KAUF" if r["richtung"] == "kauf" else "VERKAUF"
    s = f"{kopf} {r['symbol']} x{r['menge']} Kurs {r['preis']:.2f} (Spielgeld)"
    if r["richtung"] == "verkauf" and r.get("pct") is not None:
        s += f" | Ergebnis {_pct(r['pct'])}"
    return s + f" | Grund: {r['grund']}"


def text_tag(d, tag_pct: float, start_pct: float, offen: list[str], drawdown: float, kaeufe: int, verkaeufe: int,
             nachgeholt: bool = False) -> str:
    abstand = (MAX_DRAWDOWN_NOTSTOPP - drawdown) * 100
    pos = f"{len(offen)} offen" + (f" ({', '.join(sorted(offen))})" if offen else "")
    s = (f"Handelstag {d}{' (nachgeholt)' if nachgeholt else ''}: Tag {_pct(tag_pct)}, seit Start {_pct(start_pct)}. "
         f"Positionen: {pos}. Heute {kaeufe} Kauf, {verkaeufe} Verkauf. "
         f"Abstand zum Not-Stopp: {abstand:.1f} Prozentpunkte (Drawdown {drawdown * 100:.1f} % von {MAX_DRAWDOWN_NOTSTOPP * 100:.0f} %).")
    return s


def klassifiziere_sperre(text: str) -> str:
    if "Not-Stopp" in text:
        return "notstopp"
    if "STOP-Datei" in text:
        return "stop"
    if "Halal" in text:
        return "halal"
    return "daten"


SPERR_TEXT = {"notstopp": "NOT-STOPP aktiv: keine neuen Kaeufe, Neustart nur durch Harun",
              "stop": "STOP-Datei aktiv: keine neuen Kaeufe",
              "halal": "Halal-Fehler: Kaeufe gesperrt",
              "daten": "Datenfehler: Kaeufe gesperrt"}
