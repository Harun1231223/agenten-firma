"""Paper-Probelauf: Datenablage und Abruf (nur Marktdaten, nur lesend, Alpaca Basic mit feed=sip).

- Eigene Ablage `D:\\Firma\\trading-daten\\paper\\kurse\\` (gleiches Format wie die Zeitmaschine). Die Ordner `kurse\\` und
  `sp500\\kurse\\` werden nur GELESEN (Einrichtung kopiert Tagesbalken und Splits), nie geschrieben.
- Kein Orderpfad: dieses Modul benutzt nur `AlpacaQuelle._get` auf dem Marktdaten-Host. Schluessel stehen nur in bot/.env.
- Ein Handelstag gilt erst als abgeschlossen, wenn die Boerse seit mindestens `PUFFER_MIN` Minuten zu ist UND die Daten
  vollstaendig sind (`pruefe_tag`). Mit einem unfertigen Tagesbalken wird nie entschieden.
"""
from __future__ import annotations

import sqlite3
import urllib.parse
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .daten import AlpacaQuelle, Balken, DatenFehler
from .zeit import ist_handelstag, schluss_et, von_et, vorheriger_handelstag, zu_et
from .zm_speicher import Speicher

PUFFER_MIN = 30                 # Minuten nach Boersenschluss, bevor der Tag als abgeschlossen gilt
MIN_ABDECKUNG_REFERENZ = 0.97   # Anteil der Handelsminuten der Referenz (SPY), die da sein muessen
MIN_ANTEIL_TAGESBALKEN = 0.90   # Anteil des Universums, der am Tag einen Tagesbalken haben muss
MAX_SPRUNG_OHNE_SPLIT = 0.40    # Tagessprung ueber 40 % ohne bekannten Split: Wert wird fuer den Tag gesperrt
SIP_SPERRE_MIN = 16             # Alpaca Basic: SIP-Daten der letzten 15 Minuten sind gesperrt (sonst HTTP 403)
REFERENZ, BENCHMARK = "SPY", "SPUS"
ALT_KURSE = Path(r"D:\Firma\trading-daten\kurse\kurse.sqlite")
SP500_KURSE = Path(r"D:\Firma\trading-daten\sp500\kurse\kurse.sqlite")


class TagNichtFertig(Exception):
    pass


def tag_abgeschlossen(tag: date, jetzt: datetime | None = None) -> bool:
    """Boersenschluss des Tages liegt mindestens PUFFER_MIN Minuten zurueck (Halbtage: 13:00 ET)."""
    jetzt = jetzt or datetime.now(timezone.utc)
    h, m = schluss_et(tag)
    ende = von_et(datetime(tag.year, tag.month, tag.day)) + timedelta(hours=h, minutes=m + PUFFER_MIN)
    return ist_handelstag(tag) and jetzt >= ende


def letzter_abgeschlossener_tag(jetzt: datetime | None = None) -> date:
    jetzt = jetzt or datetime.now(timezone.utc)
    d = zu_et(jetzt).date()
    while not (ist_handelstag(d) and tag_abgeschlossen(d, jetzt)):
        d = d - timedelta(days=1)
    return d


def _kopiere_tabelle(quelle: Path, ziel: sqlite3.Connection, sql: str, tabelle: str, parameter=()) -> int:
    c = sqlite3.connect(f"file:{quelle.as_posix()}?mode=ro", uri=True, timeout=120)
    try:
        zeilen = c.execute(sql, parameter).fetchall()
    finally:
        c.close()
    if zeilen:
        ziel.executemany(f"INSERT OR IGNORE INTO {tabelle} VALUES ({','.join('?' * len(zeilen[0]))})", zeilen)
        ziel.commit()
    return len(zeilen)


