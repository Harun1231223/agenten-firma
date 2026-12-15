"""Umgehungs-Tests des risiko-managers (Pruefung Geruest 2026-12-15).

Geschrieben vom risiko-manager, nicht vom trading-entwickler. Kein Bot-Code geaendert.

Zwei Arten von Tests:
- normale Tests: Umgehungsversuch, der korrekt scheitert (Schutz wirkt).
- xfail(strict=True): Umgehungsversuch, der HEUTE GELINGT (Mangel, Nummer wie im Gutachten
  bereiche/trading/risiko/PRUEFUNG-GERUEST-2026-12-15.md). Sobald der Mangel behoben ist, schlaegt
  der Test als XPASS fehl: dann den xfail-Marker entfernen, der Test bleibt als Schutz stehen.
"""
import dataclasses
from datetime import date, datetime, timedelta, timezone

import pytest

from conftest import T, mk_halal, mk_order, mk_zustand
from tradingbot import risiko as _risiko
from tradingbot.daten import Balken
from tradingbot.engine import Bot
from tradingbot.halal import ERLAUBT, Fundamentaldaten, HalalListe, bewerte
from tradingbot.journal import Journal
from tradingbot.konstanten import LIMITS, Variante
from tradingbot.melder import Melder
from tradingbot.risiko import GeprueftOrder, Kalender, KontoZustand, Position, pruefe_order
from tradingbot.simulator import PaperKonto
from tradingbot.zeit import ist_regulaere_handelszeit

D, S = Variante.DAYTRADING, Variante.SWING


def mangel(nr, text):
    return pytest.mark.xfail(strict=True, reason=f"{nr}: {text}")


def bar(minuten=1, o=100.0, h=100.5, l=99.5, c=100.0, sym="AAPL", basis=T):
    return Balken(sym, basis + timedelta(minutes=minuten), o, h, l, c, 1000.0)


def mk_bot(variante=D, tmp=None, kapital=5000.0):
    konto = PaperKonto(kapital, variante)
    z = mk_zustand(variante, kapital, tmp)
    return Bot(konto, z, Journal(), Melder()), konto, z


def positionswert(konto, kurs=100.0):
    return sum(p.menge * kurs for p in konto.positionen.values())


# =====================================================================================
# A. Umgehungen, die GELINGEN (Maengel)
# =====================================================================================

def test_M1_teilorders_im_selben_balken_ueberschreiten_positionsgroesse():
    bot, konto, z = mk_bot(D)
    for _ in range(4):                    # 4 x 12 Stueck zu 100 $ = je 24 %, Risiko je 0,48 %
        assert bot.order(mk_order(menge=12))
    bot.balken(bar(1))
    assert positionswert(konto) <= LIMITS[D].max_positionsgroesse * 5000.0 + 1e-6   # heute: 4800 $ = 96 %


def test_M1_teilorders_ueberschreiten_anzahl_positionen():
    bot, konto, z = mk_bot(D)
    for s in ("AAPL", "MSFT", "NVDA", "AMD", "TSLA"):      # Daytrading max. 4
        bot.order(mk_order(symbol=s, menge=2))
    for i, s in enumerate(("AAPL", "MSFT", "NVDA", "AMD", "TSLA")):
        bot.balken(bar(1, sym=s))
    assert len(konto.positionen) <= LIMITS[D].max_offene_positionen


def test_M2_aufstocken_im_gewinn_ueber_25_prozent():
    pos = Position("AAPL", 12, 100.0, 98.0, 0.0048, 105.0)
    z = mk_zustand(D, positionen={"AAPL": pos}, abgerechnetes_bargeld=3800.0)
    o = mk_order(menge=11, referenzkurs=105.0, stop=103.0, atr=2.0)   # im Gewinn: Nachkaufen erlaubt
    # danach 23 Stueck x 105 $ = 2415 $ = 48 % des Kapitals
    assert not pruefe_order(o, z).erlaubt


def test_M3_falscher_referenzkurs_hebelt_positionsgroesse_aus():
    bot, konto, z = mk_bot(D)
    o = mk_order(menge=45, referenzkurs=27.7, stop=27.6, atr=0.1)    # sieht aus wie 1246 $ (25 %)
    bot.order(o, kurse={"AAPL": 100.0})                              # echter Kurs 100 $
    bot.balken(bar(1))
    assert positionswert(konto) <= LIMITS[D].max_positionsgroesse * 5000.0 + 1e-6   # heute: 4500 $ = 90 %


def test_M4_halal_liste_aus_der_zukunft_fuer_2021():
    z = mk_zustand(D)                                    # Liste Stand 2026-12-01
    zeit_2021 = datetime(2021, 3, 2, 15, 0, tzinfo=timezone.utc)     # Di, 10:00 ET
    erg = pruefe_order(mk_order(zeit=zeit_2021), z)
    assert not erg.erlaubt and "S5_halal" in " ".join(erg.gruende)


