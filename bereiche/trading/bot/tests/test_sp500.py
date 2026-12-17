"""Tests Paket 1 (2026-12-17): S&P-500-Universum (Mitgliedschafts-Historie, CIK-Zuordnung, Zaehlung). Offline, nur erfundene
Beispiele, keine Netzzugriffe."""
from __future__ import annotations

import inspect
import sys
from datetime import date
from pathlib import Path

import pytest

from tradingbot import zm_sp500 as Z

HEUTE_HTML = """
<table class="wikitable" id="constituents"><tbody>
<tr><th>Symbol</th><th>Security</th><th>GICS Sector</th><th>GICS Sub-Industry</th><th>HQ</th><th>Date added</th><th>CIK</th><th>Founded</th></tr>
<tr><td>AAA</td><td>Alpha Corp</td><td>IT</td><td>x</td><td>x</td><td>2010-05-01</td><td>0000000111</td><td>1990</td></tr>
<tr><td>BBB</td><td>Beta Inc.</td><td>IT</td><td>x</td><td>x</td><td>2017-03-20</td><td>0000000222</td><td>1990</td></tr>
<tr><td>NEU</td><td>Neuer Name AG</td><td>IT</td><td>x</td><td>x</td><td>2018-06-20</td><td>0000000333</td><td>1990</td></tr>
</tbody></table>"""

AEND_HTML = """
<table class="wikitable" id="changes"><tbody>
<tr><th rowspan="2">Effective Date</th><th colspan="2">Added</th><th colspan="2">Removed</th><th rowspan="2">Reason</th><th rowspan="2">Refs</th></tr>
<tr><th>Ticker</th><th>Security</th><th>Ticker</th><th>Security</th></tr>
<tr><td>December 21, 2026</td><td>ZUK</td><td>Zukunft</td><td>AAA</td><td>Alpha Corp</td><td>Market cap.</td><td><sup>[1]</sup></td></tr>
<tr><td>March 20, 2017</td><td>BBB</td><td><a href="#">Beta Inc.</a></td><td>OLD</td><td>Old Co</td><td>Market cap.<sup>[2]</sup></td><td></td></tr>
<tr><td rowspan="2">June 20, 2018</td><td>ALT</td><td>Alter Name Ltd</td><td>XYZ</td><td>Xyz Corp</td><td>Acquired.</td><td></td></tr>
<tr><td>QRS</td><td>Qrs Corp</td><td>DEF</td><td>Def Inc</td><td>Acquired.</td><td></td></tr>
<tr><td>June 1, 2014</td><td>OLD</td><td>Old Co</td><td>GHI</td><td>Ghi</td><td>Alt.</td><td></td></tr>
</tbody></table>"""


def test_tabellen_rowspan_und_fussnoten():
    t = Z.lese_tabellen(AEND_HTML)["changes"]
    zeilen = [r for r in t if Z.parse_datum(r[0])]
    assert len(zeilen) == 5
    assert zeilen[2][0] == zeilen[3][0] == "June 20, 2018"            # rowspan: Datum gilt fuer beide Zeilen
    assert zeilen[1][5] == "Market cap."                                # Fussnote <sup> entfernt
    assert zeilen[1][2] == "Beta Inc."                                  # Link-Text


def test_parse_datum_und_symbol():
    assert Z.parse_datum("2017-03-20") == date(2017, 3, 20)
    assert Z.parse_datum("December 21, 2026") == date(2026, 12, 21)
    assert Z.parse_datum("Effective Date") is None and Z.parse_datum("") is None
    assert Z.norm_symbol(" brk.b ") == "BRK.B"


def test_parse_heutige_und_aenderungen():
    heute = Z.parse_heutige(HEUTE_HTML)
    assert [m.symbol for m in heute] == ["AAA", "BBB", "NEU"] and heute[1].cik == 222 and heute[1].beitritt == date(2017, 3, 20)
    ae = Z.parse_aenderungen(AEND_HTML)
    assert len(ae) == 5 and ae[0].plus == "ZUK" and ae[0].minus == "AAA" and ae[0].tag == date(2026, 12, 21)
    with pytest.raises(ValueError):
        Z.parse_heutige("<table id='x'></table>")


