"""Tests des trading-entwicklers zu den behobenen Maengeln (zusaetzlich zu tests/test_risiko_pruefung.py)."""
import json
import os
import pathlib
from datetime import date, datetime, timedelta, timezone

import pytest

from conftest import T, mk_halal, mk_order, mk_zustand
from tradingbot import edgar, notaus
from tradingbot import halal as H
from tradingbot.daten import (AlpacaQuelle, Balken, BeispielQuelle, FEED_IEX, FEED_SYNTHETISCH, iex_abdeckung)
from tradingbot.engine import Bot
from tradingbot.journal import Journal
from tradingbot.konstanten import LIMITS, Variante
from tradingbot.markt import MarktdatenTracker, Marktdaten
from tradingbot.melder import Melder
from tradingbot.risiko import KontoZustand, pruefe_order
from tradingbot.simulator import PaperKonto
from tradingbot.universum import Universum, UniversumFehler
from tradingbot import zeit as Z

D, S = Variante.DAYTRADING, Variante.SWING
FIX = pathlib.Path(__file__).parent / "fixtures"


def bar(minuten=1, o=100.0, h=100.5, l=99.5, c=100.0, sym="AAPL", basis=T, vol=1000.0):
    return Balken(sym, basis + timedelta(minutes=minuten), o, h, l, c, vol)


def mk_bot(variante=D, tmp=None):
    z = mk_zustand(variante, 5000.0, tmp)
    return Bot(PaperKonto(5000.0, variante), z, Journal(), Melder()), z


# ---- M13: ATR aus den Daten der Engine ----
def tagesbalken(sym, n, hoch_tief=2.0, basis=datetime(2026, 11, 2, 15, 0, tzinfo=timezone.utc)):
    return [Balken(sym, basis + timedelta(days=i), 100, 100 + hoch_tief / 2, 100 - hoch_tief / 2, 100, 1_000_000.0, 1440)
            for i in range(n)]


def test_M13_tracker_berechnet_atr_und_volumen_nur_aus_abgeschlossenen_tagen():
    t = MarktdatenTracker()
    for b in tagesbalken("AAPL", 25):
        t.fuettere(b)
    d = t.daten("AAPL")
    assert d.atr == pytest.approx(2.0) and d.tagesvolumen_20 == pytest.approx(1_000_000.0)
    assert d.tagesumsatz_20 == pytest.approx(100_000_000.0)
    assert MarktdatenTracker().daten("AAPL").atr is None          # zu wenig Historie: keine ATR


def test_M13_winzige_strategie_atr_wird_durch_engine_atr_ersetzt():
    z = mk_zustand(D)
    z.marktdaten["AAPL"] = Marktdaten(100.0, 2.0, 1e7, 5e8)
    o = mk_order(menge=12, stop=99.99, atr=0.0001)       # Risiko mit echter ATR 2 $: 24 $ = 0,48 %
    assert pruefe_order(o, z).erlaubt
    o2 = mk_order(menge=13, stop=99.99, atr=0.0001)      # 26 $ = 0,52 % > 0,5 %: nur mit Engine-ATR sichtbar
    erg = pruefe_order(o2, z)
    assert not erg.erlaubt and any(g.startswith("S1_risiko_pro_trade") for g in erg.gruende)


def test_M12_engine_volumen_verschaerft_nur():
    z = mk_zustand(D)
    z.marktdaten["AAPL"] = Marktdaten(100.0, 2.0, 1000.0, 5e8)       # echtes Volumen 1000: 0,5 % = 5 Stueck
    assert not pruefe_order(mk_order(menge=10, tagesvolumen_20=1e9), z).erlaubt


# ---- M3: Marktkurs ----
def test_M3_referenzkurs_weicht_von_marktkurs_ab_blockiert():
    z = mk_zustand(D)
    z.marktdaten["AAPL"] = Marktdaten(100.0, 2.0, 1e7, 5e8)
    erg = pruefe_order(mk_order(menge=10, referenzkurs=90.0, stop=88.0), z)
    assert not erg.erlaubt and any("referenzkurs_nah_am_marktkurs" in g for g in erg.gruende)


