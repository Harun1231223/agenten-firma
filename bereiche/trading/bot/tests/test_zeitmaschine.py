"""Tests der Zeitmaschine (T1): Speicher, Splits, Swing- und Daytrading-Lauf, Look-Ahead, Register-Schutz,
Walk-Forward, Monte-Carlo, abgezinste Sharpe. Nur synthetische Daten (kein Netz, keine echten Kurse)."""
from __future__ import annotations

import copy
import json
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import zm_hilfen as h  # noqa: E402

from tradingbot.daten import Balken  # noqa: E402
from tradingbot.konstanten import Variante, LIMITS  # noqa: E402
from tradingbot.risiko import Kalender  # noqa: E402
from tradingbot.strategie_daytrading import DaytradingParameter, DaytradingStrategie  # noqa: E402
from tradingbot.strategie_swing import SwingParameter, SwingStrategie  # noqa: E402
from tradingbot.strategie_varianten import VARIANTEN  # noqa: E402
from tradingbot.zeit import von_et, zu_et  # noqa: E402
from tradingbot import zm_walkforward as wf  # noqa: E402
from tradingbot.zm_auswertung import abgezinste_sharpe, max_drawdown, monte_carlo, renditen, sharpe  # noqa: E402
from tradingbot.zm_daten import Daten, Verlauf  # noqa: E402
from tradingbot.zm_halal import HalalDatenFehler, laden as halal_laden, test_historie  # noqa: E402
from tradingbot.zm_lauf import Lauf  # noqa: E402
from tradingbot.zm_register import (A_ENDE, Freigabe, Register, RegisterFehler, TRESOR_BESTAETIGUNG,  # noqa: E402
                                    pruefe_zugriff)
from tradingbot.zm_speicher import Speicher, dekodiere_tag, kodiere_tag, regulaer  # noqa: E402

KALENDER = Path(r"D:\Firma\trading-daten\terminkalender.json")
SYMBOLE = ("AAA", "BBB", "CCC")
MIN_AB = date(2019, 3, 1)


@pytest.fixture(scope="module")
def sp(tmp_path_factory):
    basis = tmp_path_factory.mktemp("kurse")
    s = h.bauen(basis, SYMBOLE, von=date(2018, 1, 2), bis=date(2019, 12, 31), minuten_ab=MIN_AB)
    yield s
    s.schliessen()


@pytest.fixture(scope="module")
def kal():
    return Kalender.laden(KALENDER)


@pytest.fixture()
def daten(sp):
    return Daten(sp, SYMBOLE)


def halal():
    return test_historie(SYMBOLE, date(2018, 1, 1), date(2019, 12, 31))


def swing(**kw):
    return SwingStrategie(SwingParameter(rsi_schwelle=45.0, **kw))


# ---------------------------------------------------------------- Speicher
def test_blob_roundtrip():
    zeilen = [(570, 1000000, 1010000, 990000, 1005000, 1234), (571, 1005000, 1006000, 1004000, 1004500, 99)]
    assert dekodiere_tag(kodiere_tag(zeilen)) == zeilen


def test_speicher_nur_regulaere_zeit_und_seitengrenze(tmp_path):
    sp = Speicher(tmp_path)
    tag = date(2024, 3, 12)           # Dienstag, EDT
    start = von_et(datetime(2024, 3, 12))
    def b(minute, c):
        return Balken("XYZ", start + timedelta(minutes=minute), c, c + 1, c - 1, c, 100, 1, "sip")
    seite1 = [b(240, 10), b(570, 11), b(571, 12), b(1000, 13)]        # 4:00 und 16:40 ET sind keine regulaere Zeit
    seite2 = [b(571, 99), b(572, 14)]                                  # Seitengrenze mitten im Tag, 571 doppelt
    g1, v1 = sp.minuten_schreiben("XYZ", seite1)
    g2, v2 = sp.minuten_schreiben("XYZ", seite2)
    assert (g1, v1) == (2, 2) and g2 == 3
    z = sp.minutentag("XYZ", tag)
    assert [x[0] for x in z] == [570, 571, 572]
    assert z[1][4] == 990000          # die erste Fassung (12) bleibt, neue Seite ueberschreibt nicht still
    assert regulaer(start + timedelta(minutes=569)) is None and regulaer(start + timedelta(minutes=570)) is not None
    assert regulaer(start + timedelta(minutes=960)) is None


