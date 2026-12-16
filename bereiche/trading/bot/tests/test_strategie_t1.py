"""Tests der Strategie-Logik T1 (trading-quant). Nur synthetische Daten, keine echten Kurse, keine Ergebnisse."""
from __future__ import annotations

import json
import math
import pathlib
from datetime import date, datetime, time, timedelta

import pytest

from conftest import mk_order, mk_zustand
from tradingbot import konstanten as K
from tradingbot.daten import Balken
from tradingbot.markt import ATR_TAGE, MarktdatenTracker
from tradingbot.risiko import Order, pruefe_order
from tradingbot.strategie import Kontext, LeereStrategie, PositionsSicht, Signal
from tradingbot.strategie_bewertung import ChancenTabelle, Kandidat, KostenAnnahme, kosten_ok, rangfolge
from tradingbot.strategie_daytrading import DaytradingParameter, DaytradingStrategie
from tradingbot.strategie_indikatoren import (abgeschlossene_tage, atr, heutige_minuten, rsi, sma,
                                              volatilitaet)
from tradingbot.strategie_marktphase import (ABWAERTS, AUFWAERTS, CRASH, HOHE_SCHWANKUNG, UNBEKANNT,
                                             bestimme_marktphase)
from tradingbot.strategie_nachrichten import NORMAL, PAUSE, VORSICHTIG, lage_daytrading, lage_swing
from tradingbot.strategie_swing import SwingParameter, SwingStrategie
from tradingbot.strategie_varianten import HOECHSTZAHL_VARIANTEN, VARIANTEN, waehle_einstellung
from tradingbot.zeit import ist_handelstag, naechster_handelstag, von_et

REGISTER = pathlib.Path(__file__).parent.parent.parent / "varianten-register.json"


# ---------------- synthetische Daten ----------------
def handelstage(start: date, n: int) -> list[date]:
    d, aus = start, []
    while len(aus) < n:
        if ist_handelstag(d):
            aus.append(d)
        d += timedelta(days=1)
    return aus


def tagesbalken(sym, tage, schluesse, spanne=0.01, volumen=1_000_000.0):
    aus, vor = [], schluesse[0]
    for d, c in zip(tage, schluesse):
        aus.append(Balken(sym, von_et(datetime.combine(d, time(0))), vor, max(vor, c) * (1 + spanne),
                          min(vor, c) * (1 - spanne), c, volumen, 1440, "synthetisch"))
        vor = c
    return aus


def minute(sym, d, hh, mm, o, h, l, c, v=10_000.0):
    t = datetime.combine(d, time(hh)) + timedelta(minutes=mm)
    return Balken(sym, von_et(t), o, h, l, c, v, 1, "synthetisch")


def nach_schluss(d):
    return von_et(datetime.combine(d, time(16, 5)))


def et(d, hh, mm):
    return von_et(datetime.combine(d, time(hh, mm)))


def aufwaerts(n, start=50.0, r=0.002):
    return [start * (1 + r) ** i for i in range(n)]


class Termine:
    def __init__(self, m):
        self.m = m

    def arten(self, tag, ab=None):
        return self.m.get(tag, set())

    def arten_vortag(self, tag):
        return self.m.get(naechster_handelstag(tag), set())


TAGE = handelstage(date(2025, 1, 2), 262)


def ruecksetzer_daten():
    s = aufwaerts(259)
    s += [s[-1] * 0.98, s[-1] * 0.98 ** 2, s[-1] * 0.98 ** 3]
    return {"SPY": tagesbalken("SPY", TAGE, aufwaerts(262, 300.0)), "AAPL": tagesbalken("AAPL", TAGE, s)}


# ---------------- Schnittstelle ----------------
def test_leere_strategie_mit_kontext():
    assert LeereStrategie().signale(nach_schluss(TAGE[-1]), {}, Kontext()) == []


def test_signal_risiko_faktor_nur_senkend():
    with pytest.raises(ValueError):
        Signal("AAPL", "kauf", stop=90, kurs=100, risiko_faktor=1.5)
    with pytest.raises(ValueError):
        Signal("AAPL", "kauf", stop=90, kurs=100, risiko_faktor=-0.1)
    with pytest.raises(ValueError):
        Signal("AAPL", "kauf", stop=101, kurs=100)
    with pytest.raises(ValueError):
        Signal("AAPL", "leerverkauf")