# ---- M19: Tageswechsel ----
def test_M19_tageswechsel_setzt_tagesbeginn_und_gibt_T_plus_1_frei():
    bot, z = mk_bot(D)
    assert bot.order(mk_order(menge=10))
    bot.balken(bar(1))
    bot.order(mk_order(richtung="verkauf", menge=10, zeit=T + timedelta(minutes=2)))
    bot.balken(bar(3, o=102.0, h=103, l=101.5, c=102.5))               # Gewinn, Erloes unabgerechnet
    assert bot.konto.unabgerechnet
    frei_vorher = bot.konto.abgerechnet
    morgen = datetime(2026, 12, 16, 14, 31, tzinfo=timezone.utc)
    bot.balken(Balken("AAPL", morgen, 102.0, 102.5, 101.5, 102.0, 1000.0))
    assert not bot.konto.unabgerechnet and bot.konto.abgerechnet > frei_vorher
    assert z.kapital_tagesbeginn == pytest.approx(bot.konto.kapital(), rel=0.01)   # Bezug neu gesetzt
    assert z.kapital_tagesbeginn > 5000.0


def test_M19_tagesverlust_limit_wirkt_nach_gewinntag():
    bot, z = mk_bot(S)
    z.kapital_tagesbeginn = 5000.0
    bot.konto.abgerechnet = 5300.0                                      # Gewinn gestern
    bot.balken(bar(1))                                                  # Tag 15.12. (Uhr kommt nur aus Balken, N1)
    bot.balken(Balken("AAPL", datetime(2026, 12, 16, 15, 0, tzinfo=timezone.utc), 100.0, 100.5, 99.5, 100.0, 1000.0))
    assert z.kapital_tagesbeginn == pytest.approx(5300.0)               # nicht mehr 5000


# ---- M11: Uhr der Engine ----
def test_M11_zurueckdatierte_order_wird_blockiert_und_protokolliert():
    bot, z = mk_bot(D)
    bot.balken(bar(5))                                                  # Uhr = T + 6 min
    assert not bot.order(mk_order(zeit=T + timedelta(minutes=1)))
    assert bot.journal.anzahl_blockiert() == 1


def test_M11_zu_et_lehnt_naive_zeit_ab():
    with pytest.raises(ValueError):
        Z.zu_et(datetime(2026, 12, 15, 10, 0))


# ---- M10 ----
def test_M10_halbtage_und_schluss():
    assert date(2026, 11, 27) in Z.halbtage(2026) and date(2026, 12, 24) in Z.halbtage(2026)
    assert date(2025, 7, 3) in Z.halbtage(2025) and date(2026, 7, 3) not in Z.halbtage(2026)   # 2026: Feiertag
    assert Z.daytrading_schluss_et(date(2026, 12, 24)) == (12, 50) and Z.daytrading_schluss_et(date(2026, 12, 15)) == (15, 50)
    assert Z.ist_regulaere_handelszeit(datetime(2026, 12, 24, 17, 59, tzinfo=timezone.utc))      # 12:59 ET
    assert not Z.ist_regulaere_handelszeit(datetime(2026, 12, 24, 18, 0, tzinfo=timezone.utc))   # 13:00 ET
    assert not Z.ist_handelstag(date(2018, 12, 5))


def test_M9_daytrading_schliesst_am_halbtag_um_1250():
    bot, z = mk_bot(D)
    zeit = datetime(2026, 12, 24, 15, 0, tzinfo=timezone.utc)        # 10:00 ET
    assert bot.order(mk_order(menge=5, zeit=zeit))
    bot.balken(Balken("AAPL", zeit + timedelta(minutes=1), 100, 100.5, 99.5, 100, 1000.0))
    bot.pruefe_notfaelle(datetime(2026, 12, 24, 17, 51, tzinfo=timezone.utc), {"AAPL": 100.0})   # 12:51 ET
    assert bot.konto.positionen == {}