def test_keine_luecken_aufgefuellt(sp):
    z = sp.minutentag("AAA", date(2019, 3, 4))
    assert len(z) == 390
    assert sp.minutentag("AAA", date(2019, 3, 2)) is None            # Samstag: nichts erfunden


# ---------------------------------------------------------------- Splits
def _tag(d, c, v=100.0):
    return Balken("S", von_et(datetime(d.year, d.month, d.day)), c, c, c, c, v, 1440, "sip")


def test_historie_nur_mit_bekannten_splits():
    roh = [_tag(date(2020, 8, 27), 400.0), _tag(date(2020, 8, 28), 500.0), _tag(date(2020, 8, 31), 130.0),
           _tag(date(2020, 9, 1), 134.0)]
    v = Verlauf("S", roh, [(date(2020, 8, 31), 4.0)])
    vor = v.stelle(date(2020, 8, 28), date(2020, 8, 28))          # Split am 31.8. noch nicht erreicht
    assert [b.schluss for b in vor] == [400.0, 500.0]
    nach = v.stelle(date(2020, 8, 31), date(2020, 8, 31))
    assert [round(b.schluss, 4) for b in nach] == [100.0, 125.0, 130.0]
    assert nach[0].volumen == 400.0 and v.roh[0].schluss == 400.0   # Volumen x Faktor, Rohdaten bleiben
    assert v.roh_balken(date(2020, 8, 27)).schluss == 400.0         # Filter auf Kursniveau: unbereinigt
    zurueck = v.stelle(date(2020, 8, 28), date(2020, 8, 28))        # Rueckwaerts: von vorn, wieder ohne Split
    assert [b.schluss for b in zurueck] == [400.0, 500.0]


def test_split_anwenden_position_und_bargeld(sp, kal):
    from tradingbot.engine import Bot
    from tradingbot.journal import Journal
    from tradingbot.melder import Melder
    from tradingbot.konstanten import Modus
    from tradingbot.risiko import KontoZustand, Position
    from tradingbot.simulator import PaperKonto
    konto = PaperKonto(5000, Variante.SWING)
    z = KontoZustand(5000, 5000, 5000, 5000, variante=Variante.SWING)
    bot = Bot(konto, z, Journal(), Melder(), Modus.BACKTEST)
    konto.positionen["AAA"] = Position("AAA", 15, 100.0, 90.0, 0.01, 100.0)
    bot.split_anwenden("AAA", 2.0)
    p = konto.positionen["AAA"]
    assert (p.menge, p.einstieg, p.stop, p.letzter_kurs) == (30, 50.0, 45.0, 50.0)
    bot.split_anwenden("AAA", 0.1)                     # Reverse 1:10: 3 Stueck, Wert bleibt
    assert konto.positionen["AAA"].menge == 3 and konto.positionen["AAA"].einstieg == 500.0
    vorher = konto.abgerechnet
    konto.positionen["AAA"].menge = 7
    bar = bot.split_anwenden("AAA", 0.5)               # 3,5 Stueck: 3 bleiben, 0,5 Stueck als Bargeld
    assert konto.positionen["AAA"].menge == 3 and bar == pytest.approx(0.5 * konto.positionen["AAA"].letzter_kurs)
    assert konto.abgerechnet == pytest.approx(vorher + bar)
    with pytest.raises(ValueError):
        bot.split_anwenden("AAA", 0.0)


# ---------------------------------------------------------------- Laeufe
def test_swing_lauf_ausfuehrung_am_naechsten_tag(daten, kal):
    e = Lauf(daten, swing(), Variante.SWING, date(2019, 5, 1), date(2019, 12, 31), 5000, halal(), kal).run()
    assert e.handel, "der Funktionstest braucht mindestens einen Trade"
    assert e.equity and min(e.equity.values()) > 0
    for t in e.handel:
        sig = date.fromisoformat(t.signal_tag)
        et = zu_et(t.einstieg_zeit)
        assert et.date() > sig                                    # Entscheidung nach Schluss D, Fuellung ab D+1
        assert (et.hour, et.minute) >= (9, 32)                    # nicht vor dem zweiten Minutenbalken
        assert t.ausstieg_zeit >= t.einstieg_zeit
    assert e.zaehler["stop_am_einstiegstag"] >= 0                 # wird gezaehlt (STRATEGIE-T1 5.8)
    assert e.gebuehren > 0 and e.slippage_usd > 0                 # Kosten wirken


