"""S4, S9, T+1, Kostenmodell, S6 im Simulator, Journal-Anbindung."""
from datetime import date, datetime, timedelta, timezone

import pytest

from conftest import T, mk_order, mk_zustand
from tradingbot import notaus
from tradingbot.daten import Balken
from tradingbot.engine import Bot
from tradingbot.journal import Journal
from tradingbot.konstanten import Modus, Variante
from tradingbot.melder import Melder
from tradingbot.risiko import pruefe_order
from tradingbot.simulator import PaperKonto, SimulatorFehler, gebuehr, regulatorisch

D, S = Variante.DAYTRADING, Variante.SWING


def bar(minuten=1, o=100.0, h=100.5, l=99.5, c=100.0, sym="AAPL"):
    return Balken(sym, T + timedelta(minutes=minuten), o, h, l, c, 1000.0)


def mk_bot(variante=D, tmp=None, kapital=5000.0):
    konto = PaperKonto(kapital, variante)
    z = mk_zustand(variante, kapital, tmp)
    return Bot(konto, z, Journal(), Melder()), konto, z


# ---- Kostenmodell ----
def test_gebuehr_mindestens_1_dollar():
    assert gebuehr(10, 1000.0) == 1.0
    assert gebuehr(100, 10_000.0) == 1.0          # 0,5 $ -> Minimum 1 $


def test_gebuehr_pro_aktie_ueber_minimum():
    assert gebuehr(1000, 100_000.0) == pytest.approx(5.0)    # 1000 * 0,005


def test_gebuehr_deckel_ein_prozent_des_wertes():
    assert gebuehr(10_000, 20_000.0) == pytest.approx(50.0)    # roh 50 $, Deckel 200 $ greift nicht
    assert gebuehr(10_000, 2_000.0) == pytest.approx(20.0)     # Deckel greift (1 % von 2000 = 20 < 50)


def test_regulatorische_gebuehr_nur_auf_verkauf():
    assert regulatorisch(10_000.0) == pytest.approx(1.0)       # 0,01 %
    k = PaperKonto(5000.0, D)
    z = mk_zustand(D)
    k.einreichen(pruefe_order(mk_order(menge=5), z).geprueft)
    k.bar_verarbeiten(bar(1))
    kauf = k.fuellungen[0]
    assert kauf.gebuehr == 1.0                                 # kein regulatorischer Anteil beim Kauf


def test_slippage_daytrading_10bp_swing_5bp_stress_doppelt():
    for v, bp, faktor in ((D, 10, 1), (S, 5, 1), (D, 20, 2), (S, 10, 2)):
        k = PaperKonto(5000.0, v, slippage_faktor=faktor)
        k.einreichen(pruefe_order(mk_order(menge=5), mk_zustand(v)).geprueft)
        f = k.bar_verarbeiten(bar(1, o=100.0))[0]
        assert f.preis == pytest.approx(100.0 * (1 + bp / 10000))
        assert f.slippage_bp == bp * 1.0


def test_verkauf_slippage_gegen_uns_und_regulatorisch():
    k = PaperKonto(5000.0, D)
    k.einreichen(pruefe_order(mk_order(menge=5), mk_zustand(D)).geprueft)
    k.bar_verarbeiten(bar(1))
    z = mk_zustand(D, positionen=k.positionen)
    k.einreichen(pruefe_order(mk_order(richtung="verkauf", menge=5, zeit=T + timedelta(minutes=2)), z).geprueft)
    f = k.bar_verarbeiten(bar(3, o=100.0))[0]
    assert f.preis == pytest.approx(100.0 * (1 - 0.001))
    assert f.gebuehr == pytest.approx(1.0 + 0.0001 * f.preis * 5)