def test_M9_zwangsschluss_laeuft_auch_ueber_balken_ohne_extra_aufruf():
    bot, z = mk_bot(D)
    assert bot.order(mk_order(menge=5))
    bot.balken(bar(1))
    spaet = datetime(2026, 12, 15, 20, 49, tzinfo=timezone.utc)       # Balken 15:49-15:50 ET
    fs = bot.balken(Balken("AAPL", spaet, 100, 100.5, 99.5, 100, 1000.0))
    assert bot.konto.positionen == {} and any(t["begruendung"] for t in bot.journal.alle_trades())


# ---- M8 / M22 ----
def test_M8_verfallene_order_steht_im_journal():
    bot, z = mk_bot(D)
    assert bot.order(mk_order(menge=5, zeit=datetime(2026, 12, 15, 20, 40, tzinfo=timezone.utc)))
    bot.balken(Balken("AAPL", datetime(2026, 12, 16, 14, 31, tzinfo=timezone.utc), 100, 100.5, 99.5, 100, 1000.0))
    assert bot.journal.anzahl_blockiert() == 1 and not bot.konto.offene_orders


def test_M22_nicht_gedeckte_order_steht_im_journal():
    bot, z = mk_bot(D)
    assert bot.order(mk_order(menge=10))
    bot.konto.abgerechnet = 100.0                      # Geld ist bis zur Fuellung weg
    bot.balken(bar(1))                                 # Ablehnung bei der Fuellung wird protokolliert, nicht still verworfen
    assert bot.journal.anzahl_blockiert() >= 1 and bot.konto.positionen == {}


# ---- M21 / M24 ----
def test_M21_verkauf_und_stop_werden_gemeldet():
    log = []
    z = mk_zustand(D)
    bot = Bot(PaperKonto(5000.0, D), z, Journal(), Melder(log=log))
    bot.order(mk_order(menge=5))
    bot.balken(bar(1))
    bot.order(mk_order(richtung="verkauf", menge=5, zeit=T + timedelta(minutes=2)))
    assert any("VERKAUF AAPL" in x for x in log)
    bot.balken(bar(3))
    assert bot.order(mk_order(menge=5, zeit=T + timedelta(minutes=4)))
    bot.balken(bar(5))
    bot.balken(bar(6, o=99.0, h=99.0, l=97.0, c=97.5))
    bot.balken(bar(7, o=97.0, h=97.5, l=96.5, c=97.0))
    assert any("stop" in x for x in log)
    assert not any("$" in x for x in log)


def test_M24_swing_tagesverlust_meldung(tmp_path):
    log = []
    z = mk_zustand(S, 5000.0, tmp_path)
    bot = Bot(PaperKonto(5000.0, S), z, Journal(), Melder(log=log))
    bot.pruefe_notfaelle(T, {})
    z.kapital_tagesbeginn = 5300.0
    bot.pruefe_notfaelle(T + timedelta(minutes=1), {})
    assert any("TAGESVERLUST" in x for x in log)


# ---- M16 / M20: Hoechststand dauerhaft, Neustart ----
def test_M16_hoechststand_wird_gespeichert_und_nach_neustart_geladen(tmp_path):
    bot, z = mk_bot(D, tmp_path)
    bot.konto.abgerechnet = 6000.0
    bot.sync_zustand()
    assert notaus.hoechststand_lesen(tmp_path / "HOECHSTSTAND.json")[0] == 6000.0
    # Neustart: neuer Zustand mit Kapital 5000, gespeicherter Hoechststand 6000
    z2 = mk_zustand(D, 5000.0, tmp_path)
    bot2 = Bot(PaperKonto(5000.0, D), z2, Journal(), Melder())
    assert z2.hoechststand == 6000.0 and z2.drawdown == pytest.approx(1 / 6)
    assert bot2.pruefe_notfaelle(T, {}) and notaus.notstopp_aktiv(tmp_path / "NOTSTOPP.json")