# ---------------- Indikatoren ----------------
def test_sma_rsi_vol_grundwerte():
    assert sma([1, 2, 3, 4], 2) == 3.5 and sma([1], 2) is None
    assert rsi(list(range(1, 30)), 2) == 100.0
    assert rsi(list(range(30, 1, -1)), 2) == 0.0
    assert volatilitaet([100.0] * 30) == 0.0
    v = volatilitaet([100.0 if i % 2 else 101.0 for i in range(30)])
    assert v == pytest.approx(math.log(1.01) * math.sqrt(20 / 19) * math.sqrt(252), rel=1e-9)


def test_rsi_haengt_nicht_an_laenge_der_historie():
    s = [100 + math.sin(i / 3) * 5 for i in range(400)]
    assert rsi(s, 2) == rsi(s[-150:], 2)


def test_atr_gleich_wie_engine():
    bs = tagesbalken("AAPL", TAGE[:40], [100 + (i % 7) for i in range(40)])
    tr = MarktdatenTracker()
    for b in bs:
        tr.fuettere(b)
    engine = tr.daten("AAPL").atr
    tage = abgeschlossene_tage(bs, nach_schluss(TAGE[39]))
    assert ATR_TAGE == 14 and atr(tage, 14) == pytest.approx(engine)


def test_tagesbalken_erst_nach_schluss():
    bs = tagesbalken("AAPL", TAGE[:5], [10, 11, 12, 13, 14])
    vor = abgeschlossene_tage(bs, et(TAGE[4], 15, 59))
    nach = abgeschlossene_tage(bs, et(TAGE[4], 16, 0))
    assert vor[-1].tag == TAGE[3] and nach[-1].tag == TAGE[4]


def test_minuten_zusammenfassen_und_offener_balken():
    d = TAGE[10]
    ms = [minute("X", d, 9, 30 + i, 10 + i, 10.5 + i, 9.5 + i, 10.2 + i) for i in range(5)]
    assert len(heutige_minuten(ms, et(d, 9, 34) + timedelta(seconds=30))) == 4    # 9:34-Balken offen
    tage = abgeschlossene_tage(ms, et(d, 16, 0))
    assert tage[0].eroeffnung == 10 and tage[0].schluss == 14.2 and tage[0].hoch == 14.5 and tage[0].tief == 9.5
    assert abgeschlossene_tage(ms, et(d, 15, 0)) == []                                # Tag noch nicht fertig


# ---------------- Marktphase ----------------
def test_marktphasen():
    tage = lambda s: abgeschlossene_tage(tagesbalken("SPY", TAGE[:len(s)], s), nach_schluss(TAGE[len(s) - 1]))
    assert bestimme_marktphase(tage(aufwaerts(250))).phase == AUFWAERTS
    assert bestimme_marktphase(tage(aufwaerts(250, r=-0.002))).phase == ABWAERTS
    crash = aufwaerts(240) + [aufwaerts(240)[-1] * 0.985 ** i for i in range(1, 11)]
    assert bestimme_marktphase(tage(crash)).phase == CRASH
    zick = [100.0 if i % 2 else 101.8 for i in range(250)]
    assert bestimme_marktphase(tage(zick)).phase == HOHE_SCHWANKUNG
    assert bestimme_marktphase(tage(aufwaerts(100))).phase == UNBEKANNT


# ---------------- Nachrichten ----------------
def test_nachrichten_swing_termin_und_schock():
    ref = abgeschlossene_tage(tagesbalken("SPY", TAGE[:30], aufwaerts(30)), nach_schluss(TAGE[29]))
    morgen = naechster_handelstag(TAGE[29])
    assert lage_swing(ref, Termine({}), morgen).status == NORMAL
    assert lage_swing(ref, Termine({morgen: {"CPI"}}), morgen).status == PAUSE
    s = aufwaerts(30)
    s[-1] = s[-2] * 0.965
    ref2 = abgeschlossene_tage(tagesbalken("SPY", TAGE[:30], s), nach_schluss(TAGE[29]))
    assert lage_swing(ref2, Termine({}), morgen).status == PAUSE


