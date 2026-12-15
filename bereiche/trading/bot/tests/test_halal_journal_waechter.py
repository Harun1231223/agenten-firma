"""Halal-Screening, Journal (S15), Waechter (S10-S12), Melder (S13), Daten, Strategie-Schnittstelle."""
import json
import sqlite3
from datetime import date, datetime, timedelta, timezone

import pytest

from conftest import T
from tradingbot import halal as H
from tradingbot import waechter as W
from tradingbot.daten import AlpacaQuelle, Balken, BeispielQuelle, DatenFehler, lade_env
from tradingbot.journal import Journal
from tradingbot.konstanten import Modus, Variante
from tradingbot.melder import Melder, formatiere_trade, nachricht_sauber
from tradingbot.strategie import LeereStrategie


# ---- Halal ----
def fd(**kw):
    d = dict(symbol="X", branche="Software", zinsschulden=100.0, zinsanlagen=100.0, marktkap=[1000.0],
             umsatz=500.0, unerlaubte_einnahmen=5.0, veroeffentlicht=date(2026, 11, 15), sic="7372")
    d.update(kw)
    return H.Fundamentaldaten(**d)


def test_halal_erlaubt_bei_allen_schwellen_ok():
    assert H.bewerte(fd())[0] == H.ERLAUBT


@pytest.mark.parametrize("kw,grund", [
    (dict(zinsschulden=300.0), "Zinsschulden"),            # genau 30 % = nicht unter 30 %
    (dict(zinsanlagen=300.0), "Zinsanlagen"),
    (dict(unerlaubte_einnahmen=25.0), "unerlaubte Einnahmen"),   # genau 5 %
])
def test_halal_schwellen(kw, grund):
    st, g = H.bewerte(fd(**kw))
    assert st == H.NICHT_ERLAUBT and g == grund


@pytest.mark.parametrize("branche", ["Banks", "Beverages - Brewers", "Tobacco", "Aerospace & Defense",
                                     "Casinos & Gaming", "Insurance", "Gambling"])
def test_halal_verbotene_branche_englisch(branche):
    assert H.bewerte(fd(branche=branche, sic=None))[0] == H.NICHT_ERLAUBT


@pytest.mark.parametrize("sic", ["6021", "6022", "6141", "6311", "2082", "2084", "2111", "3489", "3760", "7990", "7993"])
def test_halal_verbotene_branche_sic(sic):
    assert H.bewerte(fd(branche=None, sic=sic))[0] == H.NICHT_ERLAUBT


@pytest.mark.parametrize("branche", ["alkohol", "Tabak", "Waffen", "Ruestung", "Gluecksspiel", "Versicherung", "technologie"])
def test_halal_deutsche_woerter_sind_nie_erlaubt(branche):
    """Weissliste: eine unbekannte (auch deutsche) Bezeichnung ist nicht erlaubt."""
    assert H.bewerte(fd(branche=branche, sic=None))[0] != H.ERLAUBT


@pytest.mark.parametrize("sic", ["7372", "3571", "3674", "2834", "1311", "4911", "3711"])
def test_halal_erlaubte_sic_kommen_zur_kennzahlenpruefung(sic):
    assert H.bewerte(fd(branche=None, sic=sic))[0] == H.ERLAUBT


@pytest.mark.parametrize("sic", ["7011", "5812", "5411", "4841", "3812", "3721", "2011", "6200", "6798", "9999", "0200"])
def test_halal_unklare_sic_sind_nicht_erlaubt(sic):
    assert H.bewerte(fd(branche=None, sic=sic))[0] == H.UNBEKANNT


@pytest.mark.parametrize("kw", [dict(branche=None, sic=None), dict(zinsschulden=None), dict(zinsanlagen=None),
                                dict(marktkap=[]), dict(umsatz=None), dict(unerlaubte_einnahmen=None), dict(umsatz=0.0)])
def test_halal_unbekannt_wenn_etwas_fehlt(kw):
    assert H.bewerte(fd(**kw))[0] == H.UNBEKANNT


def test_halal_keine_daten_unbekannt():
    assert H.bewerte(None)[0] == H.UNBEKANNT


def test_halal_strengere_marktkap_gilt():
    # Stichtag 1000 (10 % Schulden), 36-Monats-Schnitt 200 -> 50 %: strengere Quote gilt
    assert H.bewerte(fd(zinsschulden=100.0, marktkap=[1000.0, 200.0]))[0] == H.NICHT_ERLAUBT


