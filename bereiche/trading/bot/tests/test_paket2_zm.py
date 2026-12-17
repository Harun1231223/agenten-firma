"""Tests Paket 2 (2026-12-17): Parameter-Stabilitaet 1.11, Kapital-Staffel 1.14, Tabelle je Rasterpunkt und Zaehler je Fenster
in der Ergebnisdatei. Nur synthetische Daten (Abschnitt A bzw. erfundene Kurse), KEIN Lauf auf Abschnitt B oder Tresor."""
from __future__ import annotations

import inspect
from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from test_zeitmaschine import daten, halal, kal, sp  # noqa: F401  (Fixtures aus dem vorhandenen Testmodul)
from tradingbot import zm_walkforward as wf
from tradingbot.strategie_varianten import VARIANTEN

FW = wf.Fenster(1, date(2019, 5, 1), date(2019, 9, 30), date(2019, 10, 1), date(2019, 12, 31))
FW2 = wf.Fenster(2, date(2019, 5, 1), date(2019, 9, 30), date(2019, 10, 1), date(2019, 12, 31))


def _res(einstellung, fw=FW, test=None):
    return {"fenster": fw, "einstellung": einstellung, "punkte": [], "test": test, "stress": None, "chancen_trades": None}


# ---------------------------------------------------------------- Tabelle je Rasterpunkt
def _erg(trades=0, notstopp=None, equity=None):
    tage = [date(2019, 10, 1) + timedelta(days=i) for i in range(30)]
    eq = equity or {t: 5000.0 + 10 * i + (7 if i % 3 == 0 else 0) for i, t in enumerate(tage)}
    return SimpleNamespace(handel=[object()] * trades, notstopp_tag=notstopp, equity=eq, startkapital=5000.0)


def test_bewertung_mit_grund_nennt_alle_gruende():
    ok = wf.bewerte_einstellung_mit_grund(_erg(trades=10), 5)
    assert ok["gueltig"] and ok["ziel"] is not None and ok["ungueltig_grund"] == [] and ok["trades"] == 10
    wenig = wf.bewerte_einstellung_mit_grund(_erg(trades=2), 5)
    assert wenig["ziel"] is None and wenig["ungueltig_grund"] == ["zu_wenige_trades"]
    stopp = wf.bewerte_einstellung_mit_grund(_erg(trades=10, notstopp=date(2019, 10, 2)), 5)
    assert stopp["ungueltig_grund"] == ["notstopp"] and stopp["notstopp"] == "2019-10-02"
    dd = wf.bewerte_einstellung_mit_grund(_erg(trades=10, equity={date(2019, 10, 1): 5000.0, date(2019, 10, 2): 4000.0}), 5)
    assert dd["ungueltig_grund"] == ["drawdown_ueber_15_prozent"] and dd["drawdown"] > 0.15
    leer = wf.bewerte_einstellung_mit_grund(_erg(trades=10, equity={date(2019, 10, 1): 5000.0}), 5)
    assert leer["ziel"] is None and leer["ungueltig_grund"] == ["zielwert_nicht_berechenbar"] and not leer["gueltig"]
    alles = wf.bewerte_einstellung_mit_grund(_erg(trades=0, notstopp=date(2019, 10, 2),
                                                  equity={date(2019, 10, 1): 5000.0, date(2019, 10, 2): 4000.0}), 5)
    assert set(alles["ungueltig_grund"]) == {"zu_wenige_trades", "drawdown_ueber_15_prozent", "notstopp"}


def test_bewertung_alt_und_neu_stimmen_ueberein():
    for e, n in ((_erg(trades=10), 5), (_erg(trades=2), 5), (_erg(trades=10, notstopp=date(2019, 10, 2)), 5)):
        assert wf.bewerte_einstellung(e, "swing", n) == wf.bewerte_einstellung_mit_grund(e, n)["ziel"]