def test_ausfuehrung_erst_im_naechsten_balken_kein_lookahead():
    k = PaperKonto(5000.0, D)
    k.einreichen(pruefe_order(mk_order(menge=5, zeit=T + timedelta(minutes=1)), mk_zustand(D)).geprueft)
    assert k.bar_verarbeiten(bar(1)) == []               # Balken beginnt zur Signalzeit -> nicht fuellbar
    assert len(k.bar_verarbeiten(bar(2))) == 1


def test_stop_fuellung_schlechterer_wert_und_slippage():
    k = PaperKonto(5000.0, D)
    k.einreichen(pruefe_order(mk_order(menge=5), mk_zustand(D)).geprueft)
    k.bar_verarbeiten(bar(1))
    assert k.bar_verarbeiten(bar(2, o=97.0, h=97.5, l=96.0, c=96.5)) == []   # Stop beruehrt: Fuellung erst im NAECHSTEN Balken
    fs = k.bar_verarbeiten(bar(3, o=97.0, h=97.5, l=96.0, c=96.5))
    assert fs[0].grund == "stop" and fs[0].preis == pytest.approx(97.0 * 0.999)      # Eroeffnung ist schlechter
    k2 = PaperKonto(5000.0, D)
    k2.einreichen(pruefe_order(mk_order(menge=5), mk_zustand(D)).geprueft)
    k2.bar_verarbeiten(bar(1))
    k2.bar_verarbeiten(bar(2, o=99.0, h=99.0, l=97.0, c=97.5))
    f = k2.bar_verarbeiten(bar(3, o=99.0, h=99.0, l=98.5, c=98.7))[0]
    assert f.preis == pytest.approx(98.0 * 0.999)                                    # Stop-Kurs ist schlechter


# ---- T+1 / S6 im Simulator ----
def test_T_plus_1_erloes_erst_am_naechsten_handelstag():
    k = PaperKonto(5000.0, D)
    k.einreichen(pruefe_order(mk_order(menge=5), mk_zustand(D)).geprueft)
    k.bar_verarbeiten(bar(1))
    vor = k.abgerechnet
    z = mk_zustand(D, positionen=k.positionen)
    k.einreichen(pruefe_order(mk_order(richtung="verkauf", menge=5, zeit=T + timedelta(minutes=2)), z).geprueft)
    k.bar_verarbeiten(bar(3))
    assert k.abgerechnet == pytest.approx(vor)           # nichts frei
    assert len(k.unabgerechnet) == 1
    k.tag_abschluss(date(2026, 12, 15))
    assert k.abgerechnet == pytest.approx(vor)           # gleicher Tag: noch nicht
    k.tag_abschluss(date(2026, 12, 16))
    assert k.abgerechnet > vor + 400


def test_T_plus_1_ueber_wochenende_und_feiertag():
    from tradingbot.zeit import naechster_handelstag
    assert naechster_handelstag(date(2026, 12, 18)) == date(2026, 12, 21)    # Fr -> Mo
    assert naechster_handelstag(date(2026, 12, 24)) == date(2026, 12, 28)    # Do vor Weihnachten (Fr frei) -> Mo


def test_S6_kein_kauf_mit_unabgerechnetem_geld_im_simulator():
    k = PaperKonto(1000.0, D)
    k.unabgerechnet.append((date(2026, 12, 16), 4000.0))            # viel Geld, aber nicht abgerechnet
    z = mk_zustand(D, kapital=5000.0, abgerechnetes_bargeld=1000.0)
    g = pruefe_order(mk_order(menge=2, stop=95.0, atr=5.0), z)
    assert g.erlaubt
    k.einreichen(g.geprueft)
    k.bar_verarbeiten(bar(1, o=600.0, h=600.0, l=600.0, c=600.0))   # Kurs sprang: Kosten 1200 > 1000 abgerechnet
    assert k.positionen == {} and k.abgerechnet == 1000.0


def test_S6_simulator_nimmt_nur_geprueftes_order():
    with pytest.raises(SimulatorFehler):
        PaperKonto(5000.0, D).einreichen(mk_order())