def test_rekonstruktion_rueckwaerts_und_zukunft_nicht_angewendet():
    heute, ae = Z.parse_heutige(HEUTE_HTML), Z.parse_aenderungen(AEND_HTML)
    h = Z.rekonstruiere(heute, ae, date(2026, 12, 7), date(2016, 1, 1), alias={})
    assert [a.plus for a in h.zukuenftig] == ["ZUK"]
    assert h.mitglieder(date(2016, 6, 1)) == {"AAA", "NEU", "OLD", "XYZ", "DEF"}    # vor allen Aenderungen
    assert h.mitglieder(date(2017, 3, 19)) == {"AAA", "NEU", "OLD", "XYZ", "DEF"}
    assert h.mitglieder(date(2017, 3, 20)) == {"AAA", "NEU", "BBB", "XYZ", "DEF"}   # Aufnahme am Wirksamkeitstag, Entfernte nicht mehr
    assert "XYZ" not in h.mitglieder(date(2018, 6, 20)) and "DEF" not in h.mitglieder(date(2018, 6, 20))
    # ALT und QRS sind in der Beispielseite keine heutigen Mitglieder: Widerspruch wird gezaehlt
    assert any("plus ALT" in w for w in h.widersprueche) and any("plus QRS" in w for w in h.widersprueche)


def test_widerspruch_wird_gezaehlt_nicht_repariert():
    heute = [Z.Mitglied("AAA", "Alpha", "", date(2010, 1, 1), 1)]
    ae = [Z.Aenderung(date(2020, 5, 1), "ZZZ", "Zeta", "YYY", "Ypsilon", "x")]
    h = Z.rekonstruiere(heute, ae, date(2026, 1, 1), date(2016, 1, 1), alias={})
    assert len(h.widersprueche) == 1 and "plus ZZZ" in h.widersprueche[0]
    assert "ZZZ" not in h.mitglieder(date(2019, 1, 1))


def test_umbenennung_ueber_namen_und_beitrittsdatum():
    heute = [Z.Mitglied("NEU", "Neuer Name AG", "", date(2018, 6, 20), 3), Z.Mitglied("QQQ", "Qq", "", date(2018, 6, 20), 4)]
    ae = [Z.Aenderung(date(2018, 6, 20), "ALT", "Alter Name AG", "XYZ", "Xyz", "x"),
          Z.Aenderung(date(2018, 6, 20), "QQQ", "Qq", "DEF", "Def", "x")]
    # Name "Alter Name" passt nicht zu "Neuer Name": Beleg ist das Beitrittsdatum, QQQ hat eine eigene Aufnahme am Tag und zaehlt nicht
    al = Z.finde_umbenennungen(heute, ae, date(2026, 1, 1), date(2016, 1, 1))
    assert al == {"ALT": "NEU"}
    h = Z.rekonstruiere(heute, ae, date(2026, 1, 1), date(2016, 1, 1))
    assert h.widersprueche == [] and h.alias == {"ALT": "NEU"}
    assert "NEU" in h.mitglieder(date(2019, 1, 1)) and "NEU" not in h.mitglieder(date(2018, 6, 19))


def test_umbenennung_gleicher_name_hat_vorrang():
    heute = [Z.Mitglied("UA", "Under Armour (Class C)", "", date(2016, 4, 8), 1)]
    ae = [Z.Aenderung(date(2016, 4, 8), "UA.C", "Under Armour (Class C)", None, "", "x")]
    assert Z.finde_umbenennungen(heute, ae, date(2026, 1, 1), date(2016, 1, 1)) == {"UA.C": "UA"}


def test_groesse_in_der_mitte_unveraendert():
    heute, ae = Z.parse_heutige(HEUTE_HTML), Z.parse_aenderungen(AEND_HTML)
    h = Z.rekonstruiere(heute, ae, date(2026, 12, 7), date(2016, 1, 1), alias={})
    kurve = Z.groessenkurve(h, date(2016, 1, 1), date(2020, 1, 1), 365)
    assert all(n == 5 for _, n in kurve)


def test_namensabgleich():
    assert Z.name_passt("Apple Inc.", "APPLE INC") and Z.name_passt("Alphabet Inc. (Class A)", "Alphabet Inc.")
    assert Z.name_passt("Exxon Mobil Corporation", "EXXON MOBIL CORP")
    assert not Z.name_passt("American Express", "American Airlines Group")
    assert not Z.name_passt("", "x") and not Z.name_passt("Ab", "Abcdefgh")


