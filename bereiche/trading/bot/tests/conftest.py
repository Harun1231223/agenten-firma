import os
import sys
import tempfile
from datetime import date, datetime, timezone

import pytest

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HIER)

from tradingbot.halal import HalalListe  # noqa: E402
from tradingbot.konstanten import Variante  # noqa: E402
from tradingbot.risiko import KontoZustand, Order  # noqa: E402

# Dienstag 2026-12-15, 15:00 UTC = 10:00 ET (Winterzeit)
T = datetime(2026, 12, 15, 15, 0, tzinfo=timezone.utc)


def mk_halal(stand=date(2026, 12, 1), **status):
    e = {"AAPL": ("erlaubt", "ok"), "MSFT": ("erlaubt", "ok"), "NVDA": ("erlaubt", "ok"),
         "AMD": ("erlaubt", "ok"), "TSLA": ("erlaubt", "ok"), "BAD": ("nicht_erlaubt", "Bank")}
    e.update(status)
    return HalalListe(stand, e)


# Standard-Pfade fuer Tests ohne tmp_path: eigener Ordner unter daten/ (ignoriert), je Test-Zustand neu (M16:
# ohne gesetzte Pfade gibt es keine Kaeufe, deshalb muessen Tests Pfade angeben).
_PFAD_BASIS = os.path.join(HIER, "daten", "testpfade")


def _frische_pfade():
    os.makedirs(_PFAD_BASIS, exist_ok=True)
    from pathlib import Path
    return Path(tempfile.mkdtemp(dir=_PFAD_BASIS))


def mk_zustand(variante=Variante.DAYTRADING, kapital=5000.0, tmp=None, **kw):
    tmp = tmp or _frische_pfade()
    z = KontoZustand(kapital=kapital, kapital_tagesbeginn=kapital, hoechststand=kapital,
                     abgerechnetes_bargeld=kapital, variante=variante, halal=mk_halal(),
                     stop_datei=tmp / "STOP", notstopp_markierung=tmp / "NOTSTOPP.json",
                     hoechststand_datei=tmp / "HOECHSTSTAND.json")
    for k, v in kw.items():
        setattr(z, k, v)
    return z


def mk_order(**kw):
    d = dict(symbol="AAPL", richtung="kauf", menge=10, referenzkurs=100.0, zeit=T, stop=98.0, atr=2.0,
             begruendung="Test", signal_werte={"x": 1},
             tagesumsatz_20=500_000_000.0, tagesvolumen_20=10_000_000.0)
    d.update(kw)
    return Order(**d)


@pytest.fixture
def tmp_bot(tmp_path):
    return tmp_path