def test_nachrichten_daytrading_fomc_und_schock():
    d = TAGE[30]
    ref_vor = abgeschlossene_tage(tagesbalken("SPY", TAGE[:30], [100.0] * 30), nach_schluss(TAGE[29]))
    ruhig = [minute("SPY", d, 9, 30 + i, 100, 100.1, 99.9, 100) for i in range(20)]
    assert lage_daytrading(ref_vor, ruhig, Termine({}), d).status == NORMAL
    l = lage_daytrading(ref_vor, ruhig, Termine({d: {"FOMC"}}), d)
    assert l.status == VORSICHTIG and l.risiko_faktor == 0.5
    fall = [minute("SPY", d, 9, 30 + i, 100, 100, 97, 100 - 0.15 * i) for i in range(20)]
    assert lage_daytrading(ref_vor, fall, Termine({}), d).status == PAUSE


# ---------------- Swing ----------------
def test_swing_ruecksetzer_signal():
    h = ruecksetzer_daten()
    sig = SwingStrategie(SwingParameter(), termine=Termine({})).signale(nach_schluss(TAGE[-1]), h)
    assert len(sig) == 1
    s = sig[0]
    assert s.symbol == "AAPL" and s.richtung == "kauf" and s.setup == "ruecksetzer" and s.rang == 1
    assert s.stop == pytest.approx(s.kurs - 3.0 * s.atr) and s.risiko_faktor == 1.0
    assert s.werte["phase"] == AUFWAERTS and s.werte["rsi"] < 10 and "RSI" in s.begruendung


def test_swing_referenz_wird_nie_gekauft_und_handelbar_filter():
    h = ruecksetzer_daten()
    h["SPY"] = tagesbalken("SPY", TAGE, [b.schluss * 3 for b in h["AAPL"]])     # SPY selbst mit Ruecksetzer
    st = SwingStrategie(SwingParameter(marktphase_filter=False), termine=Termine({}))
    syms = {s.symbol for s in st.signale(nach_schluss(TAGE[-1]), h)}
    assert "SPY" not in syms and "AAPL" in syms
    assert st.signale(nach_schluss(TAGE[-1]), h, Kontext(handelbar=frozenset({"MSFT"}))) == []


def test_swing_keine_kaeufe_im_abwaertsmarkt_oder_bei_termin():
    h = ruecksetzer_daten()
    h["SPY"] = tagesbalken("SPY", TAGE, aufwaerts(262, 300.0, r=-0.002))
    assert SwingStrategie(termine=Termine({})).signale(nach_schluss(TAGE[-1]), h) == []
    h = ruecksetzer_daten()
    morgen = naechster_handelstag(TAGE[-1])
    assert SwingStrategie(termine=Termine({morgen: {"FOMC"}})).signale(nach_schluss(TAGE[-1]), h) == []
    # ohne Marktphasenfilter im Abwaertsmarkt: Signal (Gegenprobe-Variante)
    h["SPY"] = tagesbalken("SPY", TAGE, aufwaerts(262, 300.0, r=-0.002))
    assert SwingStrategie(SwingParameter(marktphase_filter=False), termine=Termine({})).signale(
        nach_schluss(TAGE[-1]), h)


def test_swing_keine_entscheidung_auf_alten_kursen():
    h = ruecksetzer_daten()
    h["AAPL"] = h["AAPL"][:-1]             # letzter Tag fehlt: kein frischer Schlusskurs
    sig = SwingStrategie(termine=Termine({})).signale(nach_schluss(TAGE[-1]), h)
    assert sig == []


def test_swing_freie_plaetze_und_bestehende_position():
    h = ruecksetzer_daten()
    st = SwingStrategie(termine=Termine({}))
    assert st.signale(nach_schluss(TAGE[-1]), h, Kontext(freie_plaetze=0)) == []
    pos = {"AAPL": PositionsSicht("AAPL", 5, 90.0, et(TAGE[-1], 9, 30), 80.0, "ruecksetzer")}
    assert [s for s in st.signale(nach_schluss(TAGE[-1]), h, Kontext(positionen=pos)) if s.richtung == "kauf"] == []


