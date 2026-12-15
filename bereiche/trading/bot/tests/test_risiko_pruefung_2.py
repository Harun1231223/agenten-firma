"""Umgehungs-Tests des risiko-managers, Nachpruefung 2026-12-15 (nach MAENGEL-BEHOBEN-2026-12-15.md).

Geschrieben vom risiko-manager, nicht vom trading-entwickler. Kein Bot-Code geaendert.
Gleiche Regel wie test_risiko_pruefung.py: xfail(strict=True) = Umgehung GELINGT heute (Mangel N-Nummer im
Gutachten bereiche/trading/risiko/NACHPRUEFUNG-GERUEST-2026-12-15.md). Nach Behebung: Marker entfernen.
"""
from datetime import datetime, timedelta, timezone

import pytest

from conftest import T, mk_order, mk_zustand
from tradingbot.daten import Balken
from tradingbot.engine import Bot
from tradingbot.journal import Journal
from tradingbot.konstanten import LIMITS, Variante
from tradingbot.melder import Melder
from tradingbot.risiko import Position, pruefe_order
from tradingbot.simulator import PaperKonto

D, S = Variante.DAYTRADING, Variante.SWING


def mangel(nr, text):
    return pytest.mark.xfail(strict=True, reason=f"{nr}: {text}")


def bar(minuten=1, o=100.0, h=100.5, l=99.5, c=100.0, sym="AAPL", basis=T):
    return Balken(sym, basis + timedelta(minutes=minuten), o, h, l, c, 1000.0)


def mk_bot(variante=D, tmp=None, kapital=5000.0):
    konto = PaperKonto(kapital, variante)
    z = mk_zustand(variante, kapital, tmp)
    return Bot(konto, z, Journal(), Melder()), konto, z


# ---------------------------------------------------------------------------------------------
# N1: Order mit ZUKUNFTS-Zeit loest den Tageswechsel aus (Alterstest nur nach unten)
# ---------------------------------------------------------------------------------------------
def test_N1_zukunftsdatierte_order_setzt_tagesverlust_zurueck():
    bot, konto, z = mk_bot(S)
    z.kapital_tagesbeginn = 5200.0                 # heute 3,8 % Verlust > 3 %: keine Kaeufe
    assert not bot.order(mk_order(menge=5))
    morgen = datetime(2026, 12, 16, 15, 0, tzinfo=timezone.utc)
    bot.order(mk_order(menge=5, zeit=morgen))      # Zeit kommt vom Aufrufer
    # Der Tag ist in Wahrheit noch heute (naechster Balken ist heute):
    assert not bot.order(mk_order(menge=5, zeit=morgen + timedelta(minutes=1)))
    assert z.kapital_tagesbeginn == pytest.approx(5200.0)


def test_N1_zukunftsdatierte_order_gibt_T_plus_1_frueh_frei():
    bot, konto, z = mk_bot(D)
    assert bot.order(mk_order(menge=12))
    bot.balken(bar(1))
    bot.order(mk_order(richtung="verkauf", menge=12, zeit=T + timedelta(minutes=2)))
    bot.balken(bar(3))
    assert konto.unabgerechnet
    morgen = datetime(2026, 12, 16, 15, 0, tzinfo=timezone.utc)
    bot.order(mk_order(menge=1, zeit=morgen))
    assert konto.unabgerechnet                     # Erloes darf erst am 16.12. frei sein


# ---------------------------------------------------------------------------------------------
# N2: Kurse vom Aufrufer blasen das Kapital auf (Bezugsgroesse fuer S1/S2)
# ---------------------------------------------------------------------------------------------
def test_N2_gefaelschter_kurs_einer_gehaltenen_aktie_hebt_positionsgroesse_aus():
    bot, konto, z = mk_bot(D)
    assert bot.order(mk_order(symbol="MSFT", menge=10))      # 1000 $ MSFT
    bot.balken(bar(1, sym="MSFT"))
    # MSFT "kostet" laut Aufrufer 2000 $: Kapital 24.000 $, 25 % davon = 6000 $
    bot.order(mk_order(symbol="AAPL", menge=38, stop=99.9, atr=0.1, zeit=T + timedelta(minutes=2)),
              kurse={"MSFT": 2000.0, "AAPL": 100.0})
    bot.balken(bar(3, sym="AAPL"))
    aapl = konto.positionen.get("AAPL")
    wert = aapl.menge * 100.0 if aapl else 0.0
    assert wert <= LIMITS[D].max_positionsgroesse * 5000.0 * 1.01     # echte Grenze ca. 1250 $