def test_einstellen_speichert_tabelle_und_fenstergrund(sp, kal, daten, monkeypatch):
    wf.kontext_setzen(daten, halal(), kal)
    v = VARIANTEN["S01"]
    # Z8-Mindestzahl hier sehr hoch: kein Punkt gueltig, Grund "zu_wenige_trades", Fenster = Bargeld
    monkeypatch.setattr(wf, "min_trades_einstellen", lambda h, a: 10_000)
    e = wf.einstellen(v, FW.einstell_von, FW.einstell_bis, 5000, None)
    assert e["gewaehlt"] is None and e["fenster_grund"] == "kein_gueltiger_rasterpunkt" and len(e["punkte"]) == 9
    for p in e["punkte"]:
        assert set(p) >= {"einstellung", "ziel", "trades", "min_trades", "drawdown", "notstopp", "gueltig", "ungueltig_grund"}
        assert p["ziel"] is None and "zu_wenige_trades" in p["ungueltig_grund"] and p["min_trades"] == 10_000
    # ohne Huerde: mindestens ein Punkt gueltig
    monkeypatch.setattr(wf, "min_trades_einstellen", lambda h, a: 0)
    e2 = wf.einstellen(v, FW.einstell_von, FW.einstell_bis, 5000, None)
    assert e2["fenster_grund"] in ("ok", "kein_gueltiger_rasterpunkt")
    assert (e2["gewaehlt"] is not None) == (e2["fenster_grund"] == "ok")
    assert sum(1 for p in e2["punkte"] if p["gueltig"]) >= (1 if e2["gewaehlt"] else 0)
    # zu wenig Daten im Einstellfenster (Z8): keine Tabelle, eigener Grund
    monkeypatch.setattr(wf, "min_trades_einstellen", lambda h, a: None)
    e3 = wf.einstellen(v, FW.einstell_von, FW.einstell_bis, 5000, None)
    assert e3["gewaehlt"] is None and e3["punkte"] == [] and e3["fenster_grund"] == "zu_wenig_daten_im_einstellfenster"


def test_walkforward_ergebnis_hat_tabelle_zaehler_und_bargeld_grund(sp, kal, daten, monkeypatch):
    wf.kontext_setzen(daten, halal(), kal)
    v = VARIANTEN["S01"]
    monkeypatch.setattr(wf, "min_trades_einstellen", lambda h, a: 0)
    res = wf.walk_forward(v, 5000, None, None, fenster=[FW])
    assert res[0]["fenster_grund"] is not None
    # zweites Fenster als Bargeld erzwingen
    bargeld = {**res[0], "fenster": FW2, "einstellung": None, "test": None, "stress": None,
               "fenster_grund": "kein_gueltiger_rasterpunkt"}
    if res[0]["einstellung"] is None:                     # auch das erste kann Bargeld sein: dann gibt es nichts zu testen
        pytest.skip("kein gueltiger Rasterpunkt auf den synthetischen Daten")
    a = wf.auswerten([res[0], bargeld], daten, 5000, 1, mc_laeufe=200)
    f1, f2 = a["fenster"]
    assert len(f1["rasterpunkte"]) == 9 and all("ungueltig_grund" in p for p in f1["rasterpunkte"])
    assert isinstance(f1["zaehler"], dict) and f1["zaehler"].get("orders_gesendet", 0) > 0
    assert f2["bargeld"] and f2["bargeld_grund"] == "kein_gueltiger_rasterpunkt" and f2["zaehler"] == {}


# ---------------------------------------------------------------- 1.14 Kapital-Staffel
def test_kapital_staffel_vier_stufen_und_bargeld(sp, kal, daten):
    wf.kontext_setzen(daten, halal(), kal)
    v = VARIANTEN["S01"]
    assert wf.KAPITAL_STAFFEL == (2000.0, 5000.0, 10000.0, 25000.0)
    res = [_res({"rsi_schwelle": 10.0, "stop_atr": 3.0}, FW), _res(None, FW2)]
    st = wf.kapital_staffel(v, res, wf.KAPITAL_STAFFEL, None, daten)
    assert set(st) == set(wf.KAPITAL_STAFFEL)
    for k, x in st.items():
        assert x["tage"] > 40 and "vorsprung_pp" in x and x["fenster_bargeld"] == 1 and "fenster_mit_notstopp" in x
    # Bargeld-Fenster zaehlt mit seinen Tagen (gleiche Tagezahl bei jedem Kapital, Fenster 2 deckt dieselben Tage ab)
    assert len({x["tage"] for x in st.values()}) == 1


def test_kapital_staffel_ohne_einstellung_ist_nur_bargeld(sp, kal, daten):
    wf.kontext_setzen(daten, halal(), kal)
    st = wf.kapital_staffel(VARIANTEN["S01"], [_res(None, FW)], (2000.0,), None, daten)
    assert st[2000.0]["fenster_bargeld"] == 1 and st[2000.0]["trades"] == 0


# ---------------------------------------------------------------- 1.11 Parameter-Stabilitaet
def test_nachbarn_s01_sind_keine_20_prozent(sp, kal, daten):
    wf.kontext_setzen(daten, halal(), kal)
    nb = wf.nachbar_stabilitaet(VARIANTEN["S01"], [_res({"rsi_schwelle": 10.0, "stop_atr": 3.0})], 5000, None, daten)
    assert nb["anzahl"] == 4
    s = nb["schritt_prozent"]
    assert s["rsi_schwelle-1"]["min"] == pytest.approx(-50.0) and s["rsi_schwelle+1"]["max"] == pytest.approx(50.0)
    assert s["stop_atr-1"]["max"] == pytest.approx(-100 / 6, abs=0.01) and s["stop_atr+1"]["innerhalb_20_prozent"]
    assert not s["rsi_schwelle-1"]["innerhalb_20_prozent"]
    assert nb["bildet_20_prozent_ab"] is False and "nicht +-20" in nb["hinweis"]
    assert "referenz_vorsprung_pp" in nb and set(nb["fenster_ohne_nachbar"]) == set(nb["nachbarn"])


