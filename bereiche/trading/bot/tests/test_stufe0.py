"""Tests der Stufe-0-Zaehlung (nur synthetische Daten): Terminlogik, Q ohne Blick in die Zukunft, Haltepuffer, Abbauregel,
Auswahlmenge, Bezahlbarkeit, Schutz gegen Renditen und gegen Zeitraeume ausserhalb von Abschnitt A."""
from __future__ import annotations

import math
from datetime import date, timedelta

import pytest

from tradingbot import stufe0 as S
from tradingbot.halal import ERLAUBT, NICHT_ERLAUBT, UNBEKANNT
from tradingbot.risiko import Kalender
from tradingbot.zeit import ist_handelstag


def tage_zwischen(von: date, bis: date) -> list[date]:
    aus, d = [], von
    while d <= bis:
        if ist_handelstag(d):
            aus.append(d)
        d += timedelta(days=1)
    return aus


# ------------------------------------------------------------------ Termine
HT = tage_zwischen(date(2018, 1, 2), date(2019, 3, 29))


def test_termine_basis_ist_6_und_16_handelstag():
    t, entf = S.termin_tage(HT, Kalender(), date(2018, 6, 1), date(2018, 6, 30))
    juni = [d for d in HT if (d.year, d.month) == (2018, 6)]
    assert t == [juni[5], juni[15]] and entf == []


def test_termin_wird_verschoben_bei_termin_an_k_oder_k_plus_1():
    juni = [d for d in HT if (d.year, d.month) == (2018, 6)]
    k = Kalender(termine={juni[5]: {"CPI"}})                       # Termin am 6. Handelstag selbst
    assert S.termin_tage(HT, k, date(2018, 6, 1), date(2018, 6, 30))[0][0] == juni[6]
    k = Kalender(termine={juni[6]: {"FOMC"}})                      # Termin am Tag NACH dem Basistag: K waere 5, K+1 gesperrt
    t = S.termin_tage(HT, k, date(2018, 6, 1), date(2018, 6, 30))[0]
    assert t[0] == juni[7]                                         # Kandidat 6: K+1 gesperrt, Kandidat 7: K selbst gesperrt
    assert juni[5] not in t and juni[6] not in t


def test_termin_entfaellt_wenn_5_kandidaten_gesperrt():
    juni = [d for d in HT if (d.year, d.month) == (2018, 6)]
    k = Kalender(termine={juni[i]: {"ARBEITSMARKT"} for i in range(5, 11)})
    t, entf = S.termin_tage(HT, k, date(2018, 6, 1), date(2018, 6, 30))
    assert juni[5] not in t and all(d not in t for d in juni[5:10])
    assert entf == [{"basistag": juni[5].isoformat(), "n": 6}]
    assert juni[15] in t                                           # der zweite Termin bleibt


def test_nicht_vorab_bekannter_termin_sperrt_nicht():
    juni = [d for d in HT if (d.year, d.month) == (2018, 6)]
    # Notfall-Termin am 6. Handelstag, erst AM Termintag um 14:00 bekanntgegeben: am Ende von K-1 unbekannt
    k = Kalender(termine={juni[5]: {"FOMC"}}, bekanntgabe={juni[5]: {"FOMC": (juni[5], None)}})
    assert S.termin_tage(HT, k, date(2018, 6, 1), date(2018, 6, 30))[0][0] == juni[5]
    # bekanntgegeben vor K-1: gilt als bekannt
    k = Kalender(termine={juni[5]: {"FOMC"}}, bekanntgabe={juni[5]: {"FOMC": (juni[2], None)}})
    assert S.termin_tage(HT, k, date(2018, 6, 1), date(2018, 6, 30))[0][0] == juni[6]


def test_termine_nur_im_zeitraum():
    t, _ = S.termin_tage(HT, Kalender(), date(2018, 3, 1), date(2018, 3, 31))
    assert len(t) == 2 and all(d.month == 3 for d in t)


