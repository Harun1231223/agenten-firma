"""Maengel Z1 bis Z6 aus PRUEFUNG-ZEITMASCHINE-2026-12-16.md (risiko-manager). Alles offline und ohne Abschnitt B.

Z1  Schulden/Zinsanlagen per Rangfolge statt Summe (Nachweis mit den echten Rohdaten, falls vorhanden)
Z2  Halal gilt ab dem naechsten Handelstag
Z3  Bekanntgabe je Termin (unangekuendigte Fed-Termine wirken nie am Vortag)
Z4  Fenster ohne Einstellung = Bargeld gegen SPUS an denselben Tagen
Z5  Ergebnis enthaelt Tagesrenditen und Trade-Liste
Z6  B-Wiederholung nur mit Register-Eintrag, Lauf-Einstellungen im B-Eintrag
"""
import gzip
import json
import shutil
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

import pytest

from conftest import mk_order, mk_zustand
from tradingbot import edgar
from tradingbot import halal as H
from tradingbot import zm_walkforward as wf
from tradingbot.konstanten import LIMITS, Variante
from tradingbot.risiko import Kalender, KalenderFehler, effektives_risiko, pruefe_order
from tradingbot.strategie_varianten import VARIANTEN
from tradingbot.zeit import von_et
from tradingbot.zm_lauf import Handel, LaufErgebnis
from tradingbot.zm_register import LAUF_FELDER, Register, RegisterFehler, lauf_einstellungen, sha256_datei

ROH = Path(r"D:\Firma\trading-daten\edgar\roh")
KALENDER_ECHT = Path(r"D:\Firma\trading-daten\terminkalender.json")


# ====================================================================== Z1
def _echt(cik: int, symbol: str, filed: str):
    p = ROH / f"CIK{cik:010d}-companyfacts.json.gz"
    if not p.exists():
        pytest.skip("Rohdaten nicht vorhanden")
    with gzip.open(p, "rt", encoding="utf-8") as f:
        j = json.load(f)
    treffer = [d for d in edgar.parse_companyfacts(symbol, j) if d.veroeffentlicht.isoformat() == filed]
    assert len(treffer) == 1
    return treffer[0]


def test_z1_echt_abbv_2021_08_02_nicht_erlaubt():
    d = _echt(1551152, "ABBV", "2021-08-02")
    assert d.zinsschulden == pytest.approx(82.138e9, rel=1e-6)          # 74,237 + 7,884 + 0,017 (war 0,017)
    d = H.Fundamentaldaten(**{**d.__dict__, "marktkap": [143.9e9, 205.5e9], "sic": "7372"})      # Marktkap. laut Gutachten
    assert H.bewerte(d) == (H.NICHT_ERLAUBT, "Zinsschulden")


def test_z1_echt_nvda_2021_08_20_keine_doppelzaehlung():
    assert _echt(1045810, "NVDA", "2021-08-20").zinsschulden == pytest.approx(11.943e9, rel=1e-9)   # war 23,886


def test_z1_echt_googl_2022_07_27_gesamt_tag():
    assert _echt(1652044, "GOOGL", "2022-07-27").zinsschulden == pytest.approx(14.966e9, rel=1e-9)   # war 0


def test_z1_echt_xom_2023_02_22():
    # 40,559 langfristig + DebtCurrent 0,634 (enthaelt faellige Langfrist-Schuld 0,181 und CP 0,074) = 41,193.
    # Das Gutachten nennt "etwa 41,4": dort ist die faellige Schuld 0,181 doppelt gezaehlt. Wir zaehlen sie nur einmal.
    assert _echt(34088, "XOM", "2023-02-22").zinsschulden == pytest.approx(41.193e9, rel=1e-6)


def _facts(eintraege: list[dict], umsatz_je_accn: dict[str, tuple[str, str, str]]) -> dict:
    """Minimal-companyfacts. eintraege: {tag, val, accn, end, kind: 'instant'|'dauer'}; umsatz_je_accn: accn -> (filed, start, end)."""
    gaap: dict[str, dict] = {}
    for accn, (filed, start, end) in umsatz_je_accn.items():
        gaap.setdefault("Revenues", {"units": {"USD": []}})["units"]["USD"].append(
            {"val": 1000.0, "accn": accn, "form": "10-Q", "filed": filed, "start": start, "end": end})
    for e in eintraege:
        filed = umsatz_je_accn[e["accn"]][0]
        gaap.setdefault(e["tag"], {"units": {"USD": []}})["units"]["USD"].append(
            {"val": e["val"], "accn": e["accn"], "form": "10-Q", "filed": filed, "end": e["end"]})
    return {"facts": {"us-gaap": gaap}}