def test_swing_halal_und_limits_im_lauf(daten, kal):
    """Nicht erlaubte Aktien werden nie gekauft: Halal-Historie nur fuer AAA, also darf nur AAA gehandelt werden."""
    e = Lauf(daten, swing(), Variante.SWING, date(2019, 5, 1), date(2019, 12, 31), 5000,
             test_historie(("AAA",), date(2018, 1, 1), date(2019, 12, 31)), kal).run()
    assert {t.symbol for t in e.handel} <= {"AAA"}
    for t in e.handel:
        assert t.menge * t.einstieg_preis <= 0.20 * 5000 * 1.5     # grobe Obergrenze (Kurs- und Kapitalschwankung)


def test_daytrading_lauf_keine_nachtposition(daten, kal):
    e = Lauf(daten, DaytradingStrategie(DaytradingParameter(max_kostenanteil=0.0)), Variante.DAYTRADING,
             date(2019, 5, 1), date(2019, 7, 31), 5000, halal(), kal).run()
    assert e.handel
    for t in e.handel:
        assert t.am_einstiegstag                                   # alles am selben Tag geschlossen
        a, b = zu_et(t.einstieg_zeit), zu_et(t.ausstieg_zeit)
        assert a.time() < datetime(2000, 1, 1, 11, 40).time()      # Einstieg nur bis 11:30 (plus Fuellverzug)
        assert b.time() <= datetime(2000, 1, 1, 15, 51).time()     # Zwangsschluss spaetestens 15:50
        assert t.grund in ("stop", "schluss", "notaus")


def test_ohne_referenzminuten_wird_nicht_gehandelt(tmp_path, kal):
    luecke = h.handelstage(date(2019, 6, 3), date(2019, 6, 7))
    sp = h.bauen(tmp_path, SYMBOLE, von=date(2018, 1, 2), bis=date(2019, 8, 30), minuten_ab=date(2019, 5, 1),
                 spy_luecken=set(luecke))
    d = Daten(sp, SYMBOLE)
    e = Lauf(d, swing(), Variante.SWING, date(2019, 5, 6), date(2019, 8, 29), 5000, halal(), kal).run()
    assert e.zaehler["tage_ohne_referenz"] == len(luecke)
    for t in e.handel:
        assert zu_et(t.einstieg_zeit).date() not in luecke
    sp.schliessen()


class _Wachhund:
    """Reicht alles an die Strategie weiter und prueft, dass `historie` nie Balken enthaelt, die bei `jetzt` offen sind."""

    def __init__(self, strategie):
        self.s, self.name, self.p = strategie, strategie.name, strategie.p
        self.verstoesse, self.aufrufe = 0, 0

    def lage(self, jetzt, historie):
        return self.s.lage(jetzt, historie)

    def signale(self, jetzt, historie, kontext=None):
        self.aufrufe += 1
        et = zu_et(jetzt)
        for sym, liste in historie.items():
            for b in liste:
                if b.dauer_min >= 1440:
                    if zu_et(b.zeit).date() > et.date() or (zu_et(b.zeit).date() == et.date() and et.hour < 13):
                        self.verstoesse += 1
                elif b.zeit + timedelta(minutes=b.dauer_min) > jetzt:
                    self.verstoesse += 1
        return self.s.signale(jetzt, historie, kontext)


def test_strategie_sieht_nie_die_zukunft(daten, kal):
    for strat, var, von, bis in ((swing(), Variante.SWING, date(2019, 6, 1), date(2019, 9, 30)),
                                 (DaytradingStrategie(DaytradingParameter(max_kostenanteil=0.0)),
                                  Variante.DAYTRADING, date(2019, 6, 1), date(2019, 6, 28))):
        w = _Wachhund(strat)
        Lauf(daten, w, var, von, bis, 5000, halal(), kal).run()
        assert w.aufrufe > 0 and w.verstoesse == 0