def test_M16_defekte_hoechststand_datei_sperrt_kaeufe(tmp_path):
    (tmp_path / "HOECHSTSTAND.json").write_text("{kaputt")
    z = mk_zustand(D, 5000.0, tmp_path)
    bot = Bot(PaperKonto(5000.0, D), z, Journal(), Melder())
    assert z.hoechststand_defekt and not bot.order(mk_order())


def test_M16_fehlende_pfade_je_einzeln_sperren():
    for feld in ("stop_datei", "notstopp_markierung", "hoechststand_datei"):
        z = mk_zustand(D)
        setattr(z, feld, None)
        assert not pruefe_order(mk_order(), z).erlaubt, feld


def test_M20_neustart_freigabe_setzt_hoechststand_auf_kapital_beim_neustart(tmp_path):
    bot, z = mk_bot(D, tmp_path)
    z.hoechststand = 6000.0
    bot.konto.abgerechnet = 5000.0
    bot.pruefe_notfaelle(T, {})                                         # 16,7 % Drawdown: Not-Stopp
    assert notaus.notstopp_aktiv(tmp_path / "NOTSTOPP.json")
    assert not bot.neustart_pruefen(T) and not bot.order(mk_order())    # ohne Freigabe bleibt es gesperrt
    (tmp_path / "NEUSTART-FREIGABE").write_text("")                     # nur Harun legt sie an
    assert bot.neustart_pruefen(T + timedelta(minutes=1))
    assert z.hoechststand == pytest.approx(5000.0) and z.drawdown == 0.0
    assert notaus.hoechststand_lesen(tmp_path / "HOECHSTSTAND.json") == (5000.0, False)
    assert bot.pruefe_notfaelle(T + timedelta(minutes=2), {}) == []     # Not-Stopp loest nicht sofort wieder aus
    assert bot.order(mk_order(zeit=T + timedelta(minutes=3)))


# ---- M4 historische Halal-Liste ----
def fd(sym="X", veroeff=date(2021, 2, 20), sic="7372", **kw):
    d = dict(symbol=sym, branche=None, zinsschulden=100.0, zinsanlagen=100.0, marktkap=[1000.0], umsatz=500.0,
             unerlaubte_einnahmen=5.0, veroeffentlicht=veroeff, sic=sic)
    d.update(kw)
    return H.Fundamentaldaten(**d)


def test_M4_historie_status_je_stichtag_ohne_look_ahead():
    h = H.HalalHistorie([fd(veroeff=date(2021, 2, 20)), fd(veroeff=date(2021, 5, 5), zinsschulden=900.0)])
    assert h.pruefe("X", date(2021, 2, 19)).status == H.UNBEKANNT         # vor der Einreichung
    assert h.pruefe("X", date(2021, 2, 20)).status == H.UNBEKANNT         # Einreichungstag selbst: noch nicht (Z2)
    assert h.pruefe("X", date(2021, 2, 22)).status == H.ERLAUBT           # 20.2. war ein Samstag: Montag 22.2.
    assert h.pruefe("X", date(2021, 5, 4)).status == H.ERLAUBT            # neue Zahlen noch nicht eingereicht
    assert h.pruefe("X", date(2021, 5, 5)).status == H.ERLAUBT            # Einreichungstag: noch der alte Stand (Z2)
    assert h.pruefe("X", date(2021, 5, 6)).status == H.NICHT_ERLAUBT
    assert h.pruefe("X", date(2021, 5, 5) + timedelta(days=121)).status == H.UNBEKANNT   # veraltet
    assert h.pruefe("Y", date(2021, 5, 5)).status == H.UNBEKANNT


def test_M4_historie_ohne_einreichungsdatum_wird_nie_benutzt():
    assert H.HalalHistorie([fd(veroeff=None)]).pruefe("X", date(2021, 6, 1)).status == H.UNBEKANNT
    liste = H.HalalListe.aus_fundamentaldaten(date(2021, 6, 1), [fd(veroeff=None)])
    assert liste.pruefe("X", date(2021, 6, 2)).status == H.UNBEKANNT


