"""Zeitmaschine: Bau der echten Halal-Historie aus SEC EDGAR (Einreichungsdatum, kein Look-Ahead).

Ablauf je Symbol: Kuerzel -> CIK (SEC-Liste `company_tickers.json`; fuer Firmen, die es nicht mehr gibt, eine feste
Tabelle `MANUELLE_CIK`, deren Namen beim Abruf gegen `NAMEN_HINWEIS` geprueft werden) -> `submissions` und `companyfacts`
(Abruf ueber `edgar.EdgarQuelle`, 5 Anfragen/s, User-Agent nur aus `.env`, nie ausgegeben oder gespeichert) -> Zwischenspeicher
`D:\\Firma\\trading-daten\\edgar\\` (gz, nicht im Repo) -> eine Zeile je 10-K/10-Q mit Marktkapitalisierung aus den ROH-Kursen
der Zeitmaschine (`marktkap.py`, mit Split-Anpassung) -> JSON im Format von `zm_halal.laden`.

Zeitpunktgerecht: `veroeffentlicht` ist das Einreichungsdatum (`filed`), nicht das Periodenende. Die Marktkapitalisierung
einer Einreichung nutzt nur Kurse STRENG VOR dem Einreichungsdatum (der Schlusskurs des Tages selbst gaebe es erst nach
der Veroeffentlichung). Je Tag D gilt (HalalHistorie) die juengste Einreichung mit Einreichungsdatum <= D, hoechstens 120 Tage alt.

Bekannte Grenzen (im Bericht aufgefuehrt): SIC-Code ist der HEUTIGE (submissions kennt keinen historischen); Auslandsfirmen mit
20-F/40-F haben keine us-gaap-10-K/10-Q-Daten; die 36-Monats-Mittel-Marktkap braucht Kurse ab 36 Monate vor der Einreichung
(Kurse der Zeitmaschine beginnen 2016-01, also Marktkap frueheestens ab Mitte 2018); fehlende Kennzahl = unbekannt = gesperrt.
"""
from __future__ import annotations

import gzip
import json
import sqlite3
import time
from dataclasses import asdict, replace
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

from .edgar import EdgarFehler, EdgarQuelle, parse_companyfacts, parse_submissions
from .halal import ERLAUBT, NICHT_ERLAUBT, UNBEKANNT, Fundamentaldaten, HalalHistorie, bewerte
from .marktkap import mit_marktkap_aus_kursen, parse_aktienzahlen_voll

BASIS = Path(r"D:\Firma\trading-daten\edgar")
KURSE_DB = Path(r"D:\Firma\trading-daten\kurse\kurse.sqlite")

# Firmen, die nicht (mehr) in der aktuellen SEC-Kuerzelliste stehen (ausgeschieden/uebernommen). CIK aus dem
# Gedaechtnis des Entwicklers, JEDE wird beim Abruf gegen den Firmennamen aus `submissions` geprueft (`NAMEN_HINWEIS`);
# passt der Name nicht, wird das Symbol NICHT verwendet (Status: keine EDGAR-Daten).
MANUELLE_CIK: dict[str, int] = {
    "ROKU": 1428439, "TWTR": 1418091, "XLNX": 743988, "ATVI": 718877, "CERN": 804753, "ALXN": 899866,
    "CELG": 816284, "AGN": 1578845, "ESRX": 1532063, "CA": 356028, "RTN": 1047122, "LLTC": 791907,
    "MYL": 1623613, "WYN": 1361658, "DISCA": 1437107,
}
NAMEN_HINWEIS: dict[str, str] = {
    "ROKU": "roku", "TWTR": "twitter", "XLNX": "xilinx", "ATVI": "activision", "CERN": "cerner", "ALXN": "alexion",
    "CELG": "celgene", "AGN": "allergan", "ESRX": "express scripts", "CA": "ca, inc", "RTN": "raytheon",
    "LLTC": "linear tech", "MYL": "mylan", "WYN": "wyndham", "DISCA": "discovery",
}
# Firmen, deren Einreichungen unter MEHREREN CIK liegen (Holding-Umbau): das Symbol zeigt heute auf die neue CIK, die alte
# Historie steht unter der alten. Beide werden gelesen (Namenspruefung mit Hinweis wie oben).
ZUSATZ_CIK: dict[str, tuple[int, ...]] = {"XOM": (34088,)}
ZUSATZ_NAMEN: dict[str, str] = {"XOM": "exxon"}
AUSGENOMMEN = ("SPY", "SPUS")                 # Referenz und Benchmark (ETFs): kein Halal-Screening, nie kaufbar
RETRY_WARTE = (5, 30, 120)                    # Sekunden vor Wiederholung bei 429/5xx/Netzfehler


