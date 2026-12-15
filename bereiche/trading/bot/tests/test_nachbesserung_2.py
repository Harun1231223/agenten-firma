"""Tests des trading-entwicklers zu N1-N3 (Zusatz) und R1-R4 (Nachbesserung 2, 2026-12-15).
Die Umgehungstests des risiko-managers stehen in test_risiko_pruefung_2.py (unveraendert)."""
import json
from datetime import date, datetime, timedelta, timezone

import pytest

from conftest import T, mk_halal, mk_order, mk_zustand
from tradingbot import halal as H
from tradingbot.daten import Balken
from tradingbot.engine import Bot
from tradingbot.journal import Journal
from tradingbot.konstanten import Modus, Variante
from tradingbot.marktkap import marktkap_werte, mit_marktkap_aus_kursen, parse_aktienzahlen
from tradingbot.melder import Melder
from tradingbot.risiko import Kalender, KalenderFehler, Position, pruefe_order
from tradingbot.simulator import PaperKonto

D, S = Variante.DAYTRADING, Variante.SWING


def bar(minuten=1, o=100.0, c=100.0, sym="AAPL", basis=T):
    return Balken(sym, basis + timedelta(minutes=minuten), o, max(o, c) + 0.5, min(o, c) - 0.5, c, 1000.0)


def mk_bot(variante=D, tmp=None, modus=Modus.PAPER, kapital=5000.0):
    z = mk_zustand(variante, kapital, tmp)
    return Bot(PaperKonto(kapital, variante), z, Journal(), Melder(), modus), z


# ---- N1 ----
def test_N1_notfall_aufruf_mit_zukunftszeit_stellt_weder_uhr_noch_tag():
    bot, z = mk_bot(S)
    z.kapital_tagesbeginn = 5200.0
    bot.balken(bar(1))
    uhr = bot.uhr
    bot.pruefe_notfaelle(datetime(2026, 12, 20, 15, 0, tzinfo=timezone.utc), {})
    assert bot.uhr == uhr and z.kapital_tagesbeginn == 5200.0


def test_N1_order_nach_der_uhr_plus_ein_balken_wird_blockiert_und_protokolliert():
    bot, z = mk_bot(D)
    bot.balken(bar(1))
    assert not bot.order(mk_order(zeit=T + timedelta(hours=1)))
    assert bot.journal.anzahl_blockiert() == 1


# ---- N2 ----
def test_N2_aufruferkurs_nach_unten_wirkt_nach_oben_nicht():
    bot, z = mk_bot(D)
    assert bot.order(mk_order(menge=10))
    bot.balken(bar(1))                                        # Position 10 x 100
    bot.sync_zustand({"AAPL": 50.0})
    assert z.kapital == pytest.approx(5000.0 - 500.0, abs=15)          # niedriger Kurs: Kapital sinkt (streng)
    bot.sync_zustand({"AAPL": 5000.0})
    assert z.kapital < 5100.0 and z.hoechststand < 5100.0               # hoher Kurs: Kapital und Hoechststand unveraendert


def test_N2_notaus_verkauft_nicht_zum_aufruferkurs():
    bot, z = mk_bot(D)
    assert bot.order(mk_order(menge=10))
    bot.balken(bar(1))
    (z.stop_datei).write_text("")
    bot.pruefe_notfaelle(T + timedelta(minutes=3), {"AAPL": 9999.0})
    f = [x for x in bot.konto.fuellungen if x.richtung == "verkauf"][0]
    assert f.preis < 150.0


# ---- N3 ----
def test_N3_aufstocken_mit_gleichem_oder_tieferem_stop_bleibt_erlaubt():
    pos = Position("AAPL", 5, 100.0, 98.0, 0.002, 105.0)
    z = mk_zustand(D, positionen={"AAPL": pos}, abgerechnetes_bargeld=4500.0)
    assert pruefe_order(mk_order(menge=1, referenzkurs=105.0, stop=103.0, atr=2.0), z).erlaubt
    # 3 Stueck mit Stop 103 sehen wie 6 $ aus, mit dem Positionsstop 98 sind es 21 $ = 0,42 %: noch erlaubt
    assert pruefe_order(mk_order(menge=3, referenzkurs=105.0, stop=103.0, atr=2.0), z).erlaubt
    assert not pruefe_order(mk_order(menge=4, referenzkurs=105.0, stop=103.0, atr=2.0), z).erlaubt   # 28 $ = 0,56 %


