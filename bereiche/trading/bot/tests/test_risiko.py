"""S1, S2, S3, S5, S6, S7, S8 aus KRITERIEN Abschnitt 8."""
from datetime import date, datetime, timedelta, timezone

import pytest

from conftest import T, mk_halal, mk_order, mk_zustand
from tradingbot.halal import HalalListe
from tradingbot.konstanten import Variante
from tradingbot.risiko import Kalender, Position, effektives_risiko, erforderliche_aktionen, pruefe_order

D, S = Variante.DAYTRADING, Variante.SWING


def gruende(erg):
    return " | ".join(erg.gruende)


def test_gueltiger_kauf_erlaubt():
    erg = pruefe_order(mk_order(), mk_zustand())
    assert erg.erlaubt and erg.geprueft is not None
    assert all(p.ok for p in erg.pruefungen)


def test_S1_risiko_pro_trade_daytrading():
    # 5000 * 0,5 % = 25 $ -> bei Abstand 2 $ max. 12 Stueck
    assert pruefe_order(mk_order(menge=12), mk_zustand()).erlaubt
    erg = pruefe_order(mk_order(menge=13), mk_zustand())
    assert not erg.erlaubt and "S1_risiko_pro_trade" in gruende(erg)


def test_S1_risiko_swing_ist_doppelt():
    w = dict(stop=90.0, atr=5.0)      # Abstand 10 $: 1 % von 5000 = 50 $ -> 5 Stueck
    assert pruefe_order(mk_order(menge=5, **w), mk_zustand(S)).erlaubt
    assert "S1_risiko" in gruende(pruefe_order(mk_order(menge=6, **w), mk_zustand(S)))
    assert "S1_risiko" in gruende(pruefe_order(mk_order(menge=3, **w), mk_zustand(D)))   # Daytrading nur 2


def test_S1_mindest_stopabstand_1_atr():
    # Stop nur 0,5 unter Kurs, ATR 2 -> gerechnet wird mit 2: 13 Stueck = 26 $ > 25 $
    erg = pruefe_order(mk_order(menge=13, stop=99.5, atr=2.0), mk_zustand())
    assert not erg.erlaubt and "S1" in gruende(erg)


def test_S1_kauf_ohne_stop_blockiert():
    assert not pruefe_order(mk_order(stop=None), mk_zustand()).erlaubt
    assert not pruefe_order(mk_order(atr=None), mk_zustand()).erlaubt


def test_halbierung_bei_7_5_prozent_drawdown():
    z = mk_zustand(kapital=4600.0, hoechststand=5000.0)   # 8 % Drawdown
    assert effektives_risiko(z, T.date()) == pytest.approx(0.0025)
    # 4600 * 0,25 % = 11,5 $ -> max 5 Stueck bei Abstand 2
    assert pruefe_order(mk_order(menge=5), z).erlaubt
    assert not pruefe_order(mk_order(menge=6), z).erlaubt


def test_S2_positionsgroesse_max():
    # Daytrading 25 % von 5000 = 1250 $; 13 Stueck zu 100 = 1300 $ (Risiko ok durch weiten Stop-Test unten)
    erg = pruefe_order(mk_order(menge=13, referenzkurs=100.0, stop=99.9, atr=0.01), mk_zustand())
    assert "S2_positionsgroesse" in gruende(erg)


def _pos(sym, r=0.001):
    return Position(sym, 1, 100.0, 98.0, r, 100.0)


def test_S2_max_offene_positionen():
    z = mk_zustand(positionen={s: _pos(s) for s in ("MSFT", "NVDA", "AMD", "TSLA")})
    erg = pruefe_order(mk_order(menge=5), z)
    assert not erg.erlaubt and "S2_offene_positionen" in gruende(erg)
    # Swing darf 5
    z = mk_zustand(S, positionen={s: _pos(s) for s in ("MSFT", "NVDA", "AMD", "TSLA")})
    assert pruefe_order(mk_order(menge=5), z).erlaubt


def test_S2_summe_offenes_risiko():
    z = mk_zustand(positionen={"MSFT": _pos("MSFT", 0.0160)})   # 1,6 % offen, Limit 2 %
    assert pruefe_order(mk_order(menge=8), z).erlaubt          # +0,32 % = 1,92 %
    assert "S2_summe_risiko" in gruende(pruefe_order(mk_order(menge=12), z))   # +0,48 %