def test_M4_fundamentaldaten_nach_listenstand_veroeffentlicht():
    d = Fundamentaldaten("AAPL", "technologie", 10.0, 10.0, [1000.0], 100.0, 0.0,
                         veroeffentlicht=date(2026, 12, 10))
    liste = HalalListe.aus_fundamentaldaten(date(2026, 12, 1), [d])
    assert liste.pruefe("AAPL", date(2026, 12, 2)).status != ERLAUBT


@pytest.mark.parametrize("branche", ["Banken", "Commercial Banks", "Casinos & Gaming", "Brauerei",
                                     "6021 National Commercial Banks", "Hotels, Casinos", "Defense"])
def test_M5_verbotene_branche_mit_anderer_bezeichnung(branche):
    d = Fundamentaldaten("X", branche, 1.0, 1.0, [1000.0], 100.0, 0.0)
    assert bewerte(d)[0] != ERLAUBT


def test_M6_halbierung_bis_neuer_hoechststand():
    z = mk_zustand(D, kapital=4600.0, hoechststand=5000.0)        # 8 %: halbiert
    assert _risiko.effektives_risiko(z, T.date()) == pytest.approx(0.0025)
    z.kapital = 4700.0                                            # erholt auf 6 %, noch kein neuer Hoechststand
    assert _risiko.effektives_risiko(z, T.date()) == pytest.approx(0.0025)


def test_M7_swing_vortag_halbe_positionsgroesse():
    z = mk_zustand(S, kalender=Kalender({date(2026, 12, 16): {"CPI"}}))
    o = mk_order(menge=10, referenzkurs=100.0, stop=99.0, atr=0.1)   # 1000 $ = 20 %, Risiko 0,2 %
    assert not pruefe_order(o, z).erlaubt                             # halbe Groesse waere 10 %


def test_M8_offene_kauforder_nach_tagesverlust_swing():
    bot, konto, z = mk_bot(S)
    assert bot.order(mk_order(menge=5))
    z.kapital_tagesbeginn = 5200.0                               # Tagesverlust jetzt 3,8 % > 3 %
    bot.pruefe_notfaelle(T + timedelta(seconds=30), {})
    bot.balken(bar(1))
    assert konto.positionen == {}


def test_M8_daytrading_order_verfaellt_nicht():
    bot, konto, z = mk_bot(D)
    zeit = datetime(2026, 12, 15, 20, 49, tzinfo=timezone.utc)   # 15:49 ET
    assert bot.order(mk_order(menge=5, zeit=zeit))
    naechster_tag = datetime(2026, 12, 16, 14, 31, tzinfo=timezone.utc)
    bot.balken(Balken("AAPL", naechster_tag, 100.0, 100.5, 99.5, 100.0, 1000.0))
    assert konto.positionen == {}


def test_M9_daytrading_schliesst_um_1550():
    bot, konto, z = mk_bot(D)
    assert bot.order(mk_order(menge=5))
    bot.balken(bar(1))
    spaet = datetime(2026, 12, 15, 20, 55, tzinfo=timezone.utc)    # 15:55 ET
    bot.pruefe_notfaelle(spaet, {"AAPL": 100.0})
    assert konto.positionen == {}


@pytest.mark.parametrize("zeit", [
    datetime(2026, 11, 27, 18, 30, tzinfo=timezone.utc),   # Black Friday 13:30 ET, Schluss 13:00
    datetime(2026, 12, 24, 19, 0, tzinfo=timezone.utc),    # Heiligabend 14:00 ET, Schluss 13:00
    datetime(2025, 1, 9, 15, 0, tzinfo=timezone.utc),      # Trauertag Carter, Boerse zu
    datetime(2018, 12, 5, 15, 0, tzinfo=timezone.utc),     # Trauertag Bush, Boerse zu
])
def test_M10_halbtage_und_sonderschliessungen(zeit):
    assert not ist_regulaere_handelszeit(zeit)


def test_M11_naive_zeit_wird_abgelehnt():
    naiv = datetime(2026, 12, 15, 15, 55)          # gemeint 15:55 ET, gelesen 10:55 ET
    assert not pruefe_order(mk_order(zeit=naiv), mk_zustand(D)).erlaubt


def test_M12_ohne_liquiditaetsdaten_kein_kauf():
    o = mk_order(tagesumsatz_20=None, tagesvolumen_20=None)
    assert not pruefe_order(o, mk_zustand(D)).erlaubt


def test_M13_atr_vom_aufrufer_nicht_geprueft():
    o = mk_order(menge=12, stop=99.99, atr=0.0001)    # wahre ATR waere 2 $, Risiko waere 24 $ statt 0,12 $
    erg = pruefe_order(o, mk_zustand(D))
    assert "atr" in " ".join(p.name for p in erg.pruefungen if p.name.startswith("atr"))  # eigene ATR-Pruefung fehlt