# ---------------------------------------------------------------- CIK
def cik_tabelle(ticker_json: dict, symbole: list[str]) -> dict[str, tuple[int, str]]:
    """Symbol -> (CIK, Quelle 'sec-liste' | 'manuell'). Nicht aufloesbare Symbole fehlen im Ergebnis."""
    aktuell: dict[str, int] = {}
    for v in ticker_json.values():
        aktuell.setdefault(str(v["ticker"]).upper(), int(v["cik_str"]))
    aus: dict[str, tuple[int, str]] = {}
    for s in symbole:
        if s in MANUELLE_CIK and s not in aktuell:
            aus[s] = (MANUELLE_CIK[s], "manuell")
        elif s in aktuell:
            aus[s] = (aktuell[s], "sec-liste")
    return aus


def name_passt(symbol: str, name: str, quelle: str, frueher=()) -> bool:
    """Manuelle CIK: der Firmenname (heute oder einer der frueheren Namen aus `formerNames`) muss den Hinweis enthalten."""
    if quelle != "manuell":
        return True
    hinweis = NAMEN_HINWEIS.get(symbol, "\0")
    return any(hinweis in (n or "").lower() for n in (name, *frueher))


def fruehere_namen(sub: dict | None) -> list[str]:
    return [x.get("name", "") for x in (sub or {}).get("formerNames", []) if isinstance(x, dict)]