Q1 = {"a1": ("2021-05-05", "2021-01-01", "2021-03-31")}
Q12 = {"a1": ("2021-05-05", "2021-01-01", "2021-03-31"), "a2": ("2021-08-05", "2021-01-01", "2021-06-30")}


def _schuld(werte: dict, accn="a1", end="2021-03-31"):
    return [{"tag": t, "val": v, "accn": accn, "end": end} for t, v in werte.items()]


def test_z1_rangfolge_gesamt_tag_vor_teilen_keine_doppelzaehlung():
    j = _facts(_schuld({"LongTermDebt": 100.0, "LongTermDebtNoncurrent": 90.0, "LongTermDebtCurrent": 10.0}), Q1)
    assert edgar.parse_companyfacts("X", j)[0].zinsschulden == 100.0


def test_z1_teile_langfristig_plus_faellig_plus_kurzfristig_ohne_doppelung():
    # DebtCurrent (15) enthaelt die faellige Langfrist-Schuld (10) und CP (3): kurzfristig = max(CP, ShortTerm, 15 - 10)
    j = _facts(_schuld({"LongTermDebtAndCapitalLeaseObligations": 70.0, "LongTermDebtAndCapitalLeaseObligationsCurrent": 10.0,
                        "DebtCurrent": 15.0, "CommercialPaper": 3.0}), Q1)
    assert edgar.parse_companyfacts("X", j)[0].zinsschulden == 70.0 + 10.0 + 5.0
    j = _facts(_schuld({"LongTermDebtNoncurrent": 70.0, "LongTermDebtCurrent": 10.0, "ShortTermBorrowings": 4.0,
                        "CommercialPaper": 3.0}), Q1)
    assert edgar.parse_companyfacts("X", j)[0].zinsschulden == 84.0     # CP steckt in den kurzfristigen Krediten, nicht addiert


def test_z1_teilsumme_ohne_langfrist_angabe_ist_unbekannt_wenn_frueher_vorhanden():
    j = _facts(_schuld({"LongTermDebtNoncurrent": 80.0}, "a1", "2021-03-31")
               + _schuld({"CommercialPaper": 0.0}, "a2", "2021-06-30"), Q12)
    a1, a2 = edgar.parse_companyfacts("X", j)
    assert a1.zinsschulden == 80.0
    assert a2.zinsschulden is None                  # Teilsumme (0) waere "erlaubt" gewesen; jetzt unbekannt, nie 0
    d = H.Fundamentaldaten(**{**a2.__dict__, "marktkap": [1e3], "zinsanlagen": 0.0, "unerlaubte_einnahmen": 0.0, "sic": "7372"})
    assert H.bewerte(d)[0] == H.UNBEKANNT


def test_z1_ohne_fruehere_langfrist_angabe_gilt_der_kurzfristige_teil():
    j = _facts(_schuld({"CommercialPaper": 5.0}), Q1)
    assert edgar.parse_companyfacts("X", j)[0].zinsschulden == 5.0
    assert edgar.parse_companyfacts("X", _facts([], Q1))[0].zinsschulden is None      # gar nichts: unbekannt


def test_z1_zinsanlagen_gesamt_tag_max_statt_summe_und_unbekannt_ohne_kasse():
    j = _facts(_schuld({"CashAndCashEquivalentsAtCarryingValue": 10.0, "ShortTermInvestments": 30.0,
                        "MarketableSecuritiesCurrent": 30.0, "CashCashEquivalentsAndShortTermInvestments": 40.0}), Q1)
    assert edgar.parse_companyfacts("X", j)[0].zinsanlagen == 40.0      # max(40, 10 + max(30, 30)), keine Summe 70
    j = _facts(_schuld({"CashAndCashEquivalentsAtCarryingValue": 10.0}, "a1", "2021-03-31")
               + _schuld({"ShortTermInvestments": 1.0}, "a2", "2021-06-30"), Q12)
    a1, a2 = edgar.parse_companyfacts("X", j)
    assert a1.zinsanlagen == 10.0 and a2.zinsanlagen is None             # Kasse fehlt trotz frueherer Angabe: unbekannt