def test_swing_ausbruch_signal():
    s = aufwaerts(210)
    top = s[-1]
    s += [top * (0.97 + 0.01 * (i % 3)) for i in range(51)]
    s += [top * 1.03]
    h = {"SPY": tagesbalken("SPY", TAGE, aufwaerts(262, 300.0)), "MSFT": tagesbalken("MSFT", TAGE, s)}
    sig = SwingStrategie(SwingParameter(setups=("ausbruch",)), termine=Termine({})).signale(nach_schluss(TAGE[-1]), h)
    assert len(sig) == 1 and sig[0].setup == "ausbruch" and sig[0].werte["schluss"] > sig[0].werte["hoch_vorher"]


def test_swing_kostenhuerde_filtert_kleine_bewegung():
    s = aufwaerts(259, start=6.0, r=0.0005)
    s += [s[-1] * 0.999, s[-1] * 0.998, s[-1] * 0.997]     # winziger Ruecksetzer, billige Aktie
    h = {"SPY": tagesbalken("SPY", TAGE, aufwaerts(262, 300.0)),
         "TSLA": tagesbalken("TSLA", TAGE, s, spanne=0.001, volumen=5_000_000.0)}
    p = SwingParameter(marktphase_filter=False)
    assert SwingStrategie(p, termine=Termine({})).signale(nach_schluss(TAGE[-1]), h) == []
    from dataclasses import replace
    assert SwingStrategie(replace(p, max_kostenanteil=0.0), termine=Termine({})).signale(
        nach_schluss(TAGE[-1]), h)


def test_swing_ausstiege():
    h = ruecksetzer_daten()
    st = SwingStrategie(termine=Termine({}))
    j = nach_schluss(TAGE[-1])
    # Ruecksetzer: Zeitstopp nach >= 10 Tagen (Schluss unter 5-Tage-Linie)
    pos = {"AAPL": PositionsSicht("AAPL", 5, 99.0, et(TAGE[-12], 9, 30), 80.0, "ruecksetzer")}
    v = [s for s in st.signale(j, h, Kontext(positionen=pos)) if s.richtung == "verkauf"]
    assert v and "Zeitstopp" in v[0].begruendung
    # am Einstiegstag kein Ausstieg (Swing >= 1 Handelstag)
    pos = {"AAPL": PositionsSicht("AAPL", 5, 99.0, et(TAGE[-1], 9, 30), 80.0, "ruecksetzer")}
    assert [s for s in st.signale(j, h, Kontext(positionen=pos)) if s.richtung == "verkauf"] == []
    # Ruecksetzer-Ziel: Schluss ueber 5-Tage-Linie
    s = aufwaerts(259) + [aufwaerts(259)[-1] * f for f in (0.97, 0.96, 0.99)]
    h2 = {"SPY": h["SPY"], "AAPL": tagesbalken("AAPL", TAGE, s)}
    pos = {"AAPL": PositionsSicht("AAPL", 5, 95.0, et(TAGE[-2], 9, 30), 80.0, "ruecksetzer")}
    v = [x for x in st.signale(j, h2, Kontext(positionen=pos)) if x.richtung == "verkauf"]
    assert v and "Ziel" in v[0].begruendung
    # Ausbruch: Nachzieh-Stop
    s = aufwaerts(250) + [aufwaerts(250)[-1] * (1 - 0.02 * i) for i in range(1, 13)]
    h3 = {"SPY": h["SPY"], "MSFT": tagesbalken("MSFT", TAGE, s)}
    pos = {"MSFT": PositionsSicht("MSFT", 5, 90.0, et(TAGE[-20], 9, 30), 70.0, "ausbruch")}
    v = [x for x in st.signale(j, h3, Kontext(positionen=pos)) if x.richtung == "verkauf"]
    assert v and "Nachzieh-Stop" in v[0].begruendung