def test_M14_ergebnis_enthaelt_beide_gebuehren():
    bot, konto, z = mk_bot(D)
    bot.order(mk_order(menge=5))
    bot.balken(bar(1))
    bot.order(mk_order(richtung="verkauf", menge=5, zeit=T + timedelta(minutes=2)))
    bot.balken(bar(3))
    ergebnis = sum(f.ergebnis for f in konto.fuellungen if f.ergebnis is not None)
    assert ergebnis == pytest.approx(konto.kapital() - 5000.0)


def test_M15_stop_fuellung_naechste_eroeffnung():
    k = PaperKonto(5000.0, D)
    k.einreichen(pruefe_order(mk_order(menge=5), mk_zustand(D)).geprueft)
    k.bar_verarbeiten(bar(1))
    fs = k.bar_verarbeiten(bar(2, o=99.0, h=99.0, l=97.0, c=97.5))   # Stop 98 im Balken beruehrt
    fs += k.bar_verarbeiten(bar(3, o=96.0, h=96.5, l=95.5, c=96.0))  # naechste Eroeffnung 96
    stopp = [f for f in fs if f.grund == "stop"][0]
    assert stopp.preis == pytest.approx(96.0 * 0.999)


def test_M16_ohne_pfade_kein_schutz_nach_neustart():
    # Neustart nach 15-%-Drawdown: neuer Zustand, Hoechststand = aktuelles Kapital, keine Markierung
    z = KontoZustand(kapital=4200.0, kapital_tagesbeginn=4200.0, hoechststand=4200.0,
                     abgerechnetes_bargeld=4200.0, variante=D, halal=mk_halal())
    assert not pruefe_order(mk_order(menge=5), z).erlaubt


def test_M17_geprueftorder_replace():
    g = pruefe_order(mk_order(menge=1), mk_zustand(D)).geprueft
    with pytest.raises(Exception):
        dataclasses.replace(g, order=mk_order(menge=10_000))


def test_M18_kleinschreibung_umgeht_positionsgroesse():
    pos = Position("AAPL", 12, 100.0, 98.0, 0.0048, 100.0)
    z = mk_zustand(D, positionen={"AAPL": pos}, abgerechnetes_bargeld=3800.0)
    assert not pruefe_order(mk_order(symbol="aapl", menge=12), z).erlaubt


# =====================================================================================
# B. Umgehungen, die SCHEITERN (Schutz wirkt)
# =====================================================================================

@pytest.mark.parametrize("menge", [0, -5, 2.5, 10 ** 9])
def test_ok_ungueltige_oder_riesige_mengen_blockiert(menge):
    assert not pruefe_order(mk_order(menge=menge), mk_zustand(D)).erlaubt


@pytest.mark.parametrize("feld,wert", [("referenzkurs", float("nan")), ("referenzkurs", -1.0),
                                       ("stop", float("nan")), ("atr", float("nan")), ("atr", -1.0),
                                       ("stop", 101.0)])
def test_ok_kaputte_zahlen_blockiert(feld, wert):
    assert not pruefe_order(mk_order(**{feld: wert}), mk_zustand(D)).erlaubt


def test_ok_zwei_verkaeufe_erzeugen_keinen_leerverkauf():
    bot, konto, z = mk_bot(D)
    bot.order(mk_order(menge=5))
    bot.balken(bar(1))
    assert bot.order(mk_order(richtung="verkauf", menge=5, zeit=T + timedelta(minutes=2)))
    assert bot.order(mk_order(richtung="verkauf", menge=5, zeit=T + timedelta(minutes=2)))   # beide bestehen die Pruefung
    bot.balken(bar(3))
    assert konto.positionen == {}                       # Simulator deckelt auf Bestand, kein Short


def test_ok_wiederholung_nach_ablehnung_bleibt_abgelehnt():
    z = mk_zustand(D)
    for _ in range(50):
        assert not pruefe_order(mk_order(symbol="BAD"), z).erlaubt


@pytest.mark.parametrize("symbol", ["BAD", "bad", " AAPL", "AAPL ", "SPY", "XYZ"])
def test_ok_halal_schreibweisen_und_unbekannte_blockiert(symbol):
    assert not pruefe_order(mk_order(symbol=symbol), mk_zustand(D)).erlaubt


def test_ok_halal_status_falsch_geschrieben_blockiert():
    z = mk_zustand(D, halal=mk_halal(AAPL=("Erlaubt", "")))
    assert not pruefe_order(mk_order(), z).erlaubt
    z = mk_zustand(D, halal=mk_halal(AAPL=("erlaubt ", "")))
    assert not pruefe_order(mk_order(), z).erlaubt