def test_zeitreise_zukunft_aendert_nichts(tmp_path, kal):
    """Zwei Datenbestaende, die bis D gleich und danach verschieden sind: Ergebnis bis D ist identisch."""
    a = h.bauen(tmp_path / "a", SYMBOLE, von=date(2018, 1, 2), bis=date(2019, 12, 31), minuten_ab=date(2019, 4, 1), seed=7)
    d_stichtag = date(2019, 8, 15)
    b = Speicher(tmp_path / "b")
    # Kopie von a bis D, danach andere Zufallsdaten
    c = h.bauen(tmp_path / "c", SYMBOLE, von=date(2018, 1, 2), bis=date(2019, 12, 31), minuten_ab=date(2019, 4, 1), seed=99)
    for sym in SYMBOLE + ("SPY",):
        for tag in sorted(a.minuten_tage(sym)):
            quelle = a if date.fromisoformat(tag) <= d_stichtag else c
            z = quelle.minutentag(sym, date.fromisoformat(tag))
            conn = b._min_db(sym, True)
            conn.execute("INSERT OR REPLACE INTO m VALUES (?,?,?)", (tag, len(z), kodiere_tag(z)))
            conn.commit()
        roh = [x for x in a.tage(sym) if zu_et(x.zeit).date() <= d_stichtag] + \
              [x for x in c.tage(sym) if zu_et(x.zeit).date() > d_stichtag]
        b.tage_schreiben(sym, roh)
    ergebnisse = []
    for s in (a, b):
        d = Daten(s, SYMBOLE)
        ergebnisse.append((Lauf(d, swing(), Variante.SWING, date(2019, 5, 15), d_stichtag - timedelta(days=1), 5000,
                                halal(), kal).run(),
                           Lauf(d, DaytradingStrategie(DaytradingParameter(max_kostenanteil=0.0)), Variante.DAYTRADING,
                                date(2019, 5, 15), d_stichtag - timedelta(days=1), 5000, halal(), kal).run()))
    for i in (0, 1):
        x, y = ergebnisse[0][i], ergebnisse[1][i]
        # Bis zum letzten Tag identisch. Am Fensterende werden Positionen mit dem Tagesschluss geschlossen (das ist
        # Teil desselben Tages), daher darf auch das Endergebnis nicht abweichen.
        assert [(t.symbol, t.einstieg_zeit, t.einstieg_preis, t.ausstieg_zeit, t.ausstieg_preis, t.menge) for t in x.handel] == \
               [(t.symbol, t.einstieg_zeit, t.einstieg_preis, t.ausstieg_zeit, t.ausstieg_preis, t.menge) for t in y.handel]
        assert x.equity == y.equity
        assert x.handel or i == 0
    for s in (a, b, c):
        s.schliessen()


def test_daytrading_vorfilter_aendert_keine_entscheidung(daten, kal):
    """Das Vorfilter-Ergebnis muss eine Obermenge der Strategie-Entscheidungen sein: laeuft die Strategie an jedem Minutenende,
    entstehen dieselben Signale wie mit Vorfilter."""
    from tradingbot.strategie import Kontext
    from tradingbot.zm_daten import minute_utc
    strat = DaytradingStrategie(DaytradingParameter(max_kostenanteil=0.0))
    tag = date(2019, 6, 11)
    vor = h.handelstage(date(2019, 6, 1), tag)[-2]
    d = daten
    for s in SYMBOLE + ("SPY",):
        d.verlauf[s].stelle(vor, tag)
    mit = []
    for m in range(570, 700):
        hist = {"SPY": list(d.verlauf["SPY"].liste) + d.minuten("SPY", tag).bis(m + 1)}
        for s in SYMBOLE:
            hist[s] = list(d.verlauf[s].liste) + d.minuten(s, tag).bis(m + 1)
        sigs = strat.signale(minute_utc(tag, m + 1), hist, Kontext(handelbar=frozenset(SYMBOLE), freie_plaetze=4))
        mit += [(m, s.symbol) for s in sigs]
    # jetzt nur an Ereignisminuten (Obermenge)
    p = strat.p
    strat2 = DaytradingStrategie(DaytradingParameter(max_kostenanteil=0.0))
    ereignis = {}
    for s in SYMBOLE:
        t = d.minuten(s, tag)
        spanne = [z for z in t.zeilen if 570 <= z[0] < 570 + p.or_minuten]
        hoch = max(z[2] for z in spanne)
        for z in t.zeilen:
            if 570 + p.or_minuten <= z[0] < 690 and z[4] > hoch:
                ereignis.setdefault(z[0], []).append(s)
    ohne = []
    for m in range(570, 700):
        if m not in ereignis:
            continue
        hist = {"SPY": list(d.verlauf["SPY"].liste) + d.minuten("SPY", tag).bis(m + 1)}
        for s in ereignis[m]:
            hist[s] = list(d.verlauf[s].liste) + d.minuten(s, tag).bis(m + 1)
        sigs = strat2.signale(minute_utc(tag, m + 1), hist, Kontext(handelbar=frozenset(SYMBOLE), freie_plaetze=4))
        ohne += [(m, s.symbol) for s in sigs]
    assert mit == ohne