# ====================================================================== Z2
def _fd(veroeff: date, **kw):
    d = dict(symbol="X", branche=None, zinsschulden=1.0, zinsanlagen=1.0, marktkap=[1000.0], umsatz=500.0,
             unerlaubte_einnahmen=0.0, veroeffentlicht=veroeff, sic="7372")
    d.update(kw)
    return H.Fundamentaldaten(**d)


def test_z2_am_einreichungstag_um_10_uhr_unbekannt_ab_naechstem_handelstag_erlaubt():
    h = H.HalalHistorie([_fd(date(2021, 8, 2))])                                   # Montag
    assert h.pruefe("X", datetime(2021, 8, 2, 14, 0, tzinfo=timezone.utc)).status == H.UNBEKANNT      # 10:00 ET
    assert h.pruefe("X", date(2021, 8, 2)).status == H.UNBEKANNT
    assert h.pruefe("X", date(2021, 8, 3)).status == H.ERLAUBT


def test_z2_freitag_einreichung_gilt_ab_montag_und_feiertag_zaehlt_nicht():
    h = H.HalalHistorie([_fd(date(2021, 8, 6))])                                   # Freitag
    assert h.pruefe("X", date(2021, 8, 7)).status == H.UNBEKANNT
    assert h.pruefe("X", date(2021, 8, 9)).status == H.ERLAUBT
    h = H.HalalHistorie([_fd(date(2021, 12, 23))])                                 # Do vor Weihnachten, Fr 24.12. 2021 geschlossen
    assert h.pruefe("X", date(2021, 12, 24)).status == H.UNBEKANNT
    assert h.pruefe("X", date(2021, 12, 27)).status == H.ERLAUBT


def test_z2_alter_stand_gilt_am_tag_der_neuen_einreichung_weiter():
    h = H.HalalHistorie([_fd(date(2021, 5, 3)), _fd(date(2021, 8, 2), zinsschulden=900.0)])
    assert h.pruefe("X", date(2021, 8, 2)).status == H.ERLAUBT                     # neuer (schlechter) Stand erst morgen
    assert h.pruefe("X", date(2021, 8, 3)).status == H.NICHT_ERLAUBT


# ====================================================================== Z3
def _kal(bekanntgabe=None, termine=None):
    return Kalender(termine or {date(2020, 3, 3): {"FOMC"}, date(2020, 3, 4): {"CPI"}},
                    (date(2020, 1, 1), date(2020, 12, 31)), "Test", bekanntgabe or {})


def test_z3_unangekuendigter_termin_wirkt_weder_am_vortag_noch_vor_der_bekanntgabe():
    k = _kal({date(2020, 3, 3): {"FOMC": (date(2020, 3, 3), time(10, 0))}})
    assert k.arten_vortag(date(2020, 3, 2)) == set()                              # Vortag: kein Termin
    assert k.arten(date(2020, 3, 3)) == set()                                     # Tagesbeginn: noch unbekannt
    assert k.arten(date(2020, 3, 3), time(9, 59)) == set()
    assert k.arten(date(2020, 3, 3), time(10, 0)) == {"FOMC"}
    assert k.arten_vortag(date(2020, 3, 3)) == {"CPI"}                            # angekuendigte Termine wie bisher
    assert _kal().arten_vortag(date(2020, 3, 2)) == {"FOMC"}                      # ohne Bekanntgabe: angekuendigt


def test_z3_bekanntgabe_ohne_uhrzeit_gilt_ab_tagesbeginn_nie_am_vortag():
    k = _kal({date(2020, 3, 3): {"FOMC": (date(2020, 3, 3), None)}})
    assert k.arten_vortag(date(2020, 3, 2)) == set()
    assert k.arten(date(2020, 3, 3), time(9, 30)) == {"FOMC"}