def test_nachbarn_nur_stop_atr_liegt_innerhalb_20_prozent(sp, kal, daten):
    wf.kontext_setzen(daten, halal(), kal)
    nb = wf.nachbar_stabilitaet(VARIANTEN["S03"], [_res({"stop_atr": 3.0})], 5000, None, daten)
    assert set(nb["nachbarn"]) == {"stop_atr-1", "stop_atr+1"} and nb["bildet_20_prozent_ab"] is True


def test_nachbarn_am_rand_und_bargeld_fenster(sp, kal, daten):
    wf.kontext_setzen(daten, halal(), kal)
    # gewaehlter Wert am Rand: nur eine Richtung; Fenster 2 ohne Einstellung bleibt Bargeld, Fenster 1 hat keinen Nachbarn nach oben
    res = [_res({"stop_atr": 3.5}, FW), _res(None, FW2)]
    nb = wf.nachbar_stabilitaet(VARIANTEN["S03"], res, 5000, None, daten)
    assert set(nb["nachbarn"]) == {"stop_atr-1"} and nb["anzahl"] == 1
    # Rasterschritt 3.5 -> 3.0 ist -14,3 %
    assert nb["schritt_prozent"]["stop_atr-1"]["min"] == pytest.approx(-100 / 7, abs=0.01)
    assert nb["nachbarn"]["stop_atr-1"] is not None


def test_nachbarn_ohne_einstellung_ergeben_nichts(sp, kal, daten):
    wf.kontext_setzen(daten, halal(), kal)
    nb = wf.nachbar_stabilitaet(VARIANTEN["S01"], [_res(None)], 5000, None, daten)
    assert nb["anzahl"] == 0 and nb["mehrheit_ueber_spus"] is False and nb["bildet_20_prozent_ab"] is False


# ---------------------------------------------------------------- Einbindung in den Lauf
def test_lauf_ruft_beide_zusatzrechnungen_auf_und_speichert():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import zeitmaschine_lauf as zl
    quelle = inspect.getsource(zl.walkforward)
    assert "wf.nachbar_stabilitaet(" in quelle and "wf.kapital_staffel(" in quelle and "wf.KAPITAL_STAFFEL" in quelle
    assert 'aus["parameter_stabilitaet"]' in quelle and 'aus["kapital_staffel"]' in quelle
    # beides VOR dem Schliessen des Prozess-Pools (sonst kein executor), und vor dem Register-Eintrag
    assert quelle.index("wf.kapital_staffel(") < quelle.index("n_versuche =") < quelle.index("reg.b_eintragen(")


def test_kriterien_tabelle_enthaelt_1_11_und_1_14_wenn_vorhanden():
    g = {"vorsprung_pp": 1.0, "sharpe": 1.0, "max_drawdown": 0.1, "trades": 300, "profit_faktor": 1.3,
         "ohne_beste_1_prozent_gewinn": 1.0, "groesster_aktienanteil_am_gewinn": 0.1, "benchmark": {"sharpe": 0.5, "max_drawdown": 0.3}}
    a = {"gesamt": g, "stress": {"vorsprung_pp": 1.0}, "fenster": [{"trades": 20, "vorsprung_gesamt_pp": 1.0}], "dsr": {"dsr": 0.5},
         "parameter_stabilitaet": {"ueber_spus": 3, "anzahl": 4, "mehrheit_ueber_spus": True, "bildet_20_prozent_ab": False},
         "kapital_staffel": {"2000": {"vorsprung_pp": 1.0}, "5000": {"vorsprung_pp": 2.0}, "10000": {"vorsprung_pp": 3.0},
                             "25000": {"vorsprung_pp": 4.0}}}
    k = wf.kriterien(a, "swing")
    assert k["1.11 Parameter-Stabilitaet (Naeherung: naechster Rasterpunkt)"]["ok"] is True
    assert k["1.11 Parameter-Stabilitaet (Naeherung: naechster Rasterpunkt)"]["naeherung"] is True
    assert k["1.14 Mindestkapital ausgewiesen"]["ok"] is True
    del a["kapital_staffel"]["25000"]
    assert wf.kriterien(a, "swing")["1.14 Mindestkapital ausgewiesen"]["ok"] is False
    del a["parameter_stabilitaet"], a["kapital_staffel"]
    k2 = wf.kriterien(a, "swing")
    assert not any(n.startswith(("1.11", "1.14")) for n in k2)