def test_S6_verkauf_nie_ueber_bestand_im_simulator():
    k = PaperKonto(5000.0, D)
    k.einreichen(pruefe_order(mk_order(menge=5), mk_zustand(D)).geprueft)
    k.bar_verarbeiten(bar(1))
    z = mk_zustand(D, positionen=k.positionen)
    g = pruefe_order(mk_order(richtung="verkauf", menge=5, zeit=T + timedelta(minutes=2)), z).geprueft
    k.einreichen(g)
    k.positionen["AAPL"].menge = 2        # Bestand schrumpft nachtraeglich (z. B. Stop lief)
    f = k.bar_verarbeiten(bar(3))[0]
    assert f.menge == 2 and "AAPL" not in k.positionen


# ---- S9 Not-Aus ----
def test_S9_stop_datei_blockiert_neue_kaeufe(tmp_path):
    z = mk_zustand(D, tmp=tmp_path)
    assert pruefe_order(mk_order(menge=5), z).erlaubt
    (tmp_path / "STOP").write_text("")
    erg = pruefe_order(mk_order(menge=5), z)
    assert not erg.erlaubt and "S9_not_aus_datei" in " ".join(erg.gruende)


def test_S9_daytrading_notaus_schliesst_alles_und_storniert(tmp_path):
    bot, konto, z = mk_bot(D, tmp_path)
    assert bot.order(mk_order(menge=5))
    bot.balken(bar(1))
    assert "AAPL" in konto.positionen
    assert bot.order(mk_order(symbol="MSFT", menge=5, zeit=T + timedelta(minutes=2)))     # offene Order
    (tmp_path / "STOP").write_text("")
    dauer = bot.not_aus_ausfuehren(T + timedelta(minutes=3), {"AAPL": 100.0})
    assert dauer < 60
    assert konto.positionen == {} and konto.offene_orders == []
    assert not bot.order(mk_order(zeit=T + timedelta(minutes=4)))                          # neue Kaeufe blockiert
    assert any(t["richtung"] == "verkauf" for t in bot.journal.alle_trades())


def test_S9_swing_notaus_nur_keine_kaeufe_stops_bleiben(tmp_path):
    bot, konto, z = mk_bot(S, tmp_path)
    assert bot.order(mk_order(menge=5))
    bot.balken(bar(1))
    assert bot.order(mk_order(symbol="MSFT", menge=5, zeit=T + timedelta(minutes=2)))     # offene Kauf-Order
    (tmp_path / "STOP").write_text("")
    bot.not_aus_ausfuehren(T + timedelta(minutes=3), {"AAPL": 100.0})
    assert "AAPL" in konto.positionen and konto.positionen["AAPL"].stop == 98.0           # Position + Stop bleiben
    assert konto.offene_orders == []                                                      # offene Kaeufe storniert
    assert bot.balken(bar(4, o=99.0, h=99.0, l=97.0, c=97.5)) == []                       # Stop beruehrt
    f = bot.balken(bar(5, o=97.5, h=98.0, l=97.0, c=97.5))                                # Stop greift weiterhin
    assert f and f[0].grund == "stop"
    assert not bot.order(mk_order(symbol="NVDA", zeit=T + timedelta(minutes=6)))


def test_S9_notaus_funktioniert_ohne_melder_und_dashboard(tmp_path):
    bot, konto, z = mk_bot(D, tmp_path)
    assert bot.order(mk_order(menge=5))
    bot.balken(bar(1))
    def tot(*a, **k):
        raise RuntimeError("Melder tot")
    bot.melder.melde = tot                                        # Melder ausgefallen
    (tmp_path / "STOP").write_text("")
    bot.not_aus_ausfuehren(T + timedelta(minutes=2), {"AAPL": 100.0})
    assert konto.positionen == {}