def test_M4_historie_wirkt_im_risiko_modul():
    z = mk_zustand(D, halal=H.HalalHistorie([fd(sym="AAPL", veroeff=date(2026, 12, 1))]))
    assert pruefe_order(mk_order(), z).erlaubt
    z2 = mk_zustand(D, halal=H.HalalHistorie([fd(sym="AAPL", veroeff=date(2026, 12, 20))]))
    assert not pruefe_order(mk_order(), z2).erlaubt


# ---- M5 Branchen ----
@pytest.mark.parametrize("sic,erwartet", [("6021", "verboten"), ("2082", "verboten"), ("7990", "verboten"),
                                          ("3489", "verboten"), ("7372", "erlaubt"), ("7011", "unklar"),
                                          ("abc", "unklar"), (None, "unklar")])
def test_branchen_sic(sic, erwartet):
    from tradingbot.branchen import klassifiziere
    assert klassifiziere(sic, None)[0] == erwartet


def test_branchen_beschreibung_aus_edgar_gibt_nicht_frei_aber_schliesst_aus():
    from tradingbot.branchen import klassifiziere
    assert klassifiziere("7372", "Services-Prepackaged Software")[0] == "erlaubt"
    assert klassifiziere("7372", "Commercial Banks")[0] == "verboten"


# ---- EDGAR (nur Offline-Fixtures) ----
def test_edgar_parser_mit_einreichungsdatum():
    sub = edgar.parse_submissions(json.loads((FIX / "edgar_submissions_beispiel.json").read_text()))
    assert sub.sic == "7372" and sub.cik == "0000999001"
    assert [e[0] for e in sub.einreichungen] == ["10-Q", "10-K"]          # 8-K ist kein Bericht
    facts = json.loads((FIX / "edgar_companyfacts_beispiel.json").read_text())
    ds = edgar.parse_companyfacts("BSP", facts, sub)
    assert [d.veroeffentlicht for d in ds] == [date(2021, 2, 20), date(2021, 5, 5)]
    jahr = ds[0]
    assert jahr.umsatz == 1000.0 and jahr.zinsschulden == 100.0 and jahr.zinsanlagen == 50.0
    assert jahr.unerlaubte_einnahmen == 10.0 and jahr.sic == "7372" and jahr.marktkap == []
    assert H.bewerte(jahr)[0] == H.UNBEKANNT                               # ohne Marktkap: nicht erlaubt
    voll = edgar.mit_marktkap(jahr, [2000.0])
    assert H.bewerte(voll)[0] == H.ERLAUBT


def test_edgar_user_agent_nur_aus_env(tmp_path):
    with pytest.raises(edgar.EdgarFehler):
        edgar.EdgarQuelle(tmp_path / "gibt-es-nicht")
    p = tmp_path / ".env"
    p.write_text("SEC_USER_AGENT=hier_name_und_kontakt\n")
    with pytest.raises(edgar.EdgarFehler):
        edgar.EdgarQuelle(p)                                                  # Platzhalter
    p.write_text("SEC_USER_AGENT=Test Kontakt test@example.invalid\n")
    urls = []
    q = edgar.EdgarQuelle(p, abruf=lambda u: urls.append(u) or {})
    q.submissions(5)
    assert urls == ["https://data.sec.gov/submissions/CIK0000000005.json"]


def test_edgar_kein_name_oder_mail_im_code():
    import re
    basis = pathlib.Path(edgar.__file__).parent
    for datei in basis.glob("*.py"):
        assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", datei.read_text(encoding="utf-8")), datei.name


# ---- Universum (Survivorship) ----
def test_universum_enthaelt_delistete_firmen():
    u = Universum.laden(FIX / "universum_beispiel.json")
    assert {p.symbol for p in u.am(date(2018, 1, 2))} == {"ALIVE", "GONE"}
    assert {p.symbol for p in u.am(date(2023, 1, 3))} == {"ALIVE", "NEW"}
    assert [p.symbol for p in u.delistet_bis(date(2023, 1, 3))] == ["GONE"]
    assert u.anteil_ohne_kursdaten(date(2018, 1, 2), {"alive"}) == pytest.approx(0.5)