# ------------------------------------------------------------------ Q
def fakt(tag, val, accn, filed, end, start=None, form="10-K"):
    p = {"end": end, "val": val, "accn": accn, "form": form, "filed": filed}
    if start:
        p["start"] = start
    return tag, p


def facts(*punkte):
    gaap = {}
    for tag, p in punkte:
        gaap.setdefault(tag, {"units": {"USD": []}})["units"]["USD"].append(p)
    return {"facts": {"us-gaap": gaap}}


def test_q_aus_grossprofit_durch_assets_derselben_einreichung():
    j = facts(fakt("Assets", 1000.0, "A1", "2019-02-20", "2018-12-31"),
              fakt("Assets", 900.0, "A1", "2019-02-20", "2017-12-31"),
              fakt("GrossProfit", 250.0, "A1", "2019-02-20", "2018-12-31", "2018-01-01"),
              fakt("GrossProfit", 100.0, "A1", "2019-02-20", "2017-12-31", "2017-01-01"))
    z = S.extrahiere_q(j)
    assert len(z) == 1 and z[0]["q"] == pytest.approx(0.25) and z[0]["quelle"] == "GrossProfit"
    assert z[0]["ende"] == "2018-12-31"


def test_q_ersatz_umsatz_minus_umsatzkosten_und_quartalswerte_zaehlen_nicht():
    j = facts(fakt("Assets", 2000.0, "A1", "2019-02-20", "2018-12-31"),
              fakt("Revenues", 900.0, "A1", "2019-02-20", "2018-12-31", "2018-01-01"),
              fakt("CostOfRevenue", 400.0, "A1", "2019-02-20", "2018-12-31", "2018-01-01"),
              fakt("GrossProfit", 999.0, "A1", "2019-02-20", "2018-12-31", "2018-10-01"))     # nur ein Quartal: ignoriert
    z = S.extrahiere_q(j)[0]
    assert z["q"] == pytest.approx(0.25) and z["quelle"] == "Umsatz-Umsatzkosten"


def test_q_ignoriert_spaetere_korrekturen_und_10k_a_und_folgejahre():
    j = facts(fakt("Assets", 1000.0, "A1", "2019-02-20", "2018-12-31"),
              fakt("GrossProfit", 250.0, "A1", "2019-02-20", "2018-12-31", "2018-01-01"),
              # spaeter korrigierter Wert fuer dasselbe Jahr in der Einreichung des Folgejahres: nicht verwenden
              fakt("GrossProfit", 300.0, "A2", "2020-02-20", "2018-12-31", "2018-01-01"),
              fakt("Assets", 1100.0, "A2", "2020-02-20", "2019-12-31"),
              fakt("GrossProfit", 330.0, "A2", "2020-02-20", "2019-12-31", "2019-01-01"),
              # Berichtigung 10-K/A zum ersten Jahr: kein eigener Eintrag
              fakt("Assets", 1000.0, "A1B", "2019-06-01", "2018-12-31", form="10-K/A"),
              fakt("GrossProfit", 111.0, "A1B", "2019-06-01", "2018-12-31", "2018-01-01", form="10-K/A"))
    z = {x["accn"]: x for x in S.extrahiere_q(j)}
    assert set(z) == {"A1", "A2"}
    assert z["A1"]["q"] == pytest.approx(0.25) and z["A2"]["q"] == pytest.approx(0.30)


def test_q_gilt_ab_handelstag_nach_einreichung_und_hoechstens_460_tage():
    z = [{"accn": "A1", "filed": "2019-02-20", "ende": "2018-12-31", "q": 0.25, "quelle": "GrossProfit"}]
    assert S.q_am(z, date(2019, 2, 20)) == (None, "kein 10-K")                # am Einreichungstag noch nicht
    assert S.q_am(z, date(2019, 2, 21))[0] == 0.25
    assert S.q_am(z, date(2019, 2, 20) + timedelta(days=460))[0] == 0.25
    assert S.q_am(z, date(2019, 2, 20) + timedelta(days=461)) == (None, "10-K zu alt")


