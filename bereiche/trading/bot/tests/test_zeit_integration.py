from datetime import date, datetime, timezone

from conftest import mk_zustand
from tradingbot.daten import BeispielQuelle
from tradingbot.engine import Bot
from tradingbot.journal import Journal
from tradingbot.konstanten import Modus, Variante
from tradingbot.melder import Melder
from tradingbot.simulator import PaperKonto
from tradingbot.strategie import LeereStrategie
from tradingbot import zeit as Z


def test_sommerzeit_usa_2027():
    assert Z.et_offset_stunden(datetime(2027, 3, 14, 6, 59, tzinfo=timezone.utc)) == -5
    assert Z.et_offset_stunden(datetime(2027, 3, 14, 7, 0, tzinfo=timezone.utc)) == -4
    assert Z.et_offset_stunden(datetime(2027, 11, 7, 5, 59, tzinfo=timezone.utc)) == -4
    assert Z.et_offset_stunden(datetime(2027, 11, 7, 6, 0, tzinfo=timezone.utc)) == -5


def test_feiertage_2026():
    f = Z.boersenfeiertage(2026)
    assert {date(2026, 1, 1), date(2026, 4, 3), date(2026, 7, 3), date(2026, 11, 26), date(2026, 12, 25)} <= f
    assert date(2026, 12, 15) not in f and Z.ist_handelstag(date(2026, 12, 15))


def test_zu_et_und_zurueck():
    u = datetime(2027, 7, 1, 13, 30, tzinfo=timezone.utc)
    assert Z.zu_et(u).hour == 9 and Z.von_et(Z.zu_et(u)) == u


def test_ende_zu_ende_mit_leerer_strategie_keine_orders():
    q = BeispielQuelle()
    b = q.balken("AAPL", datetime(2026, 12, 15, 14, 0, tzinfo=timezone.utc), datetime(2026, 12, 15, 22, 0, tzinfo=timezone.utc))
    bot = Bot(PaperKonto(5000.0, Variante.DAYTRADING), mk_zustand(Variante.DAYTRADING), Journal(), Melder(), Modus.BACKTEST)
    s = LeereStrategie()
    for x in b:
        assert s.signale(x.zeit, {"AAPL": [x]}) == []
        assert bot.balken(x) == []
    assert bot.journal.alle_trades() == [] and bot.konto.kapital() == 5000.0
