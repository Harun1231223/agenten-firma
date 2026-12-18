"""Tests der Handy-Meldungen des Paper-Probelaufs. KEIN echtes Senden: nur ein Fake-Sender (und unter pytest sperrt der
Standard-Sender ohnehin). Synthetische Daten wie in test_paper.py."""
from __future__ import annotations

import json
import sqlite3
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_paper import ENTSCHEIDUNG, LETZTER_TAG, ZWEI, abend, mk, store, zm_hilfen  # noqa: E402,F401
from tradingbot.melder import nachricht_sauber
from tradingbot.paper_melder import PaperMeldungen, ntfy_senden

TOPIC = "geheim-" + "t" * 40


class Fake:
    def __init__(self, fehler=False):
        self.gesendet: list[tuple] = []
        self.fehler = fehler

    def __call__(self, topic, titel, text, prio, tags):
        if self.fehler:
            raise ConnectionError("kein Netz " + topic)       # Topic im Fehlertext: darf nie im Log landen
        self.gesendet.append((topic, titel, text, prio, tags))


def mit_melder(b, fake=None, topic=TOPIC):
    f = fake or Fake()
    b._meldungen = PaperMeldungen(b.basis, b.env, sender=f, topic=topic)
    return f


def alle_dateitexte(b) -> str:
    t = ""
    for p in b.basis.rglob("*"):
        if p.is_file() and p.suffix in (".log", ".json", ".txt"):
            t += p.read_text(encoding="utf-8", errors="replace")
    return t


# ---------------------------------------------------------------------------------------------- Senden nur mit Topic
def test_ohne_topic_wird_nie_gesendet(tmp_path, store):
    b = mk(tmp_path, store)
    f = mit_melder(b, topic=None)
    b.lauf(abend(LETZTER_TAG))
    assert f.gesendet == []
    assert not b.meldungen.aktiv()


def test_zu_kurzes_topic_wird_nicht_benutzt(tmp_path, store):
    b = mk(tmp_path, store)
    f = mit_melder(b, topic="kurz")
    assert not b.meldungen.senden("k1", "Paper S05 - Test", "Test") and f.gesendet == []


def test_mit_topic_wird_gesendet_und_topic_kommt_aus_env_datei(tmp_path, store):
    b = mk(tmp_path, store)
    b.env.write_text(f"NTFY_TOPIC={TOPIC}\n", encoding="utf-8")
    f = Fake()
    b._meldungen = PaperMeldungen(b.basis, b.env, sender=f)
    assert b.meldungen.senden("k1", "Paper S05 - Test", "Test") and f.gesendet[0][0] == TOPIC


def test_standard_sender_sendet_unter_pytest_nie_echt():
    with pytest.raises(RuntimeError):
        ntfy_senden(TOPIC, "t", "x", "default", "")


# ---------------------------------------------------------------------------------------------- Keine Geheimnisse
def test_topic_nie_in_logs_dateien_ausgaben_und_dashboard(tmp_path, store, capfd):
    b = mk(tmp_path, store, konten=ZWEI)
    f = Fake(fehler=True)                                      # Fehlertext enthaelt das Topic
    mit_melder(b, f)
    b.lauf(abend(LETZTER_TAG))
    print(b.status_text())
    b.testmeldung()
    out = capfd.readouterr()
    assert TOPIC not in out.out + out.err
    assert TOPIC not in alle_dateitexte(b)
    assert TOPIC not in b.dashboard_json.read_text(encoding="utf-8")
    assert "melder.log" and (b.basis / "melder.log").exists()


