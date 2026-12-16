"""Z8 (Festlegungen vor B): Mindestzahl Trades je Einstellfenster anteilig, eingebaut in die Zeitmaschine.
Synthetisch und offline; ein Test mit den echten Dateien wird uebersprungen, wenn sie fehlen."""
from __future__ import annotations

import json
import os
from datetime import date, timedelta
from types import SimpleNamespace


from tradingbot import zm_walkforward as wf
from tradingbot.strategie_varianten import VARIANTEN, min_trades_einstellen
from tradingbot.zeit import ist_handelstag
from tradingbot.zm_halal import test_historie

REGISTER = os.path.join(os.path.dirname(__file__), "..", "..", "varianten-register.json")


def _stub(trades: int, tage: int = 30):
    t0 = date(2019, 1, 2)
    eq = {t0 + timedelta(days=i): 5000.0 + i + (3 if i % 2 else 0) for i in range(tage)}
    return SimpleNamespace(equity=eq, startkapital=5000.0, handel=[object()] * trades, notstopp_tag=None)


def _tage(von, bis):
    return [von + timedelta(days=i) for i in range((bis - von).days + 1) if ist_handelstag(von + timedelta(days=i))]


def test_anteil_aus_halal_und_handelstagen():
    h = test_historie(["AAA"], date(2019, 6, 1), date(2019, 12, 31))
    a = wf.anteil_einstellfenster(h, ["AAA"], date(2019, 1, 1), date(2019, 12, 31))
    alle = _tage(date(2019, 1, 1), date(2019, 12, 31))
    assert a["tage_gesamt"] == len(alle)
    assert 0 < a["tage_mit_handelbarer_aktie"] < len(alle)
    assert a["anteil"] == a["tage_mit_handelbarer_aktie"] / len(alle)
    # Look-Ahead-Probe: am letzten Tag vor der ersten Einreichung ist nichts handelbar
    erst = date(2019, 6, 1) - timedelta(days=30)
    vor = wf.anteil_einstellfenster(h, ["AAA"], erst - timedelta(days=20), erst - timedelta(days=1))
    assert vor["tage_mit_handelbarer_aktie"] == 0 and vor["anteil"] == 0.0


def test_ohne_symbole_anteil_null():
    h = test_historie(["AAA"], date(2019, 1, 1), date(2019, 12, 31))
    a = wf.anteil_einstellfenster(h, [], date(2019, 1, 1), date(2019, 12, 31))
    assert a["anteil"] == 0.0 and a["tage_mit_handelbarer_aktie"] == 0


def test_bewerte_einstellung_nutzt_uebergebene_mindestzahl():
    assert wf.bewerte_einstellung(_stub(59), "swing", 59) is not None
    assert wf.bewerte_einstellung(_stub(58), "swing", 59) is None


def test_grenzfall_25_prozent(monkeypatch):
    v = VARIANTEN["S01"]
    n_punkte = len(v.rasterpunkte())
    aufrufe = []

    def fake_alle(specs, executor):
        aufrufe.append(len(specs))
        return [_stub(30) for _ in specs]

    monkeypatch.setattr(wf, "_alle", fake_alle)
    # 0,2499: keine Einstellung, es wird nicht einmal gerechnet (Fenster = Bargeld)
    e = wf.einstellen(v, date(2019, 1, 1), date(2019, 12, 31), 5000, None,
                      anteil={"anteil": 0.2499, "tage_mit_handelbarer_aktie": 188, "tage_gesamt": 752})
    assert e["gewaehlt"] is None and e["min_trades"] is None and e["punkte"] == [] and aufrufe == []
    # genau 0,25: Einstellung moeglich, Mindestzahl 30 (Swing)
    e = wf.einstellen(v, date(2019, 1, 1), date(2019, 12, 31), 5000, None,
                      anteil={"anteil": 0.25, "tage_mit_handelbarer_aktie": 188, "tage_gesamt": 752})
    assert e["min_trades"] == 30 and e["anteil"] == 0.25 and e["min_anteil"] == 0.25
    assert aufrufe == [n_punkte] and e["gewaehlt"] is not None
    # 29 Trades bei Mindestzahl 30: alle Punkte ungueltig, Bargeld, aber mit Meta
    monkeypatch.setattr(wf, "_alle", lambda specs, ex: [_stub(29) for _ in specs])
    e = wf.einstellen(v, date(2019, 1, 1), date(2019, 12, 31), 5000, None,
                      anteil={"anteil": 0.25, "tage_mit_handelbarer_aktie": 188, "tage_gesamt": 752})
    assert e["gewaehlt"] is None and e["min_trades"] == 30


def test_meta_in_walk_forward_und_ergebnis(monkeypatch):
    """Anteil und Mindestzahl je Fenster stehen in der Fensterliste der Ergebnisdatei (auch bei Bargeld)."""
    v = VARIANTEN["S01"]
    fw = [wf.Fenster(1, date(2019, 1, 1), date(2019, 12, 31), date(2020, 1, 1), date(2020, 6, 30))]
    wf.kontext_setzen(SimpleNamespace(symbole=["AAA"]), test_historie(["AAA"], date(2019, 11, 1), date(2020, 6, 30)),
                      None)
    monkeypatch.setattr(wf, "_alle", lambda specs, ex: [_stub(200) for _ in specs])
    res = wf.walk_forward(v, 5000, None, None, fw)
    m = res[0]["einstell_meta"]
    assert set(m) == {"anteil", "tage_mit_handelbarer_aktie", "tage_gesamt", "min_trades", "min_anteil"}
    assert m["anteil"] < 0.25 and m["min_trades"] is None
    assert res[0]["einstellung"] is None and res[0]["test"] is None      # Bargeld


def test_register_werte_und_funktion_stimmen_ueberein():
    with open(REGISTER, encoding="utf-8") as f:
        z8 = [x for x in json.load(f)["festlegungen_vor_b"] if x["nr"] == "Z8"][0]
    assert z8["min_anteil"] == wf.MIN_ANTEIL_EINSTELLFENSTER
    for name, w in z8["erwartet_mit_halal_datei_2026_12_16"].items():
        a, b = w["anteil"].split("/") if "/" in w["anteil"] else (w["anteil"], "1")
        x = int(a) / int(b)
        assert min_trades_einstellen("daytrading", x) == w["daytrading"], name
        assert min_trades_einstellen("swing", x) == w["swing"], name
