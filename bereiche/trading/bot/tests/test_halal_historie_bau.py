"""Tests fuer den Bau der echten Halal-Historie (zm_halal_bau, marktkap-Splits, edgar-Abruf). Alles offline, nur
synthetische Daten und tmp-Ordner: kein Netz, nie die echten Kurse (D:\\Firma\\trading-daten) und nie die echte .env."""
import gzip
import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from tradingbot import edgar, zm_halal_bau as B
from tradingbot.halal import ERLAUBT, UNBEKANNT, Fundamentaldaten
from tradingbot.marktkap import marktkap_werte, parse_aktienzahlen_voll
from tradingbot.zm_halal import laden

UA = "Testfirma geheim@beispiel.invalid"


def _kurse(von, bis, f):
    aus, t = [], von
    while t <= bis:
        if t.weekday() < 5:
            aus.append((t, f(t)))
        t += timedelta(days=1)
    return aus


# ---------------------------------------------------------------- Splits in der Marktkapitalisierung
def test_split_zwischen_einreichung_und_kurs_wird_angepasst():
    """Roh-Kurs fiel durch 4:1-Split auf 1/4, Aktienzahl der Einreichung ist noch die alte: ohne Anpassung 4x zu klein."""
    stich = date(2021, 6, 15)
    aktien = [(date(2018, 1, 10), 100.0)]
    split = date(2020, 8, 31)
    kurse = _kurse(date(2018, 1, 1), stich, lambda t: 10.0 if t < split else 2.5)
    ohne = marktkap_werte(stich, aktien, kurse)
    mit = marktkap_werte(stich, aktien, kurse, [(split, 4.0)])
    assert ohne[0] == 250.0 and ohne[1] < 1000.0          # Fehlerbild
    assert mit == [1000.0, 1000.0]                          # richtig


def test_split_vor_der_einreichung_ist_schon_in_der_aktienzahl():
    stich = date(2021, 6, 15)
    split = date(2020, 8, 31)
    aktien = [(date(2018, 1, 10), 100.0), (date(2020, 10, 30), 400.0)]
    kurse = _kurse(date(2018, 1, 1), stich, lambda t: 10.0 if t < split else 2.5)
    assert marktkap_werte(stich, aktien, kurse, [(split, 4.0)])[0] == 1000.0     # 400 * 2,5, kein zweites Mal x4


def test_split_nach_dem_stichtag_zaehlt_nicht_kein_look_ahead():
    stich = date(2021, 6, 15)
    aktien = [(date(2018, 1, 10), 100.0)]
    kurse = _kurse(date(2018, 1, 1), stich, lambda t: 10.0)
    assert marktkap_werte(stich, aktien, kurse, [(date(2021, 7, 1), 4.0)]) == [1000.0, 1000.0]


def test_reverse_split_wird_angepasst():
    stich = date(2021, 6, 15)
    aktien = [(date(2018, 1, 10), 800.0)]
    split = date(2020, 3, 2)
    kurse = _kurse(date(2018, 1, 1), stich, lambda t: 1.0 if t < split else 8.0)
    assert marktkap_werte(stich, aktien, kurse, [(split, 0.125)]) == [800.0, 800.0]


def test_echte_splits_nur_saubere_verhaeltnisse():
    zeilen = [(date(2020, 8, 31), 4.0), (date(2018, 1, 1), 1.5), (date(2021, 8, 2), 0.125), (date(2016, 7, 5), 1.319),
              (date(2016, 10, 3), 1.0053282396702523), (date(2017, 1, 4), 0.4873294346978557), (date(2021, 11, 2), 1.973)]
    assert B.echte_splits(zeilen) == [(date(2020, 8, 31), 4.0), (date(2018, 1, 1), 1.5), (date(2021, 8, 2), 0.125)]