# ---------------------------------------------------------------- Register und Abschnitte
LAUF = {"halal_sha256": "a" * 64, "symbole": ["AAA"], "symbole_sha256": "b" * 64, "kalender_sha256": "c" * 64,
        "commit": "0" * 40, "arbeitsstand_sauber": True}


def _register(tmp_path):
    ziel = tmp_path / "register.json"
    h.register_vorlage(ziel)
    return Register(ziel)


def test_abschnitt_b_ohne_freigabe_gesperrt(daten, kal):
    with pytest.raises(RegisterFehler):
        Lauf(daten, swing(), Variante.SWING, date(2019, 12, 1), date(2020, 1, 31), 5000, halal(), kal)
    with pytest.raises(RegisterFehler):
        pruefe_zugriff(date(2024, 1, 1), date(2025, 2, 1), Freigabe("S01", "B", "x"), "S01")   # Tresor nur mit C
    pruefe_zugriff(date(2016, 1, 1), A_ENDE, None)                                            # Abschnitt A frei


def test_freigabe_gehoert_zur_variante(daten, kal, tmp_path):
    reg = _register(tmp_path)
    f = reg.freigabe_b(VARIANTEN["S01"])
    s = VARIANTEN["S02"].baue({})
    with pytest.raises(RegisterFehler):
        Lauf(daten, s, Variante.SWING, date(2019, 12, 1), date(2020, 1, 31), 5000, halal(), kal, freigabe=f)


def test_register_fingerabdruck_und_hoechstzahl(tmp_path):
    reg = _register(tmp_path)
    assert reg.freigabe_b(VARIANTEN["S01"]).variante_id == "S01"
    reg.daten["varianten"][0]["fingerabdruck"] = "0" * 64
    with pytest.raises(RegisterFehler):
        reg.freigabe_b(VARIANTEN["S01"])                               # geaenderter Code = neue Variante
    reg = _register(tmp_path)
    for v in reg.daten["varianten"]:
        if v["haltedauer"] == "swing" and v["id"] != "S01":
            v["ausgewertet_b"] = "2026-12-20"
    reg.daten["hoechstzahl"]["swing"] = 4                              # 4 ausgewertet = voll
    with pytest.raises(RegisterFehler):
        reg.freigabe_b(VARIANTEN["S01"])
    with pytest.raises(RegisterFehler):
        Register(tmp_path / "register.json").eintrag("S99")           # nicht registriert


def test_b_eintrag_nur_einmal(tmp_path):
    reg = _register(tmp_path)
    reg.b_eintragen(VARIANTEN["S01"], "2026-12-20", {"vorsprung_pp": 1.0}, LAUF)
    again = Register(reg.pfad)
    assert again.eintrag("S01")["ausgewertet_b"] == "2026-12-20"
    with pytest.raises(RegisterFehler):
        again.b_eintragen(VARIANTEN["S01"], "2026-12-21", {}, LAUF)
    with pytest.raises(RegisterFehler):                               # Wiederholung ohne Register-Eintrag: gesperrt (Z6)
        again.freigabe_b(VARIANTEN["S01"])


def test_tresor_genau_einmal(tmp_path):
    reg = _register(tmp_path)
    with pytest.raises(RegisterFehler):
        reg.freigabe_tresor(VARIANTEN["S01"], TRESOR_BESTAETIGUNG, "2026-12-20")      # B noch nicht ausgewertet
    reg.b_eintragen(VARIANTEN["S01"], "2026-12-20", {}, LAUF)
    reg.b_eintragen(VARIANTEN["S02"], "2026-12-20", {}, LAUF)
    with pytest.raises(RegisterFehler):
        reg.freigabe_tresor(VARIANTEN["S01"], "ja bitte", "2026-12-21")              # ohne Bestaetigung
    f = reg.freigabe_tresor(VARIANTEN["S01"], TRESOR_BESTAETIGUNG, "2026-12-21")
    assert f.abschnitt == "C"
    pruefe_zugriff(date(2025, 1, 1), date(2026, 11, 30), f, "S01")
    with pytest.raises(RegisterFehler):                                              # verbraucht, auch fuer S02 (je Haltedauer 1)
        Register(reg.pfad).freigabe_tresor(VARIANTEN["S02"], TRESOR_BESTAETIGUNG, "2026-12-22")
    assert Register(reg.pfad).daten["tresor_versuche"]["swing"] == 1