# ---------------------------------------------------------------------------------------------- Sendefehler
def test_sendefehler_haelt_den_lauf_nicht_an_und_wird_nachgesendet(tmp_path, store):
    (tmp_path / "ok").mkdir()
    (tmp_path / "kaputt").mkdir()
    ok, kaputt = mk(tmp_path / "ok", store), mk(tmp_path / "kaputt", store)
    mit_melder(ok)
    fk = Fake(fehler=True)
    mit_melder(kaputt, fk)
    r = kaputt.lauf(abend(LETZTER_TAG))
    ok.lauf(abend(LETZTER_TAG))
    assert r["fehler"] is None and len(r["verarbeitet"]) > 5
    c1, c2 = sqlite3.connect(ok.db), sqlite3.connect(kaputt.db)
    assert c1.execute("SELECT * FROM tageslauf").fetchall()[0][:2] and \
        c1.execute("SELECT tag,kapital FROM tageslauf").fetchall() == c2.execute("SELECT tag,kapital FROM tageslauf").fetchall()
    c1.close(); c2.close()
    log = (kaputt.basis / "melder.log").read_text(encoding="utf-8")
    assert "fehlgeschlagen (ConnectionError)" in log
    offen = json.loads((kaputt.basis / "meldungen.json").read_text(encoding="utf-8"))["offen"]
    assert offen
    # Netz wieder da: naechster Start sendet nach, nichts doppelt
    f2 = Fake()
    mit_melder(kaputt, f2)
    kaputt.meldungen.nachsenden()
    assert len(f2.gesendet) == len(offen)
    kaputt.meldungen.nachsenden()
    assert len(f2.gesendet) == len(offen)


def test_sender_der_unerwartet_abstuerzt_stoert_nichts(tmp_path, store):
    b = mk(tmp_path, store)
    def boese(*a):
        raise MemoryError("boese")
    b._meldungen = PaperMeldungen(b.basis, b.env, sender=boese, topic=TOPIC)
    assert b.lauf(abend(LETZTER_TAG))["fehler"] is None


# ---------------------------------------------------------------------------------------------- Doppelstart
def test_doppelstart_keine_doppelten_meldungen(tmp_path, store):
    b = mit_b = mk(tmp_path, store)
    f = mit_melder(b)
    b.lauf(abend(date(2027, 1, 8)))
    n = len(f.gesendet)
    assert n > 0
    b.lauf(abend(date(2027, 1, 8)))
    assert len(f.gesendet) == n
    # auch derselbe Schluessel direkt zweimal
    assert b.meldungen.senden("x|1", "Paper S05 - A", "Text") and not b.meldungen.senden("x|1", "Paper S05 - A", "Text")
    # frische Instanz (neuer Prozess) kennt die gesendeten Schluessel aus der Datei
    f2 = Fake()
    b._meldungen = PaperMeldungen(b.basis, b.env, sender=f2, topic=TOPIC)
    assert not b.meldungen.senden("x|1", "Paper S05 - A", "Text") and f2.gesendet == []


# ---------------------------------------------------------------------------------------------- Inhalt
def test_verkauf_meldung_mit_ergebnis_in_prozent_ohne_betrag(tmp_path, store):
    from tradingbot.paper_melder import text_trade
    b = mk(tmp_path, store)
    f = mit_melder(b)
    c = sqlite3.connect(b.db)
    for rt, preis, erg in (("kauf", 100.0, None), ("verkauf", 104.0, 380.0)):
        c.execute("INSERT INTO trades (zeit,symbol,richtung,menge,preis,gebuehr,slippage_bp,begruendung,signal_werte,modus,variante,"
                  "halal_status,limit_pruefungen,ergebnis) VALUES ('2027-01-05T15:00:00','AAA',?,100,?,0,5,'Stop 3 x ATR','{}',"
                  "'paper','swing','erlaubt','[]',?)", (rt, preis, erg))
    c.commit()
    c.close()
    t = b._trades_neu("S05", 0)
    assert abs(t[1]["pct"] - 3.8) < 1e-9
    for x in t:
        b._m(f"S05|trade|{x['id']}", "S05", "Kauf" if x["richtung"] == "kauf" else "Verkauf", text_trade(x))
    verk = [m for m in f.gesendet if m[1] == "Paper S05 - Verkauf"][0][2]
    assert verk.startswith("VERKAUF AAA x100 Kurs 104.00") and "Ergebnis +3.80 %" in verk and "Grund: Stop 3 x ATR" in verk
    assert "$" not in verk and nachricht_sauber(verk)


def test_unsaubere_nachricht_wird_nicht_gesendet(tmp_path, store):
    b = mk(tmp_path, store)
    f = mit_melder(b)
    assert not b.meldungen.senden("u1", "Paper S05 - Test", "Gewinn 120 $")
    assert f.gesendet == [] and "NICHT GESENDET" in (b.basis / "melder.log").read_text(encoding="utf-8")


