"""Zeitmaschine: Kennzahlen, Vergleich mit SPUS, Monte-Carlo (10.000 Laeufe, fester Seed), abgezinste Sharpe-Quote.

Alles reine Rechnung (nur Standardbibliothek), keine Strategie. Formeln stehen in den Docstrings, damit der
risiko-manager sie nachrechnen kann. Annualisierung: 252 Handelstage. Sharpe ohne Zins (Zinsen sind ausgeschlossen).
"""
from __future__ import annotations

import math
import random
import statistics
from dataclasses import dataclass
from datetime import date
from statistics import NormalDist

TAGE_JAHR = 252
MC_SEED = 20261215            # fester Startwert: gleiche Eingaben -> gleiche Ergebnisse (KRITERIEN: Nachweis)
MC_LAEUFE = 10_000
MC_BLOCK = 20
MC_HORIZONT = 252
EULER = 0.5772156649015329


def renditen(equity: dict[date, float], start: float) -> tuple[list[date], list[float]]:
    """Tagesrenditen aus Tages-Eigenkapital. Die erste Rendite misst gegen das Startkapital."""
    tage = sorted(equity)
    r, vor = [], start
    for t in tage:
        r.append(equity[t] / vor - 1 if vor > 0 else 0.0)
        vor = equity[t]
    return tage, r


def benchmark_renditen(tage: list[date], serie: dict[date, float], vorher: float | None = None) -> tuple[list[float], int]:
    """Renditen der Benchmark (Schlusskurse mit Dividenden) auf denselben Tagen. Fehlt ein Kurs, gilt 0 % fuer den
    Tag (Anzahl wird zurueckgegeben). `vorher` = Schluss vor dem ersten Tag."""
    r, vor, fehlt = [], vorher, 0
    for t in tage:
        c = serie.get(t)
        if c is None or vor is None:
            if c is not None:
                vor = c
            r.append(0.0)
            fehlt += 1
            continue
        r.append(c / vor - 1)
        vor = c
    return r, fehlt


def wachstum(r: list[float]) -> float:
    g = 1.0
    for x in r:
        g *= 1 + x
    return g


def max_drawdown(r: list[float]) -> float:
    """Groesster Rueckgang vom bisherigen Hoechststand (Start = 1,0) in Anteilen."""
    wert, hoch, dd = 1.0, 1.0, 0.0
    for x in r:
        wert *= 1 + x
        hoch = max(hoch, wert)
        dd = max(dd, 1 - wert / hoch)
    return dd


def sharpe(r: list[float]) -> float | None:
    """Mittel / Standardabweichung der Tagesrenditen x Wurzel(252). None bei weniger als 20 Tagen oder Streuung 0."""
    if len(r) < 20:
        return None
    s = statistics.stdev(r)
    return None if s == 0 else statistics.fmean(r) / s * math.sqrt(TAGE_JAHR)


def pro_jahr(r: list[float]) -> float | None:
    """Annualisierte Rendite (geometrisch) aus n Tagesrenditen: Wachstum^(252/n) - 1."""
    if not r:
        return None
    g = wachstum(r)
    return g ** (TAGE_JAHR / len(r)) - 1 if g > 0 else -1.0


def handel_kennzahlen(handel) -> dict:
    """Trade-Kennzahlen aus `Handel`-Objekten (Ergebnis nach Kosten)."""
    n = len(handel)
    if n == 0:
        return {"trades": 0, "profit_faktor": None, "trefferquote": None, "mittel_r": None,
                "ohne_beste_1_prozent_gewinn": None, "groesster_aktienanteil_am_gewinn": None}
    gew = sum(h.ergebnis for h in handel if h.ergebnis > 0)
    verl = -sum(h.ergebnis for h in handel if h.ergebnis < 0)
    netto = sum(h.ergebnis for h in handel)
    sortiert = sorted((h.ergebnis for h in handel), reverse=True)
    ohne_top = sum(sortiert[max(1, math.ceil(0.01 * n)):])
    je_symbol: dict[str, float] = {}
    for h in handel:
        je_symbol[h.symbol] = je_symbol.get(h.symbol, 0.0) + h.ergebnis
    anteil = max(je_symbol.values()) / netto if netto > 0 else None
    return {"trades": n, "profit_faktor": (gew / verl if verl > 0 else None),
            "trefferquote": sum(1 for h in handel if h.ergebnis > 0) / n,
            "mittel_r": statistics.fmean(h.r for h in handel), "netto_usd": netto,
            "ohne_beste_1_prozent_gewinn": ohne_top, "groesster_aktienanteil_am_gewinn": anteil}