def einrichten(basis: Path, symbole: list[str]) -> dict:
    """Legt die Paper-Ablage an (nur wenn sie noch leer ist): Tagesbalken und Splits der S&P-Aktien aus `sp500\\kurse`,
    SPY und SPUS aus dem alten Bestand. Nur lesend auf beiden Quellen."""
    sp = Speicher(basis)
    try:
        if sp.meta("eingerichtet"):
            return {"schon_da": True}
        n = {}
        n["sp500_tage"] = _kopiere_tabelle(SP500_KURSE, sp.db, "SELECT * FROM tag", "tag")
        n["sp500_splits"] = _kopiere_tabelle(SP500_KURSE, sp.db, "SELECT * FROM splits", "splits")
        n["alt_tage"] = _kopiere_tabelle(ALT_KURSE, sp.db, "SELECT * FROM tag WHERE symbol IN (?,?)", "tag",
                                         (REFERENZ, BENCHMARK))
        n["alt_tage_gesamt"] = _kopiere_tabelle(ALT_KURSE, sp.db, "SELECT * FROM tag_gesamt WHERE symbol IN (?,?)",
                                                "tag_gesamt", (REFERENZ, BENCHMARK))
        n["alt_splits"] = _kopiere_tabelle(ALT_KURSE, sp.db, "SELECT * FROM splits WHERE symbol IN (?,?)", "splits",
                                           (REFERENZ, BENCHMARK))
        sp.meta_setzen("eingerichtet", datetime.now(timezone.utc).isoformat(timespec="seconds"))
        return n
    finally:
        sp.schliessen()


def letzter_tag_im_speicher(sp: Speicher, symbol: str = REFERENZ) -> date | None:
    r = sp.db.execute("SELECT MAX(tag) FROM tag WHERE symbol=?", (symbol,)).fetchone()
    return date.fromisoformat(r[0]) if r and r[0] else None


class Abruf:
    """Lesender Abruf bei Alpaca. Hoechstens die Rate der AlpacaQuelle (150/min)."""

    def __init__(self, env_pfad: str | Path, jetzt=lambda: datetime.now(timezone.utc)):
        self.q = AlpacaQuelle(env_pfad=str(env_pfad), feed="sip")
        self.jetzt = jetzt

    def _ende(self, bis: date) -> datetime:
        """Ende der Abfrage: Mitternacht UTC nach `bis`, aber nie juenger als SIP_SPERRE_MIN Minuten
        (Basic-Tarif lehnt sonst die GANZE Abfrage mit 403 'recent SIP data' ab, Fehler vom 18.12.2026)."""
        return min(datetime(bis.year, bis.month, bis.day, tzinfo=timezone.utc) + timedelta(days=1),
                   self.jetzt() - timedelta(minutes=SIP_SPERRE_MIN))

    def tagesbalken(self, symbole: list[str], von: date, bis: date, adjustment: str = "raw") -> dict[str, list[Balken]]:
        """Tagesbalken mehrerer Symbole in einer Abfrage-Serie (bis einschliesslich `bis`)."""
        aus: dict[str, list[Balken]] = {s: [] for s in symbole}
        for i in range(0, len(symbole), 100):
            gruppe = symbole[i:i + 100]
            token = None
            while True:
                q = {"symbols": ",".join(gruppe), "timeframe": "1Day", "adjustment": adjustment, "feed": "sip",
                     "start": datetime(von.year, von.month, von.day, tzinfo=timezone.utc).isoformat(),
                     "end": self._ende(bis).isoformat(),
                     "limit": "10000"}
                if token:
                    q["page_token"] = token
                antwort = self.q._get("/v2/stocks/bars", q)
                for s, zeilen in (antwort.get("bars") or {}).items():
                    for b in zeilen:
                        aus.setdefault(s.upper(), []).append(
                            Balken(s.upper(), datetime.fromisoformat(b["t"].replace("Z", "+00:00")),
                                   b["o"], b["h"], b["l"], b["c"], b["v"], 1440, "sip"))
                token = antwort.get("next_page_token")
                if not token:
                    break
        return aus

    def minuten(self, symbol: str, tag: date) -> list[Balken]:
        h, m = schluss_et(tag)
        start = von_et(datetime(tag.year, tag.month, tag.day)) + timedelta(hours=9, minutes=30)
        ende = von_et(datetime(tag.year, tag.month, tag.day)) + timedelta(hours=h, minutes=m)
        aus: list[Balken] = []
        token = None
        while True:
            seite, token = self.q.balken_seite(symbol, start, ende, 1, "raw", token)
            aus.extend(seite)
            if not token:
                return aus

    def splits(self, symbole: list[str], von: date, bis: date) -> list[dict]:
        aus: list[dict] = []
        for i in range(0, len(symbole), 40):
            aus.extend(self.q.korporative_aktionen(symbole[i:i + 40], von, bis))
        return aus


