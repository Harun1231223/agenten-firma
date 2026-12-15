"""Zeitmaschine: wiederaufnehmbarer Download der Kurshistorie von Alpaca (Basic, feed=sip, nur lesend).

- Nur Marktdaten-Host (data.alpaca.markets), nur GET. Kein Trading-Endpunkt, keine Orders (`AlpacaQuelle` hat keinen).
- Rate-Limit: gemeinsamer Takt aller Threads, 150 Anfragen pro Minute (Basic erlaubt 200). 429/5xx: Wartezeit, Wiederholung.
- Fortschritt je Symbol und Art in `kurse.sqlite` (Tabelle fortschritt); ein Abbruch kostet hoechstens eine Seite.
- Nutzungsbedingungen: kostenloser Basic-Tarif, Daten nur fuer die eigene Auswertung, keine Weitergabe. Die Dateien
  liegen ausserhalb des Repos (D:\\Firma\\trading-daten\\kurse).
- Schluessel kommen nur aus bot/.env ueber `AlpacaQuelle` und werden nie ausgegeben oder geloggt.
- Abbruch von Hand: leere Datei `STOP-DOWNLOAD` im Kurse-Ordner anlegen.
"""
from __future__ import annotations

import threading
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .daten import AlpacaQuelle, DatenFehler
from .zm_kandidaten import BENCHMARK, REFERENZ, alle
from .zm_speicher import BASIS_STANDARD, Speicher

HISTORIE_VON = date(2016, 1, 1)
HISTORIE_BIS = date(2026, 11, 30)             # KRITERIEN Abschnitt 4: 2016-01 bis 2026-11
SIP_VERZUG = timedelta(minutes=20)            # SIP-Historie nur fuer Daten aelter als 15 Minuten
MIT_GESAMTRENDITE = (BENCHMARK, REFERENZ)     # adjustment=all (Dividenden + Splits) fuer den Vergleich


def _utc(d: date, ende: bool = False) -> datetime:
    return datetime(d.year, d.month, d.day, tzinfo=timezone.utc) + (timedelta(days=1) if ende else timedelta())