def test_halal_liste_aus_daten_und_pruefe():
    liste = H.HalalListe.aus_fundamentaldaten(date(2026, 12, 1), [fd(symbol="OK"), fd(symbol="BK", branche=None, sic="6021")])
    assert liste.pruefe("ok", date(2026, 12, 15)).status == H.ERLAUBT
    assert liste.pruefe("BK", date(2026, 12, 15)).status == H.NICHT_ERLAUBT
    assert liste.pruefe("ZZZ", date(2026, 12, 15)).status == H.UNBEKANNT


def test_halal_liste_veraltet_ab_121_tagen():
    l = H.HalalListe(date(2026, 1, 1), {"A": (H.ERLAUBT, "")})
    assert l.pruefe("A", date(2026, 1, 1) + timedelta(days=120)).status == H.ERLAUBT
    assert l.pruefe("A", date(2026, 1, 1) + timedelta(days=121)).status == H.UNBEKANNT


def test_halal_liste_laden_defekt_oder_fehlend_ist_alles_unbekannt(tmp_path):
    assert H.HalalListe.laden(tmp_path / "gibt-es-nicht.json").pruefe("A", date(2026, 12, 15)).status == H.UNBEKANNT
    (tmp_path / "k.json").write_text("{kaputt")
    assert H.HalalListe.laden(tmp_path / "k.json").pruefe("A", date(2026, 12, 15)).status == H.UNBEKANNT
    (tmp_path / "g.json").write_text(json.dumps({"stand": "2026-12-10", "werte": {"A": {"status": "erlaubt"}}}))
    assert H.HalalListe.laden(tmp_path / "g.json").pruefe("A", date(2026, 12, 15)).status == H.ERLAUBT


def test_halal_unbekannter_statuswert_wird_nicht_erlaubt():
    l = H.HalalListe(date(2026, 12, 1), {"A": ("vielleicht", "")})
    assert l.pruefe("A", date(2026, 12, 2)).status == H.UNBEKANNT


# ---- Journal ----
def kw(**o):
    d = dict(zeit=T, symbol="AAPL", richtung="kauf", menge=5, preis=100.0, gebuehr=1.0, slippage_bp=10.0,
             begruendung="x", signal_werte={}, modus=Modus.PAPER, variante=Variante.SWING, halal_status="erlaubt",
             halal_listendatum=date(2026, 12, 1), geplantes_risiko_pct=0.5, stop=98.0, limit_pruefungen=[])
    d.update(o)
    return d


def test_journal_schreibt_alle_pflichtfelder():
    j = Journal()
    j.trade(**kw())
    r = j.alle_trades()[0]
    for feld in ("zeit", "symbol", "richtung", "menge", "preis", "gebuehr", "begruendung", "signal_werte", "modus",
                 "variante", "halal_status", "halal_listendatum", "geplantes_risiko_pct", "stop", "limit_pruefungen"):
        assert feld in r and r[feld] is not None, feld
    assert (r["modus"], r["variante"]) == ("paper", "swing")


@pytest.mark.parametrize("fehler", [dict(begruendung=""), dict(begruendung="  "), dict(menge=0), dict(preis=0.0),
                                    dict(richtung="leer"), dict(gebuehr=-1.0)])
def test_journal_lehnt_unvollstaendige_oder_ungueltige_ab(fehler):
    with pytest.raises(sqlite3.IntegrityError):
        Journal().trade(**kw(**fehler))


@pytest.mark.parametrize("fehler", [dict(modus="live"), dict(variante="scalping")])
def test_journal_lehnt_unbekannten_modus_variante_ab(fehler):
    with pytest.raises(ValueError):
        Journal().trade(**kw(**fehler))


def test_journal_blockierte_order():
    j = Journal()
    j.blockiert(zeit=T, symbol="BAD", richtung="kauf", menge=1, modus=Modus.BACKTEST, variante=Variante.DAYTRADING,
                gruende=["S5_halal"], limit_pruefungen=[])
    assert j.anzahl_blockiert() == 1


def test_journal_persistent(tmp_path):
    p = tmp_path / "j.db"
    j = Journal(p)
    j.trade(**kw())
    j.db.close()
    assert len(Journal(p).alle_trades()) == 1


# ---- Waechter ----
def reihe(n=5, start=T, schritt=1, kurs=100.0):
    return [Balken("AAPL", start + timedelta(minutes=i * schritt), kurs, kurs, kurs, kurs, 10.0) for i in range(n)]


