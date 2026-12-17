"""Festlegungen vor B (2026-12-16): Z8 anteilige Einstell-Mindestzahl, Terminkalender nur mit Wissen zum
Entscheidungszeitpunkt (arten mit Uhrzeit bzw. arten_vortag). Siehe bereiche/trading/FESTLEGUNGEN-VOR-B-2026-12-16.md."""
from __future__ import annotations

import json
import pathlib
from datetime import date, datetime, time

import pytest

from tradingbot.risiko import Kalender
from tradingbot.strategie_daytrading import DaytradingStrategie
from tradingbot.strategie_nachrichten import NORMAL, PAUSE, VORSICHTIG, lage_daytrading, lage_swing
from tradingbot.strategie_varianten import (MIN_TRADES_EINSTELLFENSTER, VARIANTEN, min_trades_einstellen)
from tradingbot.zeit import von_et

REGISTER = pathlib.Path(__file__).parent.parent.parent / "varianten-register.json"


# ---------------- Z8 ----------------
def test_z8_volles_fenster_unveraendert():
    assert MIN_TRADES_EINSTELLFENSTER == {"daytrading": 300, "swing": 120}
    assert min_trades_einstellen("daytrading", 1.0) == 300
    assert min_trades_einstellen("swing", 1.0) == 120


def test_z8_anteilig_aufgerundet_mit_heutigen_anteilen():
    # Anteile aus halal-historie.json (streng, Stand 2026-12-16): F1 365/754, F2 490/754, F3 618/756, F4 742/755
    erwartet = {(365, 754): (146, 59), (490, 754): (195, 78), (618, 756): (246, 99), (742, 755): (295, 118)}
    for (a, n), (dt, sw) in erwartet.items():
        assert min_trades_einstellen("daytrading", a / n) == dt
        assert min_trades_einstellen("swing", a / n) == sw
    # Rate je Handelstag mit Daten nie unter der des vollen Fensters
    for a in (0.25, 0.3, 0.484, 0.65, 0.817, 0.99):
        assert min_trades_einstellen("daytrading", a) / a >= 300 - 1e-9
        assert min_trades_einstellen("swing", a) / a >= 120 - 1e-9


def test_z8_zu_wenig_daten_und_fehleingaben():
    assert min_trades_einstellen("swing", 0.2499) is None
    assert min_trades_einstellen("daytrading", 0.0) is None
    assert min_trades_einstellen("swing", 0.25) == 30
    for x in (-0.1, 1.01, float("nan")):
        with pytest.raises(ValueError):
            min_trades_einstellen("swing", x)


def test_z8_fingerabdruecke_unveraendert_und_festlegung_im_register():
    reg = json.loads(REGISTER.read_text(encoding="utf-8"))
    for e in reg["varianten"]:
        assert e["fingerabdruck"] == VARIANTEN[e["id"]].fingerabdruck()
        # (frueher: ausgewertet_b is None. Seit den B-Laeufen 2026-12-16 steht dort das Datum; die Festlegungen selbst
        # tragen das Datum VOR den Ergebnissen, geprueft ueber den Fingerabdruck oben)
    f = {x["nr"]: x for x in reg["festlegungen_vor_b"]}
    assert f["Z8"]["basis"] == MIN_TRADES_EINSTELLFENSTER
    assert f["Z8"]["min_anteil"] == 0.25


# ---------------- Terminkalender: nur Wissen zum Entscheidungszeitpunkt ----------------
FED_0303 = date(2020, 3, 3)          # unangekuendigte Zinssenkung, Bekanntgabe 10:00 ET
FED_0323 = date(2020, 3, 23)         # unangekuendigt, Uhrzeit nicht belegt (gilt ab 00:00 des Tages)
FOMC_0129 = date(2020, 1, 29)        # regulaere, lange angekuendigte Sitzung


def kalender():
    return Kalender({FED_0303: {"FOMC"}, FED_0323: {"FOMC"}, FOMC_0129: {"FOMC"}},
                    bekanntgabe={FED_0303: {"FOMC": (FED_0303, time(10, 0))}, FED_0323: {"FOMC": (FED_0323, None)}})


def test_daytrading_vorsicht_erst_ab_bekanntgabe():
    k = kalender()
    assert lage_daytrading([], [], k, FED_0303, uhr=time(9, 45)).status == NORMAL
    l = lage_daytrading([], [], k, FED_0303, uhr=time(10, 0))
    assert l.status == VORSICHTIG and l.risiko_faktor == 0.5
    assert lage_daytrading([], [], k, FOMC_0129, uhr=time(9, 31)).status == VORSICHTIG


def test_daytrading_strategie_uebergibt_uhrzeit():
    st = DaytradingStrategie(termine=kalender())
    assert st.lage(von_et(datetime.combine(FED_0303, time(9, 45))), {}).nachrichten.status == NORMAL
    assert st.lage(von_et(datetime.combine(FED_0303, time(10, 1))), {}).nachrichten.status == VORSICHTIG


def test_swing_kennt_unangekuendigte_termine_nicht_am_vorabend():
    k = kalender()
    # Entscheidung nach Schluss Fr 2020-03-20 fuer Mo 03-23: Fed-Aktion war am Freitag noch unbekannt
    assert lage_swing([], k, FED_0323, signal_tag=date(2020, 3, 20)).status == NORMAL
    # angekuendigte Sitzung am Folgetag: Pause wie bisher
    assert lage_swing([], k, FOMC_0129, signal_tag=date(2020, 1, 28)).status == PAUSE
    with pytest.raises(ValueError):
        lage_swing([], k, FOMC_0129, signal_tag=date(2020, 1, 27))