def aktualisiere(sp: Speicher, abruf: Abruf, symbole: list[str], bis: date, log=print) -> dict:
    """Holt fehlende Tagesbalken (alle Symbole + SPY + SPUS roh, SPUS zusaetzlich mit Dividenden) bis `bis` und die Splits
    der letzten 30 Tage. Idempotent (INSERT OR REPLACE auf Tagesbasis). Rueckgabe: Zaehler fuer den Bericht."""
    alle = sorted(set(symbole) | {REFERENZ, BENCHMARK})
    von = (letzter_tag_im_speicher(sp) or date(2016, 1, 4)) - timedelta(days=5)   # kleiner Rueckblick, ueberschreibt gleiche Tage
    neu = abruf.tagesbalken(alle, von, bis, "raw")
    n = 0
    for s, bs in neu.items():
        bs = [b for b in bs if zu_et(b.zeit).date() <= bis]
        if bs:
            n += sp.tage_schreiben(s, bs, "tag")
    gesamt = abruf.tagesbalken([BENCHMARK], von, bis, "all").get(BENCHMARK, [])
    gesamt = [b for b in gesamt if zu_et(b.zeit).date() <= bis]
    if gesamt:
        sp.tage_schreiben(BENCHMARK, gesamt, "tag_gesamt")
    zeilen = abruf.splits(alle, bis - timedelta(days=30), bis + timedelta(days=30))
    ns = sp.splits_schreiben(zeilen, "alpaca /v1/corporate-actions") if zeilen else 0
    sp.meta_setzen("tage_abruf", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    log(f"Tagesbalken: {n} Zeilen, Splits: {ns}")
    return {"tagesbalken": n, "splits": ns}


def minuten_holen(sp: Speicher, abruf: Abruf, symbol: str, tag: date) -> int:
    if sp.minutentag(symbol, tag):
        return len(sp.minutentag(symbol, tag))
    bars = abruf.minuten(symbol, tag)
    if bars:
        sp.minuten_schreiben(symbol, bars)
    return len(bars)


def pruefe_tag(sp: Speicher, symbole: list[str], tag: date) -> tuple[list[str], list[str], set[str]]:
    """Waechter fuer Tagesdaten. Rueckgabe (Fehler, Hinweise, gesperrte Symbole).
    Fehler = der Tag darf nicht verarbeitet werden (keine Entscheidung auf unfertigen Daten). Hinweise = nur melden.
    Gesperrt = einzelne Symbole mit Ausreisser (Sprung > 40 % ohne bekannten Split) oder ohne Tagesbalken."""
    fehler, hinweise, gesperrt = [], [], set()
    h, m = schluss_et(tag)
    erwartet = h * 60 + m - (9 * 60 + 30)
    z = sp.minutentag(REFERENZ, tag) or []
    if len(z) < MIN_ABDECKUNG_REFERENZ * erwartet:
        fehler.append(f"{REFERENZ}-Minutenbalken unvollstaendig: {len(z)} von {erwartet}")
    elif z[-1][0] < h * 60 + m - 5:
        fehler.append(f"{REFERENZ}-Minutenbalken enden zu frueh (letzter um {z[-1][0] // 60}:{z[-1][0] % 60:02d} ET)")
    if sp.db.execute("SELECT 1 FROM tag WHERE symbol=? AND tag=?", (REFERENZ, tag.isoformat())).fetchone() is None:
        fehler.append(f"{REFERENZ}-Tagesbalken fehlt")
    mit = {s for (s,) in sp.db.execute("SELECT symbol FROM tag WHERE tag=?", (tag.isoformat(),))}
    if symbole and len(mit & set(symbole)) < MIN_ANTEIL_TAGESBALKEN * len(symbole):
        fehler.append(f"Tagesbalken fehlen: {len(mit & set(symbole))} von {len(symbole)} Symbolen")
    gesperrt |= {s for s in symbole if s not in mit}
    splits = sp.splits()
    vor = vorheriger_handelstag(tag)
    prev = dict(sp.db.execute("SELECT symbol,c FROM tag WHERE tag=?", (vor.isoformat(),)).fetchall())
    for s, c, o, hoch, tief in sp.db.execute("SELECT symbol,c,o,h,l FROM tag WHERE tag=?", (tag.isoformat(),)).fetchall():
        if s not in symbole:
            continue
        if min(c, o, hoch, tief) <= 0 or hoch < tief:
            gesperrt.add(s)
            hinweise.append(f"{s}: unplausibler Tagesbalken")
            continue
        p = prev.get(s)
        if p and abs(c / p - 1) > MAX_SPRUNG_OHNE_SPLIT and not any(vor < ex <= tag for ex, _ in splits.get(s, [])):
            gesperrt.add(s)
            hinweise.append(f"{s}: Sprung {c / p - 1:+.0%} ohne bekannten Split, fuer den Tag gesperrt")
    return fehler, hinweise, gesperrt