# ---------------------------------------------------------------- Aktienzahl: Deckblatt und Ersatz
def test_aktienzahl_ersatz_nur_fuer_einreichungen_ohne_deckblattzahl():
    j = {"facts": {
        "dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [
            {"val": 100, "filed": "2023-02-01", "accn": "a"}]}}},
        "us-gaap": {"CommonStockSharesOutstanding": {"units": {"shares": [
            {"val": 99, "end": "2022-12-31", "filed": "2023-02-01", "accn": "a", "form": "10-K"},      # accn a hat dei
            {"val": 90, "end": "2022-12-31", "filed": "2023-05-01", "accn": "b", "form": "10-Q"},      # Vergleichsstichtag
            {"val": 95, "end": "2023-03-31", "filed": "2023-05-01", "accn": "b", "form": "10-Q"},      # juengster Stichtag
            {"val": 7, "end": "2023-03-31", "filed": "2023-05-02", "accn": "c", "form": "8-K"}]}}}}}   # kein 10-K/10-Q
    dei, ersatz = parse_aktienzahlen_voll(j)
    assert dei == [(date(2023, 2, 1), 100.0)]
    assert ersatz == [(date(2023, 5, 1), 95.0)]
    assert parse_aktienzahlen_voll(j, fallback=False)[1] == []
    assert parse_aktienzahlen_voll({}) == ([], [])


# ---------------------------------------------------------------- Bau je Symbol
def _facts(filed: str, schuld: float, einkommen=0.0, umsatz=1000.0, accn="0001-19-000001"):
    def pt(val, **kw):
        return {"val": val, "accn": accn, "fy": 2019, "fp": "FY", "form": "10-K", "filed": filed, **kw}
    return {"facts": {
        "dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [
            {"val": 100.0, "filed": "2016-02-01", "accn": "0001-16-000001"}]}}},
        "us-gaap": {
            "Revenues": {"units": {"USD": [pt(umsatz, start="2018-01-01", end="2018-12-31")]}},
            "LongTermDebtNoncurrent": {"units": {"USD": [pt(schuld, end="2018-12-31")]}},
            "CashAndCashEquivalentsAtCarryingValue": {"units": {"USD": [pt(10.0, end="2018-12-31")]}},
            "InvestmentIncomeInterest": {"units": {"USD": [pt(einkommen, start="2018-01-01", end="2018-12-31")]}},
        }}}


SUB = {"cik": 1, "name": "Beispiel Software Inc", "sic": "7372", "sicDescription": "Services-Prepackaged Software",
       "filings": {"recent": {"form": ["10-K"], "filingDate": ["2019-05-01"], "accessionNumber": ["0001-19-000001"]}}}


def test_baue_symbol_zeitpunktgerecht_und_ohne_kurs_des_einreichungstages():
    filed = date(2019, 5, 1)
    kurse = _kurse(date(2016, 1, 4), date(2020, 12, 31), lambda t: 10.0 if t != filed else 1e9)
    daten, info = B.baue_symbol("BSP", SUB, _facts(filed.isoformat(), 100.0), kurse, [])
    assert len(daten) == 1 and info["einreichungen"] == 1 and info["marktkap_leer"] == 0
    d = daten[0]
    assert d.veroeffentlicht == filed                         # Einreichungsdatum, nicht Periodenende 2018-12-31
    assert d.marktkap == [1000.0, 1000.0]                     # Kurs 1e9 am Einreichungstag zaehlt NICHT
    from tradingbot.halal import HalalHistorie
    h = HalalHistorie(daten)
    assert h.pruefe("BSP", date(2019, 4, 30)).status == UNBEKANNT           # vor der Einreichung
    assert h.pruefe("BSP", date(2019, 5, 1)).status == UNBEKANNT            # am Einreichungstag noch nicht (Z2)
    assert h.pruefe("BSP", date(2019, 5, 2)).status == ERLAUBT              # ab dem naechsten Handelstag
    assert h.pruefe("BSP", date(2019, 5, 1) + timedelta(days=121)).status == UNBEKANNT   # zu alt