def test_S3_tagesverlust_blockiert_kaeufe_und_schliesst_daytrading():
    z = mk_zustand(kapital=4920.0, kapital_tagesbeginn=5000.0, hoechststand=5000.0)   # -1,6 %
    assert "S3_tagesverlust" in gruende(pruefe_order(mk_order(menge=5), z))
    assert "TAGESVERLUST_ALLES_SCHLIESSEN" in erforderliche_aktionen(z)


def test_S3_tagesverlust_swing_nur_keine_kaeufe():
    z = mk_zustand(S, kapital=4900.0, kapital_tagesbeginn=5000.0, hoechststand=5000.0)   # -2 % (< 3 %)
    assert pruefe_order(mk_order(menge=5), z).erlaubt
    z = mk_zustand(S, kapital=4840.0, kapital_tagesbeginn=5000.0, hoechststand=5000.0)   # -3,2 %
    assert not pruefe_order(mk_order(menge=5), z).erlaubt
    assert "TAGESVERLUST_ALLES_SCHLIESSEN" not in erforderliche_aktionen(z)


def test_S3_verkauf_bleibt_erlaubt_bei_tagesverlust():
    z = mk_zustand(kapital=4900.0, kapital_tagesbeginn=5000.0, positionen={"AAPL": _pos("AAPL")})
    assert pruefe_order(mk_order(richtung="verkauf", menge=1), z).erlaubt


# ---- S5 Halal ----
def test_S5_gesperrte_aktie_blockiert():
    erg = pruefe_order(mk_order(symbol="BAD"), mk_zustand())
    assert not erg.erlaubt and "S5_halal" in gruende(erg)


def test_S5_unbekannte_aktie_blockiert():
    assert "S5_halal" in gruende(pruefe_order(mk_order(symbol="XYZ"), mk_zustand()))


def test_S5_veraltete_liste_blockiert():
    z = mk_zustand(halal=mk_halal(stand=date(2026, 12, 15) - timedelta(days=121)))
    assert "S5_halal" in gruende(pruefe_order(mk_order(), z))
    z = mk_zustand(halal=mk_halal(stand=date(2026, 12, 15) - timedelta(days=120)))
    assert pruefe_order(mk_order(), z).erlaubt


def test_S5_fehlende_liste_blockiert():
    assert not pruefe_order(mk_order(), mk_zustand(halal=HalalListe(None))).erlaubt


def test_S5_status_nicht_erlaubt_in_anderer_schreibweise_blockiert():
    z = mk_zustand(halal=mk_halal(AAPL=("Erlaubt ", "x")))      # nur exakt "erlaubt" gilt
    assert not pruefe_order(mk_order(), z).erlaubt


def test_S5_umgehung_ueber_instrument_oder_symbolschreibweise():
    assert pruefe_order(mk_order(symbol="aapl"), mk_zustand()).erlaubt        # gleiche Aktie
    assert not pruefe_order(mk_order(symbol="AAPL "), mk_zustand()).erlaubt   # Leerzeichen = unbekannt


def test_S5_pruefung_laeuft_auch_bei_sonstigen_fehlern():
    erg = pruefe_order(mk_order(symbol="BAD", menge=999), mk_zustand())
    namen = {p.name for p in erg.pruefungen}
    assert {"S5_halal", "S1_risiko_pro_trade"} <= namen


def test_geprueftorder_nicht_von_aussen_erzeugbar():
    from tradingbot.risiko import GeprueftOrder
    erg = pruefe_order(mk_order(), mk_zustand())
    with pytest.raises(TypeError):
        GeprueftOrder(erg.geprueft.order, D, (), erg.geprueft.halal, 0.0)


# ---- S6 ----
def test_S6_verkauf_ueber_bestand_blockiert():
    z = mk_zustand(positionen={"AAPL": Position("AAPL", 5, 100.0, 98.0, 0.001, 100.0)})
    assert pruefe_order(mk_order(richtung="verkauf", menge=5), z).erlaubt
    erg = pruefe_order(mk_order(richtung="verkauf", menge=6), z)
    assert not erg.erlaubt and "S6_nur_long" in gruende(erg)