def _tagesweise(b, bis):
    from tradingbot.zeit import naechster_handelstag
    d = ENTSCHEIDUNG
    while d <= bis:
        b.lauf(abend(d))
        d = naechster_handelstag(d)


def test_inhalt_trades_tagesende_und_kennzeichnung(tmp_path, store):
    b = mk(tmp_path, store, konten=ZWEI)
    f = mit_melder(b)
    _tagesweise(b, LETZTER_TAG)
    titel = [m[1] for m in f.gesendet]
    assert all(t.startswith("Paper S04") or t.startswith("Paper S05") for t in titel)
    assert any(t.startswith("Paper S04 - Kauf") for t in titel) or any(t.startswith("Paper S05 - Kauf") for t in titel)
    kauf = next(m for m in f.gesendet if " - Kauf" in m[1])
    assert kauf[2].startswith("KAUF ") and " x" in kauf[2] and " Kurs " in kauf[2] and "Grund:" in kauf[2] and "Spielgeld" in kauf[2]
    tag = [m for m in f.gesendet if "Tagesende" in m[1]]
    assert {m[1] for m in tag} == {"Paper S04 - Tagesende", "Paper S05 - Tagesende"} or len(tag) > 5
    t = tag[0][2]
    for wort in ("Tag ", "seit Start", "Positionen:", "Abstand zum Not-Stopp", "Prozentpunkte"):
        assert wort in t, wort
    # Verkaeufe und Kaeufe gehen je Konto: Anzahl Kauf-Meldungen = Kaeufe im Journal
    for v in ZWEI:
        c = sqlite3.connect(b.db_von(v))
        n_k = c.execute("SELECT COUNT(*) FROM trades WHERE richtung='kauf'").fetchone()[0]
        n_v = c.execute("SELECT COUNT(*) FROM trades WHERE richtung='verkauf'").fetchone()[0]
        c.close()
        assert sum(1 for m in f.gesendet if m[1] == f"Paper {v} - Kauf") == n_k
        assert sum(1 for m in f.gesendet if m[1] == f"Paper {v} - Verkauf") == n_v
    # nie Betraege/Kontodaten: jede Nachricht besteht die Pruefung aus melder.py (unveraendert) und hat kein Dollarzeichen
    for m in f.gesendet:
        assert nachricht_sauber(m[1]) and nachricht_sauber(m[2]), m
        assert "$" not in m[2] and "USD" not in m[2] and "Kontostand" not in m[2]


def test_nachgeholte_tage_werden_gesammelt(tmp_path, store):
    b = mk(tmp_path, store, konten=ZWEI)
    f = mit_melder(b)
    b.lauf(abend(LETZTER_TAG))                                   # alle Tage auf einmal = nachgeholt bis auf den letzten
    for v in ZWEI:
        sammel = [m for m in f.gesendet if m[1] == f"Paper {v} - nachgeholt"]
        assert len(sammel) == 1 and "nachgeholt:" in sammel[0][2] and "Abstand zum Not-Stopp" in sammel[0][2]
    assert all("Tagesende" not in m[1] or "nachgeholt" not in m[1] for m in f.gesendet)
    # keine Flut: weit weniger Nachrichten als Handelstage
    assert len(f.gesendet) < 12


# ---------------------------------------------------------------------------------------------- Warnungen
def test_warnung_stop_datei(tmp_path, store):
    b = mk(tmp_path, store)
    f = mit_melder(b)
    b.stop.write_text("")
    b.lauf(abend(LETZTER_TAG))
    w = [m for m in f.gesendet if "WARNUNG" in m[1] and "STOP-Datei" in m[2]]
    assert w and all(m[3] == "high" for m in w)


def test_warnung_not_stopp_urgent_nur_fuer_das_konto(tmp_path, store):
    b = mk(tmp_path, store, konten=ZWEI)
    f = mit_melder(b)
    b.notstopp_von("S04").write_text(json.dumps({"grund": "Test"}))
    b.lauf(abend(LETZTER_TAG))
    w = [m for m in f.gesendet if "NOT-STOPP" in m[2]]
    assert w and all(m[3] == "urgent" and m[1].startswith("Paper S04") for m in w)