def test_q_zeitreise_spaetere_einreichungen_aendern_vergangene_werte_nicht():
    a = {"accn": "A1", "filed": "2019-02-20", "ende": "2018-12-31", "q": 0.25, "quelle": "GrossProfit"}
    b = {"accn": "A2", "filed": "2020-02-20", "ende": "2019-12-31", "q": 0.40, "quelle": "GrossProfit"}
    for tag in (date(2019, 3, 1), date(2019, 12, 31), date(2020, 2, 20)):
        assert S.q_am([a], tag) == S.q_am([a, b], tag)
    assert S.q_am([a, b], date(2020, 2, 21))[0] == 0.40


def test_q_letzter_10k_ohne_q_faellt_nicht_auf_aelteren_zurueck():
    a = {"accn": "A1", "filed": "2018-02-20", "ende": "2017-12-31", "q": 0.25, "quelle": "GrossProfit"}
    b = {"accn": "A2", "filed": "2019-02-20", "ende": "2018-12-31", "q": None, "quelle": "fehlt"}
    assert S.q_am([a, b], date(2019, 3, 1)) == (None, "Q nicht berechenbar")


# ------------------------------------------------------------------ Merkmale und Ränge
def test_prozentrang_mit_gleichstand_und_einzelwert():
    assert S.prozentrang({"a": 1, "b": 2, "c": 3}) == {"a": 0.0, "b": 0.5, "c": 1.0}
    r = S.prozentrang({"a": 1, "b": 1, "c": 3})
    assert r["a"] == r["b"] == 0.25 and r["c"] == 1.0
    assert S.prozentrang({"a": 5}) == {"a": 0.5} and S.prozentrang({}) == {}


def test_momentum_und_schwankung_nur_aus_vergangenheit():
    c = [100.0 * 1.001 ** i for i in range(300)]
    m = S.momentum_12_1(c)
    assert m == pytest.approx(c[-22] / c[-253] - 1)
    assert S.momentum_12_1(c[:252]) is None
    assert S.schwankung_126([1.0] * 126) is None
    assert S.schwankung_126(c) == pytest.approx(0.0, abs=1e-12)
    # Zeitreise: Der Wert fuer Tag D haengt nur von den Schluessen bis D ab (Schluesse nach D werden nie gelesen)
    assert S.momentum_12_1(c[:260]) == pytest.approx(c[259 - 21] / c[259 - 252] - 1)


# ------------------------------------------------------------------ Bezahlbarkeit
def test_bezahlbar_grenzen_wie_in_der_konzepttabelle():
    for kap, voll in ((2000, 255), (5000, 637), (10000, 1274), (25000, 3185)):
        g = S.bezahlbar_grenzen(kap)
        assert g["voll"] == pytest.approx(voll, abs=1.0) and g["halb"] == pytest.approx(g["voll"] / 2)
    ks = [S.Kandidat("A", 100.0, 1e8), S.Kandidat("B", 300.0, 1e8), S.Kandidat("C", 700.0, 1e8), S.Kandidat("D", 5000.0, 1e8)]
    a = S.anteil_bezahlbar(ks, 5000)
    assert a["voll"] == 0.5 and a["halb"] == 0.5          # 637 voll: A und B; halb 318: A und B (300 <= 318)
    assert S.anteil_bezahlbar([], 5000)["voll"] is None


# ------------------------------------------------------------------ Synthetische Welt fuer Auswahl und Mechanik
class Hal:
    """Halal-Attrappe: status(symbol, tag) ueber eine Funktion."""

    def __init__(self, f=None):
        self.f = f or (lambda s, d: ERLAUBT)

    def pruefe(self, s, d):
        class P:
            status = self.f(s, d)
        return P()