# ---------------------------------------------------------------- Zwischenspeicher
def _gz_schreiben(pfad: Path, j: dict) -> None:
    pfad.parent.mkdir(parents=True, exist_ok=True)
    tmp = pfad.with_suffix(".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        json.dump(j, f, separators=(",", ":"))
    tmp.replace(pfad)


def _gz_lesen(pfad: Path) -> dict:
    with gzip.open(pfad, "rt", encoding="utf-8") as f:
        return json.load(f)


def pfad_roh(basis: Path, cik: int, art: str) -> Path:
    return Path(basis) / "roh" / f"CIK{int(cik):010d}-{art}.json.gz"


def hole(quelle: EdgarQuelle, basis: Path, cik: int, art: str, warte=time.sleep, melde=lambda t: None) -> dict | None:
    """Aus dem Zwischenspeicher oder von EDGAR (art = 'submissions' | 'companyfacts'). None = EDGAR kennt nichts (404).
    Wiederholt 429/5xx/Netzfehler mit steigender Wartezeit, danach wirft sie EdgarFehler."""
    p = pfad_roh(basis, cik, art)
    if p.exists():
        j = _gz_lesen(p)
        return None if j.get("_keine_daten") else j
    abruf = quelle.submissions if art == "submissions" else quelle.companyfacts
    letzter: EdgarFehler | None = None
    for versuch in range(len(RETRY_WARTE) + 1):
        try:
            j = abruf(cik)
            _gz_schreiben(p, j)
            return j
        except EdgarFehler as e:
            letzter = e
            if e.code == 404:
                _gz_schreiben(p, {"_keine_daten": True})
                return None
            if e.code in (400, 401, 403) or versuch >= len(RETRY_WARTE):
                break
            melde(f"CIK{int(cik):010d} {art}: {e} -> Wiederholung in {RETRY_WARTE[versuch]} s")
            warte(RETRY_WARTE[versuch])
    raise letzter or EdgarFehler("unbekannter Fehler")


def lies_roh(basis: Path, cik: int, art: str) -> dict | None:
    p = pfad_roh(basis, cik, art)
    if not p.exists():
        return None
    j = _gz_lesen(p)
    return None if j.get("_keine_daten") else j


# ---------------------------------------------------------------- Kurse und Splits (nur lesend)
def echte_splits(zeilen: list[tuple[date, float]]) -> list[tuple[date, float]]:
    """Nur saubere Aktiensplits (Verhaeltnis kleiner ganzer Zahlen, z. B. 4:1, 3:2, 1:8). Die Alpaca-Liste enthaelt
    auch Abspaltungen/Sonderausschuettungen mit krummen Faktoren (HON 1,0053, DHR 1,319, HLT 0,487 ...): dort aendert sich
    die Aktienzahl nicht, nur der Kurs. Faktoren, die kein Verhaeltnis mit Nenner/Zaehler <= 10 sind, bleiben unbeachtet."""
    aus = []
    for ex, f in zeilen:
        fr = Fraction(f).limit_denominator(10)
        if fr > 0 and abs(float(fr) - f) < 1e-9 and fr != 1:
            aus.append((ex, float(fr)))
    return aus


def lade_kurse(symbole: list[str], db: Path = KURSE_DB) -> tuple[dict[str, list[tuple[date, float]]],
                                                                  dict[str, list[tuple[date, float]]]]:
    """(Schlusskurse roh je Symbol, Splits je Symbol). Nur lesend (mode=ro), stoert den laufenden Download nicht."""
    c = sqlite3.connect(f"file:{Path(db).as_posix()}?mode=ro", uri=True, timeout=120)
    try:
        kurse = {s: [(date.fromisoformat(t), float(k)) for t, k in
                     c.execute("SELECT tag,c FROM tag WHERE symbol=? AND c IS NOT NULL ORDER BY tag", (s,))]
                 for s in symbole}
        splits: dict[str, list[tuple[date, float]]] = {}
        for s, d, f in c.execute("SELECT symbol,ex_datum,faktor FROM splits ORDER BY symbol,ex_datum"):
            splits.setdefault(s, []).append((date.fromisoformat(d), f))
    finally:
        c.close()
    return kurse, splits


# ---------------------------------------------------------------- Bau je Symbol
SZENARIEN = ("streng", "zins_vortragen", "obergrenze")
ZINS_VORTRAG_MAX_TAGE = 400          # so alt darf die Einreichung sein, deren Zinsertragsquote vorgetragen wird


def szenario_anwenden(daten: list[Fundamentaldaten], szenario: str) -> list[Fundamentaldaten]:
    """streng (Standard, STANDARD.md: fehlende Kennzahl = unbekannt = gesperrt): nichts aendern.
    zins_vortragen: fehlt der Zinsertrag einer Einreichung (10-Q ohne Angabe), gilt die Quote Zinsertrag/Umsatz der letzten
      frueheren Einreichung (hoechstens 400 Tage alt), mal heutiger Umsatz. Nur Daten, die vorher veroeffentlicht waren.
    obergrenze (NUR Statistik, wie viel Spielraum es gaebe): zusaetzlich fehlende Zinsschulden/-anlagen = 0.
    Beide Abweichungen sind SCHAETZUNGEN und lockerer als der Standard: nur Harun darf sie freigeben."""
    if szenario not in SZENARIEN:
        raise ValueError(szenario)
    if szenario == "streng":
        return list(daten)
    aus, quote, wann = [], None, None
    for d in sorted(daten, key=lambda x: x.veroeffentlicht):
        if d.unerlaubte_einnahmen is not None and d.umsatz:
            quote, wann = d.unerlaubte_einnahmen / d.umsatz, d.veroeffentlicht
        elif d.unerlaubte_einnahmen is None and quote is not None and d.umsatz and wann is not None \
                and (d.veroeffentlicht - wann).days <= ZINS_VORTRAG_MAX_TAGE:
            d = replace(d, unerlaubte_einnahmen=quote * d.umsatz)
        if szenario == "obergrenze":
            d = replace(d, zinsschulden=0.0 if d.zinsschulden is None else d.zinsschulden,
                        zinsanlagen=0.0 if d.zinsanlagen is None else d.zinsanlagen)
        aus.append(d)
    return aus


def baue_symbol(symbol: str, sub: dict | None, facts: dict | None, kurse: list[tuple[date, float]],
                splits: list[tuple[date, float]], ersatz_aktien: bool = True,
                zusatz: list[tuple[dict | None, dict]] | None = None) -> tuple[list[Fundamentaldaten], dict]:
    """Eine Fundamentaldaten-Zeile je 10-K/10-Q (mit Marktkap.). `info` zaehlt, was fehlt. `zusatz`: weitere
    (submissions, companyfacts) derselben Firma unter anderer CIK (Aktienzahlen und Einreichungen werden vereint)."""
    info = {"einreichungen": 0, "marktkap_leer": 0, "marktkap_nur_mit_ersatz_aktienzahl": 0, "ersatz_aktienzahl_noetig": False}
    if not facts or "facts" not in facts:
        return [], {**info, "grund": "keine companyfacts"}
    stamm = parse_submissions(sub) if sub else None
    fund = parse_companyfacts(symbol, facts, stamm)
    dei, ersatz = parse_aktienzahlen_voll(facts, fallback=True)
    for zs, zf in zusatz or ():
        fund = sorted(fund + parse_companyfacts(symbol, zf, parse_submissions(zs) if zs else None),
                      key=lambda d: d.veroeffentlicht)
        d2, e2 = parse_aktienzahlen_voll(zf, fallback=True)
        dei, ersatz = sorted(dei + d2, key=lambda x: x[0]), sorted(ersatz + e2, key=lambda x: x[0])
    mit = sorted(dei + ersatz, key=lambda x: x[0])
    nur_dei = list(dei)
    sp = echte_splits(splits)
    aus = []
    for d in fund:
        vor = [k for k in kurse if k[0] < d.veroeffentlicht]          # Kurs des Einreichungstages selbst NICHT
        voll = mit_marktkap_aus_kursen(d, mit if ersatz_aktien else nur_dei, vor, sp)
        if ersatz_aktien and ersatz:
            ohne = mit_marktkap_aus_kursen(d, nur_dei, vor, sp)
            if voll.marktkap and not ohne.marktkap:
                info["marktkap_nur_mit_ersatz_aktienzahl"] += 1
        info["einreichungen"] += 1
        if not voll.marktkap:
            info["marktkap_leer"] += 1
        aus.append(voll)
    info["ersatz_aktienzahl_noetig"] = bool(ersatz) and not dei
    return aus, info


def zeile(d: Fundamentaldaten) -> dict:
    z = asdict(d)
    z["veroeffentlicht"] = d.veroeffentlicht.isoformat() if d.veroeffentlicht else None
    return z


def schreibe_historie(pfad: Path, daten: list[Fundamentaldaten]) -> None:
    Path(pfad).parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(str(pfad) + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump([zeile(d) for d in daten], f, ensure_ascii=False, separators=(",", ":"))
    tmp.replace(pfad)


# ---------------------------------------------------------------- Statistik
def tageweise_statistik(daten: list[Fundamentaldaten], symbole: list[str], tage: list[date],
                        stichtage: list[date]) -> dict:
    """Je Symbol und Tag der Status laut HalalHistorie (Wertpapier-Tage), Summen und Momentaufnahmen."""
    h = HalalHistorie(daten)
    ges = {ERLAUBT: 0, NICHT_ERLAUBT: 0, UNBEKANNT: 0}
    gruende: dict[str, int] = {}
    je_symbol: dict[str, dict] = {}
    for s in symbole:
        z = {ERLAUBT: 0, NICHT_ERLAUBT: 0, UNBEKANNT: 0}
        for t in tage:
            p = h.pruefe(s, t)
            z[p.status] += 1
            if p.status == UNBEKANNT:
                gruende[p.grund] = gruende.get(p.grund, 0) + 1
        for k in z:
            ges[k] += z[k]
        je_symbol[s] = z
    momente = {}
    for st in stichtage:
        m = {ERLAUBT: 0, NICHT_ERLAUBT: 0, UNBEKANNT: 0}
        for s in symbole:
            m[h.pruefe(s, st).status] += 1
        momente[st.isoformat()] = m
    return {"wertpapier_tage": ges, "unbekannt_gruende": dict(sorted(gruende.items(), key=lambda x: -x[1])),
            "momentaufnahmen": momente, "je_symbol": je_symbol}


def symbol_klassen(je_symbol: dict[str, dict]) -> dict[str, list[str]]:
    """Symbole nach Anteil: nie erlaubt, immer/meist erlaubt (>= 50 % der Tage), sonst teils."""
    aus: dict[str, list[str]] = {"nie_erlaubt": [], "teils_erlaubt": [], "mehr_als_haelfte_erlaubt": []}
    for s, z in je_symbol.items():
        n = sum(z.values()) or 1
        if z[ERLAUBT] == 0:
            aus["nie_erlaubt"].append(s)
        elif z[ERLAUBT] / n >= 0.5:
            aus["mehr_als_haelfte_erlaubt"].append(s)
        else:
            aus["teils_erlaubt"].append(s)
    return aus