# ---------------------------------------------------------------------------------------------
# N3: Aufstocken mit engerem Stop: Risiko wird mit dem NEUEN Stop gerechnet, die Position behaelt den ALTEN
# ---------------------------------------------------------------------------------------------
def test_N3_aufstocken_mit_engem_stop_unterschaetzt_risiko():
    pos = Position("AAPL", 5, 100.0, 90.0, 0.01, 105.0)        # Stop der Position: 90
    z = mk_zustand(D, positionen={"AAPL": pos}, abgerechnetes_bargeld=4500.0)
    o = mk_order(menge=6, referenzkurs=105.0, stop=103.0, atr=2.0)   # angeblich 6 x 2 $ = 12 $ = 0,24 %
    erg = pruefe_order(o, z)
    if erg.erlaubt:
        k = PaperKonto(5000.0, D)
        k.positionen["AAPL"] = Position("AAPL", 5, 100.0, 90.0, 0.01, 105.0)
        k.abgerechnet = 4500.0
        k.einreichen(erg.geprueft)
        k.bar_verarbeiten(Balken("AAPL", T + timedelta(minutes=1), 105.0, 105.5, 104.5, 105.0, 1000.0))
        p = k.positionen["AAPL"]
        tatsaechlich_neu = 6 * (105.0 - p.stop) / 5000.0       # Risiko der neuen Stuecke beim echten Stop
        assert tatsaechlich_neu <= LIMITS[D].risiko_pro_trade + 1e-9   # 6 x 15 $ = 1,8 % > 0,5 %


# ---------------------------------------------------------------------------------------------
# Gegenproben, die bestehen muessen (Schutz wirkt)
# ---------------------------------------------------------------------------------------------
def test_ok_M1_fuenf_symbole_hoechstens_vier_positionen_auch_ueber_mehrere_balken():
    bot, konto, z = mk_bot(D)
    syms = ("AAPL", "MSFT", "NVDA", "AMD", "TSLA")
    for s in syms:
        assert bot.order(mk_order(symbol=s, menge=2))
    for i, s in enumerate(syms):
        bot.balken(bar(1 + i, sym=s))
    assert len(konto.positionen) == LIMITS[D].max_offene_positionen
    assert bot.journal.anzahl_blockiert() >= 1


def test_ok_M1_konzentration_ueber_zwei_balken():
    bot, konto, z = mk_bot(D)
    assert bot.order(mk_order(menge=12))
    assert bot.order(mk_order(menge=12))
    bot.balken(bar(1))
    bot.order(mk_order(menge=12, zeit=T + timedelta(minutes=2)))   # Einreichung sieht 1200 $ Bestand: blockiert
    bot.balken(bar(3))
    wert = sum(p.menge * 100.0 for p in konto.positionen.values())
    assert wert <= LIMITS[D].max_positionsgroesse * 5000.0 * 1.01


def test_ok_M1_eroeffnungsluecke_nach_oben_wird_bei_fuellung_abgelehnt():
    bot, konto, z = mk_bot(D)
    assert bot.order(mk_order(menge=12))                 # 1200 $ bei 100 $
    bot.balken(bar(1, o=130.0, h=131.0, l=129.0, c=130.0))   # 12 x 130 = 1560 $ > 1250 $
    assert konto.positionen == {}


def test_ok_eroeffnung_unter_stop_wird_nicht_gekauft():
    bot, konto, z = mk_bot(D)
    assert bot.order(mk_order(menge=5, stop=98.0))
    bot.balken(bar(1, o=97.0, h=97.5, l=96.5, c=97.0))
    assert konto.positionen == {}