def welt(n=14, bis=date(2019, 12, 31), umsatz=1e6, bruch=None):
    """n Aktien mit stetigem Anstieg (Aktie i hat die Tagesrendite 0,0004 + 0,00006 * i plus kleines Rauschen), Umsatz gross."""
    k = S.Kurse()
    tage = tage_zwischen(date(2017, 1, 3), bis)
    for i in range(n):
        s = f"S{i:02d}"
        c = 50.0 + i
        for j, t in enumerate(tage):
            o = c
            c = c * math.exp(0.0004 + 0.00006 * i + 0.003 * math.sin(0.7 * j + i))
            h, l = max(o, c) * 1.01, min(o, c) * 0.99
            if bruch and bruch[0] == s and t == bruch[1]:
                l = c * 0.5
            k.add(s, t, o, h, l, c, umsatz)
    mi = S.Mitgliedschaft({f"S{i:02d}": [(date(2016, 1, 1), None)] for i in range(n)})
    return k, mi, tage


def lauf(k, mi, tage, halal=None, kal=None, q=None, kk=3.0, risiko=0.01, mit_q=False, regel="termin"):
    return S.zaehle_variante_a(k, mi, halal or Hal(), q or {}, kal or Kalender(), tage, kk, risiko=risiko, mit_q=mit_q,
                               unbekannt_regel=regel)


def test_auswahlmenge_filter():
    k, mi, tage = welt(4)
    d = date(2019, 6, 28)
    assert [c.symbol for c in S.auswahlmenge(k, mi, Hal(), d)] == ["S00", "S01", "S02", "S03"]
    z = {}
    assert S.auswahlmenge(k, mi, Hal(lambda s, dd: NICHT_ERLAUBT if s == "S01" else ERLAUBT), d, z)[1].symbol == "S02"
    assert z["halal_nicht_erlaubt"] == 1
    assert S.auswahlmenge(k, mi, Hal(lambda s, dd: UNBEKANNT), d) == []                    # unbekannt = nicht erlaubt
    k2, mi2, _ = welt(4, umsatz=100.0)
    assert S.auswahlmenge(k2, mi2, Hal(), d) == []                                           # Umsatz < 10 Mio.
    assert S.auswahlmenge(k, mi, Hal(), date(2017, 6, 1)) == []                              # weniger als 253 Schluesse
    mi3 = S.Mitgliedschaft({"S00": [(date(2016, 1, 1), date(2019, 6, 28))]})                 # am Austrittstag kein Mitglied mehr
    assert S.auswahlmenge(k, mi3, Hal(), d) == []
    assert S.auswahlmenge(k, mi3, Hal(), date(2019, 6, 27))[0].symbol == "S00"
    assert S.auswahlmenge(k, mi, Hal(), date(2019, 6, 29)) == []                              # kein frischer Kurs (Samstag)


def test_auswahl_kurs_unter_5_unbereinigt():
    k = S.Kurse()
    for j, t in enumerate(tage_zwischen(date(2017, 1, 3), date(2019, 6, 28))):
        k.add("X", t, 4.0, 4.1, 3.9, 4.0, 1e8)
    mi = S.Mitgliedschaft({"X": [(date(2016, 1, 1), None)]})
    assert S.auswahlmenge(k, mi, Hal(), date(2019, 6, 28)) == []


def test_bereinigung_nur_mit_splits_bis_zum_stichtag():
    k = S.Kurse()
    tage = tage_zwischen(date(2018, 1, 2), date(2018, 12, 31))
    for t in tage:
        k.add("X", t, 100.0, 100.0, 100.0, 100.0, 10.0)
    k.add_split("X", date(2018, 11, 1), 2.0)                       # Ex-Datum nach dem Stichtag
    vor = S.bereinigte_reihen(k, "X", date(2018, 10, 31), 20)
    assert all(x[4] == 100.0 for x in vor)                         # Zukunftssplit unsichtbar
    nach = S.bereinigte_reihen(k, "X", date(2018, 11, 30), 40)
    assert nach[0][4] == 50.0 and nach[-1][4] == 100.0 and nach[0][5] == 20.0