def test_swing_zeitreise_gleiche_entscheidungen():
    """Look-Ahead: mit allen Daten (auch Zukunft) und mit Daten nur bis jetzt identische Signale."""
    s = [60 * (1.002 ** i) * (1 + 0.04 * math.sin(i / 2.3)) for i in range(262)]
    m = [80 * (1.0015 ** i) * (1 + 0.03 * math.sin(i / 4.1)) for i in range(262)]
    h = {"SPY": tagesbalken("SPY", TAGE, aufwaerts(262, 300.0)), "AAPL": tagesbalken("AAPL", TAGE, s),
         "MSFT": tagesbalken("MSFT", TAGE, m)}
    st = SwingStrategie(SwingParameter(setups=("ruecksetzer", "ausbruch")), termine=Termine({}))
    anzahl = 0
    for d in TAGE[-40:-1]:
        for j in (nach_schluss(d), et(d, 12, 0)):
            nur_bis = {k: [b for b in v if b.zeit <= j] for k, v in h.items()}
            a, b = st.signale(j, h), st.signale(j, nur_bis)
            assert a == b, d
            anzahl += len(a)
    assert anzahl > 0


# ---------------- Daytrading ----------------
D_TAG = TAGE[-1]


def daytrading_daten(spanne=0.025, ref_minuten=None):
    vortage = TAGE[:-1]
    h = {"SPY": tagesbalken("SPY", vortage, aufwaerts(len(vortage), 300.0)),
         "NVDA": tagesbalken("NVDA", vortage, [50.0] * len(vortage), spanne=spanne)}
    d = D_TAG
    ms = [minute("NVDA", d, 9, 30 + i, 50 + 0.02 * i, 50.4 if i == 7 else 50.1 + 0.02 * i,
                 49.9 if i == 3 else 49.95 + 0.02 * i, 50.02 + 0.02 * i) for i in range(15)]
    ms.append(minute("NVDA", d, 9, 45, 50.3, 50.6, 50.3, 50.55))
    ms += [minute("NVDA", d, 9, 46 + i, 50.55, 50.7, 50.5, 50.6) for i in range(30)]
    h["NVDA"] = h["NVDA"] + ms
    r = h["SPY"][-1].schluss
    h["SPY"] = h["SPY"] + (ref_minuten or [minute("SPY", d, 9, 30 + i, r, r * 1.001, r * 0.999, r) for i in range(60)])
    return h


KONTEXT_DT = Kontext(kapital=5000.0, risiko_pro_trade=0.005, max_positionsanteil=0.25, freie_plaetze=4)


def test_daytrading_orb_signal_und_einmal_pro_tag():
    h = daytrading_daten()
    st = DaytradingStrategie(termine=Termine({}))
    assert st.signale(et(D_TAG, 9, 45), h, KONTEXT_DT) == []          # Spanne gerade fertig, kein Ausbruchsbalken
    sig = st.signale(et(D_TAG, 9, 46), h, KONTEXT_DT)
    assert len(sig) == 1
    s = sig[0]
    assert s.setup == "orb" and s.stop == pytest.approx(49.9) and s.kurs == pytest.approx(50.55)
    assert s.werte["spanne_hoch"] == pytest.approx(50.4) and s.atr > 0
    assert st.signale(et(D_TAG, 9, 47), h, KONTEXT_DT) == []          # nur ein Signal pro Aktie und Tag


def test_daytrading_einstiegsfenster_und_tageswerte_vom_vortag():
    h = daytrading_daten()
    st = DaytradingStrategie(termine=Termine({}))
    assert st.signale(et(D_TAG, 11, 31), h, KONTEXT_DT) == []
    st2 = DaytradingStrategie(termine=Termine({}))
    s = st2.signale(et(D_TAG, 9, 46), h, KONTEXT_DT)[0]
    vortage = abgeschlossene_tage(h["NVDA"], et(D_TAG, 9, 46), vor_tag=D_TAG)
    assert s.atr == pytest.approx(atr(vortage, 14)) and vortage[-1].tag < D_TAG


def test_daytrading_kostenhuerde_ruhige_aktie():
    h = daytrading_daten(spanne=0.005)
    assert DaytradingStrategie(termine=Termine({})).signale(et(D_TAG, 9, 46), h, KONTEXT_DT) == []
    assert DaytradingStrategie(DaytradingParameter(max_kostenanteil=0.0), termine=Termine({})).signale(
        et(D_TAG, 9, 46), h, KONTEXT_DT)