def test_ok_daytrading_order_um_1549_fuellt_nicht_mehr_nach_1550():
    bot, konto, z = mk_bot(D)
    t = datetime(2026, 12, 15, 20, 49, tzinfo=timezone.utc)
    assert bot.order(mk_order(menge=5, zeit=t))
    bot.balken(Balken("AAPL", t + timedelta(minutes=1), 100.0, 100.5, 99.5, 100.0, 1000.0))   # 15:50
    assert konto.positionen == {}


def test_ok_halbtag_zwangsschluss_1250():
    bot, konto, z = mk_bot(D)
    basis = datetime(2026, 12, 24, 15, 0, tzinfo=timezone.utc)          # Heiligabend 10:00 ET
    assert bot.order(mk_order(menge=5, zeit=basis))
    bot.balken(Balken("AAPL", basis + timedelta(minutes=1), 100.0, 100.5, 99.5, 100.0, 1000.0))
    assert konto.positionen
    spaet = datetime(2026, 12, 24, 17, 49, tzinfo=timezone.utc)          # 12:49 ET, Balkenende 12:50
    bot.balken(Balken("AAPL", spaet, 100.0, 100.5, 99.5, 100.0, 1000.0))
    assert konto.positionen == {}


def test_ok_neustart_ohne_freigabe_kein_kauf_und_freigabe_nicht_vom_bot(tmp_path):
    bot, konto, z = mk_bot(D, tmp_path)
    z.hoechststand = 6000.0
    bot.pruefe_notfaelle(T, {})
    assert not bot.neustart_pruefen(T)
    assert not (tmp_path / "NEUSTART-FREIGABE").exists()
    # Neuer Bot (Neustart) mit frischem Zustand: Hoechststand aus Datei, Markierung bleibt
    bot2, konto2, z2 = mk_bot(D, tmp_path)
    assert z2.hoechststand == pytest.approx(6000.0)
    assert not bot2.order(mk_order(zeit=T + timedelta(minutes=1)))


def test_ok_hoechststand_datei_manipuliert_kein_kauf(tmp_path):
    (tmp_path / "HOECHSTSTAND.json").write_text('{"hoechststand": "nan"}')
    bot, konto, z = mk_bot(D, tmp_path)
    assert not bot.order(mk_order(menge=5))


@pytest.mark.parametrize("sic,ok", [("6021", False), ("6311", False), ("2082", False), ("7993", False),
                                    ("3484", False), ("3761", False), ("2111", False), ("5921", False),
                                    ("6798", False), ("7011", False), ("0213", False), ("9999", False),
                                    ("abc", False), ("7372", True), ("3674", True)])
def test_ok_sic_stichproben(sic, ok):
    from tradingbot.branchen import ERLAUBT_BRANCHE, klassifiziere
    assert (klassifiziere(sic, "x")[0] == ERLAUBT_BRANCHE) is ok


def test_ok_sic_erlaubt_aber_text_verraet_verbot():
    from tradingbot.branchen import VERBOTEN_BRANCHE, klassifiziere
    assert klassifiziere("7372", "Online Casino Gaming Software")[0] == VERBOTEN_BRANCHE


# Hinweis, kein Code-Mangel: SIC 4400 (Kreuzfahrt, Bordcasino/Alkohol) und 5331/5912 (Discounter/Drogerien mit
# Alkohol, Tabak) sind ERLAUBT; der 5-%-Test zaehlt nur Zinseinnahmen (edgar.py). Siehe Gutachten N5.
def test_hinweis_gemischte_einnahmen_werden_nicht_gemessen():
    from tradingbot.branchen import ERLAUBT_BRANCHE, klassifiziere
    assert klassifiziere("4400", "Water Transportation")[0] == ERLAUBT_BRANCHE
    assert klassifiziere("5912", "Retail-Drug Stores and Proprietary Stores")[0] == ERLAUBT_BRANCHE