# ---- S4 Not-Stopp bei 15 % Drawdown ----
def test_S4_notstopp_bei_15_prozent_und_kein_selbststart(tmp_path):
    bot, konto, z = mk_bot(D, tmp_path)
    assert bot.order(mk_order(menge=5))
    bot.balken(bar(1))
    z.hoechststand = 6000.0                                        # Konto steht ~16 % unter Hoechststand
    aktionen = bot.pruefe_notfaelle(T + timedelta(minutes=2), {"AAPL": 100.0})
    assert "NOTSTOPP_ALLES_SCHLIESSEN" in aktionen
    assert konto.positionen == {}
    assert notaus.notstopp_aktiv(tmp_path / "NOTSTOPP.json")
    # Neustart-Versuch: Kapital erholt sich, Markierung bleibt, Kaeufe bleiben blockiert
    z.hoechststand = konto.kapital()
    assert not bot.order(mk_order(zeit=T + timedelta(minutes=5)))
    assert notaus.freigabe_pruefen_und_aufheben(tmp_path / "NOTSTOPP.json") is False
    assert notaus.notstopp_aktiv(tmp_path / "NOTSTOPP.json")


def test_S4_nur_freigabe_datei_von_harun_hebt_auf(tmp_path):
    m = tmp_path / "NOTSTOPP.json"
    notaus.notstopp_setzen(m, "test")
    assert not notaus.freigabe_pruefen_und_aufheben(m)
    (tmp_path / "NEUSTART-FREIGABE").write_text("")
    assert notaus.freigabe_pruefen_und_aufheben(m)
    assert not notaus.notstopp_aktiv(m) and not (tmp_path / "NEUSTART-FREIGABE").exists()
    z = mk_zustand(D, tmp=tmp_path)
    assert pruefe_order(mk_order(menge=5), z).erlaubt


def test_S4_kein_code_erzeugt_die_freigabe_datei():
    """Der Bot darf NEUSTART-FREIGABE nie selbst anlegen. Nur lesen/loeschen."""
    import pathlib, re
    for p in pathlib.Path(notaus.__file__).parent.glob("*.py"):
        text = p.read_text(encoding="utf-8")
        for m in re.finditer(r"open\(([^)]*)\)", text):
            if "freigabe" in m.group(1).lower():
                assert "'w'" not in m.group(1) and '"w"' not in m.group(1)
    assert "NEUSTART-FREIGABE" in pathlib.Path(notaus.__file__).read_text(encoding="utf-8")


def test_S4_notstopp_markierung_blockiert_auch_ohne_drawdown(tmp_path):
    notaus.notstopp_setzen(tmp_path / "NOTSTOPP.json", "x")
    erg = pruefe_order(mk_order(menge=5), mk_zustand(D, tmp=tmp_path))
    assert not erg.erlaubt and "S4_notstopp" in " ".join(erg.gruende)


# ---- Journal-Anbindung (S15) ----
def test_S15_jede_order_protokolliert_mit_allen_feldern():
    bot, konto, z = mk_bot(D)
    assert bot.order(mk_order(menge=5, begruendung="Test-Signal", signal_werte={"rsi": 31}))
    assert not bot.order(mk_order(symbol="BAD", menge=5))
    bot.balken(bar(1))
    t = bot.journal.alle_trades()
    assert len(t) == 1 and bot.journal.anzahl_blockiert() == 1
    r = t[0]
    assert r["begruendung"] == "Test-Signal" and '"rsi": 31' in r["signal_werte"]
    assert r["modus"] == "paper" and r["variante"] == "daytrading"
    assert r["halal_status"] == "erlaubt" and r["halal_listendatum"] == "2026-12-01"
    assert r["geplantes_risiko_pct"] == pytest.approx(0.2) and r["stop"] == 98.0
    assert "S5_halal" in r["limit_pruefungen"] and r["gebuehr"] == 1.0 and r["slippage_bp"] == 10.0


def test_kein_echtgeld_modus_im_bot():
    with pytest.raises(ValueError):
        Bot(PaperKonto(5000.0, D), mk_zustand(D), Journal(), Melder(), modus="live")