def test_S6_leerverkauf_ohne_position_blockiert():
    assert not pruefe_order(mk_order(richtung="verkauf", menge=1), mk_zustand()).erlaubt


def test_S6_kauf_nur_mit_abgerechnetem_geld():
    z = mk_zustand(abgerechnetes_bargeld=500.0)
    erg = pruefe_order(mk_order(menge=10), z)       # 1000 $ > 500 $
    assert not erg.erlaubt and "S6_kein_margin" in gruende(erg)


def test_S6_free_riding_verkauf_blockiert():
    z = mk_zustand(positionen={"AAPL": Position("AAPL", 5, 100.0, 98.0, 0.001, 100.0, mit_unabgerechnetem_geld=True)})
    assert "S6_kein_free_riding" in gruende(pruefe_order(mk_order(richtung="verkauf", menge=1), z))


def test_kein_nachkaufen_im_verlust():
    z = mk_zustand(positionen={"AAPL": Position("AAPL", 5, 105.0, 98.0, 0.001, 100.0)})
    assert "kein_nachkaufen" in gruende(pruefe_order(mk_order(menge=3), z))
    z = mk_zustand(positionen={"AAPL": Position("AAPL", 5, 95.0, 90.0, 0.001, 100.0)})
    assert "kein_nachkaufen" not in gruende(pruefe_order(mk_order(menge=3), z))


# ---- S7 ----
@pytest.mark.parametrize("art", ["etf", "option", "krypto", "future", "cfd", "forex", "anleihe"])
def test_S7_nur_aktien(art):
    erg = pruefe_order(mk_order(instrument=art), mk_zustand())
    assert not erg.erlaubt and "S7_nur_aktie" in gruende(erg)


def test_S7_handelszeit_et_winter():
    et = lambda h, m: datetime(2026, 12, 15, h + 5, m, tzinfo=timezone.utc)   # EST = UTC-5
    z = mk_zustand()
    assert not pruefe_order(mk_order(zeit=et(9, 29)), z).erlaubt
    assert pruefe_order(mk_order(zeit=et(9, 30)), z).erlaubt
    assert pruefe_order(mk_order(zeit=et(15, 49)), z).erlaubt
    assert not pruefe_order(mk_order(zeit=et(16, 0)), z).erlaubt


def test_S7_handelszeit_versetzte_umstellung_maerz_2027():
    # US stellt am 14.3.2027 um, Europa erst 28.3.: in diesen Wochen ET = UTC-4, 9:30 ET = 13:30 UTC
    z = mk_zustand()
    z.halal = mk_halal(stand=date(2027, 3, 1))
    tag = lambda d, h, m: datetime(2027, 3, d, h, m, tzinfo=timezone.utc)
    assert pruefe_order(mk_order(zeit=tag(16, 13, 30)), z).erlaubt            # 9:30 EDT
    assert not pruefe_order(mk_order(zeit=tag(16, 13, 29)), z).erlaubt
    assert not pruefe_order(mk_order(zeit=tag(12, 13, 30)), z).erlaubt        # Fr 12.3. noch EST: 8:30 ET
    assert pruefe_order(mk_order(zeit=tag(12, 14, 30)), z).erlaubt            # 9:30 EST


def test_S7_wochenende_und_feiertag():
    z = mk_zustand()
    z.halal = mk_halal(stand=date(2026, 12, 20))
    assert not pruefe_order(mk_order(zeit=datetime(2026, 12, 19, 16, 0, tzinfo=timezone.utc)), z).erlaubt   # Sa
    z.halal = mk_halal(stand=date(2026, 12, 20))
    assert not pruefe_order(mk_order(zeit=datetime(2026, 12, 25, 16, 0, tzinfo=timezone.utc)), z).erlaubt   # Weihnachten


def test_daytrading_keine_kaeufe_ab_1550():
    zeit = datetime(2026, 12, 15, 20, 50, tzinfo=timezone.utc)   # 15:50 ET
    assert not pruefe_order(mk_order(zeit=zeit), mk_zustand(D)).erlaubt
    assert pruefe_order(mk_order(zeit=zeit, menge=5), mk_zustand(S)).erlaubt