def kennzahlen(tage: list[date], r: list[float], handel=None, bench_r: list[float] | None = None) -> dict:
    """Bot (und, falls gegeben, SPUS) auf denselben Tagen. `vorsprung_pp` = Bot - SPUS in Prozentpunkten pro Jahr."""
    k = {"tage": len(r), "von": str(tage[0]) if tage else None, "bis": str(tage[-1]) if tage else None,
         "gesamt": wachstum(r) - 1, "pro_jahr": pro_jahr(r), "sharpe": sharpe(r), "max_drawdown": max_drawdown(r)}
    if handel is not None:
        k.update(handel_kennzahlen(handel))
    if bench_r is not None:
        b = {"gesamt": wachstum(bench_r) - 1, "pro_jahr": pro_jahr(bench_r), "sharpe": sharpe(bench_r),
             "max_drawdown": max_drawdown(bench_r)}
        k["benchmark"] = b
        if k["pro_jahr"] is not None and b["pro_jahr"] is not None:
            k["vorsprung_pp"] = (k["pro_jahr"] - b["pro_jahr"]) * 100
    return k


# ------------------------------------------------------------------ abgezinste Sharpe-Quote (Kriterium 1.12)
def _momente(x: list[float]) -> tuple[float, float, float, float]:
    n = len(x)
    m = statistics.fmean(x)
    s = statistics.pstdev(x)
    if s == 0:
        return m, 0.0, 0.0, 3.0
    schiefe = sum(((v - m) / s) ** 3 for v in x) / n
    kurt = sum(((v - m) / s) ** 4 for v in x) / n
    return m, s, schiefe, kurt


def abgezinste_sharpe(diff_r: list[float], n_versuche: int, trial_sharpes: list[float] | None = None) -> dict:
    """Wahrscheinlichkeit, dass der Vorsprung des Bots gegenueber SPUS echt ist, nach Abzug des Glueckes durch
    `n_versuche` getestete Varianten (Bailey und Lopez de Prado 2014, Deflated Sharpe Ratio). Eingabe: taegliche
    Differenzrenditen (Bot minus SPUS). Alle Sharpe-Werte hier TAEGLICH (nicht annualisiert).

    SR0 = Wurzel(Var_SR) * ((1 - g) * Phi^-1(1 - 1/N) + g * Phi^-1(1 - 1/(N e))), g = Euler-Konstante.
    DSR = Phi( (SR - SR0) * Wurzel(T - 1) / Wurzel(1 - Schiefe * SR + (Kurtosis - 1)/4 * SR^2) ).
    Var_SR: Varianz der taeglichen Sharpe-Werte aller Versuche, falls mindestens 2 vorliegen, sonst die asymptotische
    Varianz des Schaetzers. Bei N = 1 gilt SR0 = 0 (einfache Wahrscheinlichkeit, dass SR > 0)."""
    t = len(diff_r)
    if t < 30:
        return {"dsr": None, "grund": "zu wenige Tage"}
    m, s, g3, g4 = _momente(diff_r)
    if s == 0:
        return {"dsr": None, "grund": "keine Streuung"}
    sr = m / s
    nenner = 1 - g3 * sr + (g4 - 1) / 4 * sr * sr
    if nenner <= 0:
        return {"dsr": None, "grund": "Nenner <= 0"}
    var_sr = (nenner / (t - 1))
    if trial_sharpes and len(trial_sharpes) >= 2:
        var_sr = statistics.pvariance(trial_sharpes)
    n = max(1, int(n_versuche))
    nd = NormalDist()
    sr0 = 0.0 if n == 1 else math.sqrt(var_sr) * ((1 - EULER) * nd.inv_cdf(1 - 1 / n) + EULER * nd.inv_cdf(1 - 1 / (n * math.e)))
    dsr = nd.cdf((sr - sr0) * math.sqrt(t - 1) / math.sqrt(nenner))
    return {"dsr": dsr, "sr_taeglich": sr, "sr0": sr0, "n_versuche": n, "tage": t, "schiefe": g3, "kurtosis": g4}