def test_rangliste_ist_sortiert_und_zeitreise_stabil():
    k, mi, tage = welt(8)
    d = date(2019, 6, 28)
    kand = S.auswahlmenge(k, mi, Hal(), d)
    rl = S.rangliste(k, kand, {}, d, mit_q=False)
    assert [e.rang for e in rl] == list(range(1, 9))
    assert [e.punkte for e in rl] == sorted((e.punkte for e in rl), reverse=True)
    # Zeitreise: dieselbe Rangliste mit abgeschnittenen Daten (Daten nach d entfernt)
    k2, mi2, _ = welt(8, bis=d)
    rl2 = S.rangliste(k2, S.auswahlmenge(k2, mi2, Hal(), d), {}, d, mit_q=False)
    assert [(e.symbol, e.punkte) for e in rl] == [(e.symbol, e.punkte) for e in rl2]


def test_q_fehlt_ergibt_neutralen_wert_und_wird_gezaehlt():
    k, mi, tage = welt(6)
    d = date(2019, 6, 28)
    kand = S.auswahlmenge(k, mi, Hal(), d)
    rl = S.rangliste(k, kand, {"S00": 0.9, "S01": 0.1}, d, mit_q=True)
    fehlt = {e.symbol for e in rl if e.q_fehlt}
    assert fehlt == {"S02", "S03", "S04", "S05"} and len(rl) == 6


# ------------------------------------------------------------------ Haltepuffer, Abbauregel, Kauflogik
def test_haltepuffer_rang_1_bis_10_bleibt_darueber_wird_verkauft():
    assert S.verkaufsgrund(ERLAUBT, 1, "termin") is None
    assert S.verkaufsgrund(ERLAUBT, 10, "termin") is None
    assert S.verkaufsgrund(ERLAUBT, 11, "termin") == "Rang"
    assert S.verkaufsgrund(ERLAUBT, None, "termin") == "Rang"             # nicht mehr in der Auswahlmenge


def test_abbauregel_nicht_erlaubt_sofort_unbekannt_am_termin():
    assert S.verkaufsgrund(NICHT_ERLAUBT, 1, "termin") == "Halal nicht erlaubt"
    assert S.verkaufsgrund(NICHT_ERLAUBT, 1, "sofort") == "Halal nicht erlaubt"
    assert S.verkaufsgrund(UNBEKANNT, 1, "termin") == "Halal unbekannt"
    assert S.verkaufsgrund(UNBEKANNT, 30, "termin") == "Halal unbekannt"      # Grund ist Halal, nicht Rang


def mk(rang, sym):
    return S.Eintrag(sym, 1.0 - rang / 100, 1e8, 100.0, 2.0, False, rang)


def test_kaufkandidaten_rang_1_bis_10_gehaltene_und_gesperrte():
    rl = [mk(r, f"S{r:02d}") for r in range(1, 15)]
    k = S.kaufkandidaten(rl, {"S02"}, set())
    assert [e.rang for e in k] == [1, 3, 4, 5, 6, 7, 8, 9, 10]            # nur bis Rang 10, gehaltene entfallen
    k = S.kaufkandidaten(rl, set(), {"S03", "S07"})
    assert 3 in [e.rang for e in k] and 7 not in [e.rang for e in k]      # nach Stop: nur Rang 1 bis 5