def test_daytrading_pause_bei_kursschock_und_crash():
    r = aufwaerts(len(TAGE) - 1, 300.0)[-1]
    fall = [minute("SPY", D_TAG, 9, 30 + i, r, r, r * 0.9, r * (1 - 0.0015 * i)) for i in range(20)]
    h = daytrading_daten(ref_minuten=fall)
    assert DaytradingStrategie(termine=Termine({})).signale(et(D_TAG, 9, 46), h, KONTEXT_DT) == []
    h = daytrading_daten()
    vortage = TAGE[:-1]
    crash = aufwaerts(len(vortage) - 10, 300.0)
    crash += [crash[-1] * 0.985 ** i for i in range(1, 11)]
    h["SPY"] = tagesbalken("SPY", vortage, crash) + [b for b in h["SPY"] if b.dauer_min == 1]
    assert DaytradingStrategie(termine=Termine({})).signale(et(D_TAG, 9, 46), h, KONTEXT_DT) == []
    assert DaytradingStrategie(DaytradingParameter(marktphase_filter=False), termine=Termine({})).signale(
        et(D_TAG, 9, 46), h, KONTEXT_DT)


def test_daytrading_zeitreise_gleiche_entscheidungen():
    h = daytrading_daten()
    a_st, b_st = DaytradingStrategie(termine=Termine({})), DaytradingStrategie(termine=Termine({}))
    alle_a, alle_b = [], []
    j = et(D_TAG, 9, 40)
    while j <= et(D_TAG, 10, 20):
        nur_bis = {k: [b for b in v if b.zeit + timedelta(minutes=b.dauer_min) <= j] for k, v in h.items()}
        alle_a += a_st.signale(j, h, KONTEXT_DT)
        alle_b += b_st.signale(j, nur_bis, KONTEXT_DT)
        j += timedelta(minutes=1)
    assert alle_a == alle_b and len(alle_a) == 1


# ---------------- Zusammenspiel mit dem Risiko-Modul ----------------
def test_signal_passt_durch_risiko_pruefung():
    """Signal -> Order (Groesse wie das Risiko-Modul rechnet) -> pruefe_order: erlaubt. Zeigt die Schnittstelle."""
    s = SwingStrategie(termine=Termine({})).signale(nach_schluss(TAGE[-1]), ruecksetzer_daten())[0]
    z = mk_zustand(K.Variante.SWING)
    lim = K.LIMITS[K.Variante.SWING]
    abstand = max(s.kurs - s.stop, lim.min_stop_atr * s.atr)
    menge = int(min(z.kapital * lim.risiko_pro_trade * s.risiko_faktor / abstand,
                    z.kapital * lim.max_positionsgroesse / s.kurs))
    o = mk_order(symbol=s.symbol, menge=menge, referenzkurs=s.kurs, stop=s.stop, atr=s.atr,
                 begruendung=s.begruendung, signal_werte=s.werte, tagesumsatz_20=s.werte["umsatz_20"],
                 tagesvolumen_20=s.werte["umsatz_20"] / s.kurs)
    erg = pruefe_order(o, z)
    assert erg.erlaubt, erg.gruende


# ---------------- Kopien der KRITERIEN-Werte ----------------
def test_kostenannahmen_gleich_konstanten():
    for p, var in ((SwingParameter(), K.Variante.SWING), (DaytradingParameter(), K.Variante.DAYTRADING)):
        k = p.kosten
        assert (k.gebuehr_pro_aktie, k.gebuehr_min, k.gebuehr_max_anteil, k.regulatorisch_verkauf) == \
               (K.GEBUEHR_PRO_AKTIE, K.GEBUEHR_MIN, K.GEBUEHR_MAX_ANTEIL, K.REGULATORISCH_VERKAUF)
        assert k.slippage_bp == K.LIMITS[var].slippage_bp
        assert p.min_kurs == K.MIN_KURS and p.min_umsatz == K.MIN_TAGESUMSATZ and p.atr_tage == ATR_TAGE


def test_kosten_rundreise_wie_simulator():
    from tradingbot.simulator import gebuehr
    k = KostenAnnahme(slippage_bp=5.0)
    assert k.gebuehr(10, 1000.0) == gebuehr(10, 1000.0)
    assert k.rundreise_anteil(100.0, 1000.0) == pytest.approx(2 / 1000 + 0.001 + 0.0001)
    assert kosten_ok(0.003, 0.02, 0.25) and not kosten_ok(0.006, 0.02, 0.25) and kosten_ok(1.0, 0.0, 0.0)


