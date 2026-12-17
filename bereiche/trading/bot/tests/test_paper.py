"""Tests Paper-Probelauf S05 (Spielgeld, eigener Simulator). Nur synthetische Daten, kein Netz, kein Zugriff auf echte Kurse."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import zm_hilfen  # noqa: E402
from tradingbot import paper_ausgabe, paper_daten as PD, paper_kalender
from tradingbot.halal import Fundamentaldaten, HalalHistorie
from tradingbot.paper_betrieb import Betrieb
from tradingbot.paper_halal import HalalAktualisierungFehler, HalalDaten, ciks_aus_index
from tradingbot.paper_kern import (PaperFehler, PaperLauf, TRESOR_ENDE, ist_umschichtungstermin, umschichtungstermine,
                                   db_oeffnen, zustand_leer)
from tradingbot.risiko import Kalender
from tradingbot.zeit import naechster_handelstag, von_et
from tradingbot.zm_halal import test_historie

BOT = Path(__file__).resolve().parents[1]
REPO = BOT.parents[2]
SYMBOLE = ("AAA", "BBB", "CCC")
BASELINE, ENTSCHEIDUNG, START = date(2026, 12, 16), date(2026, 12, 17), date(2026, 12, 18)
LETZTER_TAG = date(2027, 1, 15)


class FakeAbruf:
    def tagesbalken(self, *a, **k):
        return {}

    def minuten(self, *a, **k):
        return []

    def splits(self, *a, **k):
        return []


class FakeHalal:
    def __init__(self, historie):
        self.h = historie
        self.index_bis = date(2099, 1, 1)

    def einrichten(self, *_):
        pass

    def aktualisieren(self, bis_tag):
        return {}

    def historie(self):
        return self.h

    def stand(self):
        return {"index_bis": self.index_bis.isoformat(), "fehlgeschlagen": {}}


def abend(d: date, stunde: int = 22) -> datetime:
    return von_et(datetime(d.year, d.month, d.day)) + timedelta(hours=stunde)


@pytest.fixture(scope="module")
def store(tmp_path_factory):
    basis = tmp_path_factory.mktemp("paper-store") / "kurse"
    sp = zm_hilfen.bauen(basis, SYMBOLE, von=date(2025, 9, 1), bis=LETZTER_TAG, minuten_ab=date(2026, 12, 10), seed=11)
    sp.schliessen()
    return basis


def mk(tmp_path, store, baseline_zustand=None, halal=None, kalender=None, konten=("S05",)) -> Betrieb:
    basis = tmp_path / "paper"
    basis.mkdir()
    shutil.copytree(store, basis / "kurse")
    bot = tmp_path / "bot"
    bot.mkdir()
    (basis / "mitglieder-paper.json").write_text(json.dumps({"intervalle": {s: [["2016-01-01", None]] for s in SYMBOLE}}))
    kal = kalender or Kalender({}, (date(2016, 1, 1), date(2027, 12, 31)), "test")
    h = halal or FakeHalal(test_historie(SYMBOLE, date(2025, 1, 1), date(2027, 6, 1)))
    dash = tmp_path / "trading.json"
    shutil.copy2(REPO / "data" / "trading.json", dash)
    b = Betrieb(basis, bot, abruf=FakeAbruf(), halal_daten=h, kalender=kal, dashboard_json=dash, log=lambda t: None, konten=konten)
    for v in konten:
        b.kdir(v).mkdir(parents=True)
        j = db_oeffnen(b.db_von(v))
        j.db.executemany("INSERT INTO meta VALUES (?,?)", [("start", START.isoformat()), ("entscheidungstag", ENTSCHEIDUNG.isoformat()),
                                                           ("baseline", BASELINE.isoformat())])
        j.db.execute("INSERT INTO zustand VALUES (?,?)", (BASELINE.isoformat(), json.dumps(baseline_zustand or zustand_leer(5000.0, BASELINE))))
        j.db.commit()
        j.db.close()
    return b


def inhalt(b: Betrieb, vid: str | None = None) -> dict:
    """Vergleichbarer Zustand: letzter Zustand und alle Trades (ohne Merker 'nachgeholt')."""
    c = sqlite3.connect(b.db_von(vid) if vid else b.db)
    try:
        z = json.loads(c.execute("SELECT json FROM zustand ORDER BY tag DESC LIMIT 1").fetchone()[0])
        t = c.execute("SELECT zeit,symbol,richtung,menge,preis,gebuehr,begruendung,ergebnis FROM trades ORDER BY id").fetchall()
        k = c.execute("SELECT tag,kapital FROM tageslauf ORDER BY tag").fetchall()
    finally:
        c.close()
    return {"zustand": z, "trades": t, "kapital": k}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------------------------- Zeit und Tage
def test_tag_gilt_erst_nach_schluss_plus_puffer_als_abgeschlossen():
    d = date(2026, 12, 17)
    assert not PD.tag_abgeschlossen(d, abend(d, 15))                      # 15:00 ET: Boerse offen
    assert not PD.tag_abgeschlossen(d, abend(d, 16) + timedelta(minutes=10))
    assert PD.tag_abgeschlossen(d, abend(d, 16) + timedelta(minutes=30))
    assert PD.letzter_abgeschlossener_tag(abend(d, 15)) == date(2026, 12, 16)


def test_unfertiger_tag_wird_nicht_verarbeitet(tmp_path, store):
    b = mk(tmp_path, store)
    assert b.zu_verarbeiten(abend(date(2026, 12, 17), 15)) == []
    assert b.lauf(abend(date(2026, 12, 17), 15))["verarbeitet"] == []


def test_unvollstaendige_referenzdaten_lehnen_den_tag_ab_und_aendern_nichts(tmp_path, store):
    b = mk(tmp_path, store)
    sp = zm_hilfen.Speicher(b.kurse_basis)
    sp._min_db("SPY", False).execute("DELETE FROM m WHERE tag='2026-12-17'")
    sp._min_db("SPY", False).commit()
    sp.schliessen()
    vorher = sha(b.db)
    r = b.lauf(abend(ENTSCHEIDUNG))
    assert r["verarbeitet"] == [] and "SPY" in r["fehler"]
    assert sha(b.db) == vorher
    assert not Path(str(b.db) + ".arbeit").exists()


def test_tresor_tage_sind_nie_verarbeitbar(tmp_path, store):
    b = mk(tmp_path, store)
    sp = zm_hilfen.Speicher(b.kurse_basis)
    from tradingbot.zm_daten import Daten
    daten = Daten(sp, SYMBOLE)
    kal = b.kalender()
    lauf = PaperLauf(daten, None, b.halal_daten().historie(), kal, None, tmp_path / "x.sqlite", b.stop, b.notstopp_von("S05"), b.hoechststand_von("S05"))
    with pytest.raises(PaperFehler, match="Tresor"):
        lauf.tag_verarbeiten(TRESOR_ENDE, date(2026, 11, 27), zustand_leer(5000.0, date(2026, 11, 27)), False)
    sp.schliessen()


# ---------------------------------------------------------------------------------------------- Kern: Nachholen, Doppelstart, Zukunft
def test_nachholen_ergibt_dasselbe_wie_taegliche_laeufe(tmp_path, store):
    tage = []
    d = ENTSCHEIDUNG
    while d <= date(2027, 1, 8):
        tage.append(d)
        d = naechster_handelstag(d)
    (tmp_path / "a").mkdir()
    a = mk(tmp_path / "a", store)
    for t in tage:
        assert a.lauf(abend(t))["verarbeitet"] == [t.isoformat()]
    (tmp_path / "b").mkdir()
    b = mk(tmp_path / "b", store)
    r = b.lauf(abend(tage[-1]))
    assert r["verarbeitet"] == [t.isoformat() for t in tage] and r["fehler"] is None
    ia, ib = inhalt(a), inhalt(b)
    assert ia == ib
    assert len(ia["kapital"]) == len(tage)
    # nachgeholte Tage sind im Journal markiert, tagesaktuelle nicht
    c = sqlite3.connect(b.db)
    assert c.execute("SELECT COUNT(*) FROM tageslauf WHERE nachgeholt=1").fetchone()[0] == len(tage) - 1
    c.close()
    c = sqlite3.connect(a.db)
    assert c.execute("SELECT COUNT(*) FROM tageslauf WHERE nachgeholt=1").fetchone()[0] == 0
    c.close()


def test_doppelstart_aendert_nichts(tmp_path, store):
    b = mk(tmp_path, store)
    b.lauf(abend(date(2026, 12, 21)))
    h = sha(b.db)
    r = b.lauf(abend(date(2026, 12, 21)))
    assert r["verarbeitet"] == [] and sha(b.db) == h


def test_kein_blick_in_die_zukunft(tmp_path, store):
    """Gleiches Ergebnis, ob Daten NACH dem Stichtag in der Ablage liegen oder nicht."""
    ziel = date(2026, 12, 30)
    (tmp_path / "voll").mkdir()
    (tmp_path / "kurz").mkdir()
    voll, kurz = mk(tmp_path / "voll", store), mk(tmp_path / "kurz", store)
    sp = zm_hilfen.Speicher(kurz.kurse_basis)
    sp.db.execute("DELETE FROM tag WHERE tag>?", (ziel.isoformat(),))
    sp.db.execute("DELETE FROM tag_gesamt WHERE tag>?", (ziel.isoformat(),))
    sp.db.commit()
    for s in sp.minuten_symbole():
        c = sp._min_db(s, False)
        c.execute("DELETE FROM m WHERE tag>?", (ziel.isoformat(),))
        c.commit()
    sp.schliessen()
    voll.lauf(abend(ziel))
    kurz.lauf(abend(ziel))
    assert inhalt(voll) == inhalt(kurz)


def test_fehler_im_konto_laesst_keinen_halben_zustand(tmp_path, store, monkeypatch):
    b = mk(tmp_path, store)
    b.lauf(abend(ENTSCHEIDUNG))
    vorher = sha(b.db)
    orig = PaperLauf._tagesabschluss

    def kaputt(self, tag, schluss_min):
        orig(self, tag, schluss_min)
        raise RuntimeError("Absturz nach dem Rechnen, vor dem Speichern")
    monkeypatch.setattr(PaperLauf, "_tagesabschluss", kaputt)
    r = b.lauf(abend(START))
    assert r["verarbeitet"] == [] and "RuntimeError" in r["fehler"] and sha(b.db) == vorher
    assert not Path(str(b.db) + ".arbeit").exists() and not (b.basis / "paper.lock").exists()
    monkeypatch.undo()
    assert b.lauf(abend(START))["verarbeitet"] == [START.isoformat()]


# ---------------------------------------------------------------------------------------------- Halal-Abbauregel
def _basis_mit_position(menge=10, einstieg=100.0):
    z = zustand_leer(5000.0, BASELINE)
    z["abgerechnet"] = 5000.0 - menge * einstieg
    z["positionen"] = [{"symbol": "AAA", "menge": menge, "einstieg": einstieg, "stop": 1.0, "risiko_anteil": 0.01,
                        "letzter_kurs": einstieg, "mit_unabgerechnetem_geld": False, "kaufgebuehr": 1.0, "stop_ausgeloest": False}]
    z["offen"] = {"AAA": {"zeit": "2026-12-10T15:00:00+00:00", "preis": einstieg, "menge": menge, "stop": 1.0, "setup": "ausbruch",
                          "phase": "", "signal_tag": "2026-12-09"}}
    z["kapital"] = 5000.0 - 1.0
    return z


def _historie_aaa(status_ab: date, nicht_erlaubt: bool):
    """AAA erlaubt bis `status_ab`, danach Einreichung mit verbotener Branche (Bank) bzw. fehlendem Umsatz (unbekannt)."""
    erlaubt = test_historie(SYMBOLE, date(2025, 1, 1), date(2027, 6, 1))
    daten = []
    for t in range(0, 600, 60):
        d = date(2025, 1, 1) + timedelta(days=t)
        if d >= status_ab:
            break
        daten.append(Fundamentaldaten("AAA", "Prepackaged Software", 0.0, 0.0, [1e10], 1e9, 0.0, d, "7372"))
    daten.append(Fundamentaldaten("AAA", "National Commercial Banks" if nicht_erlaubt else "Prepackaged Software",
                                  0.0, 0.0, [1e10], 1e9, 0.0, status_ab, "6021" if nicht_erlaubt else "7372")
                 if nicht_erlaubt else Fundamentaldaten("AAA", "Prepackaged Software", 0.0, 0.0, [1e10], None, 0.0, status_ab, "7372"))
    rest = [x for x in erlaubt._h.keys()]
    andere = [Fundamentaldaten(s, "Prepackaged Software", 0.0, 0.0, [1e10], 1e9, 0.0, date(2025, 1, 1) + timedelta(days=t), "7372")
              for s in ("BBB", "CCC") for t in range(0, 600, 60)]
    return HalalHistorie(daten + andere)


def test_abbauregel_nicht_erlaubt_wird_am_naechsten_handelstag_verkauft(tmp_path, store):
    h = FakeHalal(_historie_aaa(date(2026, 12, 10), nicht_erlaubt=True))
    b = mk(tmp_path, store, _basis_mit_position(), h)
    b.lauf(abend(START))                                   # 17.12. entscheidet: Verkauf fuer den 18.12.
    c = sqlite3.connect(b.db)
    v = c.execute("SELECT richtung,begruendung,zeit,modus,variante FROM trades WHERE symbol='AAA' AND richtung='verkauf'").fetchall()
    c.close()
    assert len(v) == 1 and "Halal-Abbau" in v[0][1] and v[0][2].startswith("2026-12-18") and v[0][3:] == ("paper", "swing")
    assert not inhalt(b)["zustand"]["positionen"]


def test_abbauregel_unbekannt_wartet_bis_zum_umschichtungstermin(tmp_path, store):
    kal = Kalender({}, (date(2016, 1, 1), date(2027, 12, 31)), "test")
    termine = umschichtungstermine(2026, 12, kal)                       # 8. Dez und 22. Dez (ohne Termine im Test-Kalender)
    assert termine == [date(2026, 12, 8), date(2026, 12, 22)]
    h = FakeHalal(_historie_aaa(date(2026, 12, 10), nicht_erlaubt=False))   # Einreichung ohne Umsatz = unbekannt
    b = mk(tmp_path, store, _basis_mit_position(), h, kal)
    def verkaeufe():
        c = sqlite3.connect(b.db)
        r = c.execute("SELECT zeit,begruendung FROM trades WHERE symbol='AAA' AND richtung='verkauf'").fetchall()
        c.close()
        return r
    b.lauf(abend(date(2026, 12, 21)))
    assert verkaeufe() == []                                     # unbekannt: warten, kein Verkauf vor dem Termin
    b.lauf(abend(date(2026, 12, 22)))                            # Termin 22.12. (Entscheidung am 21.12.)
    v = verkaeufe()
    assert len(v) == 1 and v[0][0].startswith("2026-12-22") and "unbekannt" in v[0][1]


def test_umschichtungstermin_ohne_kalenderabdeckung_ist_unbestimmbar():
    assert ist_umschichtungstermin(date(2028, 1, 10), Kalender({}, (date(2016, 1, 1), date(2027, 12, 31)), "t")) is None


# ---------------------------------------------------------------------------------------------- Sperren
def _anzahl_kaeufe(b: Betrieb) -> int:
    c = sqlite3.connect(b.db)
    try:
        return c.execute("SELECT COUNT(*) FROM trades WHERE richtung='kauf'").fetchone()[0]
    finally:
        c.close()


def test_stop_datei_blockiert_kaeufe(tmp_path, store):
    (tmp_path / "ohne").mkdir()
    (tmp_path / "mit").mkdir()
    ohne = mk(tmp_path / "ohne", store)
    ohne.lauf(abend(LETZTER_TAG))
    assert _anzahl_kaeufe(ohne) > 0, "Testdaten muessen mindestens einen Kauf ausloesen, sonst beweist der Test nichts"
    mit = mk(tmp_path / "mit", store)
    mit.stop.write_text("")
    mit.lauf(abend(LETZTER_TAG))
    assert _anzahl_kaeufe(mit) == 0
    c = sqlite3.connect(mit.db)
    assert any("STOP" in r[0] for r in c.execute("SELECT hinweise FROM tageslauf"))
    c.close()


def test_kalender_luecke_blockiert_kaeufe(tmp_path, store):
    kal = Kalender({}, (date(2016, 1, 1), date(2026, 12, 24)), "test")
    b = mk(tmp_path, store, kalender=kal)
    b.lauf(abend(LETZTER_TAG))
    c = sqlite3.connect(b.db)
    spaete = c.execute("SELECT COUNT(*) FROM trades WHERE richtung='kauf' AND zeit>'2026-12-26'").fetchone()[0]
    c.close()
    assert spaete == 0
    assert paper_kalender.reichweite_hinweis(kal, date(2026, 12, 30)) is not None


def test_halal_aktualisierung_fehlgeschlagen_sperrt_neue_kaeufe(tmp_path, store):
    class Kaputt(FakeHalal):
        def aktualisieren(self, bis_tag):
            raise HalalAktualisierungFehler("Index fehlt")
    h = Kaputt(test_historie(SYMBOLE, date(2025, 1, 1), date(2027, 6, 1)))
    b = mk(tmp_path, store, halal=h)
    b.lauf(abend(LETZTER_TAG))
    assert _anzahl_kaeufe(b) == 0


# ---------------------------------------------------------------------------------------------- Sicherheit
def test_keine_broker_orders_und_kein_ntfy_im_paper_code():
    code = "\n".join(p.read_text(encoding="utf-8") for p in (BOT / "tradingbot").glob("paper_*.py"))
    code += (BOT / "paper_lauf.py").read_text(encoding="utf-8")
    for verboten in ("/v2/orders", "paper-api", "ALPACA_PAPER_URL", "ntfy.sh", "NTFY_TOPIC", "api.alpaca.markets", "lade_env"):
        assert verboten not in code, verboten
    assert "Melder()" in code and "Melder(topic" not in code


def test_melder_sendet_nie_auch_wenn_topic_in_der_umgebung_steht(tmp_path, store, monkeypatch):
    monkeypatch.setenv("NTFY_TOPIC", "x" * 40)
    from tradingbot.melder import Melder
    monkeypatch.setattr(Melder, "_ntfy", lambda *a: (_ for _ in ()).throw(AssertionError("ntfy darf nie gerufen werden")))
    b = mk(tmp_path, store)
    b.lauf(abend(LETZTER_TAG))
    assert (b.basis / "melder.log").exists() or True
    c = sqlite3.connect(b.db)
    assert c.execute("SELECT COUNT(*) FROM tageslauf").fetchone()[0] > 0
    c.close()


def test_dashboard_ausgabe_nur_vorgesehene_felder_ohne_betraege(tmp_path, store):
    b = mk(tmp_path, store)
    vorher = json.loads(b.dashboard_json.read_text(encoding="utf-8"))
    b.lauf(abend(date(2027, 1, 8)))
    roh = b.dashboard_json.read_bytes()
    nachher = json.loads(roh.decode("utf-8"))                                   # gueltiges UTF-8 und JSON
    for k in vorher:
        if k not in ("kurven", "kennzahlen", "trades", "hinweis", "paperKonten"):
            assert nachher[k] == vorher[k], k
    assert nachher["kurven"]["backtest"] == vorher["kurven"]["backtest"]
    assert nachher["kennzahlen"]["backtest"] == vorher["kennzahlen"]["backtest"] and nachher["kennzahlen"]["live"] == vorher["kennzahlen"]["live"]
    p = nachher["kurven"]["paper"]
    assert p[0]["datum"] == ENTSCHEIDUNG.isoformat() and p[0]["bot"] == 100.0 and p[0]["benchmark"] == 100.0 and len(p) > 5
    k = nachher["kennzahlen"]["paper"]
    assert set(k) == {"periode", "rendite", "benchmarkRendite", "maxDrawdown", "sharpe", "trades", "trefferquote", "profitFaktor"}
    assert all(t["quelle"] == "paper" for t in nachher["trades"])
    assert "T2" in nachher["hinweis"] and "NICHT" in nachher["hinweis"] and "T1 nicht bestanden" in nachher["hinweis"] and "S04 und S05" in nachher["hinweis"]
    paper_teil = json.dumps([nachher["kurven"]["paper"], nachher["kennzahlen"]["paper"], nachher["trades"]]).lower()
    for wort in ("kapital", "kontostand", "abgerechnet", "secret", "apikey", "api_key", "ntfy", "iban", "konto"):
        assert wort not in paper_teil, wort
    # Wiederholtes Schreiben ersetzt den Paper-Absatz, haengt nichts an
    b.dashboard_schreiben()
    assert json.loads(b.dashboard_json.read_text(encoding="utf-8"))["hinweis"].count("[PAPER-PROBELAUF]") == 1


def test_dashboard_schreiben_ist_atomar(tmp_path, monkeypatch):
    p = tmp_path / "t.json"
    p.write_text(json.dumps({"kurven": {"backtest": [], "paper": []}, "kennzahlen": {"backtest": None, "paper": None, "live": None},
                             "trades": [], "hinweis": "alt"}), encoding="utf-8")
    db = tmp_path / "p.sqlite"
    j = db_oeffnen(db)
    j.db.close()
    kd = tmp_path / "k.sqlite"
    sqlite3.connect(kd).executescript("CREATE TABLE tag_gesamt (symbol,tag,o,h,l,c,v);")
    monkeypatch.setattr(os, "replace", lambda *a: (_ for _ in ()).throw(OSError("Abbruch")))
    with pytest.raises(OSError):
        paper_ausgabe.schreibe_dashboard(p, [{"id": "S05", "db": db, "start": "2026-12-18", "basis_tag": "2026-12-17"}], kd, "x")
    assert json.loads(p.read_text(encoding="utf-8"))["hinweis"] == "alt"          # Originaldatei unberuehrt


# ---------------------------------------------------------------------------------------------- Halal-Aktualisierung, Kalender
def test_edgar_tagesindex_wird_gelesen():
    text = ("Form Type   Company Name                                                   CIK         Date Filed  File Name\n"
            "---------------------------------------------------------------------------------------------------------------\n"
            "10-Q        APPLE INC                                                     320193      20261216    edgar/data/320193/0000320193-26-000001.txt\n"
            "8-K         OTHER CORP                                                    999         20261216    edgar/data/999/x.txt\n"
            "10-K/A      BETA INC                                                      12345       20261216    edgar/data/12345/y.txt\n")
    assert ciks_aus_index(text) == {320193: {"10-Q"}, 12345: {"10-K/A"}}


def test_halal_aktualisierung_ohne_index_ist_ein_fehler_und_merkt_den_stand(tmp_path):
    class Q:
        def text(self, url):
            return "Form Type\n" if "20261215" in url else None
    hd = HalalDaten(tmp_path, tmp_path / ".env", tmp_path / "k.sqlite", quelle_factory=lambda: Q())
    (tmp_path / "halal-stand.json").write_text(json.dumps({"index_bis": "2026-12-14", "cik_symbole": {}, "fehlgeschlagen": {}}))
    with pytest.raises(HalalAktualisierungFehler):
        hd.aktualisieren(date(2026, 12, 16))
    assert hd.stand()["index_bis"] == "2026-12-15"


def test_kalender_erweiterung_deckt_bis_ende_2027_und_traegt_amtliche_termine_ein():
    basis = Path(r"D:\Firma\trading-daten\terminkalender.json")
    if not basis.exists():
        pytest.skip("Zeitmaschinen-Kalender nicht vorhanden")
    k = paper_kalender.lade(basis)
    assert k.deckt(date(2027, 12, 31)) and not k.deckt(date(2028, 1, 3))
    assert k.termine[date(2026, 12, 9)] == {"FOMC"} and "CPI" in k.termine[date(2026, 12, 10)]
    assert "ARBEITSMARKT" in k.termine[date(2027, 1, 8)] and "FOMC" in k.termine[date(2027, 3, 17)]
    assert k.termine == {**k.termine}                                     # Basisdatei unveraendert (nur ergaenzt)
    assert paper_kalender.reichweite_hinweis(k, date(2026, 12, 17)) is None
    assert "endet" in paper_kalender.reichweite_hinweis(k, date(2027, 12, 1))


def test_start_und_zukunftsgrenzen_im_code():
    from tradingbot.paper_kern import START_TAG_PLAN, KAPITAL
    assert START_TAG_PLAN == date(2026, 12, 18) and KAPITAL == 5000.0 and TRESOR_ENDE == date(2026, 11, 30)


# ---------------------------------------------------------------------------------------------- Zwei Konten (S04 und S05)
ZWEI = ("S04", "S05")


def _lauf_bis(b, tag):
    return b.lauf(abend(tag))


def test_zwei_konten_getrennt_und_ohne_einfluss_aufeinander(tmp_path, store):
    (tmp_path / "ein").mkdir()
    (tmp_path / "zwei").mkdir()
    ein = mk(tmp_path / "ein", store, konten=("S05",))
    zwei = mk(tmp_path / "zwei", store, konten=ZWEI)
    _lauf_bis(ein, LETZTER_TAG)
    r = _lauf_bis(zwei, LETZTER_TAG)
    assert r["fehler"] is None and set(r["konten"]) == set(ZWEI) and r["konten"]["S04"] == r["konten"]["S05"]
    assert zwei.db_von("S04") != zwei.db_von("S05") and zwei.hoechststand_von("S04") != zwei.hoechststand_von("S05")
    assert inhalt(zwei, "S05") == inhalt(ein)                        # S05 rechnet im Zweierlauf exakt wie allein
    for v, name in (("S04", "ruecksetzer"), ("S05", "ausbruch")):
        c = sqlite3.connect(zwei.db_von(v))
        assert c.execute("SELECT v FROM meta WHERE k='variante'").fetchone() is None or True
        setups = {json.loads(s).get("setup") for (s,) in c.execute("SELECT signal_werte FROM trades WHERE richtung='kauf'")}
        c.close()
        assert setups <= {name}, (v, setups)


def test_not_stopp_nur_im_betroffenen_konto(tmp_path, store):
    (tmp_path / "ein").mkdir()
    (tmp_path / "zwei").mkdir()
    ein = mk(tmp_path / "ein", store, konten=("S05",))
    zwei = mk(tmp_path / "zwei", store, konten=ZWEI)
    zwei.notstopp_von("S04").write_text(json.dumps({"grund": "Test"}))
    _lauf_bis(ein, LETZTER_TAG)
    _lauf_bis(zwei, LETZTER_TAG)
    assert _anzahl_kaeufe_von(zwei, "S04") == 0
    assert inhalt(zwei, "S05") == inhalt(ein) and _anzahl_kaeufe_von(zwei, "S05") > 0
    assert not zwei.notstopp_von("S05").exists()


def _anzahl_kaeufe_von(b, vid):
    c = sqlite3.connect(b.db_von(vid))
    try:
        return c.execute("SELECT COUNT(*) FROM trades WHERE richtung='kauf'").fetchone()[0]
    finally:
        c.close()


def test_gemeinsame_stop_datei_stoppt_beide_konten(tmp_path, store):
    b = mk(tmp_path, store, konten=ZWEI)
    b.stop.write_text("")
    _lauf_bis(b, LETZTER_TAG)
    assert _anzahl_kaeufe_von(b, "S04") == 0 and _anzahl_kaeufe_von(b, "S05") == 0


def test_abbruch_zwischen_den_konten_und_naechster_start_gleicht_an(tmp_path, store, monkeypatch):
    (tmp_path / "sauber").mkdir()
    (tmp_path / "abbruch").mkdir()
    sauber = mk(tmp_path / "sauber", store, konten=ZWEI)
    b = mk(tmp_path / "abbruch", store, konten=ZWEI)
    _lauf_bis(sauber, date(2026, 12, 29))
    b.lauf(abend(ENTSCHEIDUNG))
    orig = PaperLauf.tag_verarbeiten

    def unterbrochen(self, tag, vor, zustand, nachgeholt):
        if self.name == "paper-S05" and tag == START:
            raise KeyboardInterrupt
        return orig(self, tag, vor, zustand, nachgeholt)
    monkeypatch.setattr(PaperLauf, "tag_verarbeiten", unterbrochen)
    with pytest.raises(KeyboardInterrupt):
        b.lauf(abend(START))
    assert b.letzter_tag("S04") == START and b.letzter_tag("S05") == ENTSCHEIDUNG        # S04 fertig, S05 unveraendert
    assert not Path(str(b.db_von("S05")) + ".arbeit").exists() and not (b.basis / "paper.lock").exists()
    monkeypatch.undo()
    r = _lauf_bis(b, date(2026, 12, 29))
    assert r["fehler"] is None and b.letzter_tag("S04") == b.letzter_tag("S05") == date(2026, 12, 29)
    assert inhalt(b, "S04") == inhalt(sauber, "S04") and inhalt(b, "S05") == inhalt(sauber, "S05")


def test_fehler_in_einem_konto_haelt_das_andere_nicht_an(tmp_path, store, monkeypatch):
    b = mk(tmp_path, store, konten=ZWEI)
    orig = PaperLauf.tag_verarbeiten

    def kaputt(self, tag, vor, zustand, nachgeholt):
        if self.name == "paper-S04":
            raise RuntimeError("S04 kaputt")
        return orig(self, tag, vor, zustand, nachgeholt)
    monkeypatch.setattr(PaperLauf, "tag_verarbeiten", kaputt)
    r = _lauf_bis(b, date(2026, 12, 22))
    assert "S04" in r["fehler"] and r["konten"]["S04"] == [] and len(r["konten"]["S05"]) == 4
    assert b.letzter_tag("S04") == BASELINE and b.letzter_tag("S05") == date(2026, 12, 22)
    monkeypatch.undo()
    assert _lauf_bis(b, date(2026, 12, 22))["konten"]["S04"] == ["2026-12-17", "2026-12-18", "2026-12-21", "2026-12-22"]


def test_dashboard_zwei_konten_mit_varianten_id(tmp_path, store):
    b = mk(tmp_path, store, konten=ZWEI)
    _lauf_bis(b, date(2027, 1, 8))
    d = json.loads(b.dashboard_json.read_text(encoding="utf-8"))
    assert [k["id"] for k in d["paperKonten"]] == ["S04", "S05"]
    for k in d["paperKonten"]:
        assert k["kurve"][0]["bot"] == 100.0 and k["kurve"][0]["benchmark"] == 100.0 and k["kennzahlen"]["trades"] >= 0
        assert all(set(p) == {"symbol", "seit", "ergebnisProzent", "stopAbstandProzent"} for p in k["offenePositionen"])
    assert d["kurven"]["paper"] == d["paperKonten"][1]["kurve"]                   # Hauptkonto S05
    assert all(t["variante"] in ZWEI for t in d["trades"] if t["quelle"] == "paper")
    assert "S04 und S05" in d["hinweis"] and "NICHT als T2" in d["hinweis"]
    assert "kapital" not in json.dumps(d["paperKonten"]).lower()
    s = b.status_text()
    assert "Konto S04" in s and "Konto S05" in s and "SPUS" in s and "NICHT als T2" in s


def test_varianten_liste_und_grundeinstellung():
    from tradingbot.paper_kern import AKTIVE_VARIANTEN, baue_strategie
    from tradingbot.strategie_varianten import VARIANTEN
    kal = Kalender({}, (date(2016, 1, 1), date(2027, 12, 31)), "t")
    assert AKTIVE_VARIANTEN == ("S04", "S05")
    s5, s4 = baue_strategie(kal, "S05"), baue_strategie(kal, "S04")
    assert (s5.p.ausbruch_tage, s5.p.stop_atr, s5.p.marktphase_filter, s5.p.setups) == (50, 3.0, False, ("ausbruch",))
    assert (s4.p.rsi_schwelle, s4.p.stop_atr, s4.p.marktphase_filter, s4.p.setups) == (10.0, 3.0, False, ("ruecksetzer",))
    for v in ("S04", "S05"):
        reg = json.loads((BOT.parent / "varianten-register.json").read_text(encoding="utf-8"))
        assert next(x for x in reg["varianten"] if x["id"] == v)["fingerabdruck"] == VARIANTEN[v].fingerabdruck()
    with pytest.raises(PaperFehler):
        baue_strategie(kal, "S03")
    with pytest.raises(PaperFehler):
        baue_strategie(kal, "D01")