def test_z3_laden_prueft_bekanntgabe(tmp_path):
    j = json.loads(KALENDER_ECHT.read_text(encoding="utf-8"))
    k = Kalender.laden(KALENDER_ECHT)
    assert k.bekanntgabe[date(2020, 3, 3)]["FOMC"] == (date(2020, 3, 3), time(10, 0))
    for kaputt in ({"2020-03-03": {"FOMC": "2020-03-04"}},           # Bekanntgabe nach dem Termin
                   {"2020-03-03": {"CPI": "2020-03-03"}},            # Art steht dort nicht im Kalender
                   {"2020-03-03": {"FOMC": "kein-datum"}}):
        j2 = {**j, "bekanntgabe": kaputt}
        (tmp_path / "k.json").write_text(json.dumps(j2), encoding="utf-8")
        with pytest.raises(KalenderFehler):
            Kalender.laden(tmp_path / "k.json")


def test_z3_echter_kalender_2020_03_02_keine_halbierung_und_03_03_vor_10_uhr_keine_sperre():
    k = Kalender.laden(KALENDER_ECHT)
    z = mk_zustand(Variante.SWING, kalender=k)
    assert effektives_risiko(z, date(2020, 3, 2)) == LIMITS[Variante.SWING].risiko_pro_trade       # nicht halbiert
    # 2019-10-04: Fed-Sonderaktion (FOMC unangekuendigt) plus angekuendigter Arbeitsmarkt-Termin: Vortag zaehlt nur den Letzten
    assert k.arten_vortag(date(2019, 10, 3)) == {"ARBEITSMARKT"}
    # ein angekuendigter Termin halbiert weiter (FOMC 2020-01-29, Vortag 01-28)
    assert effektives_risiko(z, date(2020, 1, 28)) < LIMITS[Variante.SWING].risiko_pro_trade

    def s8(variante, et):
        z = mk_zustand(variante, kalender=k)
        e = pruefe_order(mk_order(zeit=von_et(et)), z)
        return next(p for p in e.pruefungen if p.name == "S8_pause_fenster")
    assert s8(Variante.SWING, datetime(2020, 3, 3, 9, 59)).ok                      # vor 10:00: keine Sperre
    assert not s8(Variante.SWING, datetime(2020, 3, 3, 10, 30)).ok                 # ab Bekanntgabe: Pause bis 15:00
    assert s8(Variante.SWING, datetime(2020, 3, 3, 15, 5)).ok
    assert s8(Variante.DAYTRADING, datetime(2020, 3, 3, 13, 40)).ok is False


# ====================================================================== Z4 / Z5
class _Daten:
    def __init__(self, serie):
        self._s = serie

    def benchmark_serie(self, von, bis):
        return {d: c for d, c in self._s.items() if von <= d <= bis}


def _serie(von: date, bis: date, tagesrendite: float):
    from tradingbot.zeit import ist_handelstag
    s, c, d = {}, 100.0, von - timedelta(days=5)
    while d <= bis:
        if ist_handelstag(d):
            c *= 1 + tagesrendite
            s[d] = c
        d += timedelta(days=1)
    return s


def _fenster(nr: int, tv: date, tb: date):
    return wf.Fenster(nr, tv - timedelta(days=1100), tv - timedelta(days=1), tv, tb)


def _erg(fw, ende_faktor: float, mit_trade: bool):
    from tradingbot.zeit import ist_handelstag
    eq, d, n = {}, fw.test_von, 0
    tage = [d + timedelta(days=i) for i in range((fw.test_bis - fw.test_von).days + 1)]
    tage = [t for t in tage if ist_handelstag(t)]
    for i, t in enumerate(tage):
        eq[t] = 5000.0 * (1 + (ende_faktor - 1) * (i + 1) / len(tage))
    e = LaufErgebnis("S01", "S01", fw.test_von, fw.test_bis, 5000.0, 1.0, equity=eq, slippage_tag={tage[0]: 1.0})
    if mit_trade:
        e.handel.append(Handel("AAA", "ruecksetzer", "trend", datetime(2021, 1, 5, 15, tzinfo=timezone.utc),
                               datetime(2021, 1, 8, 15, tzinfo=timezone.utc), 10, 100.0, 105.0, 50.0, 25.0, "stop"))
    return e, len(tage)