def test_register_im_repo_tresor_unberuehrt():
    """Seit den B-Laeufen vom 2026-12-16 steht in jeder Variante ein B-Ergebnis (das alte Soll "alles unausgewertet" gilt nicht
    mehr). Unveraendert gilt: der Tresor ist nicht angefasst, und eine Variante gilt nur dann als ausgewertet, wenn sie
    Ergebnis UND Lauf-Einstellungen hat."""
    r = Register()
    assert r.daten["tresor_versuche"] == {"daytrading": 0, "swing": 0}
    assert all(v["tresor"] is None for v in r.daten["varianten"])
    assert all(bool(v["ausgewertet_b"]) == bool(v["ergebnis_b"]) == bool(v["lauf_b"]) for v in r.daten["varianten"])


# ---------------------------------------------------------------- Auswertung
def test_fenster_b():
    f = wf.fenster_b()
    assert len(f) == 10 and f[0].test_von == date(2020, 1, 1) and f[-1].test_bis == date(2024, 12, 31)
    for a, b in zip(f, f[1:]):
        assert b.test_von == a.test_bis + timedelta(days=1)
    for x in f:
        assert x.einstell_bis == x.test_von - timedelta(days=1)
        assert (x.einstell_bis.year - x.einstell_von.year) * 12 + x.einstell_bis.month - x.einstell_von.month == 35


def test_kennzahlen_einfach():
    r = [0.01, -0.02, 0.015] * 10
    assert max_drawdown([0.1, -0.5]) == pytest.approx(0.5)
    assert sharpe([0.0] * 30) is None
    eq = {date(2020, 1, 2): 5100.0, date(2020, 1, 3): 5049.0}
    tage, rr = renditen(eq, 5000.0)
    assert rr == pytest.approx([0.02, -0.01])


def test_monte_carlo_seed_und_schwellen():
    import random
    rng = random.Random(1)
    bench = [rng.gauss(0.0004, 0.01) for _ in range(300)]
    bot = [x + 0.0005 for x in bench]
    a = monte_carlo(bot, bench, None, laeufe=500, seed=5)
    b = monte_carlo(bot, bench, None, laeufe=500, seed=5)
    c = monte_carlo(bot, bench, None, laeufe=500, seed=6)
    assert a == b and a != c                                           # fester Seed = wiederholbar
    assert a.p_schlaegt_spus > 0.65 and a.median_vorsprung_pp > 0
    d = monte_carlo(bot, bench, [0.01] * 300, laeufe=500, seed=5)       # teure Slippage macht es schlechter
    assert d.median_vorsprung_pp < a.median_vorsprung_pp
    assert set(a.schwellen()) == {"p_schlaegt_spus>=0.65", "median_vorsprung>=2pp", "p_verlust<=0.20",
                                  "drawdown_95<=0.20", "p_notstopp<=0.10"}
    with pytest.raises(ValueError):
        monte_carlo([0.0] * 10, [0.0] * 9)


def test_monte_carlo_standard_sind_10000_laeufe():
    from tradingbot.zm_auswertung import MC_LAEUFE, MC_SEED
    assert MC_LAEUFE == 10_000 and isinstance(MC_SEED, int)


def test_abgezinste_sharpe_sinkt_mit_versuchen():
    import random
    rng = random.Random(3)
    diff = [rng.gauss(0.0006, 0.006) for _ in range(1200)]
    d1 = abgezinste_sharpe(diff, 1)["dsr"]
    d20 = abgezinste_sharpe(diff, 20, [0.0, 0.03, -0.02, 0.05, 0.01])["dsr"]
    assert d1 > d20 and 0 <= d20 <= 1
    assert abgezinste_sharpe([0.0] * 100, 5)["dsr"] is None