def test_S10_gesunde_daten_ok():
    r = reihe()
    assert W.pruefe_balken(r, r[-1].zeit + timedelta(minutes=1)) == []


def test_S10_veralteter_kurs():
    r = reihe()
    assert "Kurs veraltet" in W.pruefe_balken(r, r[-1].zeit + timedelta(minutes=2, seconds=5))
    assert "Kurs veraltet" not in W.pruefe_balken(r, r[-1].zeit + timedelta(minutes=2, seconds=5), gehalten=False)


def test_S10_luecke_ueber_3_minuten():
    r = reihe(3) + reihe(3, start=T + timedelta(minutes=8))      # fehlen 5 Minuten
    assert "Datenluecke > 3 Min" in W.pruefe_balken(r, r[-1].zeit + timedelta(minutes=1))
    r = reihe(3) + reihe(3, start=T + timedelta(minutes=6))      # fehlen 3 Minuten: noch ok
    assert "Datenluecke > 3 Min" not in W.pruefe_balken(r, r[-1].zeit + timedelta(minutes=1))


def test_S10_ausreisser_ohne_bestaetigung():
    r = reihe(3)
    r[2] = Balken("AAPL", r[2].zeit, 109.0, 109.0, 109.0, 109.0, 1.0)
    jetzt = r[-1].zeit + timedelta(minutes=1)
    assert "Ausreisser > 8 % ohne Bestaetigung" in W.pruefe_balken(r, jetzt)
    assert W.pruefe_balken(r, jetzt, bestaetigung={r[2].zeit: 109.0}) == []        # zweite Quelle bestaetigt


def test_S10_kurs_null_oder_negativ():
    r = reihe(3)
    r[1] = Balken("AAPL", r[1].zeit, 100.0, 100.0, 0.0, 100.0, 1.0)
    assert "Kurs <= 0" in W.pruefe_balken(r, r[-1].zeit)


def test_S10_falsche_zeitreihenfolge():
    r = reihe(3)
    r[1], r[2] = r[2], r[1]
    assert "falsche Zeitreihenfolge" in W.pruefe_balken(r, r[-1].zeit)


def test_S10_keine_daten():
    assert W.pruefe_balken([], T) == ["keine Daten"]


def test_S11_verbindung_weg_und_abgleich():
    v = W.VerbindungsWaechter()
    assert v.gruende(T)                                         # nie verbunden
    v.ok(T)
    assert v.gruende(T + timedelta(seconds=59)) == []
    assert v.gruende(T + timedelta(seconds=61))
    v.ok(T + timedelta(seconds=120))                            # wieder da
    assert "Positionsabgleich nach Wiederverbindung ausstehend" in v.gruende(T + timedelta(seconds=121))
    v.abgleich_erledigt()
    assert v.gruende(T + timedelta(seconds=121)) == []


def test_S12_einzelverlust_ueber_2x_risiko():
    assert W.pruefe_einzelverlust(0.011, 0.005)
    assert not W.pruefe_einzelverlust(0.010, 0.005)


def test_S12_schnellverlust_zwei_drittel_in_30_min():
    w = W.VerlustWaechter(Variante.DAYTRADING)       # Limit 1,5 % -> 1,0 %
    w.verlust_melden(T, 0.006)
    assert w.gruende(T + timedelta(minutes=5)) == []
    w.verlust_melden(T + timedelta(minutes=10), 0.005)
    assert w.gruende(T + timedelta(minutes=11))
    assert w.gruende(T + timedelta(minutes=45)) == []          # alt, ausserhalb 30 Minuten


def test_S12_abgleich_journal_broker():
    assert W.pruefe_abgleich(5000.0, 5000.0, {"A": 1}, {"A": 1}) == []
    assert W.pruefe_abgleich(5000.0, 5030.0, {"A": 1}, {"A": 1})               # 0,6 %
    assert W.pruefe_abgleich(5000.0, 5000.0, {"A": 1}, {"A": 2})
    assert W.pruefe_abgleich(5000.0, 5000.0, {}, {"A": 1})


# ---- Melder S13 ----
def test_S13_ohne_topic_nur_lokales_log():
    gesendet = []
    m = Melder(topic=None, sender=lambda t, x: gesendet.append(x))
    assert m.melde("KAUF AAPL x5 | Grund: Test | Risiko 0.20%") is False
    assert gesendet == [] and len(m.log) == 1