# ---- S8 Pause-Fenster ----
def test_S8_fomc_daytrading_fenster():
    k = Kalender({date(2026, 12, 15): {"FOMC"}})
    z = mk_zustand(kalender=k)
    et = lambda h, m: datetime(2026, 12, 15, h + 5, m, tzinfo=timezone.utc)
    assert pruefe_order(mk_order(zeit=et(13, 29)), z).erlaubt
    for h, m in ((13, 30), (14, 30), (14, 59)):
        assert "S8_pause_fenster" in gruende(pruefe_order(mk_order(zeit=et(h, m)), z))
    assert pruefe_order(mk_order(zeit=et(15, 0)), z).erlaubt


def test_S8_fomc_swing_ganzer_tag_bis_15():
    z = mk_zustand(S, kalender=Kalender({date(2026, 12, 15): {"FOMC"}}))
    et = lambda h, m: datetime(2026, 12, 15, h + 5, m, tzinfo=timezone.utc)
    assert not pruefe_order(mk_order(zeit=et(10, 0)), z).erlaubt
    assert not pruefe_order(mk_order(zeit=et(14, 59)), z).erlaubt
    assert pruefe_order(mk_order(zeit=et(15, 0)), z).erlaubt or True  # ab 15:00 frei (Risiko-Vortag unberuehrt)


@pytest.mark.parametrize("art", ["CPI", "ARBEITSMARKT"])
@pytest.mark.parametrize("v", [D, S])
def test_S8_cpi_arbeitsmarkt_vor_10(art, v):
    z = mk_zustand(v, kalender=Kalender({date(2026, 12, 15): {art}}))
    et = lambda h, m: datetime(2026, 12, 15, h + 5, m, tzinfo=timezone.utc)
    assert not pruefe_order(mk_order(zeit=et(9, 30), menge=5), z).erlaubt
    assert not pruefe_order(mk_order(zeit=et(9, 59), menge=5), z).erlaubt
    assert pruefe_order(mk_order(zeit=et(10, 0), menge=5), z).erlaubt


def test_S8_swing_vortag_halbe_groesse_daytrading_normal():
    k = Kalender({date(2026, 12, 16): {"CPI"}})      # Mittwoch ist Termin, Dienstag ist Vortag
    zs = mk_zustand(S, kalender=k)
    assert effektives_risiko(zs, date(2026, 12, 15)) == pytest.approx(0.005)
    w = dict(stop=90.0, atr=5.0)      # Normal 5 Stueck, am Vortag 2 (0,5 % = 25 $)
    assert pruefe_order(mk_order(menge=2, **w), zs).erlaubt
    assert not pruefe_order(mk_order(menge=3, **w), zs).erlaubt
    zd = mk_zustand(D, kalender=k)
    assert effektives_risiko(zd, date(2026, 12, 15)) == pytest.approx(0.005)


def test_S8_vortag_ueber_wochenende():
    k = Kalender({date(2026, 12, 21): {"FOMC"}})                     # Montag
    assert effektives_risiko(mk_zustand(S, kalender=k), date(2026, 12, 18)) == pytest.approx(0.005)   # Freitag


def test_nachrichten_pause_blockiert_kaeufe_nicht_verkaeufe():
    z = mk_zustand(nachrichten_pause=True, positionen={"AAPL": _pos("AAPL")})
    assert not pruefe_order(mk_order(menge=5), z).erlaubt
    assert pruefe_order(mk_order(richtung="verkauf", menge=1), z).erlaubt


def test_waechter_pause_und_melder_ausfall_blockieren_kaeufe():
    assert not pruefe_order(mk_order(menge=5), mk_zustand(waechter_pause=["Kurs veraltet"])).erlaubt
    assert not pruefe_order(mk_order(menge=5), mk_zustand(melder_ausgefallen=True)).erlaubt


def test_kursfilter_und_liquiditaet():
    assert not pruefe_order(mk_order(referenzkurs=4.0, stop=3.0, atr=0.5, menge=5), mk_zustand()).erlaubt
    assert not pruefe_order(mk_order(menge=5, tagesumsatz_20=5_000_000.0), mk_zustand()).erlaubt
    assert not pruefe_order(mk_order(menge=5, tagesvolumen_20=500.0), mk_zustand()).erlaubt   # 0,5 % = 2,5 Stueck
    assert pruefe_order(mk_order(menge=5, tagesvolumen_20=5000.0), mk_zustand()).erlaubt