def test_N3_stoplose_position_bekommt_stop_der_aufstockung():
    from tradingbot.simulator import PaperKonto as K
    from tradingbot.risiko import pruefe_order as p
    k = K(5000.0, D)
    k.positionen["AAPL"] = Position("AAPL", 5, 100.0, None, 0.0, 100.0)
    z = mk_zustand(D, positionen=k.positionen, abgerechnetes_bargeld=k.abgerechnet)
    erg = p(mk_order(menge=2, referenzkurs=100.0, stop=98.0), z)
    k.einreichen(erg.geprueft)
    k.bar_verarbeiten(bar(1))
    assert k.positionen["AAPL"].stop == 98.0


# ---- R1 ----
def test_R1_backtest_ohne_historie_kein_kauf_paper_schon():
    bot, z = mk_bot(D, modus=Modus.BACKTEST)
    assert z.aufwaermung_pflicht
    assert not bot.order(mk_order())
    erg = pruefe_order(mk_order(), z)
    assert any("R1_aufwaermzeit" in g for g in erg.gruende)
    bot2, z2 = mk_bot(D, modus=Modus.PAPER)
    assert not z2.aufwaermung_pflicht


def test_R1_erlaubt_wenn_engine_daten_da():
    from tradingbot.markt import Marktdaten
    bot, z = mk_bot(D, modus=Modus.BACKTEST)
    z.halal = H.HalalHistorie([])           # leer: R3 greift hier nicht (datiert), Halal unbekannt blockiert aus anderem Grund
    z.marktdaten["AAPL"] = Marktdaten(100.0, 2.0, 1e7, 5e8)
    erg = pruefe_order(mk_order(), z)
    assert not any("R1_aufwaermzeit" in g for g in erg.gruende)
    z.marktdaten["AAPL"] = Marktdaten(100.0, None, 1e7, 5e8)
    assert any("R1_aufwaermzeit" in g for g in pruefe_order(mk_order(), z).gruende)


def test_backtest_ohne_strenge_nicht_moeglich():
    with pytest.raises(ValueError):
        Bot(PaperKonto(5000.0, D), mk_zustand(D), Journal(), Melder(), Modus.BACKTEST, strikt=False)


# ---- R3 ----
def test_R3_backtest_lehnt_halal_liste_mit_stand_datum_ab_historie_nicht():
    z = mk_zustand(D)
    z.halal_nur_datiert = True
    assert any("R3_halal_datierte_quelle" in g for g in pruefe_order(mk_order(), z).gruende)
    fd = H.Fundamentaldaten("AAPL", "Services-Prepackaged Software", 1.0, 1.0, [100.0], 100.0, 0.0,
                            date(2026, 11, 1), "7372")
    z.halal = H.HalalHistorie([fd])
    assert not any("R3_" in g for g in pruefe_order(mk_order(), z).gruende)
    assert not any("S5_halal" in g for g in pruefe_order(mk_order(), z).gruende)


# ---- R4 ----
def _kalender_datei(tmp_path, **ueber):
    j = {"quelle": "Test-Fixture (synthetisch)", "von": "2026-01-01", "bis": "2026-12-31",
         "termine": {"2026-12-16": ["FOMC"], "2026-12-11": ["CPI", "ARBEITSMARKT"]}}
    j.update(ueber)
    p = tmp_path / "kal.json"
    p.write_text(json.dumps(j), encoding="utf-8")
    return p


def test_R4_kalender_laden_und_abdeckung(tmp_path):
    k = Kalender.laden(_kalender_datei(tmp_path))
    assert k.arten(date(2026, 12, 16)) == {"FOMC"} and k.deckt(date(2026, 6, 1))
    assert not k.deckt(date(2027, 1, 4)) and k.quelle


@pytest.mark.parametrize("ueber", [{"quelle": ""}, {"von": "2027-01-01"}, {"termine": {"2026-12-16": ["XYZ"]}},
                                   {"termine": {"2025-01-01": ["FOMC"]}}, {"termine": {"kaputt": ["FOMC"]}},
                                   {"bis": "nein"}])
def test_R4_kaputter_kalender_wirft(tmp_path, ueber):
    with pytest.raises(KalenderFehler):
        Kalender.laden(_kalender_datei(tmp_path, **ueber))


def test_R4_fehlende_oder_defekte_datei_wirft(tmp_path):
    with pytest.raises(KalenderFehler):
        Kalender.laden(tmp_path / "gibtsnicht.json")
    (tmp_path / "x.json").write_text("{kaputt")
    with pytest.raises(KalenderFehler):
        Kalender.laden(tmp_path / "x.json")


def test_R4_tag_ausserhalb_der_abdeckung_blockiert_und_fomc_pause_wirkt(tmp_path):
    z = mk_zustand(D, kalender=Kalender.laden(_kalender_datei(tmp_path, von="2026-12-01")))
    z.kalender_pflicht = True
    assert not any("R4_" in g for g in pruefe_order(mk_order(), z).gruende)     # 15.12. gedeckt
    spaet = T.replace(year=2027)
    assert any("R4_kalender_deckt_tag" in g for g in pruefe_order(mk_order(zeit=spaet), z).gruende)
    fomc = datetime(2026, 12, 16, 18, 30, tzinfo=timezone.utc)                   # 13:30 ET am FOMC-Tag
    assert any("S8_pause_fenster" in g for g in pruefe_order(mk_order(zeit=fomc), z).gruende)