# ------------------------------------------------------------------ Monte-Carlo
@dataclass(frozen=True)
class MCErgebnis:
    laeufe: int
    seed: int
    horizont: int
    block: int
    p_schlaegt_spus: float
    median_vorsprung_pp: float
    p_verlust: float
    drawdown_95: float
    p_notstopp: float
    median_bot: float
    median_spus: float

    def schwellen(self) -> dict[str, bool]:
        """KRITERIEN Abschnitt 4: >= 65 %, >= 2 Pp, <= 20 %, <= 20 %, <= 10 %."""
        return {"p_schlaegt_spus>=0.65": self.p_schlaegt_spus >= 0.65,
                "median_vorsprung>=2pp": self.median_vorsprung_pp >= 2.0,
                "p_verlust<=0.20": self.p_verlust <= 0.20,
                "drawdown_95<=0.20": self.drawdown_95 <= 0.20,
                "p_notstopp<=0.10": self.p_notstopp <= 0.10}


def monte_carlo(bot_r: list[float], bench_r: list[float], slip_anteil: list[float] | None = None,
                laeufe: int = MC_LAEUFE, seed: int = MC_SEED, horizont: int = MC_HORIZONT, block: int = MC_BLOCK,
                notstopp: float = 0.15) -> MCErgebnis:
    """Block-Bootstrap der TAEGLICHEN Renditen von Bot und SPUS GEMEINSAM (gleiche Tage), Bloecke von 20 Handelstagen,
    mit Zuruecklegen, zufaelliger Startpunkt je Block, Horizont 252 Tage. Je Lauf wird die Slippage zufaellig auf das
    1- bis 2-fache der Basis gesetzt: vom Tages-Ertrag werden (f - 1) x Slippage-Kosten des Tages (Anteil am
    Eigenkapital, aus dem Basislauf) abgezogen. Nur Out-of-Sample-Renditen uebergeben (Abschnitt B, spaeter + Tresor)."""
    n = len(bot_r)
    if n != len(bench_r) or n < block * 2:
        raise ValueError("Bot- und SPUS-Renditen muessen gleich lang sein und mindestens 2 Bloecke ergeben")
    slip = slip_anteil or [0.0] * n
    rng = random.Random(seed)
    bloecke = math.ceil(horizont / block)
    schlaegt = verlust = notst = 0
    vorspruenge, dds, bots, spuss = [], [], [], []
    for _ in range(laeufe):
        f = rng.uniform(1.0, 2.0)
        wb = ws = 1.0
        hoch = 1.0
        dd = 0.0
        tage = 0
        for _b in range(bloecke):
            s = rng.randrange(0, n - block + 1)
            for j in range(s, s + block):
                if tage >= horizont:
                    break
                wb *= 1 + bot_r[j] - (f - 1) * slip[j]
                ws *= 1 + bench_r[j]
                hoch = max(hoch, wb)
                dd = max(dd, 1 - wb / hoch)
                tage += 1
        bots.append(wb - 1)
        spuss.append(ws - 1)
        dds.append(dd)
        schlaegt += wb > ws
        verlust += wb < 1
        notst += dd >= notstopp
        vorspruenge.append((wb - ws) * 100)
    dds.sort()
    return MCErgebnis(laeufe, seed, horizont, block, schlaegt / laeufe, statistics.median(vorspruenge),
                      verlust / laeufe, dds[min(laeufe - 1, int(0.95 * laeufe))], notst / laeufe,
                      statistics.median(bots), statistics.median(spuss))
