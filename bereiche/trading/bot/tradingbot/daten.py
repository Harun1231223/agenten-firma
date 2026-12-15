"""Datenpipeline: Schnittstelle + Beispieldaten (offline) + Alpaca Basic (IEX).

Alpaca-Quelle braucht Schluessel aus der Umgebung/.env und ein Konto, das Harun anlegt.
Ohne Schluessel wirft sie DatenFehler. Tests laufen nur gegen BeispielQuelle.
Luecken werden NICHT mit alten Kursen aufgefuellt (KRITERIEN Abschnitt 4).
"""
from __future__ import annotations

import json
import os
import random
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import Protocol

from .konstanten import ALPACA_DATEN_URL
from .zeit import ist_regulaere_handelszeit


class DatenFehler(Exception):
    pass


# Datenmerkmal "Feed" (KRITERIEN Abschnitt 4 "IEX / SIP"): IEX ist eine einzelne Boerse mit kleinem Marktanteil
# (Volumen nur ein Bruchteil, Minuten fehlen), SIP ist der Gesamtmarkt. Jeder Balken traegt sein Feed-Merkmal,
# jeder Bericht der Zeitmaschine muss es nennen.
FEED_IEX, FEED_SIP, FEED_SYNTHETISCH, FEED_UNBEKANNT = "iex", "sip", "synthetisch", "unbekannt"
GUELTIGE_FEEDS = (FEED_IEX, FEED_SIP)
MIN_IEX_ABDECKUNG = 0.90   # KRITERIEN Abschnitt 4: nur Aktien mit >= 90 % der Handelsminuten als IEX-Balken


@dataclass(frozen=True)
class Balken:
    symbol: str
    zeit: datetime          # Beginn des Balkens, UTC aware
    eroeffnung: float
    hoch: float
    tief: float
    schluss: float
    volumen: float
    dauer_min: int = 1      # 1 = Minutenbalken, 1440 = Tag
    feed: str = FEED_UNBEKANNT   # Datenmerkmal: "iex" | "sip" | "synthetisch" | "unbekannt"

    def __post_init__(self):
        object.__setattr__(self, "symbol", self.symbol.upper())     # M18


class DatenQuelle(Protocol):
    name: str
    feed: str

    def balken(self, symbol: str, von: datetime, bis: datetime, dauer_min: int = 1) -> list[Balken]:
        """Nur ABGESCHLOSSENE Balken im Zeitraum [von, bis)."""
        ...


def lade_env(pfad: str | os.PathLike) -> dict[str, str]:
    """Liest eine .env-Datei (KEY=VALUE). Fehlt sie, leeres Dict. Setzt nichts in os.environ."""
    werte: dict[str, str] = {}
    try:
        with open(pfad, encoding="utf-8") as f:
            for zeile in f:
                zeile = zeile.strip()
                if not zeile or zeile.startswith("#") or "=" not in zeile:
                    continue
                k, v = zeile.split("=", 1)
                werte[k.strip()] = v.strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return werte


class BeispielQuelle:
    """Deterministische synthetische Minuten-/Tagesbalken (fester Seed). Nur zum Testen, keine echten Kurse."""
    name = "beispiel"
    feed = FEED_SYNTHETISCH

    def __init__(self, seed: int = 42, startkurs: float = 100.0):
        self.seed = seed
        self.startkurs = startkurs

    def balken(self, symbol, von, bis, dauer_min=1):
        rng = random.Random(f"{self.seed}:{symbol}")
        kurs = self.startkurs + (sum(map(ord, symbol)) % 50)
        aus: list[Balken] = []
        t = von.replace(second=0, microsecond=0)
        schritt = timedelta(minutes=dauer_min)
        while t < bis:
            if dauer_min < 1440 and not ist_regulaere_handelszeit(t):
                t += schritt
                continue
            if dauer_min >= 1440 and t.weekday() >= 5:
                t += schritt
                continue
            o = kurs
            c = max(1.0, o * (1 + rng.gauss(0, 0.0005 if dauer_min < 1440 else 0.01)))
            h = max(o, c) * (1 + abs(rng.gauss(0, 0.0003)))
            l = min(o, c) * (1 - abs(rng.gauss(0, 0.0003)))
            aus.append(Balken(symbol, t, round(o, 4), round(h, 4), round(l, 4), round(c, 4),
                              float(rng.randint(1000, 50000)), dauer_min, FEED_SYNTHETISCH))
            kurs = c
            t += schritt
        return aus


