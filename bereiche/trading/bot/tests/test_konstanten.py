import dataclasses

import pytest

from tradingbot import konstanten as K
from tradingbot.konstanten import LIMITS, Modus, Variante


def test_konstanten_unveraendert():
    """Werte laut KRITERIEN Abschnitt 3. Aenderung nur mit neuer Freigabe von Harun."""
    d, s = LIMITS[Variante.DAYTRADING], LIMITS[Variante.SWING]
    assert (d.risiko_pro_trade, s.risiko_pro_trade) == (0.005, 0.010)
    assert (d.max_positionsgroesse, s.max_positionsgroesse) == (0.25, 0.20)
    assert (d.max_offene_positionen, s.max_offene_positionen) == (4, 5)
    assert (d.max_summe_risiko, s.max_summe_risiko) == (0.02, 0.05)
    assert (d.tagesverlust, s.tagesverlust) == (0.015, 0.03)
    assert (d.slippage_bp, s.slippage_bp) == (10.0, 5.0)
    assert K.HALBIERUNG_DRAWDOWN == 0.075 and K.MAX_DRAWDOWN_NOTSTOPP == 0.15
    assert K.HALAL_LISTE_MAX_ALTER_TAGE == 120 and K.PAPER_STARTKAPITAL == 5000.0


def test_limits_nicht_aenderbar():
    with pytest.raises(dataclasses.FrozenInstanceError):
        LIMITS[Variante.DAYTRADING].risiko_pro_trade = 0.5
    with pytest.raises(TypeError):
        LIMITS[Variante.DAYTRADING] = None


def test_kein_echtgeld_modus():
    assert {m.value for m in Modus} == {"backtest", "paper"}
    with pytest.raises(ValueError):
        Modus("live")


def test_keine_live_url_im_code():
    import pathlib
    import re
    quelle = "\n".join(p.read_text(encoding="utf-8") for p in pathlib.Path(K.__file__).parent.glob("*.py"))
    urls = set(re.findall(r"https?://[\w./-]+", quelle))
    live = [u for u in urls if "alpaca" in u and "paper" not in u and "data." not in u]
    assert live == [], live
    assert not re.search(r"api\.alpaca\.markets", quelle.replace("paper-api.alpaca.markets", ""))