def _auswerten(zweites_fenster_leer: bool):
    f1 = _fenster(1, date(2021, 1, 1), date(2021, 3, 31))
    f2 = _fenster(2, date(2021, 4, 1), date(2021, 6, 30))
    serie = _serie(date(2021, 1, 1), date(2021, 6, 30), 0.001)
    e1, n1 = _erg(f1, 1.05, True)
    if zweites_fenster_leer:
        w = [{"fenster": f1, "einstellung": {}, "punkte": [], "test": e1, "stress": e1},
             {"fenster": f2, "einstellung": None, "punkte": [], "test": None, "stress": None}]
    else:
        e2, _ = _erg(f2, 1.02, True)
        w = [{"fenster": f1, "einstellung": {}, "punkte": [], "test": e1, "stress": e1},
             {"fenster": f2, "einstellung": {}, "punkte": [], "test": e2, "stress": e2}]
    return wf.auswerten(w, _Daten(serie), 5000.0, 1, mc_laeufe=200), serie


def test_z4_fenster_ohne_einstellung_ist_bargeld_gegen_spus_an_denselben_tagen():
    a, serie = _auswerten(True)
    f2 = a["fenster"][1]
    assert f2["bargeld"] is True and f2["trades"] == 0 and f2["gesamt"] == 0.0
    tage_f2 = [d for d in serie if date(2021, 4, 1) <= d <= date(2021, 6, 30)]
    assert f2["tage"] == len(tage_f2)
    assert f2["benchmark_gesamt"] == pytest.approx(1.001 ** len(tage_f2) - 1, rel=1e-6)
    assert f2["vorsprung_gesamt_pp"] == pytest.approx(-f2["benchmark_gesamt"] * 100)          # SPUS stieg: Bargeld liegt hinten
    # Die Bargeld-Tage stehen in der verketteten Reihe (Bot 0, SPUS echt) und damit in Monte-Carlo, Sharpe und DSR
    rr = a["rohreihen"]
    n1 = len(rr["tage"]) - len(tage_f2)
    assert rr["tage"][n1:] == [str(d) for d in tage_f2] and set(rr["bot"][n1:]) == {0.0}
    assert all(x == pytest.approx(0.001, rel=1e-6) for x in rr["spus"][n1:])
    assert a["gesamt"]["tage"] == len(rr["tage"])


def test_z4_kriterien_1_4_und_1_9_werten_das_leere_fenster():
    a, _ = _auswerten(True)
    k = wf.kriterien(a, "swing")
    assert k["1.4 Trades je Fenster >= 15"]["wert"] == 0 and not k["1.4 Trades je Fenster >= 15"]["ok"]
    assert k["1.9 kein Fenster > 10 Pp hinter SPUS"]["wert"] is not None            # war None (still weggelassen) und bestand
    # Bargeld in einem Fenster, in dem SPUS um mehr als 10 Prozent steigt, faellt durch
    f = _fenster(1, date(2021, 1, 1), date(2021, 3, 31))
    serie = _serie(date(2021, 1, 1), date(2021, 3, 31), 0.003)
    a2 = wf.auswerten([{"fenster": f, "einstellung": None, "punkte": [], "test": None, "stress": None}],
                      _Daten(serie), 5000.0, 1, mc_laeufe=200)
    assert a2["fenster"][0]["vorsprung_gesamt_pp"] < -10
    assert not wf.kriterien(a2, "swing")["1.9 kein Fenster > 10 Pp hinter SPUS"]["ok"]


def test_z5_ergebnis_enthaelt_tagesrenditen_und_trade_liste():
    a, serie = _auswerten(False)
    rr = a["rohreihen"]
    n = len(rr["tage"])
    assert n > 100 and all(len(rr[k]) == n for k in ("fenster_nr", "bot", "spus", "slippage_anteil"))
    assert len(rr["stress_tage"]) == len(rr["stress_bot"]) == len(rr["stress_spus"]) == n
    assert set(rr["fenster_nr"]) == {1, 2}
    assert len(rr["trades"]) == 2 and rr["trades"][0]["symbol"] == "AAA" and rr["trades"][0]["fenster"] == 1
    assert rr["trades"][0]["ergebnis_usd"] == 50.0
    json.dumps(a, default=str)                                                       # speicherbar


# ====================================================================== Z6
LAUF = {"halal_sha256": "a" * 64, "symbole": ["AAA", "BBB"], "symbole_sha256": "b" * 64, "kalender_sha256": "c" * 64,
        "commit": "0" * 40, "arbeitsstand_sauber": True}


def _reg(tmp_path):
    ziel = tmp_path / "register.json"
    shutil.copy(Path(__file__).resolve().parents[2] / "varianten-register.json", ziel)
    return Register(ziel)