def test_universum_ungueltige_zeile_wird_abgelehnt():
    with pytest.raises(UniversumFehler):
        Universum.aus_dicts([{"symbol": "X"}])


# ---- Feed IEX/SIP ----
def test_feed_ist_datenmerkmal():
    assert AlpacaQuelle("k", "s").feed == FEED_IEX and AlpacaQuelle("k", "s", feed="sip").name == "alpaca-sip"
    with pytest.raises(ValueError):
        AlpacaQuelle("k", "s", feed="otc")
    b = BeispielQuelle().balken("AAPL", T, T + timedelta(minutes=3))
    assert b and all(x.feed == FEED_SYNTHETISCH for x in b)


def test_iex_abdeckung():
    von, bis = T, T + timedelta(minutes=10)
    voll = BeispielQuelle().balken("AAPL", von, bis)
    assert iex_abdeckung(voll, von, bis) == pytest.approx(1.0)
    assert iex_abdeckung(voll[:5], von, bis) == pytest.approx(0.5)


# ---- M14 Teilverkauf, M15 ----
def test_M14_teilverkauf_rechnet_kaufgebuehr_anteilig():
    bot, z = mk_bot(D)
    bot.order(mk_order(menge=10))
    bot.balken(bar(1))
    bot.order(mk_order(richtung="verkauf", menge=4, zeit=T + timedelta(minutes=2)))
    bot.balken(bar(3))
    bot.order(mk_order(richtung="verkauf", menge=6, zeit=T + timedelta(minutes=4)))
    bot.balken(bar(5))
    erg = sum(f.ergebnis for f in bot.konto.fuellungen if f.ergebnis is not None)
    assert erg == pytest.approx(bot.konto.kapital() - 5000.0)


# ---- M17 ----
def test_M17_manipulation_einzelner_felder_scheitert():
    import dataclasses
    g = pruefe_order(mk_order(menge=1), mk_zustand(D)).geprueft
    for kw in ({"geplantes_risiko_pct": 0.0}, {"variante": S}, {"pruefungen": ()}):
        with pytest.raises(TypeError):
            dataclasses.replace(g, **kw)


# ---- M26: Strategie-Code darf Limits, Risiko, Simulator nicht anfassen ----
VERBOTEN_IMPORT = ("konstanten", "risiko", "simulator", "engine", "notaus", "journal", "melder", "halal",
                   "branchen", "edgar", "universum", "waechter", "importlib", "sys.modules", "__import__",
                   "setattr", "exec(", "eval(", "open(", "os.", "subprocess", "ctypes")


def _strategie_dateien():
    basis = pathlib.Path(__file__).parent.parent / "tradingbot"
    dateien = list(basis.glob("strategie*.py"))
    for ordner in basis.glob("strategie*"):
        if ordner.is_dir():
            dateien += list(ordner.rglob("*.py"))
    return dateien


def test_M26_strategie_code_importiert_keine_schutzmodule():
    dateien = _strategie_dateien()
    assert dateien
    import ast
    for d in dateien:
        baum = ast.parse(d.read_text(encoding="utf-8"))
        namen = []
        for n in ast.walk(baum):
            if isinstance(n, ast.Import):
                namen += [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom):
                namen += [(n.module or "")] + [a.name for a in n.names]
        for n in namen:
            for verboten in ("konstanten", "risiko", "simulator", "engine", "notaus", "journal", "melder", "halal",
                             "importlib", "subprocess", "ctypes"):
                assert verboten not in n.split("."), (d.name, n)
        text = d.read_text(encoding="utf-8")
        for verboten in ("sys.modules", "__import__", "setattr(", "exec(", "eval(", "open(", "os."):
            assert verboten not in text, (d.name, verboten)


def test_M26_kein_schutzmodul_importiert_strategie():
    basis = pathlib.Path(__file__).parent.parent / "tradingbot"
    for name in ("konstanten.py", "risiko.py", "simulator.py", "notaus.py", "halal.py", "engine.py"):
        assert "strategie" not in (basis / name).read_text(encoding="utf-8"), name