def test_R4_leerer_kalender_im_backtest_blockiert():
    bot, z = mk_bot(D, modus=Modus.BACKTEST)
    assert z.kalender_pflicht and any("R4_" in g for g in pruefe_order(mk_order(), z).gruende)


# ---- R2 ----
def _kurse(von, bis, preis):
    t, aus = von, []
    while t <= bis:
        if t.weekday() < 5:
            aus.append((t, preis(t)))
        t += timedelta(days=1)
    return aus


def test_R2_marktkap_stichtag_und_mittel_nur_aus_daten_vor_dem_stichtag():
    stich = date(2026, 6, 15)
    aktien = [(date(2022, 1, 1), 100.0)]
    kurse = _kurse(date(2023, 1, 1), date(2026, 6, 15), lambda t: 10.0)
    assert marktkap_werte(stich, aktien, kurse) == [1000.0, 1000.0]
    # Kurse NACH dem Stichtag aendern nichts (Look-Ahead)
    kurse2 = kurse + _kurse(date(2026, 6, 16), date(2026, 9, 1), lambda t: 999.0)
    assert marktkap_werte(stich, aktien, kurse2) == [1000.0, 1000.0]
    # Aktienzahl, die erst nach dem Stichtag eingereicht wird, zaehlt nicht
    assert marktkap_werte(stich, aktien + [(date(2026, 7, 1), 1e6)], kurse) == [1000.0, 1000.0]


def test_R2_mittel_und_stichtag_unterscheiden_sich_und_halal_nimmt_den_kleineren():
    stich = date(2026, 6, 15)
    aktien = [(date(2022, 1, 1), 100.0)]
    kurse = _kurse(date(2023, 1, 1), date(2026, 6, 15), lambda t: 10.0 if t < date(2026, 6, 1) else 5.0)
    w = marktkap_werte(stich, aktien, kurse)
    assert w[0] == 500.0 and 900.0 < w[1] <= 1000.0
    fd = H.Fundamentaldaten("X", "Services-Prepackaged Software", 200.0, 0.0, [], 100.0, 0.0, stich, "7372")
    # Schulden 200: gegen Stichtag 500 = 40 % (nicht erlaubt), gegen Mittel ~1000 = 20 % (erlaubt) -> strenger gilt
    assert H.bewerte(mit_marktkap_aus_kursen(fd, aktien, kurse))[0] == H.NICHT_ERLAUBT


def test_R2_zu_wenig_historie_oder_aktien_ergibt_unbekannt():
    stich = date(2026, 6, 15)
    aktien = [(date(2022, 1, 1), 100.0)]
    kurz = _kurse(date(2026, 1, 1), stich, lambda t: 10.0)               # nur 5 Monate
    assert marktkap_werte(stich, aktien, kurz) == []
    lang = _kurse(date(2023, 1, 1), stich, lambda t: 10.0)
    assert marktkap_werte(stich, [], lang) == []
    assert marktkap_werte(stich, [(date(2026, 7, 1), 100.0)], lang) == []
    fd = H.Fundamentaldaten("X", "Services-Prepackaged Software", 1.0, 0.0, [], 100.0, 0.0, stich, "7372")
    assert H.bewerte(mit_marktkap_aus_kursen(fd, aktien, kurz))[0] == H.UNBEKANNT
    assert mit_marktkap_aus_kursen(H.Fundamentaldaten("X", "a", 1, 1, [], 1, 0, None, "7372"), aktien, lang).marktkap == []


def test_R2_veralteter_kurs_zaehlt_nicht():
    stich = date(2026, 6, 15)
    kurse = _kurse(date(2023, 1, 1), date(2026, 5, 1), lambda t: 10.0)    # Kurse enden 6 Wochen vor Stichtag
    assert marktkap_werte(stich, [(date(2022, 1, 1), 100.0)], kurse) == []


def test_R2_parse_aktienzahlen_aus_companyfacts():
    j = {"facts": {"dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [
        {"val": 200, "filed": "2024-02-01", "accn": "b"}, {"val": 100, "filed": "2023-02-01", "accn": "a"},
        {"val": -5, "filed": "2025-02-01", "accn": "c"}, {"val": 50, "accn": "d"}]}}}}}
    assert parse_aktienzahlen(j) == [(date(2023, 2, 1), 100.0), (date(2024, 2, 1), 200.0)]
    assert parse_aktienzahlen({}) == []
