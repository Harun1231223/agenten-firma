"""Melder ueber ntfy. Topic nur aus .env (NTFY_TOPIC, mind. 32 Zeichen). Ohne Topic: nur lokales Log.
Nachrichten enthalten nur Symbol, Richtung, Menge, Grund, Risiko in %. Nie Kontodaten, Dollar-Betraege,
Schluessel. Verdaechtiges wird NICHT gesendet (nur lokal geloggt)."""
from __future__ import annotations

import re
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Callable

from .konstanten import MELDER_AUSFALL_MINUTEN, NTFY_TOPIC_MIN_LAENGE

_VERBOTEN = [
    re.compile(r"\$\s*\d"), re.compile(r"\d\s*\$"), re.compile(r"\b(USD|EUR|Dollar|Euro)\b", re.I),
    re.compile(r"\b\d{8,}\b"),                                   # Konto-/Telefonnummern
    re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,}\b"),               # IBAN
    re.compile(r"\b[A-Za-z0-9]{20,}\b"),                         # Schluessel-artige Folgen
    re.compile(r"(secret|apikey|api_key|passwor|token)", re.I),
]


def nachricht_sauber(text: str) -> bool:
    return not any(p.search(text) for p in _VERBOTEN)


def formatiere_trade(symbol: str, richtung: str, menge: int, grund: str, risiko_pct: float) -> str:
    return f"{richtung.upper()} {symbol} x{menge} | Grund: {grund} | Risiko {risiko_pct:.2f}%"


class Melder:
    def __init__(self, topic: str | None = None, sender: Callable[[str, str], None] | None = None,
                 log: list[str] | None = None, basis_url: str = "https://ntfy.sh"):
        self.topic = topic if topic and len(topic) >= NTFY_TOPIC_MIN_LAENGE else None
        self.topic_zu_kurz = bool(topic) and self.topic is None
        self._sender = sender or self._ntfy
        self._basis = basis_url
        self.log = log if log is not None else []
        self.letzter_erfolg: datetime | None = None
        self.erster_fehler: datetime | None = None

    def _ntfy(self, topic: str, text: str) -> None:
        req = urllib.request.Request(f"{self._basis}/{topic}", data=text.encode("utf-8"), method="POST")
        urllib.request.urlopen(req, timeout=10).close()

    def melde(self, text: str, jetzt: datetime | None = None) -> bool:
        jetzt = jetzt or datetime.now(timezone.utc)
        self.log.append(f"{jetzt.isoformat()} {text if nachricht_sauber(text) else '[NICHT GESENDET: unsaubere Nachricht]'}")
        if not nachricht_sauber(text) or not self.topic:
            return False
        try:
            self._sender(self.topic, text)
        except Exception:
            self.erster_fehler = self.erster_fehler or jetzt
            return False
        self.letzter_erfolg = jetzt
        self.erster_fehler = None
        return True

    def ausgefallen(self, jetzt: datetime) -> bool:
        """True, wenn Melder konfiguriert ist und seit > 10 Min. kein Versand gelang (S13: keine neuen Kaeufe)."""
        if not self.topic or not self.erster_fehler:
            return False
        return jetzt - self.erster_fehler > timedelta(minutes=MELDER_AUSFALL_MINUTEN)