def test_namensliste_und_kandidaten():
    text = "ALPHA CORP:0000000111:\nBETA INC /DE/:222:\nSCHROTT\nALPHA CORP:0000000999:\nBETA, INC.:222:\n"
    nl = Z.lese_namensliste(text)
    assert nl[tuple(Z.norm_name("Alpha Corp"))] == [111, 999] and nl[tuple(Z.norm_name("Beta Inc"))] == [222]
    k = Z.kandidaten_cik("AAA", {"Alpha Corp"}, {"AAA": 5}, {"AAA": (6, "Alpha")}, nl, {"AAA": 7})
    assert k == [(5, "wikipedia-liste"), (6, "sec-kuerzelliste"), (7, "manuell-gedaechtnis"), (111, "sec-namensliste")]
    assert len(Z.kandidaten_cik("AAA", {"Alpha Corp"}, {}, {}, nl, {})) == 2                      # beide CIK der Namensliste
    assert Z.kandidaten_cik("ZZZ", {"Niemand"}, {}, {}, nl, {}) == []                             # nichts erfunden
    assert Z.kandidaten_cik("BRK.B", set(), {}, {"BRK-B": (1067983, "Berkshire")}, {}, {}) == [(1067983, "sec-kuerzelliste")]


def test_namenspruefung_und_berichte_im_zeitraum():
    assert Z.geprueft("wikipedia-liste", {"X"}, "ganz anders")                      # CIK der Mitgliederliste ohne Namenspruefung
    assert not Z.geprueft("sec-kuerzelliste", {"Alpha Corp"}, "Fremde Firma Inc")
    assert Z.geprueft("sec-kuerzelliste", {"Alpha Corp"}, "Neue Firma", frueher=("ALPHA CORP",))
    sub = {"filings": {"recent": {"form": ["8-K", "10-K"], "filingDate": ["2017-02-01", "2017-03-01"]}}}
    assert Z.hat_berichte_im_zeitraum(sub, [(date(2017, 1, 1), date(2018, 1, 1))])
    assert not Z.hat_berichte_im_zeitraum(sub, [(date(2023, 1, 1), None)])
    assert not Z.hat_berichte_im_zeitraum(None, [(date(2017, 1, 1), None)])
    assert not Z.hat_berichte_im_zeitraum({"filings": {"recent": {"form": ["8-K"], "filingDate": ["2017-02-01"]}}}, [(date(2017, 1, 1), None)])


def _status(tabelle):
    return lambda s, t: tabelle.get((s, t), tabelle.get(s, ("unbekannt", "keine Daten")))


def test_zaehlung_je_tag_und_halbjahr_und_vereinigung():
    tage = [date(2020, 1, 2), date(2020, 1, 3), date(2020, 7, 1)]
    st = {"A": ("erlaubt", "ok"), "B": ("nicht_erlaubt", "Zinsschulden"), ("C", date(2020, 7, 1)): ("erlaubt", "ok"),
          "C": ("unbekannt", "Kennzahl fehlt: zinsertrag")}
    menge = lambda t: {"A", "B", "C"}
    z = Z.zaehle_tage(tage, menge, _status(st))
    assert [len(x["erlaubt"]) for x in z] == [1, 1, 2] and [len(x["unbekannt"]) for x in z] == [1, 1, 0]
    assert z[0]["gruende"] == {("nicht_erlaubt", "Zinsschulden"): 1, ("unbekannt", "Kennzahl fehlt: zinsertrag"): 1}
    hj = Z.mittel_je_halbjahr(z)
    assert hj["2020-H1"]["erlaubt_mittel"] == 1.0 and hj["2020-H2"]["erlaubt_mittel"] == 2.0
    assert hj["2020-H1"]["verschiedene_erlaubt"] == 1 and Z.gesamt_mittel(z)["erlaubt_mittel"] == pytest.approx(4 / 3)
    z2 = Z.zaehle_tage(tage, lambda t: {"C", "D"}, _status({"C": ("erlaubt", "ok"), "D": ("nicht_erlaubt", "x")}))
    v = Z.vereinigung(z, z2)
    assert v[0]["erlaubt"] == {"A", "C"} and v[0]["nicht_erlaubt"] == {"B", "D"} and v[0]["unbekannt"] == set()
    assert not (v[0]["erlaubt"] & v[0]["unbekannt"])