def test_baue_symbol_zu_hohe_schulden_nicht_erlaubt_und_zu_wenig_kurshistorie_unbekannt():
    filed = date(2019, 5, 1)
    kurse = _kurse(date(2016, 1, 4), date(2020, 12, 31), lambda t: 10.0)
    daten, _ = B.baue_symbol("BSP", SUB, _facts(filed.isoformat(), 400.0), kurse, [])
    assert B.HalalHistorie(daten).pruefe("BSP", filed + timedelta(days=1)).status == "nicht_erlaubt"
    kurz = _kurse(date(2018, 6, 1), date(2020, 12, 31), lambda t: 10.0)     # 36-Monats-Mittel nicht berechenbar
    daten, info = B.baue_symbol("BSP", SUB, _facts(filed.isoformat(), 100.0), kurz, [])
    assert info["marktkap_leer"] == 1
    assert B.HalalHistorie(daten).pruefe("BSP", filed).status == UNBEKANNT


def test_baue_symbol_ohne_daten_oder_ohne_branche():
    assert B.baue_symbol("X", None, None, [], []) == ([], {"einreichungen": 0, "marktkap_leer": 0,
                                                            "marktkap_nur_mit_ersatz_aktienzahl": 0,
                                                            "ersatz_aktienzahl_noetig": False, "grund": "keine companyfacts"})
    filed = date(2019, 5, 1)
    kurse = _kurse(date(2016, 1, 4), date(2020, 12, 31), lambda t: 10.0)
    sub = {**SUB, "sic": None, "sicDescription": None}
    daten, _ = B.baue_symbol("BSP", sub, _facts(filed.isoformat(), 100.0), kurse, [])
    assert B.HalalHistorie(daten).pruefe("BSP", filed).status == UNBEKANNT       # keine Branche -> gesperrt


# ---------------------------------------------------------------- CIK
def test_cik_tabelle_und_namenspruefung():
    tj = {"0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple"}}
    t = B.cik_tabelle(tj, ["AAPL", "TWTR", "XYZ"])
    assert t == {"AAPL": (320193, "sec-liste"), "TWTR": (B.MANUELLE_CIK["TWTR"], "manuell")}
    assert B.name_passt("TWTR", "Twitter, Inc.", "manuell") and not B.name_passt("TWTR", "Anderes Unternehmen", "manuell")
    assert B.name_passt("AAPL", "egal", "sec-liste")
    assert all(s in B.NAMEN_HINWEIS for s in B.MANUELLE_CIK)


def test_kandidaten_ohne_spy_und_spus():
    import zeitmaschine_halal as Z
    k = Z.kandidaten()
    assert "SPY" not in k and "SPUS" not in k and len(k) == 191


# ---------------------------------------------------------------- Abruf und Zwischenspeicher (ohne Netz)
class _Fake:
    def __init__(self, antworten):
        self.antworten, self.aufrufe = list(antworten), 0

    def companyfacts(self, cik):
        self.aufrufe += 1
        a = self.antworten.pop(0)
        if isinstance(a, Exception):
            raise a
        return a

    submissions = companyfacts


def test_hole_speichert_und_liest_aus_dem_zwischenspeicher(tmp_path):
    q = _Fake([{"x": 1}])
    assert B.hole(q, tmp_path, 5, "companyfacts") == {"x": 1}
    assert B.hole(q, tmp_path, 5, "companyfacts") == {"x": 1}
    assert q.aufrufe == 1                                     # zweites Mal aus der Datei
    assert B.pfad_roh(tmp_path, 5, "companyfacts").exists()
    assert B.lies_roh(tmp_path, 5, "companyfacts") == {"x": 1}


