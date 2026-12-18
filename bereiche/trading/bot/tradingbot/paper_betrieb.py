"""Paper-Probelauf (S04 und S05, je ein eigenes Spielgeld-Konto): Ablauf. Siehe `paper_kern` fuer die Grundsaetze.

Konten: `konten/<ID>/` mit eigener Datenbank (Journal, Zustand), eigenem Hoechststand und eigenem Not-Stopp. Gemeinsam und nur
einmal geladen: Marktdaten, Halal, Kalender, Mitgliederliste, die STOP-Datei (stoppt Kaeufe in ALLEN Konten).

Ablauf `lauf()`: 1) sperren, 2) je Konto die zu verarbeitenden Handelstage bestimmen (alles nach seinem letzten verarbeiteten Tag
bis zum letzten ABGESCHLOSSENEN Tag; nichts zu tun = Ende ohne Netzzugriff), 3) Tagesdaten holen, 4) je Tag der Reihe nach:
gemeinsam Halal und SPY-Minuten pruefen (Fehler = kein Konto rechnet den Tag), dann je Konto auf einer Arbeitskopie rechnen und
erst bei Erfolg ersetzen. Ein Fehler in einem Konto haelt das andere nicht an; ein Abbruch zwischen zwei Konten laesst keinen
halben Zustand zurueck: der naechste Start holt das fehlende Konto auf denselben Tag.
"""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import paper_ausgabe, paper_daten as PD, paper_kalender, notaus
from .edgar import EdgarFehler
from .paper_halal import HalalAktualisierungFehler, HalalDaten
from .paper_melder import PaperMeldungen, SPERR_TEXT, klassifiziere_sperre, text_tag, text_trade, titel_konto
from .paper_kern import (AKTIVE_VARIANTEN, BEKANNTE_HINWEIS, KAPITAL, PAPER_BASIS, START_TAG_PLAN, MitgliederUniversum,
                         PaperFehler, PaperLauf, baue_strategie, db_oeffnen, zustand_leer)
from .konstanten import MAX_DRAWDOWN_NOTSTOPP as MAX_DD
from .zeit import naechster_handelstag, vorheriger_handelstag, zu_et
from .zm_daten import Daten
from .zm_speicher import Speicher

BOT_DIR = Path(__file__).resolve().parents[1]
REPO = BOT_DIR.parents[2]
SP500 = Path(r"D:\Firma\trading-daten\sp500")
# Bereits bekannte Aenderungen der S&P-500-Liste NACH dem Stand der Wikipedia-Seite (2026-12-07), Wirksamkeit 2026-12-21
# (Quelle: Tabelle `changes` auf Wikipedia, in `mitglieder.json` als `aenderungen_nach_stand`).
BEKANNTE_AENDERUNGEN = {"plus": {"LNG": date(2026, 12, 21), "ROIV": date(2026, 12, 21)},
                        "minus": {"ARE": date(2026, 12, 21), "MOS": date(2026, 12, 21)}}
LOCK_MAX_ALTER_S = 6 * 3600