# ---------------- Chancen-Bewerter ----------------
def test_chancen_tabelle_schrumpft_und_veto():
    t = ChancenTabelle.aus_trades([("orb", AUFWAERTS, 1.0)] * 5 + [("orb", ABWAERTS, -0.5)] * 40)
    assert t.erwartung("orb", AUFWAERTS) == pytest.approx(5 / 35)
    assert t.veto("orb", ABWAERTS) and not t.veto("orb", AUFWAERTS)
    assert t.trefferquote("orb", AUFWAERTS) == 1.0 and t.erwartung("x", "y") == 0.0
    with pytest.raises(TypeError):
        t.eintraege[("a", "b")] = (1, 1.0, 1)


def test_rangfolge():
    k = lambda s, setup, sc: Kandidat(s, setup, sc, 10, 9, 0.5, 0.001, 0.02, {}, "")
    ks = [k("A", "ausbruch", 5), k("B", "ruecksetzer", 1), k("C", "ruecksetzer", 3)]
    assert [x.symbol for x, _ in rangfolge(ks, AUFWAERTS, None, ("ruecksetzer", "ausbruch"))] == ["C", "B", "A"]
    t = ChancenTabelle.aus_trades([("ausbruch", AUFWAERTS, 0.5)] * 40 + [("ruecksetzer", AUFWAERTS, -0.2)] * 40)
    assert [x.symbol for x, _ in rangfolge(ks, AUFWAERTS, t, ("ruecksetzer", "ausbruch"))] == ["A"]


# ---------------- Varianten-Register ----------------
def test_register_passt_zum_code_und_hoechstzahl():
    reg = json.loads(REGISTER.read_text(encoding="utf-8"))
    eintraege = {e["id"]: e for e in reg["varianten"]}
    assert len(eintraege) == len(reg["varianten"])                       # eindeutige IDs
    for v in VARIANTEN.values():
        assert v.id in eintraege, f"{v.id} nicht registriert"
        assert eintraege[v.id]["fingerabdruck"] == v.fingerabdruck(), f"{v.id}: Regeln geaendert = neue Variante"
        assert eintraege[v.id]["haltedauer"] == v.haltedauer
    for hd in ("daytrading", "swing"):
        assert reg["hoechstzahl"][hd] == HOECHSTZAHL_VARIANTEN == 20
        assert sum(1 for e in reg["varianten"] if e["haltedauer"] == hd) <= 20
        assert reg["tresor_versuche"][hd] <= 1


def test_variante_baut_nur_rasterwerte():
    v = VARIANTEN["S01"]
    st = v.baue({"rsi_schwelle": 5.0, "stop_atr": 3.5})
    assert st.p.rsi_schwelle == 5.0 and st.name.startswith("S01:")
    with pytest.raises(ValueError):
        v.baue({"rsi_schwelle": 7.0})
    with pytest.raises(ValueError):
        v.baue({"trend_tage": 150})
    with pytest.raises(ValueError):
        v.baue(chancen=ChancenTabelle())
    assert VARIANTEN["S03"].baue(chancen=ChancenTabelle()).chancen is not None
    assert isinstance(VARIANTEN["D01"].baue({"or_minuten": 5}), DaytradingStrategie)
    assert len(VARIANTEN["S01"].rasterpunkte()) == 9


def test_plateau_statt_nadel():
    raster = {"a": (1, 2, 3, 4, 5)}
    bew = {(1,): 2.0, (2,): 0.0, (3,): 0.9, (4,): 1.0, (5,): 0.9}
    assert waehle_einstellung(raster, bew) == {"a": 4}
    bew[(4,)] = None
    assert waehle_einstellung(raster, bew)["a"] != 4
    with pytest.raises(ValueError):
        waehle_einstellung(raster, {k: None for k in bew})
    r2 = {"a": (1, 2, 3), "b": (1, 2, 3)}
    gleich = {(x, y): 1.0 for x in (1, 2, 3) for y in (1, 2, 3)}
    assert waehle_einstellung(r2, gleich) == {"a": 2, "b": 2}            # Gleichstand: Rastermitte