def test_simulation_unbekannt_regel_termin_gegen_sofort():
    k, mi, tage = welt(12)

    def status(s, d):                                   # S11 (bester Rang) wird ab 2019-03-01 bis 2019-03-05 unbekannt
        return UNBEKANNT if s == "S11" and date(2019, 3, 1) <= d <= date(2019, 3, 5) else ERLAUBT
    a = lauf(k, mi, tage, Hal(status), regel="termin")
    b = lauf(k, mi, tage, Hal(status), regel="sofort")
    assert a["ausstiege"]["Halal unbekannt"] == 0                        # kurze Episode: vor dem naechsten Termin wieder erlaubt
    assert a["zaehler"]["halal_unbekannt_vor_termin_erledigt"] >= 1
    assert b["ausstiege"]["Halal unbekannt"] >= 1                        # bei sofortigem Verkauf zusaetzlicher Verkauf
    assert b["trades"] >= a["trades"]


def test_simulation_unbekannt_bleibt_bis_zum_termin_dann_verkauf():
    k, mi, tage = welt(12)

    def status(s, d):
        return UNBEKANNT if s == "S11" and d >= date(2019, 3, 1) else ERLAUBT
    a = lauf(k, mi, tage, Hal(status), regel="termin")
    assert a["ausstiege"]["Halal unbekannt"] == 1                        # Verkauf am naechsten Termin, nicht sofort
    assert a["ausstiege"]["Halal nicht erlaubt"] == 0


def test_simulation_nicht_erlaubt_wird_verkauft():
    k, mi, tage = welt(12)

    def status(s, d):
        return NICHT_ERLAUBT if s == "S11" and d >= date(2019, 3, 1) else ERLAUBT
    a = lauf(k, mi, tage, Hal(status))
    assert a["ausstiege"]["Halal nicht erlaubt"] == 1


def test_simulation_plaetze_stop_und_kein_ergebnisfeld():
    k, mi, tage = welt(12, bruch=("S11", date(2019, 4, 10)))
    r = lauf(k, mi, tage)
    assert r["ausstiege"]["Stop"] >= 1
    assert r["trades"] >= 5 and 0 <= r["quote_mittel_alle_tage"] <= 1.0
    assert sum(r["ausstiege"].values()) == r["trades"]                    # jeder Einstieg endet (spaetestens "Ende")
    verboten = ("rendite", "gewinn", "verlust", "sharpe", "drawdown", "rueckgang", "kontostand", "pnl")
    def schluessel(x):
        if isinstance(x, dict):
            for kk, v in x.items():
                yield kk
                yield from schluessel(v)
    assert not [s for s in schluessel(r) if any(v in str(s).lower() for v in verboten)]


def test_simulation_hoechstens_5_positionen_und_halbes_risiko_gleiche_trades_struktur():
    k, mi, tage = welt(12)
    voll, halb = lauf(k, mi, tage, risiko=0.01), lauf(k, mi, tage, risiko=0.005)
    assert voll["einstiege_erster_termin"] <= 5 and halb["einstiege_erster_termin"] <= 5
    assert halb["quote_mittel_alle_tage"] <= voll["quote_mittel_alle_tage"] + 1e-9


def test_nach_stop_bleibt_platz_bis_zum_naechsten_termin_bargeld():
    k, mi, tage = welt(12, bruch=("S11", date(2019, 4, 10)))
    r = lauf(k, mi, tage)
    # Zwischen Stop und naechstem Termin gibt es keine Kaeufe: Einstiege liegen nur an Terminen (Zaehler Termine mit Kauf <= Termine)
    assert r["zaehler"]["termine_mit_kauf_versuch"] <= r["termine"]


def test_mechanik_nur_auf_abschnitt_a():
    k, mi, tage = welt(4)
    for fenster in ((date(2020, 1, 2), date(2020, 6, 30)), (date(2018, 1, 2), date(2018, 6, 30)),
                    (date(2019, 1, 2), date(2020, 1, 2))):
        with pytest.raises(ValueError):
            S.zaehle_variante_a(k, mi, Hal(), {}, Kalender(), tage, 3.0, fenster=fenster)


def test_kurse_werden_nie_nach_2024_geladen():
    with pytest.raises(ValueError):
        S.lade_kurse("gibt-es-nicht.sqlite", bis=date(2025, 1, 2))
