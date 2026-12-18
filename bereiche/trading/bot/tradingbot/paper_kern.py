"""Paper-Probelauf der Swing-Varianten S04 und S05 (je ein eigenes Konto): taeglicher Lauf mit Spielgeld im EIGENEN Simulator.

Das ist ein PROBELAUF DER TECHNIK (KRITERIEN Abschnitt 5, Satz 1). Er zaehlt NICHT als T2: S04 und S05 haben T1 nicht bestanden.

Gleicher Code wie die Zeitmaschine: `PaperLauf` erbt von `zm_lauf.Lauf` und ruft dessen Tageslogik (`_tag`: Orders vom Vorabend
zur Eroeffnung, Stops auf Minutenbalken, Gebuehren, Slippage, T+1, Entscheidung nach Schluss) unveraendert auf. Neu ist nur,
dass der Zustand zwischen den Tagen gespeichert wird und die Halal-Abbauregel (Haruns Entscheidung 2026-12-17) als zusaetzliches
Verkaufssignal dazukommt. KEIN Broker, KEIN Order-Aufruf an irgendeinen Dienst (auch nicht an ein Paper-Konto): Alpaca liefert nur
Marktdaten. Handy-Meldungen sendet nur `paper_melder.py` (ueber `paper_betrieb`); dieses Modul kennt kein ntfy, sein Bot-Melder (ohne Topic) schreibt nur ins lokale Log.

Zustand und Journal liegen in EINER SQLite-Datei (`paper.sqlite`). Ein Tag wird auf einer Arbeitskopie gerechnet und erst nach
Erfolg per `os.replace` uebernommen: ein Abbruch hinterlaesst nie einen halben Zustand, ein zweiter Start rechnet den Tag neu.
"""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import notaus
from .daten import Balken
from .engine import Bot
from .journal import Journal
from .konstanten import LIMITS, PAPER_STARTKAPITAL, Modus, Variante
from .melder import Melder
from .risiko import Kalender, KontoZustand, Position
from .simulator import PaperKonto
from .strategie import Signal
from .strategie_varianten import VARIANTEN
from .waechter import pruefe_einzelverlust
from .zeit import ist_handelstag, naechster_handelstag, vorheriger_handelstag, zu_et
from .zm_daten import Daten, minute_utc
from .zm_lauf import Lauf, TagesTracker

PAPER_BASIS = Path(r"D:\Firma\trading-daten\paper")
VARIANTE_ID = "S05"
START_TAG_PLAN = date(2026, 12, 18)          # erster Handelstag nach der Inbetriebnahme (Auftrag 2026-12-17)
TRESOR_ENDE = date(2026, 11, 30)             # alles bis hierhin ist Datenbasis/Tresor: nie als Paper-Tag verarbeitbar
KAPITAL = PAPER_STARTKAPITAL                 # 5.000 $ Spielgeld (konstanten.py)
AUFWAERMEN_TAGE = 45
TERMINE_NR = (6, 16)                         # Umschichtungstermine: 6. und 16. Handelstag (KONZEPT-RANGLISTE, Abschnitt 3)
BEKANNTE_HINWEIS = ("Probelauf der Technik, zaehlt NICHT als T2. S04 und S05 haben T1 nicht bestanden "
                    "(KRITERIEN Abschnitt 5). Spielgeld, eigener Simulator, keine Orders an einen Broker.")


class PaperFehler(Exception):
    pass


@dataclass(frozen=True)
class _Papier:
    symbol: str


class MitgliederUniversum:
    """Indexmitglieder je Tag aus Intervallen [von, bis). Schnittstelle wie `universum.Universum.am`."""

    def __init__(self, intervalle: dict[str, list[tuple[date, date | None]]]):
        self.intervalle = intervalle

    def am(self, tag: date) -> list[_Papier]:
        return [_Papier(s) for s, iv in self.intervalle.items()
                if any(v <= tag and (b is None or tag < b) for v, b in iv)]