class Herunterlader:
    def __init__(self, basis=BASIS_STANDARD, env_pfad: str | Path | None = None,
                 von: date = HISTORIE_VON, bis: date = HISTORIE_BIS, log=print):
        self.basis = Path(basis)
        self.env_pfad = str(env_pfad) if env_pfad else None
        self.von, self.bis = von, bis
        self._log = log
        self._lock = threading.Lock()

    def log(self, text: str) -> None:
        with self._lock:
            self._log(f"{datetime.now().strftime('%H:%M:%S')} {text}")

    def _quelle(self) -> AlpacaQuelle:
        return AlpacaQuelle(env_pfad=self.env_pfad, feed="sip")

    def _stopp(self) -> bool:
        return (self.basis / "STOP-DOWNLOAD").exists()

    def _ende(self) -> datetime:
        return min(_utc(self.bis, True), datetime.now(timezone.utc) - SIP_VERZUG)

    # ---- Tagesbalken ----
    def tage(self, sp: Speicher, q: AlpacaQuelle, symbol: str, tabelle: str = "tag", adjustment: str = "raw") -> None:
        art = "tage" if tabelle == "tag" else "tage_gesamt"
        if sp.fertig(symbol, art):
            return
        gesamt, token, seiten = [], None, 0
        while True:
            seite, token = q.balken_seite(symbol, _utc(self.von), self._ende(), 1440, adjustment, token)
            gesamt.extend(seite)
            seiten += 1
            if not token:
                break
        sp.tage_schreiben(symbol, gesamt, tabelle)
        sp.fortschritt_setzen(symbol, art, None, True, len(gesamt), seiten)

    # ---- Splits ----
    def splits(self, sp: Speicher, q: AlpacaQuelle, symbole: list[str]) -> int:
        n = 0
        for i in range(0, len(symbole), 40):
            gruppe = symbole[i:i + 40]
            zeilen = q.korporative_aktionen(gruppe, self.von, self.bis)
            n += sp.splits_schreiben(zeilen, "alpaca /v1/corporate-actions")
        sp.meta_setzen("splits_abruf", datetime.now(timezone.utc).isoformat(timespec="seconds"))
        return n

    # ---- Minutenbalken ----
    def minuten(self, sp: Speicher, q: AlpacaQuelle, symbol: str) -> None:
        f = sp.fortschritt(symbol, "minuten") or {"naechster_start": None, "fertig": 0, "balken": 0, "seiten": 0}
        if f["fertig"]:
            return
        start = datetime.fromisoformat(f["naechster_start"]) if f["naechster_start"] else _utc(self.von)
        ende = self._ende()
        balken, seiten = f["balken"], f["seiten"]
        while start < ende:
            if self._stopp():
                self.log(f"{symbol}: Abbruch durch STOP-DOWNLOAD nach {seiten} Seiten")
                return
            seite, token = q.balken_seite(symbol, start, ende, 1, "raw")
            if seite:
                gespeichert, _ = sp.minuten_schreiben(symbol, seite)
                start = seite[-1].zeit + timedelta(minutes=1)
                balken += gespeichert
            seiten += 1
            fertig = (not token) or not seite
            sp.fortschritt_setzen(symbol, "minuten", start.isoformat(), fertig, balken, seiten)
            if fertig:
                break
        else:
            sp.fortschritt_setzen(symbol, "minuten", start.isoformat(), True, balken, seiten)
        self.log(f"{symbol}: Minuten fertig, {balken} Balken (regulaere Zeit), {seiten} Seiten")

    # ---- Ablauf ----
    def phase_tage(self, symbole: list[str]) -> None:
        sp, q = Speicher(self.basis), self._quelle()
        try:
            self.log(f"Splits fuer {len(symbole)} Symbole ...")
            self.log(f"{self.splits(sp, q, symbole)} Splits gespeichert")
            for s in symbole:
                if self._stopp():
                    return
                try:
                    self.tage(sp, q, s)
                    if s in MIT_GESAMTRENDITE:
                        self.tage(sp, q, s, "tag_gesamt", "all")
                except DatenFehler as e:
                    sp.fortschritt_setzen(s, "tage", None, False, 0, 0, str(e)[:200])
                    self.log(f"{s}: Tagesbalken Fehler {e}")
            sp.meta_setzen("feed", "sip")
            sp.meta_setzen("tage_abruf", datetime.now(timezone.utc).isoformat(timespec="seconds"))
        finally:
            sp.schliessen()

    def _arbeiter(self, warteschlange: list[str], sperre: threading.Lock) -> None:
        sp, q = Speicher(self.basis), self._quelle()
        try:
            while not self._stopp():
                with sperre:
                    if not warteschlange:
                        return
                    s = warteschlange.pop(0)
                try:
                    self.minuten(sp, q, s)
                except DatenFehler as e:
                    f = sp.fortschritt(s, "minuten") or {}
                    sp.fortschritt_setzen(s, "minuten", f.get("naechster_start"), False, f.get("balken", 0),
                                          f.get("seiten", 0), str(e)[:200])
                    self.log(f"{s}: Minuten Fehler {e}")
        finally:
            sp.schliessen()

    def phase_minuten(self, symbole: list[str], threads: int = 3) -> None:
        schlange = [s for s in symbole if s != BENCHMARK]       # SPUS: nur Tagesdaten fuer den Vergleich
        sperre = threading.Lock()
        ts = [threading.Thread(target=self._arbeiter, args=(schlange, sperre), daemon=True) for _ in range(threads)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()

    def lauf(self, symbole: list[str] | None = None, threads: int = 3, minuten: bool = True) -> None:
        symbole = symbole or alle()
        self.phase_tage(symbole)
        if minuten and not self._stopp():
            self.phase_minuten(symbole, threads)
        self.log("Download-Lauf beendet" + (" (gestoppt)" if self._stopp() else ""))


def stand(basis=BASIS_STANDARD) -> dict:
    """Download-Stand fuer den Bericht: je Symbol Tage/Minuten, Gesamtgroesse."""
    sp = Speicher(basis)
    try:
        aus = {"symbole": {}, "groesse_mb": round(sp.groesse_bytes() / 1e6, 1), "splits": sum(len(v) for v in sp.splits().values())}
        for s, art, fertig, balken, seiten, fehler in sp.db.execute(
                "SELECT symbol,art,fertig,balken,seiten,fehler FROM fortschritt ORDER BY symbol,art"):
            aus["symbole"].setdefault(s, {})[art] = {"fertig": bool(fertig), "balken": balken, "seiten": seiten,
                                                     "fehler": fehler}
        return aus
    finally:
        sp.schliessen()