def test_hole_wiederholt_bei_429_aber_nicht_bei_403_und_404_wird_vermerkt(tmp_path):
    warten = []
    q = _Fake([edgar.EdgarFehler("zu schnell", 429), edgar.EdgarFehler("5xx", 503), {"ok": True}])
    assert B.hole(q, tmp_path, 1, "companyfacts", warte=warten.append) == {"ok": True}
    assert warten == [5, 30]
    q = _Fake([edgar.EdgarFehler("gesperrt", 403)])
    with pytest.raises(edgar.EdgarFehler):
        B.hole(q, tmp_path, 2, "companyfacts", warte=warten.append)
    assert q.aufrufe == 1
    q = _Fake([edgar.EdgarFehler("nicht da", 404)])
    assert B.hole(q, tmp_path, 3, "companyfacts") is None
    assert B.lies_roh(tmp_path, 3, "companyfacts") is None
    assert B.hole(_Fake([]), tmp_path, 3, "companyfacts") is None      # nicht erneut angefragt
    q = _Fake([edgar.EdgarFehler("netz")] * 4)
    with pytest.raises(edgar.EdgarFehler):
        B.hole(q, tmp_path, 4, "companyfacts", warte=lambda s: None)
    assert q.aufrufe == 4


def test_user_agent_taucht_nirgends_auf_und_fremde_hosts_sind_gesperrt(tmp_path):
    env = tmp_path / ".env"
    env.write_text(f"SEC_USER_AGENT={UA}\n", encoding="utf-8")
    q = edgar.EdgarQuelle(env, abruf=lambda url: {"url": url})
    j = B.hole(q, tmp_path / "ablage", 7, "submissions")
    assert j["url"].startswith("https://data.sec.gov/")
    for p in (tmp_path / "ablage").rglob("*.gz"):
        assert UA.encode() not in gzip.decompress(p.read_bytes())
    # echter Abruf: andere Hosts werden vor dem Netzzugriff abgelehnt
    echt = edgar.EdgarQuelle(env)
    with pytest.raises(edgar.EdgarFehler, match="nur sec.gov"):
        echt._http("https://example.com/daten.json")
    with pytest.raises(edgar.EdgarFehler, match="nur sec.gov"):
        echt._http("https://sec.gov.example.com/x")
    # Quelltext: Skript und Bau-Modul fassen den Wert nie an
    hier = Path(__file__).resolve().parent.parent
    for datei in (hier / "zeitmaschine_halal.py", hier / "tradingbot" / "zm_halal_bau.py"):
        text = datei.read_text(encoding="utf-8")
        assert "lade_user_agent" not in text
        assert "._ua" not in text


def test_edgar_nur_sec_hosts_im_code():
    quelle = (Path(__file__).resolve().parent.parent / "tradingbot" / "edgar.py").read_text(encoding="utf-8")
    import re
    hosts = set(re.findall(r"https?://([A-Za-z0-9.\-]+)", quelle))
    assert hosts <= {"data.sec.gov", "www.sec.gov"}


# ---------------------------------------------------------------- Ausgabe und Statistik
def test_historie_schreiben_und_wieder_laden(tmp_path):
    d = Fundamentaldaten("BSP", "Services", 1.0, 2.0, [30.0, 40.0], 5.0, 0.0, date(2019, 5, 1), "7372")
    B.schreibe_historie(tmp_path / "h.json", [d])
    h = laden(tmp_path / "h.json")
    assert h.pruefe("BSP", date(2019, 5, 2)).grund == "alle Pruefungen bestanden"
    assert json.loads((tmp_path / "h.json").read_text())[0]["veroeffentlicht"] == "2019-05-01"


def test_statistik_zaehlt_wertpapier_tage():
    gut = Fundamentaldaten("A", "Services", 1.0, 0.0, [100.0], 100.0, 0.0, date(2019, 12, 31), "7372")
    schlecht = Fundamentaldaten("B", "Services", 90.0, 0.0, [100.0], 100.0, 0.0, date(2019, 12, 31), "7372")
    tage = [date(2020, 1, 1), date(2020, 1, 2), date(2020, 1, 3)]
    st = B.tageweise_statistik([gut, schlecht], ["A", "B", "C"], tage, [date(2020, 1, 3)])
    assert st["wertpapier_tage"] == {"erlaubt": 2, "nicht_erlaubt": 2, "unbekannt": 5}
    assert st["momentaufnahmen"]["2020-01-03"] == {"erlaubt": 1, "nicht_erlaubt": 1, "unbekannt": 1}
    kl = B.symbol_klassen(st["je_symbol"])
    assert kl["mehr_als_haelfte_erlaubt"] == ["A"] and set(kl["nie_erlaubt"]) == {"B", "C"}