def test_z6_zweiter_start_ohne_eintrag_bricht_ab_und_wiederholung_nur_einmal(tmp_path):
    reg = _reg(tmp_path)
    v = VARIANTEN["S01"]
    reg.freigabe_b(v)
    reg.b_eintragen(v, "2026-12-20", {"x": 1}, LAUF)
    r2 = Register(reg.pfad)
    assert r2.eintrag("S01")["lauf_b"]["commit"] == "0" * 40
    with pytest.raises(RegisterFehler, match="Wiederholung"):
        r2.freigabe_b(v)                                                              # vor dem Rechnen
    with pytest.raises(RegisterFehler):
        r2.wiederholung_vormerken("S01", "   ", "2026-12-21")                         # Grund Pflicht
    with pytest.raises(RegisterFehler):
        r2.wiederholung_vormerken("S02", "x", "2026-12-21")                           # S02 nicht ausgewertet
    r2.wiederholung_vormerken("S01", "Halal-Datei nach Z1 neu gebaut", "2026-12-21")
    assert r2.freigabe_b(v).abschnitt == "B"
    r2.b_eintragen(v, "2026-12-22", {"x": 2}, {**LAUF, "commit": "1" * 40})
    e = Register(reg.pfad).eintrag("S01")
    assert e["ergebnis_b"] == {"x": 1} and e["ausgewertet_b"] == "2026-12-20"          # erstes Ergebnis bleibt
    assert e["wiederholungen"][0]["genutzt"] == "2026-12-22" and e["wiederholungen"][0]["lauf_b"]["commit"] == "1" * 40
    with pytest.raises(RegisterFehler):                                               # Eintrag ist verbraucht
        Register(reg.pfad).freigabe_b(v)
    assert Register(reg.pfad).anzahl_ausgewertet("swing") == 1                        # Wiederholung zaehlt nicht doppelt


def test_z6_b_eintrag_braucht_vollstaendige_lauf_einstellungen(tmp_path):
    reg = _reg(tmp_path)
    for fehlt in LAUF_FELDER:
        lauf = {k: v for k, v in LAUF.items() if k != fehlt}
        with pytest.raises(RegisterFehler, match="Lauf-Einstellungen"):
            reg.b_eintragen(VARIANTEN["S01"], "2026-12-20", {}, lauf)
    assert reg.eintrag("S01")["ausgewertet_b"] is None


def test_z6_walkforward_bricht_vor_dem_rechnen_ab(tmp_path, monkeypatch):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import argparse
    import zeitmaschine_lauf as zl
    reg = _reg(tmp_path)
    reg.b_eintragen(VARIANTEN["S01"], "2026-12-20", {}, LAUF)
    (tmp_path / "h.json").write_text("[]", encoding="utf-8")

    def nie(*a, **k):
        raise AssertionError("es wurde gerechnet")
    monkeypatch.setattr(zl.wf, "walk_forward", nie)
    monkeypatch.setattr(zl.wf, "kontext_aus_konfig", nie)
    a = argparse.Namespace(basis=str(tmp_path / "zm"), variante="S01", kapital=5000.0, prozesse=1,
                           halal_datei=str(tmp_path / "h.json"), bestaetigt_durch_risiko_manager=True)
    with pytest.raises(RegisterFehler, match="Wiederholung"):
        zl.walkforward(a, register_pfad=reg.pfad)


def test_z6_lauf_einstellungen_pruefsummen(tmp_path):
    h, k = tmp_path / "h.json", tmp_path / "k.json"
    h.write_text("[1]", encoding="utf-8")
    k.write_text("{}", encoding="utf-8")
    a = lauf_einstellungen(h, ["BBB", "AAA"], k)
    assert a["symbole"] == ["AAA", "BBB"] and a["halal_sha256"] == sha256_datei(h) and len(a["kalender_sha256"]) == 64
    assert len(a["commit"]) == 40 or a["commit"] == "unbekannt"
    h.write_text("[2]", encoding="utf-8")
    assert lauf_einstellungen(h, ["BBB", "AAA"], k)["halal_sha256"] != a["halal_sha256"]
    assert lauf_einstellungen(h, ["AAA"], k)["symbole_sha256"] != a["symbole_sha256"]