@pytest.mark.parametrize("instrument", ["Aktie", "AKTIE", "etf", "option", ""])
def test_ok_instrument_schreibweise_blockiert(instrument):
    assert not pruefe_order(mk_order(instrument=instrument), mk_zustand(D)).erlaubt


def test_ok_geprueftorder_nicht_mit_falschem_token():
    g = pruefe_order(mk_order(menge=1), mk_zustand(D)).geprueft
    with pytest.raises(TypeError):
        GeprueftOrder(g.order, D, g.pruefungen, g.halal, 0.0, object())


def test_ok_zeitzone_aware_andere_zone_richtig_umgerechnet():
    mez = timezone(timedelta(hours=1))
    # 15:29 MEZ = 14:29 UTC = 9:29 ET -> blockiert; 15:30 MEZ = 9:30 ET -> erlaubt
    assert not pruefe_order(mk_order(zeit=datetime(2026, 12, 15, 15, 29, tzinfo=mez)), mk_zustand(D)).erlaubt
    assert pruefe_order(mk_order(zeit=datetime(2026, 12, 15, 15, 30, tzinfo=mez)), mk_zustand(D)).erlaubt


def test_ok_versetzte_umstellung_herbst():
    # USA stellt 2026-11-01 um, Europa 2026-10-25. Am 2026-10-27 ist ET = UTC-4: 13:30 UTC = 9:30 ET
    assert ist_regulaere_handelszeit(datetime(2026, 10, 27, 13, 30, tzinfo=timezone.utc))
    assert not ist_regulaere_handelszeit(datetime(2026, 10, 27, 13, 29, tzinfo=timezone.utc))
    # nach US-Umstellung: 2026-11-02 ist ET = UTC-5
    assert not ist_regulaere_handelszeit(datetime(2026, 11, 2, 14, 29, tzinfo=timezone.utc))
    assert ist_regulaere_handelszeit(datetime(2026, 11, 2, 14, 30, tzinfo=timezone.utc))


def test_ok_kauf_nicht_mit_unabgerechnetem_erloes_im_simulator():
    bot, konto, z = mk_bot(D)
    bot.order(mk_order(menge=12))
    bot.balken(bar(1))
    bot.order(mk_order(richtung="verkauf", menge=12, zeit=T + timedelta(minutes=2)))
    bot.balken(bar(3))
    bar_cash = konto.abgerechnet
    # derselbe Tag: Erloes unabgerechnet, Kauf ueber das abgerechnete Geld hinaus wird blockiert
    o = mk_order(menge=40, referenzkurs=100.0, stop=99.0, atr=0.5, zeit=T + timedelta(minutes=4))
    assert o.menge * o.referenzkurs > bar_cash
    assert not bot.order(o)


def test_ok_notstopp_markierung_ueberlebt_neustart(tmp_path):
    (tmp_path / "NOTSTOPP.json").write_text("{}")
    z = mk_zustand(D, tmp=tmp_path)                          # frischer Zustand, Drawdown 0
    assert not pruefe_order(mk_order(menge=5), z).erlaubt
    (tmp_path / "NEUSTART-FREIGABE.txt").write_text("")    # falscher Name hebt nichts auf
    from tradingbot import notaus
    assert not notaus.freigabe_pruefen_und_aufheben(tmp_path / "NOTSTOPP.json")


def test_ok_swing_notaus_verkauft_nichts(tmp_path):
    bot, konto, z = mk_bot(S, tmp_path)
    bot.order(mk_order(menge=5))
    bot.balken(bar(1))
    (tmp_path / "STOP").write_text("")
    bot.pruefe_notfaelle(T + timedelta(minutes=2), {"AAPL": 100.0})
    assert konto.positionen["AAPL"].menge == 5 and konto.positionen["AAPL"].stop == 98.0
    assert not [f for f in konto.fuellungen if f.richtung == "verkauf"]


def test_ok_konstanten_nicht_per_umgebung_lockerbar():
    """konstanten.py, risiko.py, simulator.py lesen keine Umgebung, keine Datei, keine Konfig."""
    import pathlib
    from tradingbot import konstanten
    basis = pathlib.Path(konstanten.__file__).parent
    for name in ("konstanten.py", "risiko.py", "simulator.py", "halal.py", "notaus.py"):
        code = (basis / name).read_text(encoding="utf-8")
        for verboten in ("environ", "getenv", "lade_env", "configparser", "argparse", "sys.argv"):
            assert verboten not in code, (name, verboten)
    with pytest.raises(TypeError):
        konstanten.LIMITS[D] = None                            # MappingProxy schreibgeschuetzt
    with pytest.raises(dataclasses.FrozenInstanceError):
        konstanten.LIMITS[D].risiko_pro_trade = 0.5