# ---------------------------------------------------------------------------------------------- Umschichtungstermine
def umschichtungstermine(jahr: int, monat: int, kalender: Kalender) -> list[date] | None:
    """Kauftage K (KONZEPT-RANGLISTE): erster Handelstag ab dem 6. bzw. 16. Handelstag des Monats, an dem weder K noch K+1
    ein FOMC-/CPI-/Arbeitsmarkt-Termin ist. Nicht in 5 Handelstagen gefunden: Termin entfaellt. None = Kalender deckt nicht ab."""
    tage = []
    d = date(jahr, monat, 1)
    while d.month == monat:
        if ist_handelstag(d):
            tage.append(d)
        d += timedelta(days=1)
    aus = []
    for nr in TERMINE_NR:
        for k in tage[nr - 1:nr + 5]:
            n = naechster_handelstag(k)
            if not (kalender.deckt(k) and kalender.deckt(n)):
                return None
            if not kalender.termine.get(k) and not kalender.termine.get(n):
                aus.append(k)
                break
    return aus


def ist_umschichtungstermin(tag: date, kalender: Kalender) -> bool | None:
    t = umschichtungstermine(tag.year, tag.month, kalender)
    return None if t is None else tag in t


# ---------------------------------------------------------------------------------------------- Datenbank
EXTRA_SCHEMA = """
CREATE TABLE IF NOT EXISTS tageslauf (tag TEXT PRIMARY KEY, verarbeitet_am TEXT NOT NULL, nachgeholt INTEGER NOT NULL,
  signale_kauf INTEGER, signale_verkauf INTEGER, orders_gesendet INTEGER, orders_blockiert INTEGER,
  kapital REAL NOT NULL, hinweise TEXT NOT NULL, kaeufe_gesperrt TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS zustand (tag TEXT PRIMARY KEY, json TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT NOT NULL);
"""


def db_oeffnen(pfad: Path) -> Journal:
    j = Journal(pfad)                                            # trades + blockierte_orders (unveraendertes Journal)
    spalten = {r[1] for r in j.db.execute("PRAGMA table_info(trades)")}
    if "nachgeholt" not in spalten:
        j.db.execute("ALTER TABLE trades ADD COLUMN nachgeholt INTEGER NOT NULL DEFAULT 0")
    j.db.executescript(EXTRA_SCHEMA)
    j.db.commit()
    return j


def _atomar_text(pfad: Path, text: str) -> None:
    tmp = Path(str(pfad) + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, pfad)


# ---------------------------------------------------------------------------------------------- Zustand
def zustand_leer(kapital: float, tag: date) -> dict:
    return {"tag": tag.isoformat(), "abgerechnet": kapital, "unabgerechnet": [], "positionen": [], "hoechststand": kapital,
            "halbierung": False, "kapital": kapital, "uhr": None, "offen": {}, "sig_info": {}, "pending": [],
            "pending_pause": False, "kurse": {}, "waechter_pause": []}


def _dt(x):
    return datetime.fromisoformat(x) if isinstance(x, str) else x


