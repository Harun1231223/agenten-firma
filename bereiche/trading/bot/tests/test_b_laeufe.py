"""b_laeufe.py (Start-Skript Abschnitt B): Reihenfolge, Ausgabeorte, Anhalten bei Abweichung. Rechnet nichts, kein Register-Schreiben."""
import json
from pathlib import Path

import pytest

import b_laeufe as b


def test_reihenfolge_und_grenzen():
    assert b.REIHENFOLGE == ("S03", "S01", "S02", "S04", "S05", "D01", "D02", "D03")
    assert b.MAX_PROZESSE == 3
    assert "zins-vortragen" not in b.HALAL_DATEI and b.HALAL_DATEI.endswith("halal-historie.json")
    assert set(b.SOLL) == {"halal_sha256", "symbole_sha256", "kalender_sha256"}
    cmd = b.lauf_befehl("S03")
    assert "--bestaetigt-durch-risiko-manager" in cmd and cmd[cmd.index("--prozesse") + 1] == "3"
    assert cmd[cmd.index("--halal-datei") + 1] == b.HALAL_DATEI
    assert "tresor" not in " ".join(cmd)


def test_ausgabeorte_liegen_nicht_unter_bot():
    bot = str(b.HIER).lower()
    for p in (b.ERGEBNISSE, b.LOGDIR):
        assert not str(Path(p).resolve()).lower().startswith(bot)
    from tradingbot.zm_register import REGISTER_STANDARD
    assert not str(Path(REGISTER_STANDARD).resolve()).lower().startswith(bot)


def test_unsauberer_code_stand_haelt_an(monkeypatch):
    monkeypatch.setattr(b, "arbeitsstand", lambda: (False, "abcdef12", " M bereiche/trading/bot/x.py"))
    with pytest.raises(b.Halt, match="nicht sauber"):
        b.vorab("S03", None, set())


def test_head_wechsel_haelt_an(monkeypatch):
    monkeypatch.setattr(b, "arbeitsstand", lambda: (True, "bbbbbbbb", ""))
    with pytest.raises(b.Halt, match="HEAD"):
        b.vorab("S01", {"commit": "aaaaaaaa"}, set())


def _reg(monkeypatch, tmp_path, lauf, laengen=(3, 3, 3, 3, 3)):
    datei = tmp_path / "B-S03.json"
    k = ("tage", "bot", "spus", "fenster_nr", "slippage_anteil")
    datei.write_text(json.dumps({"fenster": [{"bargeld": True}, {}], "n_versuche": 1,
                                 "rohreihen": {n: [0] * m for n, m in zip(k, laengen)}}), encoding="utf-8")
    monkeypatch.setattr(b, "register_lesen", lambda: {"S03": {"ausgewertet_b": "2026-12-16", "lauf_b": lauf,
                                                              "ergebnis_b": {"datei": str(datei)}}})


def _lauf(**ueber):
    return {**b.SOLL, "commit": "c" * 40, "arbeitsstand_sauber": True, **ueber}


def test_nachher_ok_zaehlt_bargeld(monkeypatch, tmp_path):
    _reg(monkeypatch, tmp_path, _lauf())
    f = b.nachher("S03", None, "c" * 40, set())
    assert f["bargeld_fenster"] == 1 and f["fenster_anzahl"] == 2 and f["laengen_rohreihen"] == 3


@pytest.mark.parametrize("ueber,text", [({"halal_sha256": "x"}, "Vorgaben"), ({"kalender_sha256": "x"}, "Vorgaben"),
                                        ({"symbole_sha256": "x"}, "Vorgaben"), ({"commit": "d" * 40}, "Commit"),
                                        ({"arbeitsstand_sauber": False}, "arbeitsstand_sauber")])
def test_nachher_haelt_bei_abweichung_an(monkeypatch, tmp_path, ueber, text):
    _reg(monkeypatch, tmp_path, _lauf(**ueber))
    with pytest.raises(b.Halt, match=text):
        b.nachher("S03", None, "c" * 40, set())


def test_nachher_abweichung_vom_ersten_lauf(monkeypatch, tmp_path):
    _reg(monkeypatch, tmp_path, _lauf())
    erster = {**b.SOLL, "halal_sha256": "anders", "commit": "c" * 40}
    with pytest.raises(b.Halt):
        b.nachher("S03", erster, "c" * 40, set())


def test_nachher_ungleiche_laengen(monkeypatch, tmp_path):
    _reg(monkeypatch, tmp_path, _lauf(), laengen=(3, 3, 2, 3, 3))
    with pytest.raises(b.Halt, match="Laengen"):
        b.nachher("S03", None, "c" * 40, set())


def test_ergebnisdatei_ohne_registereintrag(monkeypatch, tmp_path):
    monkeypatch.setattr(b, "register_lesen", lambda: {"S03": {}})
    monkeypatch.setattr(b, "ergebnisdateien", lambda vid: ["D:/x/B-S03-2026.json"])
    with pytest.raises(b.Halt, match="NICHT im Register"):
        b.nachher("S03", None, "c" * 40, set())