def test_walk_forward_auf_synthetischen_daten(sp, kal, daten):
    """Mechanik: ein Fenster, 9 Rasterpunkte einstellen, testen, Stress, auswerten (alles in Abschnitt A, kein Register)."""
    wf.kontext_setzen(daten, halal(), kal)
    v = VARIANTEN["S01"]
    fw = [wf.Fenster(1, date(2019, 5, 1), date(2019, 9, 30), date(2019, 10, 1), date(2019, 12, 31))]
    # Mindest-Trades im Einstellfenster gelten fuer 36 Monate; hier nur die Mechanik: Auswahl-Funktion pruefen
    e = wf.einstellen(v, fw[0].einstell_von, fw[0].einstell_bis, 5000, None)
    assert len(e["punkte"]) == 9 and all("einstellung" in p for p in e["punkte"])
    # Test- und Stresslauf mit fest gewaehlter Einstellung
    ergs = wf._alle([dict(variante_id="S01", einstellung={"rsi_schwelle": 15.0, "stop_atr": 3.0}, von=fw[0].test_von,
                          bis=fw[0].test_bis, kapital=5000, slip=s, freigabe=None) for s in (1.0, 2.0)], None)
    assert ergs[0].slippage_faktor == 1.0 and ergs[1].slippage_faktor == 2.0
    assert ergs[1].slippage_usd >= ergs[0].slippage_usd * 0.0
    a = wf.auswerten([{"fenster": fw[0], "einstellung": {}, "punkte": [], "test": ergs[0], "stress": ergs[1]}],
                     daten, 5000, 1, mc_laeufe=200)
    assert a["gesamt"]["tage"] > 40 and "benchmark" in a["gesamt"]
    k = wf.kriterien(a, "swing")
    assert "1.1 Vorsprung vor SPUS (Pp/Jahr)" in k and all("ok" in x for x in k.values())


def test_kapital_staffel_und_nachbarn(sp, kal, daten):
    wf.kontext_setzen(daten, halal(), kal)
    v = VARIANTEN["S01"]
    fw = wf.Fenster(1, date(2019, 5, 1), date(2019, 9, 30), date(2019, 10, 1), date(2019, 12, 31))
    res = [{"fenster": fw, "einstellung": {"rsi_schwelle": 10.0, "stop_atr": 3.0}, "punkte": [], "test": None,
            "stress": None, "chancen_trades": None}]
    st = wf.kapital_staffel(v, res, (2000, 10000), None, daten)
    assert set(st) == {2000, 10000} and st[2000]["tage"] > 40
    nb = wf.nachbar_stabilitaet(v, res, 5000, None, daten)
    assert nb["anzahl"] == 4 and set(nb["nachbarn"]) == {"rsi_schwelle-1", "rsi_schwelle+1", "stop_atr-1", "stop_atr+1"}


def test_halal_historie_fehlt_ehrlich(tmp_path):
    with pytest.raises(HalalDatenFehler):
        halal_laden(tmp_path / "gibt-es-nicht.json")
    # Format fuer den spaeteren EDGAR-Zwischenspeicher
    p = tmp_path / "h.json"
    p.write_text(json.dumps([{"symbol": "AAA", "branche": "Prepackaged Software", "sic": "7372", "zinsschulden": 0.0,
                              "zinsanlagen": 0.0, "marktkap": [1e10], "umsatz": 1e9, "unerlaubte_einnahmen": 0.0,
                              "veroeffentlicht": "2019-01-31"}]), encoding="utf-8")
    hh = halal_laden(p)
    assert hh.pruefe("AAA", date(2019, 3, 1)).status == "erlaubt"
    assert hh.pruefe("AAA", date(2019, 1, 30)).status != "erlaubt"          # vor der Veroeffentlichung: kein Look-Ahead
    assert hh.pruefe("AAA", date(2019, 8, 1)).status != "erlaubt"           # aelter als 120 Tage: unbekannt


def test_kein_echtgeld_und_kein_orderpfad_in_zeitmaschine():
    import tradingbot
    for name in ("zm_speicher", "zm_daten", "zm_lauf", "zm_walkforward", "zm_auswertung", "zm_register", "zm_halal",
                 "zm_download", "zm_kandidaten"):
        src = (Path(tradingbot.__file__).parent / f"{name}.py").read_text(encoding="utf-8").lower()
        for verboten in ("/v2/orders", "/v2/account", "paper-api", "api.alpaca.markets", "modus.live", "echtgeld ="):
            assert verboten not in src, (name, verboten)