class Betrieb:
    def __init__(self, basis: Path = PAPER_BASIS, bot_dir: Path = BOT_DIR, abruf=None, halal_daten: HalalDaten | None = None,
                 kalender=None, dashboard_json: Path | None = None, log=print, konten=AKTIVE_VARIANTEN, meldungen=None):
        self.basis, self.bot_dir = Path(basis), Path(bot_dir)
        self.konten = tuple(konten)
        self.kurse_basis = self.basis / "kurse"
        self.stop = self.bot_dir / "STOP"                      # gemeinsam: stoppt Kaeufe in allen Konten
        self.env = self.bot_dir / ".env"
        self._abruf = abruf
        self._halal = halal_daten
        self._kalender = kalender
        self.dashboard_json = dashboard_json if dashboard_json is not None else REPO / "data" / "trading.json"
        self.log_pfad = self.basis / "paper.log"
        self._log = log
        self._meldungen = meldungen

    # ---- Handy-Meldungen (nie den Lauf stoeren)
    @property
    def meldungen(self) -> PaperMeldungen:
        if self._meldungen is None:
            self._meldungen = PaperMeldungen(self.basis, self.env)
        return self._meldungen

    def _m(self, key: str, vid: str | None, art: str, text: str, prio: str = "default", tags: str = "") -> None:
        """vid None = gemeinsame Meldung fuer alle Konten."""
        try:
            name = vid if vid else " + ".join(self.konten)
            self.meldungen.senden(key, titel_konto(name, art), text, prio, tags, vid)
        except Exception:
            pass

    # ---- Pfade je Konto
    def kdir(self, vid: str) -> Path:
        return self.basis / "konten" / vid

    def db_von(self, vid: str) -> Path:
        return self.kdir(vid) / "paper.sqlite"

    def notstopp_von(self, vid: str) -> Path:
        return self.kdir(vid) / "NOTSTOPP.json"

    def hoechststand_von(self, vid: str) -> Path:
        return self.kdir(vid) / "HOECHSTSTAND.json"

    @property
    def db(self) -> Path:
        return self.db_von(self.konten[0])

    def log(self, text: str) -> None:
        z = f"{datetime.now():%Y-%m-%d %H:%M:%S} {text}"
        self._log(z)
        try:
            self.basis.mkdir(parents=True, exist_ok=True)
            with open(self.log_pfad, "a", encoding="utf-8") as f:
                f.write(z + "\n")
        except OSError:
            pass

    # ------------------------------------------------------------------ Bausteine
    def abruf(self) -> PD.Abruf:
        if self._abruf is None:
            self._abruf = PD.Abruf(self.env)
        return self._abruf

    def halal_daten(self) -> HalalDaten:
        if self._halal is None:
            self._halal = HalalDaten(self.basis, self.env, self.kurse_basis / "kurse.sqlite", log=self.log)
        return self._halal

    def kalender(self):
        if self._kalender is None:
            self._kalender = paper_kalender.lade()
        return self._kalender

    def meta(self, vid: str, k: str) -> str | None:
        if not self.db_von(vid).exists():
            return None
        c = sqlite3.connect(f"file:{self.db_von(vid).as_posix()}?mode=ro", uri=True)
        try:
            r = c.execute("SELECT v FROM meta WHERE k=?", (k,)).fetchone()
        finally:
            c.close()
        return r[0] if r else None

    def eingerichtet(self, vid: str | None = None) -> bool:
        return all(self.meta(v, "start") is not None for v in ([vid] if vid else self.konten))

    def _mitglieder(self) -> dict[str, list[tuple[date, date | None]]]:
        j = json.loads((self.basis / "mitglieder-paper.json").read_text(encoding="utf-8"))
        return {s: [(date.fromisoformat(v), date.fromisoformat(b) if b else None) for v, b in iv]
                for s, iv in j["intervalle"].items()}

    # ------------------------------------------------------------------ Einrichtung
    def einrichten(self, jetzt: datetime | None = None) -> dict:
        """Gemeinsames (Mitglieder, Kurse, Halal) einmal, dann jedes fehlende Konto mit 5.000 $ Spielgeld."""
        jetzt = jetzt or datetime.now(timezone.utc)
        self.basis.mkdir(parents=True, exist_ok=True)
        aus: dict = {"neu": []}
        if not (self.basis / "mitglieder-paper.json").exists():
            m = json.loads((SP500 / "mitglieder.json").read_text(encoding="utf-8"))
            iv = {s: [list(x) for x in v] for s, v in m["intervalle"].items()}
            for s, d in BEKANNTE_AENDERUNGEN["minus"].items():
                for x in iv.get(s, []):
                    if x[1] is None:
                        x[1] = d.isoformat()
            for s, d in BEKANNTE_AENDERUNGEN["plus"].items():
                iv.setdefault(s, []).append([d.isoformat(), None])
            self._atomar(self.basis / "mitglieder-paper.json", json.dumps({
                "quelle": "Wikipedia List_of_S&P_500_companies, Stand der Seite 2026-12-07 (CC BY-SA 4.0), plus die zwei dort schon "
                          "eingetragenen Aenderungen vom 2026-12-21; weitere Aenderungen werden NICHT automatisch nachgefuehrt",
                "stand": "2026-12-21", "intervalle": iv}, ensure_ascii=False, indent=1))
            symbole = sorted(s for s, v in iv.items() if any(b is None for _, b in v))
            aus["daten"] = PD.einrichten(self.kurse_basis, symbole)
            self.halal_daten().einrichten(date(2026, 11, 30))
        letzter = PD.letzter_abgeschlossener_tag(jetzt)
        for vid in self.konten:
            if self.meta(vid, "start") is not None:
                continue
            start = max(START_TAG_PLAN, naechster_handelstag(letzter))
            entscheidung = vorheriger_handelstag(start)
            baseline = vorheriger_handelstag(entscheidung)
            self.kdir(vid).mkdir(parents=True, exist_ok=True)
            j = db_oeffnen(self.db_von(vid))
            j.db.executemany("INSERT OR REPLACE INTO meta VALUES (?,?)", [
                ("start", start.isoformat()), ("entscheidungstag", entscheidung.isoformat()),
                ("baseline", baseline.isoformat()), ("kapital", str(KAPITAL)), ("variante", vid),
                ("eingerichtet_am", jetzt.isoformat(timespec="seconds")), ("hinweis", BEKANNTE_HINWEIS)])
            j.db.execute("INSERT OR REPLACE INTO zustand VALUES (?,?)", (baseline.isoformat(),
                                                                        json.dumps(zustand_leer(KAPITAL, baseline))))
            j.db.commit()
            j.db.close()
            self.log(f"Konto {vid} eingerichtet: Start {start}, erster Entscheidungstag {entscheidung}, Ausgangstag {baseline}")
            aus["neu"].append({"konto": vid, "start": start.isoformat(), "entscheidungstag": entscheidung.isoformat()})
        return aus

    @staticmethod
    def _atomar(pfad: Path, text: str) -> None:
        tmp = Path(str(pfad) + ".tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, pfad)

    # ------------------------------------------------------------------ Zustand lesen
    def letzter_tag(self, vid: str | None = None) -> date:
        c = sqlite3.connect(f"file:{self.db_von(vid or self.konten[0]).as_posix()}?mode=ro", uri=True)
        try:
            return date.fromisoformat(c.execute("SELECT MAX(tag) FROM zustand").fetchone()[0])
        finally:
            c.close()

    def zustand(self, vid: str, tag: date | None = None) -> dict:
        tag = tag or self.letzter_tag(vid)
        c = sqlite3.connect(f"file:{self.db_von(vid).as_posix()}?mode=ro", uri=True)
        try:
            return json.loads(c.execute("SELECT json FROM zustand WHERE tag=?", (tag.isoformat(),)).fetchone()[0])
        finally:
            c.close()

    # ------------------------------------------------------------------ Lauf
    def zu_verarbeiten(self, jetzt: datetime, vid: str | None = None) -> list[date]:
        letzter = self.letzter_tag(vid)
        ziel = PD.letzter_abgeschlossener_tag(jetzt)
        aus, d = [], naechster_handelstag(letzter)
        while d <= ziel:
            aus.append(d)
            d = naechster_handelstag(d)
        return aus

    def lauf(self, jetzt: datetime | None = None) -> dict:
        jetzt = jetzt or datetime.now(timezone.utc)
        if not self.eingerichtet():
            raise PaperFehler("Konto nicht eingerichtet (zuerst: paper_lauf.py einrichten)")
        offen = {v: self.zu_verarbeiten(jetzt, v) for v in self.konten}
        alle = sorted({d for tage in offen.values() for d in tage})
        bericht = {"verarbeitet": [], "konten": {v: [] for v in self.konten}, "fehler": None,
                   "ziel": PD.letzter_abgeschlossener_tag(jetzt).isoformat()}
        if not alle:
            self.log("Nichts zu tun: alle abgeschlossenen Handelstage sind in allen Konten verarbeitet.")
            return bericht
        lock = self.basis / "paper.lock"
        self._sperren(lock)
        try:
            self.meldungen.nachsenden()
            self._tage_rechnen(alle, offen, jetzt, bericht)
        finally:
            lock.unlink(missing_ok=True)
        try:
            self.dashboard_schreiben()
        except Exception as e:                      # Ausgabe darf den Lauf nie kippen
            self.log(f"Dashboard-Ausgabe fehlgeschlagen: {type(e).__name__}: {e}")
        return bericht

    def daten_laden(self, jetzt: datetime | None = None) -> dict:
        """Nur Daten auffrischen (Tagesbalken bis zum letzten abgeschlossenen Tag, EDGAR-Index bis zu diesem Tag). Aendert weder
        Konten noch Journale. Dient der Inbetriebnahme und der Pruefung der Anbindung."""
        jetzt = jetzt or datetime.now(timezone.utc)
        ziel = PD.letzter_abgeschlossener_tag(jetzt)
        uni = MitgliederUniversum(self._mitglieder())
        symbole = {p.symbol for p in uni.am(ziel)}
        for v in self.konten:
            symbole |= {p["symbol"] for p in self.zustand(v)["positionen"]}
        sp = Speicher(self.kurse_basis)
        try:
            r = PD.aktualisiere(sp, self.abruf(), sorted(symbole), ziel, self.log)
            r["letzter_tag_spy"] = (PD.letzter_tag_im_speicher(sp) or date.min).isoformat()
        finally:
            sp.schliessen()
        try:
            r["halal"] = self.halal_daten().aktualisieren(ziel)
        except (HalalAktualisierungFehler, EdgarFehler) as e:
            r["halal_fehler"] = str(e)
        return r

    def _sperren(self, lock: Path) -> None:
        if lock.exists() and time.time() - lock.stat().st_mtime < LOCK_MAX_ALTER_S:
            raise PaperFehler("Ein anderer Lauf ist aktiv (paper.lock). Nach einem Absturz: Datei loeschen.")
        lock.write_text(str(os.getpid()), encoding="utf-8")

    def _tage_rechnen(self, alle: list[date], offen: dict, jetzt: datetime, bericht: dict) -> None:
        kal = self.kalender()
        uni = MitgliederUniversum(self._mitglieder())
        ziel = alle[-1]
        zustaende = {v: self.zustand(v) for v in self.konten}
        letzte = {v: self.letzter_tag(v) for v in self.konten}
        symbole = {p.symbol for p in uni.am(ziel)} | {p.symbol for p in uni.am(alle[0])}
        for z in zustaende.values():
            symbole |= {p["symbol"] for p in z["positionen"]}
        sp = Speicher(self.kurse_basis)
        try:
            self.log(f"Zu verarbeiten: {', '.join(map(str, alle))} (Konten: {', '.join(self.konten)})")
            try:
                PD.aktualisiere(sp, self.abruf(), sorted(symbole), ziel, self.log)
            except Exception as e:
                bericht["fehler"] = f"Datenabruf: {type(e).__name__}: {e}"
                self.log(bericht["fehler"])
                self._m(f"warn|datenabruf|{ziel}", None, "WARNUNG", f"Datenfehler: Abruf der Kurse misslungen ({type(e).__name__}). "
                        "Lauf nicht gerechnet, keine Orders.", "high", "warning")
                return
            daten = Daten(sp, sorted(symbole))
            kaputt: set[str] = set()
            sammel: dict[str, dict] = {}
            for d in alle:
                dran = [v for v in self.konten if d in offen[v] and v not in kaputt]
                if not dran:
                    continue
                nachgeholt = zu_et(jetzt).date() != d
                try:
                    gemeinsam = self._gemeinsam(sp, daten, d, [zustaende[v] for v in dran])
                except (PD.TagNichtFertig, PaperFehler) as e:
                    bericht["fehler"] = f"{d}: {e}"
                    self.log(f"Tag {d} NICHT verarbeitet: {e}")
                    self._m(f"warn|abgelehnt|{d}|{type(e).__name__}", None, "WARNUNG",
                            f"Tag {d} abgelehnt, nicht gerechnet: {self._kurz(e)}", "high", "warning")
                    return
                for v in dran:
                    try:
                        erg = self._konto_tag(v, sp, daten, uni, kal, d, letzte[v], zustaende[v], nachgeholt, gemeinsam)
                    except (PD.TagNichtFertig, PaperFehler, Exception) as e:      # KeyboardInterrupt etc. laufen durch
                        bericht["fehler"] = (bericht["fehler"] + "; " if bericht["fehler"] else "") + f"{v} {d}: {type(e).__name__}: {e}"
                        self.log(f"Konto {v}: Tag {d} NICHT verarbeitet: {type(e).__name__}: {e}")
                        self._m(f"warn|kontofehler|{v}|{d}", v, "WARNUNG",
                                f"Tag {d} abgelehnt, nicht gerechnet: {self._kurz(e)}", "high", "warning")
                        kaputt.add(v)
                        continue
                    if d.isoformat() not in bericht["verarbeitet"]:
                        bericht["verarbeitet"].append(d.isoformat())
                    bericht["konten"][v].append(d.isoformat())
                    zustand_vorher = zustaende[v]
                    zustaende[v] = self.zustand(v, d)
                    letzte[v] = d
                    self.log(f"Konto {v}: Tag {d} verarbeitet{' (nachgeholt)' if nachgeholt else ''}: "
                             f"{erg['zaehler']['signale_kauf']} Kauf-, {erg['zaehler']['signale_verkauf']} Verkaufssignale, "
                             f"{len(erg['handel'])} Trades geschlossen")
                    for h in erg["hinweise"]:
                        self.log(f"  {v} Hinweis: {h}")
                    self._melde_tag(v, d, nachgeholt, erg, zustand_vorher, zustaende[v], gemeinsam, sammel)
            self._melde_sammlung(sammel)
        finally:
            sp.schliessen()

    @staticmethod
    def _kurz(e: BaseException) -> str:
        t = str(e).replace("\n", " ")[:150]
        return t or type(e).__name__

    # ---- Meldungen zu einem verarbeiteten Tag
    def _trades_neu(self, vid: str, ab_id: int) -> list[dict]:
        c = sqlite3.connect(f"file:{self.db_von(vid).as_posix()}?mode=ro", uri=True)
        try:
            aus = []
            for i, sym, rt, menge, preis, grund, erg in c.execute(
                    "SELECT id,symbol,richtung,menge,preis,begruendung,ergebnis FROM trades WHERE id>? ORDER BY id", (ab_id,)):
                pct = None
                if rt == "verkauf" and erg is not None:
                    k = c.execute("SELECT preis FROM trades WHERE symbol=? AND richtung='kauf' AND id<? ORDER BY id DESC LIMIT 1",
                                  (sym, i)).fetchone()
                    if k and k[0] > 0:
                        pct = erg / (k[0] * menge) * 100
                aus.append({"id": i, "symbol": sym, "richtung": rt, "menge": menge, "preis": preis, "grund": grund[:110], "pct": pct})
            return aus
        finally:
            c.close()

    def _max_trade_id(self, vid: str) -> int:
        c = sqlite3.connect(f"file:{self.db_von(vid).as_posix()}?mode=ro", uri=True)
        try:
            return c.execute("SELECT COALESCE(MAX(id),0) FROM trades").fetchone()[0]
        finally:
            c.close()

    def _melde_tag(self, v: str, d: date, nachgeholt: bool, erg: dict, alt: dict, neu: dict, gem: dict, sammel: dict) -> None:
        try:
            trades = self._trades_neu(v, erg.get("trade_id_vor", 0))
            kap_alt, kap_neu = float(alt["kapital"]), float(neu["kapital"])
            tag_pct = (kap_neu / kap_alt - 1) * 100 if kap_alt > 0 else 0.0
            start_pct = (kap_neu / KAPITAL - 1) * 100
            hoch = max(float(neu["hoechststand"]), kap_neu)
            dd = max(0.0, 1 - kap_neu / hoch) if hoch > 0 else 0.0
            offen = [p["symbol"] for p in neu["positionen"]]
            warn: list[tuple[str, str, str]] = []                       # (schluessel, text, prio)
            arten = {klassifiziere_sperre(x) for x in erg.get("sperre", [])}
            if gem.get("gesperrt"):
                arten.add("daten")
            if notaus.notstopp_aktiv(self.notstopp_von(v)):
                arten.add("notstopp")
            for a in sorted(arten):
                warn.append((f"warn|{a}|{d}|{v if a == 'notstopp' else 'alle'}", SPERR_TEXT[a], "urgent" if a == "notstopp" else "high"))
            if any(h.startswith("Waechter:") for h in erg.get("hinweise", [])):
                warn.append((f"warn|waechter|{d}|{v}", "Waechter: ungewoehnlicher Verlust, Kaeufe am naechsten Tag pausiert", "high"))
            if nachgeholt:                                               # nur sammeln, eine Nachricht am Ende
                s = sammel.setdefault(v, {"tage": [], "trades": [], "warn": set(), "start_pct": 0.0, "offen": [], "dd": 0.0,
                                          "prio": "default"})
                s["tage"].append(d)
                s["trades"] += trades
                s["warn"] |= {t for _, t, _ in warn}
                s["start_pct"], s["offen"], s["dd"] = start_pct, offen, dd
                if any(p == "urgent" for _, _, p in warn):
                    s["prio"] = "urgent"
                elif any(p == "high" for _, _, p in warn) and s["prio"] == "default":
                    s["prio"] = "high"
                return
            for t in trades:
                art = "Kauf" if t["richtung"] == "kauf" else "Verkauf"
                self._m(f"{v}|trade|{t['id']}", v, art, text_trade(t), "default", "green_circle" if t["richtung"] == "kauf" else "red_circle")
            for k, text, prio in warn:
                self._m(k, v if k.endswith(f"|{v}") else None, "WARNUNG", text, prio, "rotating_light")
            kaeufe = sum(1 for t in trades if t["richtung"] == "kauf")
            self._m(f"{v}|tag|{d}", v, "Tagesende", text_tag(d, tag_pct, start_pct, offen, dd, kaeufe, len(trades) - kaeufe),
                    "default", "bar_chart")
        except Exception as e:
            self.log(f"Meldung zu {v} {d} nicht erstellt: {type(e).__name__}")

    def _melde_sammlung(self, sammel: dict) -> None:
        for v, s in sammel.items():
            try:
                tage = sorted(s["tage"])
                zeilen = [f"nachgeholt: {len(tage)} Tag(e) {tage[0]} bis {tage[-1]}, {len(s['trades'])} Trade(s)."]
                zeilen += [text_trade(t) for t in s["trades"][:12]]
                if len(s["trades"]) > 12:
                    zeilen.append(f"... und {len(s['trades']) - 12} weitere (siehe Journal)")
                zeilen.append(f"Seit Start {s['start_pct']:+.2f} %. Positionen: {len(s['offen'])} offen. "
                              f"Abstand zum Not-Stopp: {(MAX_DD - s['dd']) * 100:.1f} Prozentpunkte.")
                zeilen += ["WARNUNG: " + w for w in sorted(s["warn"])]
                self._m(f"{v}|nachgeholt|{tage[0]}|{tage[-1]}", v, "nachgeholt", "\n".join(zeilen), s["prio"], "hourglass")
            except Exception as e:
                self.log(f"Sammelmeldung {v} nicht erstellt: {type(e).__name__}")

    def melde_absturz(self, e: BaseException) -> None:
        self._m(f"warn|absturz|{datetime.now():%Y-%m-%d %H:%M:%S}", None, "WARNUNG",
                f"Absturz des Laufs ({type(e).__name__}). Nichts Unfertiges gespeichert, naechster Start macht weiter.",
                "urgent", "skull")

    def testmeldung(self) -> bool:
        return self.meldungen.testmeldung()

    def _gemeinsam(self, sp: Speicher, daten: Daten, d: date, zustaende: list[dict]) -> dict:
        """Einmal je Tag fuer alle Konten: Halal, SPY-Minuten, Waechter, Minuten gehaltener und geplanter Aktien."""
        sperre: list[str] = []
        hd = self.halal_daten()
        try:
            hd.aktualisieren(vorheriger_handelstag(d))
        except (HalalAktualisierungFehler, EdgarFehler) as e:
            sperre.append(f"Halal-Daten nicht aktuell ({e})")
            self.log(f"Halal-Aktualisierung fehlgeschlagen: {e}")
        ab = self.abruf()
        PD.minuten_holen(sp, ab, PD.REFERENZ, d)
        fehler, hinweise, gesperrt = PD.pruefe_tag(sp, daten.symbole, d)
        if fehler:
            raise PD.TagNichtFertig("; ".join(fehler))
        brauchen = set()
        for z in zustaende:
            brauchen |= {p["symbol"] for p in z["positionen"]} | {s["symbol"] for s in z["pending"]}
        for s in sorted(brauchen):
            n = PD.minuten_holen(sp, ab, s, d)
            if n == 0 and daten.tagesbalken_roh(s, d) is not None:
                raise PD.TagNichtFertig(f"Minutenbalken fehlen fuer {s} (Position oder geplante Order), Tagesbalken ist da")
        return {"halal": hd.historie(), "sperre": sperre, "hinweise": hinweise, "gesperrt": gesperrt}

    def _konto_tag(self, vid: str, sp: Speicher, daten: Daten, uni, kal, d: date, vor: date, zustand: dict, nachgeholt: bool,
                   gem: dict) -> dict:
        db = self.db_von(vid)
        arbeit = Path(str(db) + ".arbeit")
        arbeit.unlink(missing_ok=True)
        id_vor = self._max_trade_id(vid)
        shutil.copy2(db, arbeit)
        lauf = PaperLauf(daten, baue_strategie(kal, vid), gem["halal"], kal, uni, arbeit, self.stop, self.notstopp_von(vid),
                         self.hoechststand_von(vid), KAPITAL, gem["gesperrt"], variante_id=vid)
        lauf.kaeufe_sperre = list(gem["sperre"])
        lauf.hinweise = list(gem["hinweise"])
        try:
            erg = lauf.tag_verarbeiten(d, vor, zustand, nachgeholt)
            os.replace(arbeit, db)
            erg["trade_id_vor"] = id_vor
        except BaseException:
            arbeit.unlink(missing_ok=True)
            raise
        with open(self.kdir(vid) / "melder.log", "a", encoding="utf-8") as f:       # lokales Log, nichts geht ans Handy
            for z in erg.get("melder_log", []):
                f.write(z + "\n")
        return erg

    # ------------------------------------------------------------------ Dashboard
    def konto_status(self, v: str, gemeinsam: list[str] | None = None) -> tuple[str, str | None]:
        """("laeuft"|"notstopp"|"gesperrt", kurzer Grund ohne Betraege) fuers Dashboard."""
        if notaus.notstopp_aktiv(self.notstopp_von(v)):
            return "notstopp", "Not-Stopp aktiv, Neustart nur durch Harun"
        gem = self.sperren_gemeinsam() if gemeinsam is None else gemeinsam
        gruende = list(gem) + [x for x in self.status_daten(v)["sperren"] if "Not-Stopp" not in x]
        if gruende:
            return "gesperrt", "; ".join(g[:120] for g in gruende[:3])
        return "laeuft", None

    def konten_daten(self) -> list[dict]:
        aus = []
        gem = self.sperren_gemeinsam()
        for v in self.konten:
            z = self.zustand(v)
            status, grund = self.konto_status(v, gem)
            aus.append({"id": v, "db": self.db_von(v), "start": self.meta(v, "start"), "basis_tag": self.meta(v, "entscheidungstag"),
                        "letzter_lauf": z["tag"] if z["tag"] >= (self.meta(v, "entscheidungstag") or "") else None,
                        "positionen": paper_ausgabe.offene_positionen(z["positionen"], z["offen"]),
                        "status": status, "status_grund": grund})
        return aus

    def dashboard_schreiben(self) -> dict:
        s = {v: self.status_daten(v) for v in self.konten}
        teile = [f"{v}: {s[v]['satz']}" for v in self.konten]
        satz = f"Paper-Probelauf {' und '.join(self.konten)} (zwei getrennte Konten, je ein eigener Simulator): {' '.join(teile)} {BEKANNTE_HINWEIS}"
        return paper_ausgabe.schreibe_dashboard(self.dashboard_json, self.konten_daten(), self.kurse_basis / "kurse.sqlite", satz,
                                                "S05" if "S05" in self.konten else None)

    # ------------------------------------------------------------------ Status
    def sperren_gemeinsam(self) -> list[str]:
        sperren = []
        if self.stop.exists():
            sperren.append("STOP-Datei vorhanden: keine neuen Kaeufe in allen Konten")
        try:
            h = paper_kalender.reichweite_hinweis(self.kalender(), date.today())
            if h:
                sperren.append(h)
            hs = self.halal_daten().stand()
            if (date.today() - date.fromisoformat(hs["index_bis"])).days > 5:
                sperren.append(f"Halal-Daten nicht aktuell: EDGAR-Index bis {hs['index_bis']}")
            if hs.get("fehlgeschlagen"):
                sperren.append(f"{len(hs['fehlgeschlagen'])} Firma(en) mit misslungenem Halal-Abruf")
        except Exception as e:
            sperren.append(f"Kalender/Halal nicht pruefbar: {type(e).__name__}")
        return sperren

    def status_daten(self, vid: str) -> dict:
        start, ent = self.meta(vid, "start"), self.meta(vid, "entscheidungstag")
        letzter = self.letzter_tag(vid)
        z = self.zustand(vid, letzter)
        db = self.db_von(vid)
        c = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
        try:
            tl = c.execute("SELECT tag,kapital,hinweise,kaeufe_gesperrt,nachgeholt FROM tageslauf ORDER BY tag").fetchall()
            n_tr = c.execute("SELECT COUNT(*) FROM trades").fetchone()[0]
        finally:
            c.close()
        punkte = paper_ausgabe.lese_punkte(db, self.kurse_basis / "kurse.sqlite", KAPITAL, ent) if tl and tl[0][0] == ent else []
        bot = punkte[-1]["bot"] - 100 if punkte else None
        spus = punkte[-1]["benchmark"] - 100 if punkte else None
        sperren = []
        if notaus.notstopp_aktiv(self.notstopp_von(vid)):
            sperren.append("Not-Stopp aktiv (Neustart nur mit NEUSTART-FREIGABE von Harun)")
        if tl:
            sperren += [f"letzter Lauf: {x}" for x in json.loads(tl[-1][3])]
        satz = ("noch keine Handelstage ausgewertet." if bot is None else
                f"{bot:+.2f} % gegen {spus:+.2f} % SPUS (Index, nach allen Kosten).")
        return {"start": start, "entscheidungstag": ent, "letzter_tag": letzter.isoformat(), "positionen": z["positionen"],
                "pending": z["pending"], "bot_prozent": bot, "spus_prozent": spus, "sperren": sperren, "trades": n_tr,
                "tage": len(tl), "nachgeholt": sum(1 for x in tl if x[4]), "satz": satz,
                "hinweise_letzter_tag": json.loads(tl[-1][2]) if tl else []}

    def status_text(self) -> str:
        if not self.eingerichtet():
            return "Paper-Probelauf: noch nicht eingerichtet."
        z = [f"PAPER-PROBELAUF {' + '.join(self.konten)} (Spielgeld, je Konto ein eigener Simulator). {BEKANNTE_HINWEIS}"]
        gem = self.sperren_gemeinsam()
        spus = None
        for v in self.konten:
            s = self.status_daten(v)
            spus = s["spus_prozent"] if s["spus_prozent"] is not None else spus
            z.append(f"--- Konto {v} ---")
            z.append(f"Start (erster Handelstag): {s['start']}   Letzter verarbeiteter Tag: {s['letzter_tag']}   "
                     f"Tage mit Lauf: {s['tage']} (davon nachgeholt {s['nachgeholt']})   Trades im Journal: {s['trades']}")
            z.append("Wertentwicklung: " + s["satz"])
            z.append("Offene Positionen: " + ("keine" if not s["positionen"] else ", ".join(
                f"{p['symbol']} x{p['menge']} (Einstieg {p['einstieg']:.2f}, Stop {p['stop']:.2f})" for p in s["positionen"])))
            naechster = naechster_handelstag(date.fromisoformat(s["letzter_tag"]))
            if date.fromisoformat(s["letzter_tag"]) < date.fromisoformat(s["entscheidungstag"]):
                z.append(f"Naechster Lauf rechnet {naechster} (Entscheidungstag): erst danach stehen Orders fuer {s['start']} fest.")
            z.append(f"Geplante Orders fuer {naechster}: " + ("keine" if not s["pending"] else "; ".join(
                f"{p['richtung'].upper()} {p['symbol']} ({p['begruendung'][:80]})" for p in s["pending"])))
            z.append("Sperren/Hinweise: " + ("keine" if not s["sperren"] else "; ".join(s["sperren"])))
            for h in s["hinweise_letzter_tag"]:
                z.append(f"  Hinweis letzter Tag: {h}")
        z.append("--- Gemeinsam ---")
        z.append("SPUS seit Start: " + ("noch keine Handelstage" if spus is None else f"{spus:+.2f} %"))
        z.append("Sperren (alle Konten): " + ("keine" if not gem else "; ".join(gem)))
        return "\n".join(z)
