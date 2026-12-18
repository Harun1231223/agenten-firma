"""Fehler 18.12.2026: Abfrage-Ende in der Zukunft -> Alpaca Basic 403 'recent SIP data'. Ende muss >= 16 Min zurueckliegen."""
from datetime import date, datetime, timedelta, timezone

from tradingbot import paper_daten as PD


class Q:
    def __init__(self):
        self.anfragen = []

    def _get(self, pfad, q):
        self.anfragen.append(q)
        return {"bars": {}, "next_page_token": None}


def abruf(jetzt):
    a = PD.Abruf.__new__(PD.Abruf)
    a.q, a.jetzt = Q(), (lambda: jetzt)
    return a


def test_ende_am_selben_abend_liegt_in_der_vergangenheit():
    jetzt = datetime(2026, 12, 18, 22, 0, 1, tzinfo=timezone.utc)      # 23:00 deutsche Zeit, Lauf der Aufgabe
    a = abruf(jetzt)
    a.tagesbalken(["SPY"], date(2026, 12, 17), date(2026, 12, 18))
    ende = datetime.fromisoformat(a.q.anfragen[0]["end"])
    assert ende <= jetzt - timedelta(minutes=15)


def test_ende_fuer_alte_tage_bleibt_mitternacht_danach():
    a = abruf(datetime(2026, 12, 18, 22, 0, tzinfo=timezone.utc))
    a.tagesbalken(["SPY"], date(2026, 12, 1), date(2026, 12, 16))
    assert datetime.fromisoformat(a.q.anfragen[0]["end"]) == datetime(2026, 12, 17, tzinfo=timezone.utc)