def test_warnung_halal_fehler(tmp_path, store):
    from tradingbot.paper_halal import HalalAktualisierungFehler
    from test_paper import FakeHalal, SYMBOLE
    from tradingbot.zm_halal import test_historie

    class Kaputt(FakeHalal):
        def aktualisieren(self, bis_tag):
            raise HalalAktualisierungFehler("Index fehlt")
    b = mk(tmp_path, store, halal=Kaputt(test_historie(SYMBOLE, date(2025, 1, 1), date(2027, 6, 1))))
    f = mit_melder(b)
    b.lauf(abend(LETZTER_TAG))
    assert any("Halal-Fehler" in m[2] and m[3] == "high" for m in f.gesendet)


def test_warnung_tag_abgelehnt(tmp_path, store):
    b = mk(tmp_path, store)
    f = mit_melder(b)
    sp = zm_hilfen.Speicher(b.kurse_basis)
    sp._min_db("SPY", False).execute("DELETE FROM m WHERE tag='2026-12-17'")
    sp._min_db("SPY", False).commit()
    sp.schliessen()
    b.lauf(abend(ENTSCHEIDUNG))
    b.lauf(abend(ENTSCHEIDUNG))                                  # zweiter Versuch: gleiche Warnung nicht nochmal
    w = [m for m in f.gesendet if "abgelehnt" in m[2]]
    assert len(w) == 1 and w[0][3] == "high" and w[0][1].startswith("Paper S05 - WARNUNG")


def test_warnung_absturz_und_paper_lauf_befehl(tmp_path, store, monkeypatch, capsys):
    b = mk(tmp_path, store)
    f = mit_melder(b)
    import paper_lauf
    monkeypatch.setattr(paper_lauf, "Betrieb", lambda: b)
    monkeypatch.setattr(b, "eingerichtet", lambda *a: (_ for _ in ()).throw(ValueError("kaputt")))
    assert paper_lauf.main([]) == 1
    assert any("Absturz" in m[2] and m[3] == "urgent" for m in f.gesendet)


# ---------------------------------------------------------------------------------------------- Testmeldung
def test_testmeldung_genau_eine_nachricht(tmp_path, store, monkeypatch, capsys):
    b = mk(tmp_path, store)
    f = mit_melder(b)
    import paper_lauf
    monkeypatch.setattr(paper_lauf, "Betrieb", lambda: b)
    assert paper_lauf.main(["testmeldung"]) == 0
    assert len(f.gesendet) == 1 and f.gesendet[0][2] == "Paper-Probelauf: Meldungen aktiv"
    assert TOPIC not in capsys.readouterr().out


def test_testmeldung_ohne_topic_meldet_fehlschlag(tmp_path, store, monkeypatch, capsys):
    b = mk(tmp_path, store)
    mit_melder(b, topic=None)
    import paper_lauf
    monkeypatch.setattr(paper_lauf, "Betrieb", lambda: b)
    assert paper_lauf.main(["testmeldung"]) == 1


# ---------------------------------------------------------------------------------------------- Dashboard-Status
def test_dashboard_status_je_konto(tmp_path, store):
    b = mk(tmp_path, store, konten=ZWEI)
    mit_melder(b)
    b.lauf(abend(LETZTER_TAG))
    st = {k["id"]: k for k in json.loads(b.dashboard_json.read_text(encoding="utf-8"))["paperKonten"]}
    assert st["S04"]["status"] == "laeuft" and st["S05"]["status"] == "laeuft"
    b.stop.write_text("")
    b.notstopp_von("S04").write_text(json.dumps({"grund": "Test"}))
    b.dashboard_schreiben()
    st = {k["id"]: k for k in json.loads(b.dashboard_json.read_text(encoding="utf-8"))["paperKonten"]}
    assert st["S04"]["status"] == "notstopp" and "Not-Stopp" in st["S04"]["statusGrund"]
    assert st["S05"]["status"] == "gesperrt" and "STOP-Datei" in st["S05"]["statusGrund"]
    for k in st.values():
        assert "$" not in (k.get("statusGrund") or "")