class PaperLauf(Lauf):
    """Ein Handelstag der Zeitmaschinen-Logik mit gespeichertem Zustand. Siehe Modul-Docstring."""

    def __init__(self, daten: Daten, strategie, halal, kalender: Kalender, universum, db_arbeit: Path, stop_datei: Path,
                 notstopp: Path, hoechststand: Path, kapital: float = KAPITAL, gesperrt=frozenset(),
                 variante_id: str = VARIANTE_ID):
        self.daten, self.strategie, self.variante = daten, strategie, Variante.SWING
        self.von, self.bis, self.kapital = START_TAG_PLAN, date(2999, 1, 1), float(kapital)
        self.halal, self.kalender, self.universum = halal, kalender, universum
        self.slip, self.aufwaermen, self.name = 1.0, AUFWAERMEN_TAGE, f"paper-{variante_id}"
        self.lim = LIMITS[Variante.SWING]
        self.db_arbeit, self.stop_datei, self.notstopp, self.hoechststand = db_arbeit, stop_datei, notstopp, hoechststand
        self.gesperrt = set(gesperrt)           # Symbole mit Datenfehler (Waechter) fuer diesen Tag
        self.kaeufe_sperre: list[str] = []      # Gruende, warum heute keine neuen Kaeufe entstehen (Datenfehler, Stop ...)
        self.hinweise: list[str] = []

    # ---- Aufbau mit Zustand
    def _bauen(self, zustand: dict | None = None) -> None:
        z0 = zustand
        konto = PaperKonto(self.kapital, self.variante, self.slip)
        if z0:
            konto.abgerechnet = float(z0["abgerechnet"])
            konto.unabgerechnet = [(date.fromisoformat(d), float(b)) for d, b in z0["unabgerechnet"]]
            konto.positionen = {p["symbol"]: Position(**p) for p in z0["positionen"]}
        z = KontoZustand(kapital=konto.kapital(), kapital_tagesbeginn=float(z0["kapital"]) if z0 else self.kapital,
                         hoechststand=float(z0["hoechststand"]) if z0 else self.kapital,
                         abgerechnetes_bargeld=konto.abgerechnet, variante=self.variante, halal=self.halal,
                         kalender=self.kalender, stop_datei=str(self.stop_datei), notstopp_markierung=str(self.notstopp),
                         hoechststand_datei=str(self.hoechststand))
        z.halbierung_aktiv = bool(z0["halbierung"]) if z0 else False
        z.waechter_pause = list(z0["waechter_pause"]) if z0 else []
        self.journal = db_oeffnen(self.db_arbeit)
        self.melder = Melder()                     # OHNE Topic: nur lokales Log; ntfy-Versand macht paper_betrieb/paper_melder
        self.bot = Bot(konto, z, self.journal, self.melder, Modus.PAPER, strikt=True, hoechststand_datei_nur_bei_aenderung=True)
        self.bot.tracker = TagesTracker()
        self.konto, self.z = konto, z
        from .zm_lauf import LaufErgebnis
        self.erg = LaufErgebnis(self.variante.value, self.name, self.von, self.bis, self.kapital, self.slip)
        self.zaehler = self.erg.zaehler
        for k in ("signale_kauf", "signale_verkauf", "orders_gesendet", "orders_blockiert", "orders_ohne_fuellung",
                  "verworfen_bei_fuellung", "tage_ohne_referenz", "splits_auf_positionen", "ohne_eroeffnungsbalken",
                  "stop_am_einstiegstag", "tage_gehandelt", "aufrufe_strategie", "halal_abbau_signale"):
            self.zaehler[k] = 0
        self._fi = 0
        self.offen = {s: {**o, "zeit": _dt(o["zeit"])} for s, o in (z0["offen"] if z0 else {}).items()}
        self.sig_info = dict(z0["sig_info"]) if z0 else {}
        self.pending = [Signal(**s) for s in z0["pending"]] if z0 else []
        self.pending_pause = bool(z0["pending_pause"]) if z0 else False
        self.stichtag_phase = {}
        if z0:
            self.bot._tag = date.fromisoformat(z0["tag"])
            self.bot.uhr = _dt(z0["uhr"]) if z0["uhr"] else None
            for s, k in z0["kurse"].items():
                self.bot._kurse[s] = k
                self.bot.tracker._kurs[s] = k

    def zustand(self, tag: date) -> dict:
        k = self.konto
        return {"tag": tag.isoformat(), "abgerechnet": k.abgerechnet,
                "unabgerechnet": [[d.isoformat(), b] for d, b in k.unabgerechnet],
                "positionen": [asdict(p) for p in k.positionen.values()], "hoechststand": self.z.hoechststand,
                "halbierung": self.z.halbierung_aktiv, "kapital": self.z.kapital,
                "uhr": self.bot.uhr.isoformat() if self.bot.uhr else None,
                "offen": {s: {**o, "zeit": o["zeit"].isoformat()} for s, o in self.offen.items()},
                "sig_info": self.sig_info, "pending": [asdict(s) for s in self.pending],
                "pending_pause": self.pending_pause, "kurse": {s: self.bot._kurse[s] for s in k.positionen if s in self.bot._kurse},
                "waechter_pause": list(self.z.waechter_pause)}

    # ---- Anpassungen gegenueber der Zeitmaschine
    def _handelbar(self, tag, vorhanden):
        return frozenset(s for s in super()._handelbar(tag, vorhanden) if s not in self.gesperrt)

    def _swing_signale(self, tag: date, schluss_min: int) -> None:
        super()._swing_signale(tag, schluss_min)               # strategie.signale(...) wie in der Zeitmaschine
        sperre = list(self.kaeufe_sperre)
        n_ext = naechster_handelstag(tag)
        if not self.kalender.deckt(n_ext):
            sperre.append(f"Terminkalender deckt {n_ext} nicht ab")
        if notaus.stop_aktiv(self.stop_datei):
            sperre.append("STOP-Datei vorhanden")
        if notaus.notstopp_aktiv(self.notstopp):
            sperre.append("Not-Stopp aktiv (Neustart nur durch Harun)")
        if sperre:
            kauf = [s for s in self.pending if s.richtung == "kauf"]
            self.zaehler["kauf_signale_verworfen_sperre"] = len(kauf)
            self.pending = [s for s in self.pending if s.richtung != "kauf"]
            self.hinweise.append("Keine neuen Kaeufe: " + "; ".join(sperre))
        self.kaeufe_sperre = sperre
        self._halal_abbau(tag, n_ext)

    def _halal_abbau(self, tag: date, n_ext: date) -> None:
        """Haruns Abbauregel 2026-12-17: nicht erlaubt = Verkauf am naechsten Handelstag. Unbekannt = warten bis zum naechsten
        Umschichtungstermin (6. und 16. Handelstag, Ranglisten-Konzept), dann verkaufen, falls noch unbekannt."""
        termin = ist_umschichtungstermin(n_ext, self.kalender)
        if termin is None and any(self.halal.pruefe(s, tag).status != "erlaubt" for s in self.konto.positionen):
            self.hinweise.append("Umschichtungstermin nicht bestimmbar (Kalender deckt nicht ab): 'unbekannt' wird nicht verkauft")
        for s, pos in sorted(self.konto.positionen.items()):
            pr = self.halal.pruefe(s, tag)
            grund = None
            if pr.status == "nicht_erlaubt":
                grund = f"Halal-Abbau: nicht mehr erlaubt ({pr.grund}), Verkauf am naechsten Handelstag"
            elif pr.status == "unbekannt" and termin:
                grund = f"Halal-Abbau: Status weiter unbekannt ({pr.grund}) am Umschichtungstermin {n_ext}"
            elif pr.status == "unbekannt":
                self.hinweise.append(f"{s}: Halal unbekannt, warten bis zum naechsten Umschichtungstermin")
            if grund is None:
                continue
            self.pending = [x for x in self.pending if x.symbol != s]       # ein Verkaufssignal je Aktie, Halal zuerst
            self.pending.append(Signal(s, "verkauf", begruendung=grund, setup=self.offen.get(s, {}).get("setup", ""),
                                       werte={"strategie": self.name, "ausstieg": "halal_abbau", "halal_status": pr.status,
                                              "halal_grund": pr.grund, "signal_tag": str(tag), "variante": "swing"}))
            self.zaehler["halal_abbau_signale"] += 1

    # ---- ein Tag
    def tag_verarbeiten(self, tag: date, vor: date, zustand: dict, nachgeholt: bool) -> dict:
        if tag <= TRESOR_ENDE:
            raise PaperFehler(f"{tag} liegt im Tresor/Datenbasis (bis {TRESOR_ENDE}): nie als Paper-Tag verarbeitbar")
        if not ist_handelstag(tag):
            raise PaperFehler(f"{tag} ist kein Handelstag")
        self._bauen(zustand)
        try:
            warm = [t for t in self.daten.handelstage(date(2000, 1, 1), vor)][-self.aufwaermen:]
            for t in warm:
                self._tageswerte_zufuettern(t)
            # Wie in der Zeitmaschine: die Tageslisten (Volumen fuer die Mengenrechnung) stehen zu Beginn des Tages auf dem
            # Stand der Entscheidung vom Vortag (nur Daten bis `vor`, Splits bis `vor`).
            for s in self.daten.symbole + [self.daten.referenz]:
                self.daten.verlauf[s].stelle(vor, vor)
            nach_alt = self.bot.journal.db.execute("SELECT COALESCE(MAX(id),0) FROM trades").fetchone()[0]
            if notaus.notstopp_aktiv(self.notstopp):
                self.bot.neustart_pruefen(minute_utc(tag, 9 * 60 + 30))      # nur mit NEUSTART-FREIGABE von Harun
            self._tag(tag, vor)
            self.bot.journal.db.execute("UPDATE trades SET nachgeholt=? WHERE id>?", (int(nachgeholt), nach_alt))
            kapital_vor = float(zustand["kapital"])
            self._waechter_nach_tag(tag, kapital_vor)
            neu = self.zustand(tag)
            ergebnis = {"tag": tag, "kapital": self.z.kapital, "zaehler": dict(self.zaehler), "hinweise": list(self.hinweise),
                        "sperre": list(self.kaeufe_sperre), "handel": list(self.erg.handel)}
            self.bot.journal.db.execute(
                "INSERT OR REPLACE INTO tageslauf VALUES (?,?,?,?,?,?,?,?,?,?)",
                (tag.isoformat(), datetime.now(timezone.utc).isoformat(timespec="seconds"), int(nachgeholt),
                 self.zaehler["signale_kauf"], self.zaehler["signale_verkauf"], self.zaehler["orders_gesendet"],
                 self.zaehler["orders_blockiert"], self.z.kapital, json.dumps(self.hinweise, ensure_ascii=False),
                 json.dumps(self.kaeufe_sperre, ensure_ascii=False)))
            self.bot.journal.db.execute("INSERT OR REPLACE INTO zustand VALUES (?,?)", (tag.isoformat(), json.dumps(neu, default=str)))
            self.bot.journal.db.commit()
            ergebnis["melder_log"] = list(self.melder.log)
            return ergebnis
        finally:
            self.bot.journal.db.close()

    def _waechter_nach_tag(self, tag: date, kapital_vor: float) -> None:
        """Ungewoehnlicher Verlust (S12): Einzeltrade > 2 x geplantes Risiko oder Tagesverlust ab 2/3 des Limits -> Pause am
        naechsten Tag (keine neuen Kaeufe) und Meldung ins lokale Log."""
        gruende = []
        for h in self.erg.handel:
            if h.ergebnis < 0 and h.risiko_usd > 0 and kapital_vor > 0:
                gruende += [f"{h.symbol}: {g}" for g in pruefe_einzelverlust(-h.ergebnis / kapital_vor, h.risiko_usd / kapital_vor)]
        if kapital_vor > 0 and 1 - self.z.kapital / kapital_vor >= LIMITS[self.variante].tagesverlust * 2 / 3:
            gruende.append("Tagesverlust ueber 2/3 des Limits")
        self.z.waechter_pause = gruende
        if gruende:
            self.hinweise.append("Waechter: " + "; ".join(gruende) + " -> Pause fuer neue Kaeufe am naechsten Handelstag")
            self.bot._melde("WAECHTER: " + "; ".join(gruende), minute_utc(tag, 16 * 60))


AKTIVE_VARIANTEN = ("S04", "S05")      # erweiterbar um weitere REGISTRIERTE Swing-Varianten (nur Liste, kein Code)


def baue_strategie(kalender: Kalender, variante_id: str = VARIANTE_ID):
    """Registrierte Variante mit der VORAB festgelegten Grundeinstellung (keine Einstellung auf Daten): S05 ausbruch_tage 50,
    stop_atr 3,0; S04 rsi_schwelle 10, stop_atr 3,0. Die Fingerabdruecke stehen im Register, `strategie_varianten.py` bleibt
    unveraendert. Nur Swing-Varianten ohne Chancen-Tabelle sind fuer den Probelauf vorgesehen."""
    v = VARIANTEN[variante_id]
    if v.haltedauer != "swing" or v.chancen_tabelle:
        raise PaperFehler(f"{variante_id}: nur Swing-Varianten ohne Chancen-Tabelle sind fuer den Probelauf vorgesehen")
    return v.baue({}, termine=kalender)