class AlpacaQuelle:
    """Alpaca Basic (kostenlos). Nur Lesen von Marktdaten. Kein Orderpfad.
    feed="iex" (Standard, sicher im Basic-Tarif) oder "sip". Ob die HISTORIE im Basic-Tarif mit feed=sip
    abrufbar ist (nur Daten aelter als 15 Minuten), klaert `feed_pruefen` mit EINER Abfrage, sobald Schluessel da sind.
    Bis dahin gilt: iex."""

    def __init__(self, key_id: str | None = None, secret: str | None = None, env_pfad: str | None = None,
                 feed: str = FEED_IEX):
        if feed not in GUELTIGE_FEEDS:
            raise ValueError("feed muss 'iex' oder 'sip' sein")
        self.feed = feed
        self.name = f"alpaca-{feed}"
        env = lade_env(env_pfad) if env_pfad else {}
        self._key = key_id or env.get("ALPACA_KEY_ID") or os.environ.get("ALPACA_KEY_ID")
        self._secret = secret or env.get("ALPACA_SECRET_KEY") or os.environ.get("ALPACA_SECRET_KEY")

    # Ratenbegrenzung (Basic: 200 Anfragen/Minute). Wir bleiben mit 150 deutlich darunter.
    MIN_ABSTAND_S = 60.0 / 150.0
    _letzter_abruf = 0.0
    _sperre = threading.Lock()      # gemeinsame Ratenbegrenzung fuer alle Threads

    def _get(self, pfad: str, query: dict, versuche: int = 6) -> dict:
        """Ein lesender GET gegen die Marktdaten-API (data.alpaca.markets). Schluessel gehen nur in den Header,
        nie in Fehlertexte. 429/5xx: Wartezeit und Wiederholung. Kein Trading-Endpunkt, keine Orders."""
        if not self._key or not self._secret:
            raise DatenFehler("Alpaca-Schluessel fehlen (bot/.env). Konto legt Harun an.")
        url = f"{ALPACA_DATEN_URL}{pfad}?{urllib.parse.urlencode(query)}"
        letzter = "unbekannt"
        for v in range(versuche):
            with AlpacaQuelle._sperre:
                warte = self.MIN_ABSTAND_S - (time.monotonic() - AlpacaQuelle._letzter_abruf)
                if warte > 0:
                    time.sleep(warte)
                AlpacaQuelle._letzter_abruf = time.monotonic()
            req = urllib.request.Request(url, headers={"APCA-API-KEY-ID": self._key,
                                                       "APCA-API-SECRET-KEY": self._secret})
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    return json.load(r)
            except urllib.error.HTTPError as e:
                letzter = f"HTTP {e.code}"
                if e.code in (429, 500, 502, 503, 504):
                    time.sleep(min(60.0, 2.0 * (v + 1) ** 2))
                    continue
                raise DatenFehler(f"Alpaca-Antwort {e.code}") from None
            except Exception as e:  # Verbindungsabbruch -> Waechter
                letzter = type(e).__name__
                time.sleep(min(60.0, 2.0 * (v + 1) ** 2))
        raise DatenFehler(f"Alpaca nicht erreichbar: {letzter}")

    def balken_seite(self, symbol: str, von: datetime, bis: datetime, dauer_min: int = 1, adjustment: str = "raw",
                     token: str | None = None) -> tuple[list[Balken], str | None]:
        """EINE Seite (hoechstens 10000 Balken) und das Token fuer die naechste. Fuer wiederaufnehmbare Downloads."""
        tf = "1Min" if dauer_min == 1 else ("1Day" if dauer_min == 1440 else f"{dauer_min}Min")
        q = {"timeframe": tf, "start": von.astimezone(timezone.utc).isoformat(),
             "end": bis.astimezone(timezone.utc).isoformat(), "feed": self.feed,
             "adjustment": adjustment, "limit": "10000"}
        if token:
            q["page_token"] = token
        antwort = self._get(f"/v2/stocks/{urllib.parse.quote(symbol)}/bars", q)
        aus = [Balken(symbol, datetime.fromisoformat(b["t"].replace("Z", "+00:00")),
                      b["o"], b["h"], b["l"], b["c"], b["v"], dauer_min, self.feed)
               for b in antwort.get("bars") or []]
        return aus, antwort.get("next_page_token")

    def balken(self, symbol, von, bis, dauer_min=1, adjustment: str = "raw"):
        aus: list[Balken] = []
        token = None
        while True:
            seite, token = self.balken_seite(symbol, von, bis, dauer_min, adjustment, token)
            aus.extend(seite)
            if not token:
                return aus

    def korporative_aktionen(self, symbole: list[str], von: date, bis: date) -> list[dict]:
        """Splits aus `/v1/corporate-actions` (Marktdaten-Host, nur lesend)."""
        aus: list[dict] = []
        token = None
        while True:
            q = {"symbols": ",".join(symbole), "types": "forward_split,reverse_split,unit_split",
                 "start": von.isoformat(), "end": bis.isoformat(), "limit": "1000"}
            if token:
                q["page_token"] = token
            antwort = self._get("/v1/corporate-actions", q)
            for art, zeilen in (antwort.get("corporate_actions") or {}).items():
                for z in zeilen:
                    aus.append({"art": art, **z})
            token = antwort.get("next_page_token")
            if not token:
                return aus

    def feed_pruefen(self, symbol: str, von: datetime, bis: datetime) -> dict:
        """EINE Abfrage-Serie: gleicher Zeitraum mit feed=iex und feed=sip (Zeitraum muss > 15 Minuten zurueckliegen).
        Gibt Anzahl Balken und Gesamtvolumen je Feed zurueck. Liefert 'sip' mehr Volumen, enthaelt die Historie den
        Gesamtmarkt. Wirft DatenFehler (z. B. 403), wenn der Tarif 'sip' nicht erlaubt. Wird nur von Hand
        aufgerufen, nie von Tests (kein Live-Abruf ohne Schluessel)."""
        erg = {}
        urspruenglich = self.feed
        try:
            for f in GUELTIGE_FEEDS:
                self.feed = f
                try:
                    bs = self.balken(symbol, von, bis, 1)
                    erg[f] = {"balken": len(bs), "volumen": sum(b.volumen for b in bs)}
                except DatenFehler as e:
                    erg[f] = {"fehler": str(e)}
        finally:
            self.feed = urspruenglich
        return erg


def iex_abdeckung(balken: list[Balken], von: datetime, bis: datetime) -> float:
    """Anteil der regulaeren Handelsminuten in [von, bis), zu denen ein Minutenbalken existiert (KRITERIEN: >= 90 %)."""
    erwartet, t = 0, von.replace(second=0, microsecond=0)
    while t < bis:
        if ist_regulaere_handelszeit(t):
            erwartet += 1
        t += timedelta(minutes=1)
    if erwartet == 0:
        return 0.0
    da = {b.zeit for b in balken if b.dauer_min == 1 and ist_regulaere_handelszeit(b.zeit)}
    return min(1.0, len(da) / erwartet)