def test_kursdaten_vorhanden_mit_luecke():
    kt = {"A": [date(2020, 1, 2), date(2020, 1, 3), date(2020, 1, 6)], "B": []}
    assert Z.kurs_vorhanden(kt, "A", date(2020, 1, 3)) and Z.kurs_vorhanden(kt, "A", date(2020, 1, 4))    # Wochenende
    assert not Z.kurs_vorhanden(kt, "A", date(2020, 1, 1))                                                  # vor dem ersten Balken
    assert not Z.kurs_vorhanden(kt, "A", date(2020, 2, 1))                                                  # Ende lange her
    assert not Z.kurs_vorhanden(kt, "B", date(2020, 1, 3)) and not Z.kurs_vorhanden(kt, "C", date(2020, 1, 3))


# ---------------------------------------------------------------- Schutz der alten Dateien
def test_skripte_schreiben_nie_in_alte_dateien():
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import zeitmaschine_sp500 as s1
    import zeitmaschine_sp500_halal as s2
    q2 = inspect.getsource(s2)
    q1 = inspect.getsource(s1)
    assert 'KURSE_ALT = Path(r"D:\\Firma\\trading-daten\\kurse\\kurse.sqlite")' in q2
    assert q2.count("KURSE_ALT") == 2 and "mode=ro" in q2                       # nur Definition und der lesende Zugriff
    assert q2.count("ALT_EDGAR / ") == q2.count("ALT_EDGAR / \"halal-historie.json\"") + q2.count("ALT_EDGAR / \"company_tickers.json\"")
    assert "schreibe_historie(ziel" in q2 and 'ziel = BASIS / "halal-historie-sp500.json"' in q2
    assert str(s2.BASIS).lower() != r"d:\firma\trading-daten\edgar" and "assert str(basis).lower() != r\"d:\\firma\\trading-daten\\kurse\"" in q1
    # kein Zugriff auf Minutendaten, keine Orders
    assert "phase_minuten" not in q1 and ".minuten(" not in q1 and "Order(" not in q1 and "Broker" not in q1


def test_hole2_liest_altes_nur_und_schreibt_neu(tmp_path, monkeypatch):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import zeitmaschine_sp500_halal as s2
    from tradingbot import zm_halal_bau as B
    alt, neu = tmp_path / "alt", tmp_path / "neu"
    B._gz_schreiben(B.pfad_roh(alt, 5, "submissions"), {"name": "Alt Firma"})
    monkeypatch.setattr(s2, "ALT_EDGAR", alt)
    monkeypatch.setattr(s2, "EDG", neu)
    j = s2.hole2(None, 5, "submissions")                                     # kein Netz noetig: kommt aus dem alten Speicher
    assert j == {"name": "Alt Firma"} and B.pfad_roh(neu, 5, "submissions").exists() and B.pfad_roh(alt, 5, "submissions").exists()
    assert B._gz_lesen(B.pfad_roh(alt, 5, "submissions")) == {"name": "Alt Firma"}       # Original unveraendert


def test_fehlende_felder_nur_zinsertrag():
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import zeitmaschine_sp500_halal as s2
    from tradingbot.halal import Fundamentaldaten, bewerte
    d = Fundamentaldaten("X", "Prepackaged Software", 0.0, 0.0, [1e10], 1e9, None, date(2020, 1, 1), "7372")
    assert s2.fehlende_felder(d) == ["zinsertrag"] and bewerte(d) == ("unbekannt", "Kennzahl fehlt")
    d2 = Fundamentaldaten("X", "Prepackaged Software", None, 0.0, [], 1e9, None, date(2020, 1, 1), "7372")
    assert s2.fehlende_felder(d2) == ["zinsschulden", "zinsertrag", "marktkap"]
    d3 = Fundamentaldaten("X", "Prepackaged Software", 0.0, 0.0, [1e10], 1e9, 0.0, date(2020, 1, 1), "7372")
    assert s2.fehlende_felder(d3) == [] and bewerte(d3)[0] == "erlaubt"