def test_lade_kurse_liest_nur_lesend(tmp_path):
    import sqlite3
    db = tmp_path / "k.sqlite"
    c = sqlite3.connect(db)
    c.executescript("CREATE TABLE tag (symbol TEXT, tag TEXT, o REAL, h REAL, l REAL, c REAL, v REAL);"
                    "CREATE TABLE splits (symbol TEXT, ex_datum TEXT, art TEXT, faktor REAL, quelle TEXT);"
                    "INSERT INTO tag VALUES ('A','2020-01-02',1,1,1,5.5,1);"
                    "INSERT INTO splits VALUES ('A','2020-06-01','forward_splits',4.0,'x');")
    c.commit()
    c.close()
    kurse, splits = B.lade_kurse(["A", "B"], db)
    assert kurse == {"A": [(date(2020, 1, 2), 5.5)], "B": []} and splits == {"A": [(date(2020, 6, 1), 4.0)]}
    with pytest.raises(sqlite3.OperationalError):             # Verbindung ist schreibgeschuetzt
        c = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
        c.execute("INSERT INTO tag VALUES ('X','2020-01-03',1,1,1,1,1)")


# ---------------------------------------------------------------- Szenarien und Zusatz-CIK
def _fd(tag, umsatz, zins, schuld=1.0, anlagen=1.0):
    return Fundamentaldaten("A", "Services", schuld, anlagen, [1000.0, 1000.0], umsatz, zins, tag, "7372")


def test_szenario_streng_aendert_nichts_und_vortragen_nur_aus_frueheren_daten():
    d = [_fd(date(2020, 2, 1), 100.0, 3.0), _fd(date(2020, 5, 1), 200.0, None), _fd(date(2022, 5, 1), 200.0, None)]
    assert B.szenario_anwenden(d, "streng") == d
    v = B.szenario_anwenden(d, "zins_vortragen")
    assert v[1].unerlaubte_einnahmen == pytest.approx(6.0)           # Quote 3 %, mal Umsatz 200
    assert v[2].unerlaubte_einnahmen is None                         # zu alt (> 400 Tage): bleibt gesperrt
    assert B.szenario_anwenden([_fd(date(2020, 2, 1), 100.0, None)], "zins_vortragen")[0].unerlaubte_einnahmen is None
    with pytest.raises(ValueError):
        B.szenario_anwenden(d, "egal")


def test_szenario_obergrenze_setzt_fehlende_schulden_auf_null_nur_dort():
    d = [_fd(date(2020, 2, 1), 100.0, 3.0, schuld=None, anlagen=None)]
    assert B.szenario_anwenden(d, "streng")[0].zinsschulden is None
    o = B.szenario_anwenden(d, "obergrenze")[0]
    assert o.zinsschulden == 0.0 and o.zinsanlagen == 0.0


def test_zusatz_cik_vereint_aktienzahlen_und_einreichungen():
    kurse = _kurse(date(2016, 1, 4), date(2021, 12, 31), lambda t: 10.0)
    alt = _facts("2019-05-01", 100.0)
    neu = _facts("2020-08-03", 100.0, accn="0002-20-000001")
    neu["facts"]["dei"] = {}                                         # neue Holding nennt noch keine Aktienzahl
    daten, _ = B.baue_symbol("BSP", SUB, neu, kurse, [], zusatz=[(SUB, alt)])
    assert [d.veroeffentlicht for d in daten] == [date(2019, 5, 1), date(2020, 8, 3)]
    assert daten[1].marktkap == [1000.0, 1000.0]                     # Aktienzahl der alten CIK genutzt
    assert B.ZUSATZ_CIK["XOM"] == (34088,)
