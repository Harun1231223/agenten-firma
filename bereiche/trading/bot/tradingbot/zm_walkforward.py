"""Zeitmaschine: Walk-Forward (10 Fenster), Einstellung nach der vorab festgelegten Methode, Kostenstresstest,
Kennzahlen gegen SPUS, Monte-Carlo, Kriterien-Tabelle (rechnerisch, KEIN Urteil: das faellt der risiko-manager).

Ablauf je Fenster (KRITERIEN Abschnitt 4): Einstellen auf den 36 Monaten davor (jeder Rasterpunkt, alle Kosten und Limits),
Auswahl nach `waehle_einstellung` (Plateau-Regel), Test auf den folgenden 6 Monaten mit eingefrorenen Werten, dazu ein
Stresslauf mit doppelter Slippage. Jedes Fenster startet mit dem Startkapital, offene Positionen werden am Fensterende
mit Kosten geschlossen. Die Tagesrenditen aller Testfenster werden zu EINER Out-of-Sample-Reihe verkettet.

Gerechnet wird NUR mit Freigabe des Registers (Abschnitt B ab 2020-01-01). Dieser Code wird in der Entwicklungsrunde nur auf
synthetischen Daten und auf Abschnitt A getestet.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Callable

from .konstanten import Variante as Haltedauer
from .strategie_bewertung import ChancenTabelle
from .strategie_varianten import MIN_ANTEIL_EINSTELLFENSTER, VARIANTEN, min_trades_einstellen, waehle_einstellung
from .zeit import ist_handelstag
from .zm_auswertung import (abgezinste_sharpe, benchmark_renditen, kennzahlen, monte_carlo, renditen, sharpe,
                            max_drawdown, wachstum)
from .zm_lauf import Lauf, LaufErgebnis
from .zm_register import B_ENDE, B_VON, Freigabe

MAX_DD_EINSTELLEN = 0.15
_CTX: dict = {}


# ------------------------------------------------------------------ Kontext (auch fuer Unterprozesse)
def kontext_setzen(daten, halal, kalender, universum=None) -> None:
    _CTX.update(daten=daten, halal=halal, kalender=kalender, universum=universum)


def kontext_aus_konfig(cfg: dict) -> None:
    """Initialisierung eines Unterprozesses: baut Daten, Halal-Historie und Kalender aus einer Konfiguration."""
    from .risiko import Kalender
    from .zm_daten import Daten
    from .zm_halal import laden, test_historie
    from .zm_speicher import Speicher
    sp = Speicher(cfg["basis"])
    daten = Daten(sp, cfg["symbole"], cfg.get("referenz", "SPY"), cfg.get("benchmark", "SPUS"))
    if cfg["halal"]["art"] == "datei":
        halal = laden(cfg["halal"]["pfad"])
    else:       # nur Funktionstest
        halal = test_historie(cfg["halal"]["symbole"], date.fromisoformat(cfg["halal"]["von"]),
                              date.fromisoformat(cfg["halal"]["bis"]))
    kalender = Kalender.laden(cfg["kalender"])
    kontext_setzen(daten, halal, kalender, None)


def _job(spec: dict) -> LaufErgebnis:
    c = _CTX
    v = VARIANTEN[spec["variante_id"]]
    chancen = None
    if spec.get("chancen_trades") is not None:
        chancen = ChancenTabelle.aus_trades(spec["chancen_trades"])
    strat = v.baue(spec["einstellung"], termine=c["kalender"], chancen=chancen)
    return Lauf(c["daten"], strat, Haltedauer(v.haltedauer), spec["von"], spec["bis"], spec["kapital"], c["halal"],
                c["kalender"], spec.get("slip", 1.0), c.get("universum"), name=strat.name,
                freigabe=spec.get("freigabe")).run()


def _alle(specs: list[dict], executor) -> list[LaufErgebnis]:
    if executor is None:
        return [_job(s) for s in specs]
    return list(executor.map(_job, specs))


# ------------------------------------------------------------------ Fenster
def monate(d: date, n: int) -> date:
    """d plus n Monate (Tag 1 des Monats vorausgesetzt)."""
    m = d.month - 1 + n
    return date(d.year + m // 12, m % 12 + 1, d.day)


@dataclass(frozen=True)
class Fenster:
    nr: int
    einstell_von: date
    einstell_bis: date
    test_von: date
    test_bis: date


def fenster_b() -> list[Fenster]:
    """10 Testfenster a 6 Monate, 2020-01 bis 2024-12; Einstellen jeweils auf den 36 Monaten davor."""
    aus = []
    for i in range(10):
        tv = monate(B_VON, 6 * i)
        tb = monate(tv, 6) - timedelta(days=1)
        aus.append(Fenster(i + 1, monate(tv, -36), tv - timedelta(days=1), tv, tb))
    assert aus[-1].test_bis == B_ENDE
    return aus


# ------------------------------------------------------------------ Einstellen
def anteil_einstellfenster(halal, symbole, von: date, bis: date, universum=None) -> dict:
    """Z8: Anteil der Handelstage im Einstellfenster mit mindestens einer handelbaren Aktie (Halal erlaubt UND im
    Universum). Nur Halal-Pruefung zum jeweiligen Tag (kein Look-Ahead) und, falls vorhanden, Notierung am Tag."""
    tage = [von + timedelta(days=i) for i in range((bis - von).days + 1)]
    tage = [d for d in tage if ist_handelstag(d)]
    mit = 0
    for d in tage:
        aktiv = {p.symbol for p in universum.am(d)} if universum is not None else None
        if any((aktiv is None or s in aktiv) and halal.pruefe(s, d).status == "erlaubt" for s in symbole):
            mit += 1
    gesamt = len(tage)
    return {"tage_mit_handelbarer_aktie": mit, "tage_gesamt": gesamt, "anteil": (mit / gesamt) if gesamt else 0.0}


def bewerte_einstellung_mit_grund(erg: LaufErgebnis, min_trades: int) -> dict:
    """Wie `bewerte_einstellung`, aber mit allen Angaben fuer die Tabelle je Rasterpunkt: Zielwert (None = ungueltig),
    Trades, Drawdown, Not-Stopp-Tag und die Gruende, warum ein Punkt ungueltig ist (mehrere moeglich)."""
    _, r = renditen(erg.equity, erg.startkapital)
    dd = max_drawdown(r)
    gruende = []
    if len(erg.handel) < min_trades:
        gruende.append("zu_wenige_trades")
    if dd > MAX_DD_EINSTELLEN:
        gruende.append("drawdown_ueber_15_prozent")
    if erg.notstopp_tag is not None:
        gruende.append("notstopp")
    ziel = None if gruende else sharpe(r)
    if not gruende and ziel is None:
        gruende.append("zielwert_nicht_berechenbar")          # weniger als 20 Tage oder keine Streuung (Sharpe None)
    return {"ziel": ziel, "trades": len(erg.handel), "min_trades": min_trades,
            "drawdown": dd, "notstopp": str(erg.notstopp_tag) if erg.notstopp_tag is not None else None,
            "gueltig": not gruende, "ungueltig_grund": gruende}


def bewerte_einstellung(erg: LaufErgebnis, haltedauer: str, min_trades: int) -> float | None:
    """Zielmass: Sharpe der taeglichen Renditen nach Kosten. Ungueltig bei Drawdown > 15 % oder zu wenigen Trades
    (`min_trades` je Fenster nach Z8, siehe `min_trades_einstellen`)."""
    return bewerte_einstellung_mit_grund(erg, min_trades)["ziel"]


def einstellen(variante, von: date, bis: date, kapital: float, freigabe: Freigabe | None, executor=None,
               anteil: dict | None = None) -> dict:
    if anteil is None:
        anteil = anteil_einstellfenster(_CTX["halal"], _CTX["daten"].symbole, von, bis, _CTX.get("universum"))
    min_t = min_trades_einstellen(variante.haltedauer, anteil["anteil"])
    meta = {"anteil": anteil["anteil"], "tage_mit_handelbarer_aktie": anteil["tage_mit_handelbarer_aktie"],
            "tage_gesamt": anteil["tage_gesamt"], "min_trades": min_t, "min_anteil": MIN_ANTEIL_EINSTELLFENSTER}
    if min_t is None:           # Z8: zu wenig Daten im Einstellfenster = keine Einstellung, Fenster = Bargeld (Z4)
        return {"gewaehlt": None, "punkte": [], "chancen_trades": None,
                "fenster_grund": "zu_wenig_daten_im_einstellfenster", **meta}
    punkte = variante.rasterpunkte() or [{}]
    specs = [dict(variante_id=variante.id, einstellung=p, von=von, bis=bis, kapital=kapital, freigabe=freigabe)
             for p in punkte]
    ergs = _alle(specs, executor)
    namen = list(variante.raster)
    bewertung, tabelle = {}, []
    for p, e in zip(punkte, ergs):
        b = bewerte_einstellung_mit_grund(e, min_t)
        bewertung[tuple(p[n] for n in namen)] = b["ziel"]
        tabelle.append({"einstellung": p, **b})
    try:
        gewaehlt = waehle_einstellung(variante.raster, bewertung) if namen else {}
        if not namen and bewertung[()] is None:
            raise ValueError("Variante ohne Raster ungueltig")
    except ValueError:
        return {"gewaehlt": None, "punkte": tabelle, "chancen_trades": None,
                "fenster_grund": "kein_gueltiger_rasterpunkt", **meta}
    chancen = None
    if variante.chancen_tabelle:
        e = ergs[punkte.index(gewaehlt)] if gewaehlt in punkte else None
        chancen = [(h.setup, h.phase, h.r) for h in e.handel] if e else []
    return {"gewaehlt": gewaehlt, "punkte": tabelle, "chancen_trades": chancen, "fenster_grund": "ok", **meta}


# ------------------------------------------------------------------ Walk-Forward
def walk_forward(variante, kapital: float, freigabe: Freigabe, executor=None, fenster: list[Fenster] | None = None,
                 fortschritt: Callable[[str], None] = lambda t: None) -> list[dict]:
    """Gibt je Fenster {fenster, einstellung, punkte, test (LaufErgebnis|None), stress (LaufErgebnis|None)} zurueck."""
    aus = []
    for fw in (fenster or fenster_b()):
        e = einstellen(variante, fw.einstell_von, fw.einstell_bis, kapital, freigabe, executor)
        fortschritt(f"Fenster {fw.nr}: Einstellung {e['gewaehlt']}")
        test = stress = None
        if e["gewaehlt"] is not None:
            specs = [dict(variante_id=variante.id, einstellung=e["gewaehlt"], von=fw.test_von, bis=fw.test_bis,
                          kapital=kapital, slip=s, chancen_trades=e["chancen_trades"], freigabe=freigabe)
                     for s in (1.0, 2.0)]
            test, stress = _alle(specs, executor)
        aus.append({"fenster": fw, "einstellung": e["gewaehlt"], "punkte": e["punkte"], "test": test, "stress": stress,
                    "chancen_trades": e["chancen_trades"], "fenster_grund": e.get("fenster_grund"),
                    "einstell_meta": {k: e[k] for k in ("anteil", "tage_mit_handelbarer_aktie", "tage_gesamt",
                                                        "min_trades", "min_anteil")}})
    return aus


def verketten(laeufe: list[LaufErgebnis | None], bargeld_tage: list[list[date]] | None = None):
    """Tagesrenditen aller Fenster hintereinander. Ein Fenster ohne gueltige Einstellung (Lauf None) ist BARGELD
    (Z4): Rendite 0, keine Trades, Slippage 0 an den Tagen `bargeld_tage[i]` (dieselben Tage wie SPUS). Ohne diese
    Angabe wird es ausgelassen (nur fuer Kennzahlen ohne Vergleich)."""
    tage, r, handel, slip = [], [], [], []
    for i, e in enumerate(laeufe):
        if e is None:
            if bargeld_tage is not None:
                t = list(bargeld_tage[i])
                tage += t
                r += [0.0] * len(t)
                slip += [0.0] * len(t)
            continue
        t, x = renditen(e.equity, e.startkapital)
        tage += t
        r += x
        handel += e.handel
        eq_vor = e.startkapital
        for tag in t:
            slip.append(e.slippage_tag.get(tag, 0.0) / eq_vor if eq_vor > 0 else 0.0)
            eq_vor = e.equity[tag]
    return tage, r, handel, slip


def _vorher(serie: dict, tag: date):
    """Schluss der Benchmark am letzten Tag vor `tag`."""
    kand = [d for d in serie if d < tag]
    return serie[max(kand)] if kand else None


def auswerten(wf: list[dict], daten, kapital: float, n_versuche: int, trial_sharpes: list[float] | None = None,
              mc_laeufe: int = 10_000) -> dict:
    """Kennzahlen B gesamt, je Fenster, Stresstest, Monte-Carlo, abgezinste Sharpe, rechnerische Kriterien-Tabelle."""
    tests = [w["test"] for w in wf]
    serie = daten.benchmark_serie(date(2019, 1, 1), date(2026, 12, 31))
    # Z4: Fenster ohne Einstellung = Bargeld gegen SPUS an denselben Tagen (Tage = SPUS-Handelstage im Testfenster)
    fenster_tage = [sorted(d for d in serie if w["fenster"].test_von <= d <= w["fenster"].test_bis) for w in wf]
    tage, r, handel, slip = verketten(tests, fenster_tage)
    b_r, fehlt = benchmark_renditen(tage, serie, _vorher(serie, tage[0]) if tage else None)
    gesamt = kennzahlen(tage, r, handel, b_r)
    st_tage, st_r, st_handel, _ = verketten([w["stress"] for w in wf], fenster_tage)
    sb_r, _ = benchmark_renditen(st_tage, serie, _vorher(serie, st_tage[0]) if st_tage else None)
    stress = kennzahlen(st_tage, st_r, st_handel, sb_r)
    je_fenster = []
    for w in wf:
        e = w["test"]
        meta = w.get("einstell_meta") or {}
        if e is None:
            ft = fenster_tage[len(je_fenster)]
            bx, _ = benchmark_renditen(ft, serie, _vorher(serie, ft[0]) if ft else None)
            bg = wachstum(bx) - 1
            je_fenster.append({"nr": w["fenster"].nr, "einstellung": None, "trades": 0, "gesamt": 0.0,
                               "benchmark_gesamt": bg, "vorsprung_gesamt_pp": (0.0 - bg) * 100, "bargeld": True,
                               "tage": len(ft), "einstell": meta, "bargeld_grund": w.get("fenster_grund"),
                               "rasterpunkte": w.get("punkte", []), "zaehler": {}})
            continue
        t, x = renditen(e.equity, e.startkapital)
        bx, _ = benchmark_renditen(t, serie, _vorher(serie, t[0]))
        k = kennzahlen(t, x, e.handel, bx)
        je_fenster.append({"nr": w["fenster"].nr, "einstellung": w["einstellung"], "trades": len(e.handel),
                           "gesamt": k["gesamt"], "benchmark_gesamt": k["benchmark"]["gesamt"],
                           "vorsprung_gesamt_pp": (k["gesamt"] - k["benchmark"]["gesamt"]) * 100,
                           "notstopp": str(e.notstopp_tag) if e.notstopp_tag else None, "einstell": meta,
                           "rasterpunkte": w.get("punkte", []), "zaehler": dict(e.zaehler or {})})
    diff = [a - b for a, b in zip(r, b_r)]
    dsr = abgezinste_sharpe(diff, n_versuche, trial_sharpes)
    mc = monte_carlo(r, b_r, slip, mc_laeufe) if len(r) >= 40 else None
    zaehler: dict[str, int] = {}
    for e in tests:
        for k_, v_ in (e.zaehler if e else {}).items():
            zaehler[k_] = zaehler.get(k_, 0) + v_
    return {"gesamt": gesamt, "stress": stress, "fenster": je_fenster, "dsr": dsr,
            "monte_carlo": (mc.__dict__ | {"schwellen": mc.schwellen()}) if mc else None,
            "benchmark_tage_ohne_kurs": fehlt, "zaehler": zaehler, "n_versuche": n_versuche,
            "rohreihen": rohreihen(wf, fenster_tage, tage, r, b_r, slip, st_tage, st_r, sb_r)}


def rohreihen(wf, fenster_tage, tage, r, b_r, slip, st_tage, st_r, sb_r) -> dict:
    """Z5: Tagesrenditen (Bot normal, Bot mit doppelter Slippage, SPUS, Slippage-Anteil je Tag, Fenster-Nr.) und die
    Trade-Liste, damit DSR mit endgueltigem N, Survivorship-Rechnung und die Halal-Stichprobe ohne Neulauf moeglich sind."""
    nr = []
    for w, ft in zip(wf, fenster_tage):
        nr += [w["fenster"].nr] * len(ft)
    trades = []
    for w in wf:
        for h in (w["test"].handel if w["test"] else []):
            trades.append({"fenster": w["fenster"].nr, "symbol": h.symbol, "setup": h.setup, "phase": h.phase,
                           "einstieg_zeit": h.einstieg_zeit.isoformat(), "ausstieg_zeit": h.ausstieg_zeit.isoformat(),
                           "menge": h.menge, "einstieg_preis": h.einstieg_preis, "ausstieg_preis": h.ausstieg_preis,
                           "ergebnis_usd": h.ergebnis, "risiko_usd": h.risiko_usd, "grund": h.grund,
                           "signal_tag": h.signal_tag})
    return {"tage": [str(t) for t in tage], "fenster_nr": nr, "bot": r, "spus": b_r, "slippage_anteil": slip,
            "stress_tage": [str(t) for t in st_tage], "stress_bot": st_r, "stress_spus": sb_r, "trades": trades}


def kriterien(a: dict, haltedauer: str) -> dict[str, dict]:
    """Rechnerische Kriterien-Tabelle nach KRITERIEN Abschnitt 4 (Zahlen gegen Schwellen). Kein Urteil, keine Freigabe.
    Nicht berechnet hier: 1.2/1.5 (Tresor), Pflicht-Pruefungen. 1.11 und 1.14 nur, wenn `parameter_stabilitaet` / `kapital_staffel` in `a` stehen."""
    g, s = a["gesamt"], a["stress"]
    b = g.get("benchmark") or {}
    mind = (500, 40) if haltedauer == "daytrading" else (200, 15)
    je = a["fenster"]
    def z(wert, schwelle, ok):
        return {"wert": wert, "schwelle": schwelle, "ok": bool(ok) if wert is not None else False}
    vor = g.get("vorsprung_pp")
    out = {
        "1.1 Vorsprung vor SPUS (Pp/Jahr)": z(vor, ">= 2", vor is not None and vor >= 2),
        "1.3 Sharpe >= SPUS": z(g.get("sharpe"), f">= {b.get('sharpe')}", g.get("sharpe") is not None and b.get("sharpe") is not None and g["sharpe"] >= b["sharpe"]),
        "1.3 Drawdown <= SPUS": z(g.get("max_drawdown"), f"<= {b.get('max_drawdown')}", b.get("max_drawdown") is not None and g["max_drawdown"] <= b["max_drawdown"]),
        f"1.4 Trades gesamt >= {mind[0]}": z(g.get("trades"), mind[0], g.get("trades", 0) >= mind[0]),
        f"1.4 Trades je Fenster >= {mind[1]}": z(min((f["trades"] for f in je), default=0), mind[1], min((f["trades"] for f in je), default=0) >= mind[1]),
        "1.6 Drawdown <= 15 %": z(g.get("max_drawdown"), 0.15, g["max_drawdown"] <= 0.15),
        "1.7 Profit-Faktor >= 1,25": z(g.get("profit_faktor"), 1.25, (g.get("profit_faktor") or 0) >= 1.25),
        "1.8 Stress (2x Slippage) ueber SPUS": z(s.get("vorsprung_pp"), "> 0", (s.get("vorsprung_pp") or -1) > 0),
        "1.9 Fenster vor SPUS >= 5": z(sum(1 for f in je if (f["vorsprung_gesamt_pp"] or -1) > 0), 5, sum(1 for f in je if (f["vorsprung_gesamt_pp"] or -1) > 0) >= 5),
        "1.9 kein Fenster > 10 Pp hinter SPUS": z(min((f["vorsprung_gesamt_pp"] for f in je if f["vorsprung_gesamt_pp"] is not None), default=None), -10, all((f["vorsprung_gesamt_pp"] or 0) >= -10 for f in je)),
        "1.10 ohne beste 1 % Gewinn > 0": z(g.get("ohne_beste_1_prozent_gewinn"), "> 0", (g.get("ohne_beste_1_prozent_gewinn") or 0) > 0),
        "1.10 keine Aktie > 20 % des Gewinns": z(g.get("groesster_aktienanteil_am_gewinn"), 0.20, g.get("groesster_aktienanteil_am_gewinn") is not None and g["groesster_aktienanteil_am_gewinn"] <= 0.20),
        "1.12 abgezinste Sharpe >= 90 %": z((a["dsr"] or {}).get("dsr"), 0.90, ((a["dsr"] or {}).get("dsr") or 0) >= 0.90),
    }
    ps = a.get("parameter_stabilitaet")
    if ps:
        out["1.11 Parameter-Stabilitaet (Naeherung: naechster Rasterpunkt)"] = {
            "wert": f"{ps['ueber_spus']} von {ps['anzahl']} Nachbarn ueber SPUS", "schwelle": "Mehrheit ueber SPUS",
            "ok": bool(ps["mehrheit_ueber_spus"]), "naeherung": True, "bildet_20_prozent_ab": ps["bildet_20_prozent_ab"]}
    ks = a.get("kapital_staffel")
    if ks:
        out["1.14 Mindestkapital ausgewiesen"] = {
            "wert": {k: v.get("vorsprung_pp") for k, v in ks.items()}, "schwelle": "bei 2.000/5.000/10.000/25.000 $ gerechnet",
            "ok": {int(float(k)) for k in ks} == {int(k) for k in KAPITAL_STAFFEL}}
    mc = a.get("monte_carlo")
    if mc:
        for name, ok in mc["schwellen"].items():
            out[f"1.13 Monte-Carlo {name}"] = {"wert": None, "schwelle": name, "ok": ok}
    return out


def tresor_lauf(variante, einstellung: dict, kapital: float, freigabe: Freigabe, chancen_trades=None) -> LaufErgebnis:
    """EIN Lauf auf dem Tresor (2025-01 bis 2026-11) mit eingefrorener Einstellung. Der Versuch muss vorher ueber
    `Register.freigabe_tresor` verbraucht worden sein (ohne Freigabe verweigert `Lauf` den Zugriff)."""
    from .zm_register import C_ENDE, C_VON
    if freigabe.abschnitt != "C":
        raise ValueError("Tresor-Freigabe noetig")
    return _job(dict(variante_id=variante.id, einstellung=einstellung, von=C_VON, bis=C_ENDE, kapital=kapital,
                     chancen_trades=chancen_trades, freigabe=freigabe))


KAPITAL_STAFFEL = (2000.0, 5000.0, 10000.0, 25000.0)          # KRITERIEN 1.14


def _fenster_tage(wf_ergebnis: list[dict], daten) -> list[list[date]]:
    """SPUS-Handelstage je Testfenster (wie in `auswerten`): so bekommen Fenster ohne Lauf (Bargeld) dieselben Tage."""
    serie = daten.benchmark_serie(date(2019, 1, 1), date(2026, 12, 31))
    return [sorted(d for d in serie if w["fenster"].test_von <= d <= w["fenster"].test_bis) for w in wf_ergebnis]


def _kennzahl_laeufe(laeufe, daten, fenster_tage: list[list[date]] | None = None) -> dict:
    """Kennzahlen gegen SPUS aus Testlaeufen je Fenster. Mit `fenster_tage` zaehlt ein Fenster ohne Lauf (None) als
    Bargeld an denselben Tagen wie im Hauptlauf (vergleichbar mit B gesamt); ohne die Angabe wird es ausgelassen."""
    tage, r, handel, _ = verketten(laeufe, fenster_tage)
    if not tage:
        return {"tage": 0}
    serie = daten.benchmark_serie(date(2019, 1, 1), date(2026, 12, 31))
    b_r, _ = benchmark_renditen(tage, serie, _vorher(serie, tage[0]))
    return kennzahlen(tage, r, handel, b_r)


def kapital_staffel(variante, wf_ergebnis: list[dict], kapitale, freigabe, daten, executor=None) -> dict:
    """Kriterium 1.14: dieselben (eingefrorenen) Einstellungen der Testfenster mit anderem Startkapital rechnen
    (`KAPITAL_STAFFEL` = 2.000 / 5.000 / 10.000 / 25.000 $). Die Einstellung wird NICHT je Kapital neu gesucht (bewusst:
    gleiche Regel, anderes Kapital). Fenster ohne Einstellung sind Bargeld wie im Hauptlauf. Gibt je Kapital Kennzahlen
    gegen SPUS zurueck, dazu die Zahl der Trades und der Fenster mit Not-Stopp."""
    aus = {}
    ft = _fenster_tage(wf_ergebnis, daten)
    for k in kapitale:
        specs, idx = [], []
        for i, w in enumerate(wf_ergebnis):
            if w["einstellung"] is None:
                continue
            fw = w["fenster"]
            specs.append(dict(variante_id=variante.id, einstellung=w["einstellung"], von=fw.test_von, bis=fw.test_bis,
                              kapital=k, chancen_trades=w.get("chancen_trades"), freigabe=freigabe))
            idx.append(i)
        ergs = _alle(specs, executor)
        je = [None] * len(wf_ergebnis)
        for i, e in zip(idx, ergs):
            je[i] = e
        kz = _kennzahl_laeufe(je, daten, ft)
        kz["fenster_mit_notstopp"] = sum(1 for e in ergs if e.notstopp_tag is not None)
        kz["fenster_bargeld"] = sum(1 for w in wf_ergebnis if w["einstellung"] is None)
        aus[k] = kz
    return aus


def _schritt_prozent(alt, neu) -> float:
    return (neu - alt) / alt * 100.0


def nachbar_stabilitaet(variante, wf_ergebnis: list[dict], kapital: float, freigabe, daten, executor=None) -> dict:
    """Kriterium 1.11 (Naeherung, KEINE exakte 20-%-Pruefung): Fuer jeden Rasterparameter und jede Richtung (+/- ein
    Rasterschritt) werden die Testfenster mit dem verschobenen Wert gerechnet (andere Parameter wie gewaehlt) und der
    Vorsprung vor SPUS fuer B gesamt bestimmt. Fenster ohne Einstellung sind Bargeld (wie im Hauptlauf); Fenster, in denen es in
    dieser Richtung keinen Nachbarn gibt (gewaehlter Wert am Rand des Rasters), behalten ihr Hauptergebnis (gezaehlt in
    `fenster_ohne_nachbar`). So ist die Zahl mit dem Hauptlauf vergleichbar.

    ABWEICHUNG vom Wortlaut ('jeder Hauptparameter +-20 %'): Der Nachbar ist der naechste Rasterpunkt, die Schrittweite steht
    je Nachbar in `schritt_prozent` (RSI 5/10/15: +-50 bis +100 %, Stop-ATR 2,5/3,0/3,5: 14 bis 20 %, Ausbruchstage
    20/50/100: bis +100 %, Eroeffnungsspanne 5/15/30: bis +200 %). `bildet_20_prozent_ab` ist nur wahr, wenn ALLE
    getesteten Nachbarn innerhalb von 20 % liegen. Die Funktion deutet das Kriterium nicht um; sie zeigt, was sie misst."""
    ergebnisse, schritte, ohne_nachbar = {}, {}, {}
    namen = list(variante.raster)
    ft = _fenster_tage(wf_ergebnis, daten)
    referenz = _kennzahl_laeufe([w["test"] for w in wf_ergebnis], daten, ft)
    for n in namen:
        for schritt in (-1, 1):
            specs, idx, st = [], [], []
            for j, w in enumerate(wf_ergebnis):
                if w["einstellung"] is None:
                    continue
                werte = list(variante.raster[n])
                i = werte.index(w["einstellung"][n]) + schritt
                if not 0 <= i < len(werte):
                    continue
                fw = w["fenster"]
                specs.append(dict(variante_id=variante.id, einstellung={**w["einstellung"], n: werte[i]},
                                  von=fw.test_von, bis=fw.test_bis, kapital=kapital,
                                  chancen_trades=w.get("chancen_trades"), freigabe=freigabe))
                idx.append(j)
                st.append(_schritt_prozent(w["einstellung"][n], werte[i]))
            if not specs:
                continue
            ergs = _alle(specs, executor)
            je = [w["test"] if w["einstellung"] is not None else None for w in wf_ergebnis]   # Rand: Hauptergebnis
            for j, e in zip(idx, ergs):
                je[j] = e
            name = f"{n}{schritt:+d}"
            ergebnisse[name] = _kennzahl_laeufe(je, daten, ft)
            schritte[name] = {"min": min(st), "max": max(st), "innerhalb_20_prozent": all(abs(x) <= 20.0 + 1e-9 for x in st)}
            ohne_nachbar[name] = sum(1 for w in wf_ergebnis if w["einstellung"] is not None) - len(specs)
    ok = [k for k, v in ergebnisse.items() if (v.get("vorsprung_pp") if v.get("vorsprung_pp") is not None else -1) > 0]
    return {"nachbarn": {k: v.get("vorsprung_pp") for k, v in ergebnisse.items()}, "ueber_spus": len(ok),
            "anzahl": len(ergebnisse), "mehrheit_ueber_spus": len(ok) * 2 > len(ergebnisse) if ergebnisse else False,
            "referenz_vorsprung_pp": referenz.get("vorsprung_pp"), "schritt_prozent": schritte,
            "fenster_ohne_nachbar": ohne_nachbar,
            "bildet_20_prozent_ab": bool(schritte) and all(v["innerhalb_20_prozent"] for v in schritte.values()),
            "hinweis": "naechster Rasterpunkt, nicht +-20 %; siehe Docstring"}