def test_S13_topic_unter_32_zeichen_wird_nicht_benutzt():
    gesendet = []
    m = Melder(topic="kurz", sender=lambda t, x: gesendet.append(x))
    m.melde("KAUF AAPL x5 | Grund: Test | Risiko 0.20%")
    assert gesendet == [] and m.topic_zu_kurz


def test_S13_sendet_mit_langem_topic():
    gesendet = []
    m = Melder(topic="x" * 40, sender=lambda t, x: gesendet.append((t, x)))
    assert m.melde("KAUF AAPL x5 | Grund: Test | Risiko 0.20%")
    assert gesendet[0][0] == "x" * 40


@pytest.mark.parametrize("text", [
    "Konto DE89370400440532013000", "Kontostand $4.200", "Kontostand 4200 USD", "Saldo 4.200 Euro",
    "Kontonummer 123456789", "secret=abc", "APCA key PKABCDEFGHIJKLMNOPQRST", "Passwort geaendert", "Wert 5.000$"])
def test_S13_nachrichten_ohne_konto_schluessel_betraege(text):
    assert not nachricht_sauber(text)
    gesendet = []
    m = Melder(topic="x" * 40, sender=lambda t, x: gesendet.append(x))
    assert m.melde(text) is False and gesendet == []


def test_S13_formatierte_tradenachricht_ist_sauber():
    t = formatiere_trade("AAPL", "kauf", 12, "Signal Test", 0.48)
    assert nachricht_sauber(t) and "AAPL" in t and "0.48%" in t


def test_S13_melder_10_min_weg_stoppt_kaeufe():
    def kaputt(t, x):
        raise OSError("weg")
    m = Melder(topic="x" * 40, sender=kaputt)
    m.melde("KAUF AAPL x5 | Grund: T | Risiko 0.20%", T)
    assert not m.ausgefallen(T + timedelta(minutes=9))
    assert m.ausgefallen(T + timedelta(minutes=11))
    m._sender = lambda t, x: None
    m.melde("KAUF AAPL x5 | Grund: T | Risiko 0.20%", T + timedelta(minutes=12))
    assert not m.ausgefallen(T + timedelta(minutes=13))


def test_S13_engine_blockiert_kaeufe_wenn_melder_ausgefallen(tmp_path):
    from conftest import mk_order, mk_zustand
    from tradingbot.engine import Bot
    from tradingbot.simulator import PaperKonto

    def kaputt(t, x):
        raise OSError("weg")
    m = Melder(topic="x" * 40, sender=kaputt)
    bot = Bot(PaperKonto(5000.0, Variante.DAYTRADING), mk_zustand(Variante.DAYTRADING), Journal(), m)
    assert bot.order(mk_order(menge=2))                       # Versand scheitert, noch keine 10 Minuten
    assert not bot.order(mk_order(menge=2, symbol="MSFT", zeit=T + timedelta(minutes=11)))


# ---- Daten ----
def test_beispielquelle_deterministisch_und_ohne_nachtbalken():
    q = BeispielQuelle(seed=1)
    a = q.balken("AAPL", datetime(2026, 12, 15, 14, 0, tzinfo=timezone.utc), datetime(2026, 12, 15, 22, 0, tzinfo=timezone.utc))
    b = BeispielQuelle(seed=1).balken("AAPL", datetime(2026, 12, 15, 14, 0, tzinfo=timezone.utc), datetime(2026, 12, 15, 22, 0, tzinfo=timezone.utc))
    assert a == b and len(a) == 390                           # 14:30-21:00 UTC = 9:30-16:00 EST
    assert W.pruefe_balken(a, a[-1].zeit + timedelta(minutes=1)) == []


def test_alpaca_ohne_schluessel_fehler_ohne_netz(tmp_path, monkeypatch):
    monkeypatch.delenv("ALPACA_KEY_ID", raising=False)
    monkeypatch.delenv("ALPACA_SECRET_KEY", raising=False)
    with pytest.raises(DatenFehler):
        AlpacaQuelle(env_pfad=str(tmp_path / ".env")).balken("AAPL", T, T + timedelta(hours=1))


def test_lade_env(tmp_path):
    (tmp_path / ".env").write_text("# c\nA=1\nB = \"x\"\n")
    assert lade_env(tmp_path / ".env") == {"A": "1", "B": "x"}
    assert lade_env(tmp_path / "nix") == {}


# ---- Strategie-Schnittstelle ----
def test_leere_strategie_liefert_keine_signale():
    assert LeereStrategie().signale(T, {}) == []
