"""Stufe 0 des Ranglisten-Konzepts (KONZEPT-RANGLISTE-2026-12-17.md): NUR ZAEHLEN, keine Rendite.

Dieses Modul enthaelt Terminlogik, Q-Extraktion (Bruttogewinn / Bilanzsumme ohne Blick in die Zukunft), Auswahlmenge,
Bezahlbarkeit und eine Zaehl-Mechanik fuer Variante A auf Tagesbasis. Es berechnet, gibt aus und speichert KEINE Rendite,
keinen Gewinn/Verlust, keine Sharpe, keinen Rueckgang. Die Mechanik fuehrt nur Stueckzahlen und Einstandskosten (fester
Kapitalansatz, kein Mitwachsen des Kontos), damit Positionen, Platzzahl und Barbestand stimmen.

Naeherung (nur fuer die Zaehlung, KEIN neues Fuellmodell): Kauf zur Eroeffnung des Tages, Verkauf zur Eroeffnung, Stop
ausgeloest, wenn das Tagestief <= Stop. Gebuehren und Slippage fliessen nicht ein (Zaehlung, kein Ergebnis).
"""
from __future__ import annotations

import bisect
import gzip
import json
import math
import sqlite3
from array import array
from dataclasses import dataclass, field
from datetime import date, time, timedelta
from pathlib import Path

from .halal import ERLAUBT, NICHT_ERLAUBT, UNBEKANNT
from .strategie_indikatoren import Tag, atr as _atr
from .zeit import ist_handelstag, naechster_handelstag, vorheriger_handelstag

# ---------------------------------------------------------------- feste Werte aus dem Konzept (nichts nachjustiert)
MIN_KURS = 5.0
MIN_UMSATZ_20T = 10_000_000.0
MIN_SCHLUESSE = 253
MAX_POSITIONEN = 5                  # KRITERIEN Abschnitt 3
MAX_ANTEIL_POSITION = 0.20
RISIKO_PRO_TRADE = 0.01
HALTE_RANG = 10                     # Verkauf erst bei Rang > 10
KAUF_RANG = 5
Q_MAX_ALTER_TAGE = 460
Q_SCHWELLE = 0.70
TERMIN_BASIS = (6, 16)              # 6. und 16. Handelstag des Monats
TERMIN_MAX_VERSCHIEBUNG = 4         # K = Basistag oder einer der 4 folgenden Handelstage (5 Kandidaten)
KAPITALE = (2000.0, 5000.0, 10000.0, 25000.0)
POSITION_ANTEIL_PLAN = 0.13         # Konzept Abschnitt 4: 65 % / 5 Plaetze
POSITION_ABZUG = 0.98               # reproduziert die Tabelle (255 / 637 / 1274 / 3185 $)
K_RASTER = (2.5, 3.0, 3.5)
ABSCHNITT_A = (date(2018, 7, 19), date(2019, 12, 31))
DATEN_BIS = date(2024, 12, 31)      # nichts spaeter wird geladen (Tresor 2025-2026 bleibt unberuehrt)
KEIN_KURS_TAGE = 5                  # Regel der Zeitmaschine: 5 Handelstage ohne Kurs = Ausstieg

EINSTIEGSGRUENDE = ("Stop", "Rang", "Halal nicht erlaubt", "Halal unbekannt", "Ende", "Kein Kurs")


def _o(d: date) -> int:
    return d.toordinal()


# ---------------------------------------------------------------- Kurse
class Kurse:
    """Tagesbalken roh (unbereinigt) je Symbol, kompakt in Arrays. Bereinigung nur zum Stichtag (nur Splits bis dahin)."""

    def __init__(self):
        self.tag: dict[str, array] = {}
        self.o: dict[str, array] = {}
        self.h: dict[str, array] = {}
        self.l: dict[str, array] = {}
        self.c: dict[str, array] = {}
        self.v: dict[str, array] = {}
        self.splits: dict[str, list[tuple[int, float]]] = {}

    def add(self, s: str, d: date, o: float, h: float, l: float, c: float, v: float) -> None:
        if s not in self.tag:
            for a in (self.tag, ):
                a[s] = array("i")
            for a in (self.o, self.h, self.l, self.c, self.v):
                a[s] = array("d")
        self.tag[s].append(_o(d))
        self.o[s].append(o)
        self.h[s].append(h)
        self.l[s].append(l)
        self.c[s].append(c)
        self.v[s].append(v)

    def add_split(self, s: str, ex: date, f: float) -> None:
        self.splits.setdefault(s, []).append((_o(ex), f))

    def anzahl_bis(self, s: str, d: date) -> int:
        t = self.tag.get(s)
        return bisect.bisect_right(t, _o(d)) if t is not None else 0

    def index_am(self, s: str, d: date) -> int | None:
        t = self.tag.get(s)
        if t is None:
            return None
        i = bisect.bisect_left(t, _o(d))
        return i if i < len(t) and t[i] == _o(d) else None

    def split_faktor(self, s: str, ab_exkl: int, bis_inkl: int) -> float:
        """Produkt der Split-Faktoren mit ab_exkl < Ex-Datum <= bis_inkl (Ordinalzahlen)."""
        f = 1.0
        for ex, fak in self.splits.get(s, ()):
            if ab_exkl < ex <= bis_inkl:
                f *= fak
        return f


def lade_kurse(db: Path, bis: date = DATEN_BIS) -> Kurse:
    """Liest die Tagesbalken NUR bis `bis` (nie spaeter) und die Splits mit Ex-Datum bis `bis`. Nur lesend."""
    if bis > DATEN_BIS:
        raise ValueError("Daten nach 2024-12-31 werden nie geladen (Tresor)")
    k = Kurse()
    con = sqlite3.connect(f"file:{Path(db).as_posix()}?mode=ro", uri=True, timeout=120)
    try:
        for s, t, o, h, l, c, v in con.execute(
                "SELECT symbol,tag,o,h,l,c,v FROM tag WHERE tag<=? ORDER BY symbol,tag", (bis.isoformat(),)):
            k.add(s, date.fromisoformat(t), o, h, l, c, v)
        for s, ex, f in con.execute("SELECT symbol,ex_datum,faktor FROM splits WHERE ex_datum<=? ORDER BY symbol,ex_datum",
                                    (bis.isoformat(),)):
            k.add_split(s, date.fromisoformat(ex), f)
    finally:
        con.close()
    return k


# ---------------------------------------------------------------- Mitgliedschaft
class Mitgliedschaft:
    def __init__(self, intervalle: dict[str, list[tuple[date, date | None]]]):
        self.iv = {s: [(_o(v), _o(b) if b else 10 ** 9) for v, b in lst] for s, lst in intervalle.items()}

    @classmethod
    def aus_datei(cls, pfad: Path) -> "Mitgliedschaft":
        m = json.loads(Path(pfad).read_text(encoding="utf-8"))
        return cls({s: [(date.fromisoformat(v), date.fromisoformat(b) if b else None) for v, b in iv]
                    for s, iv in m["intervalle"].items()})

    def mitglieder(self, d: date) -> list[str]:
        x = _o(d)
        return sorted(s for s, iv in self.iv.items() if any(v <= x < b for v, b in iv))


# ---------------------------------------------------------------- Termine
def bekannte_termine(kalender, tag: date, stichtag: date) -> set[str]:
    """Wirtschaftstermine am `tag`, die am Ende von `stichtag` schon bekannt waren (nur vorab Bekanntes)."""
    arten = kalender.termine.get(tag, set())
    return {a for a in arten if kalender._bekannt(tag, a, stichtag, time(23, 59))}


def termin_tage(handelstage: list[date], kalender, von: date, bis: date) -> tuple[list[date], list[dict]]:
    """Kauftage K (2 je Monat): erster Handelstag ab dem 6. bzw. 16. Handelstag des Monats, an dem weder K noch der
    Handelstag nach K ein FOMC-, CPI- oder Arbeitsmarkttermin ist, soweit am Ende von K-1 bekannt. Kandidaten: Basistag und
    die 4 folgenden Handelstage. Sonst entfaellt der Termin. Rueckgabe: (Kauftage in [von, bis], entfallene Termine)."""
    ordinal = {t: i for i, t in enumerate(handelstage)}
    monate = sorted({(t.year, t.month) for t in handelstage})
    termine, entfallen = [], []
    for (j, m) in monate:
        erste = next(i for i, t in enumerate(handelstage) if (t.year, t.month) == (j, m))
        for n in TERMIN_BASIS:
            basis = erste + n - 1
            if basis >= len(handelstage):
                continue
            gefunden = None
            for off in range(TERMIN_MAX_VERSCHIEBUNG + 1):
                i = basis + off
                if i >= len(handelstage) or i < 2:
                    break
                k, vor = handelstage[i], handelstage[i - 1]
                folge = naechster_handelstag(k)
                if bekannte_termine(kalender, k, vor) or bekannte_termine(kalender, folge, vor):
                    continue
                gefunden = k
                break
            if gefunden is None:
                if von <= handelstage[basis] <= bis:
                    entfallen.append({"basistag": handelstage[basis].isoformat(), "n": n})
            elif von <= gefunden <= bis:
                termine.append(gefunden)
    return sorted(termine), entfallen


# ---------------------------------------------------------------- Q (Bruttogewinn / Bilanzsumme)
Q_GROSS = ("GrossProfit",)
Q_UMSATZ = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
            "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet", "SalesRevenueGoodsNet")
Q_KOSTEN = ("CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold")
JAHR_TAGE = (350, 380)


def _usd(gaap: dict, tag: str) -> list[dict]:
    return gaap.get(tag, {}).get("units", {}).get("USD", [])


def _jahreswert(gaap: dict, tags, accn: str, ende: str):
    """Jahreswert (Dauer 350 bis 380 Tage) der Einreichung `accn` mit Periodenende `ende`: der ERSTE Tag der Liste, der einen
    Wert hat. Nur Fakten genau dieser Einreichung (also nie spaetere Korrekturen oder Folgejahre)."""
    for tag in tags:
        for p in _usd(gaap, tag):
            if p.get("accn") != accn or p.get("form") != "10-K" or p.get("end") != ende or "start" not in p:
                continue
            tage = (date.fromisoformat(p["end"]) - date.fromisoformat(p["start"])).days
            if JAHR_TAGE[0] <= tage <= JAHR_TAGE[1]:
                return p["val"], tag
    return None, None


def extrahiere_q(j: dict) -> list[dict]:
    """Eine Zeile je 10-K (Formular genau '10-K', keine 10-K/A, die waeren spaetere Korrekturen):
    {accn, filed, ende, q, quelle}. q = GrossProfit / Assets desselben Jahresberichts, sonst (Umsatz - Umsatzkosten) / Assets,
    sonst None. Periodenende = spaetestes Stichtagsdatum von Assets in dieser Einreichung."""
    gaap = j.get("facts", {}).get("us-gaap", {})
    jahre: dict[str, dict] = {}
    for p in _usd(gaap, "Assets"):
        if p.get("form") != "10-K" or "start" in p or "accn" not in p or "filed" not in p or "end" not in p:
            continue
        cur = jahre.get(p["accn"])
        if cur is None or p["end"] > cur["ende"]:
            jahre[p["accn"]] = {"accn": p["accn"], "filed": p["filed"], "ende": p["end"], "assets": p["val"]}
    aus = []
    for a, z in sorted(jahre.items(), key=lambda kv: (kv[1]["filed"], kv[0])):
        q, quelle = None, "fehlt"
        if z["assets"] is not None and z["assets"] > 0:
            gp, _ = _jahreswert(gaap, Q_GROSS, a, z["ende"])
            if gp is not None:
                q, quelle = gp / z["assets"], "GrossProfit"
            else:
                umsatz, _ = _jahreswert(gaap, Q_UMSATZ, a, z["ende"])
                kosten, _ = _jahreswert(gaap, Q_KOSTEN, a, z["ende"])
                if umsatz is not None and kosten is not None:
                    q, quelle = (umsatz - kosten) / z["assets"], "Umsatz-Umsatzkosten"
        aus.append({"accn": a, "filed": z["filed"], "ende": z["ende"], "q": q, "quelle": quelle})
    return aus


def q_am(zeilen: list[dict], d: date, max_alter: int = Q_MAX_ALTER_TAGE, ab_periodenende: bool = False):
    """Q an Tag d aus dem LETZTEN 10-K, der an d schon gilt (ab dem Handelstag nach der Einreichung). Hoechstens
    `max_alter` Tage alt (ab Einreichungsdatum, oder mit `ab_periodenende` ab Periodenende). Rueckgabe (q oder None, Grund).
    Faellt der letzte 10-K aus (Q nicht berechenbar), wird NICHT auf einen aelteren zurueckgegriffen."""
    gueltig = [z for z in zeilen if naechster_handelstag(date.fromisoformat(z["filed"])) <= d]
    if not gueltig:
        return None, "kein 10-K"
    z = max(gueltig, key=lambda x: (x["filed"], x["accn"]))
    bezug = date.fromisoformat(z["ende"] if ab_periodenende else z["filed"])
    if (d - bezug).days > max_alter:
        return None, "10-K zu alt"
    if z["q"] is None:
        return None, "Q nicht berechenbar"
    return z["q"], "ok"


def lade_q(roh_dir: Path, cik: int) -> list[dict] | None:
    p = Path(roh_dir) / f"CIK{int(cik):010d}-companyfacts.json.gz"
    if not p.exists():
        return None
    with gzip.open(p, "rt", encoding="utf-8") as f:
        return extrahiere_q(json.load(f))


# ---------------------------------------------------------------- Auswahlmenge und Merkmale
@dataclass
class Kandidat:
    symbol: str
    schluss: float                 # unbereinigt
    umsatz20: float


def umsatz_20(kurse: Kurse, s: str, i: int) -> float | None:
    if i < 19:
        return None
    c, v = kurse.c[s], kurse.v[s]
    return sum(c[j] * v[j] for j in range(i - 19, i + 1)) / 20.0


def auswahlmenge(kurse: Kurse, mitgl: Mitgliedschaft, halal, d: date, zaehler: dict | None = None) -> list[Kandidat]:
    """Konzept Abschnitt 2: Halal erlaubt, damaliges Mitglied, frischer Schlusskurs von d, Kurs >= 5 $ (unbereinigt),
    20-Tage-Umsatz >= 10 Mio. $, >= 253 Tagesschluesse bis d."""
    z = zaehler if zaehler is not None else {}
    aus = []
    for s in mitgl.mitglieder(d):
        z["mitglieder"] = z.get("mitglieder", 0) + 1
        i = kurse.index_am(s, d)
        if i is None:
            z["kein_kurs_am_tag"] = z.get("kein_kurs_am_tag", 0) + 1
            continue
        if halal.pruefe(s, d).status != ERLAUBT:
            z["halal_nicht_erlaubt"] = z.get("halal_nicht_erlaubt", 0) + 1
            continue
        c = kurse.c[s][i]
        if not c >= MIN_KURS:
            z["kurs_unter_5"] = z.get("kurs_unter_5", 0) + 1
            continue
        u = umsatz_20(kurse, s, i)
        if u is None or u < MIN_UMSATZ_20T:
            z["umsatz_unter_10mio"] = z.get("umsatz_unter_10mio", 0) + 1
            continue
        if i + 1 < MIN_SCHLUESSE:
            z["unter_253_schluesse"] = z.get("unter_253_schluesse", 0) + 1
            continue
        aus.append(Kandidat(s, c, u))
    return aus


def bezahlbar_grenzen(kapital: float) -> dict:
    """Hoechster Kurs, bei dem mindestens eine ganze Aktie in die Position passt (Konzept Abschnitt 4: 13 % x 0,98, auch
    bei halbiertem Risiko, und zusaetzlich bei der Hoechstposition von 20 %)."""
    voll = POSITION_ANTEIL_PLAN * kapital * POSITION_ABZUG
    return {"voll": voll, "halb": voll / 2.0, "hoechstposition": MAX_ANTEIL_POSITION * kapital,
            "hoechstposition_halb": MAX_ANTEIL_POSITION * kapital / 2.0}


def anteil_bezahlbar(kandidaten: list[Kandidat], kapital: float) -> dict:
    g = bezahlbar_grenzen(kapital)
    n = len(kandidaten)
    if n == 0:
        return {k: None for k in g}
    return {k: sum(1 for c in kandidaten if c.schluss <= g[k]) / n for k in g}


def bereinigte_reihen(kurse: Kurse, s: str, d: date, n_bars: int):
    """Letzte `n_bars` Balken bis d (d muss ein Balken sein), bereinigt mit Splits, deren Ex-Datum <= d (nichts Spaeteres)."""
    i = kurse.index_am(s, d)
    if i is None or i + 1 < n_bars:
        return None
    ab = i + 1 - n_bars
    tage = kurse.tag[s]
    aus = []
    for j in range(ab, i + 1):
        f = kurse.split_faktor(s, tage[j], _o(d))
        aus.append((tage[j], kurse.o[s][j] / f, kurse.h[s][j] / f, kurse.l[s][j] / f, kurse.c[s][j] / f,
                    kurse.v[s][j] * f))
    return aus


def momentum_12_1(schluesse: list[float]) -> float | None:
    """C[D-21] / C[D-252] - 1; `schluesse` endet mit C[D] und hat mindestens 253 Werte."""
    if len(schluesse) < 253:
        return None
    a, b = schluesse[-1 - 252], schluesse[-1 - 21]
    return b / a - 1.0 if a > 0 and b > 0 else None


def schwankung_126(schluesse: list[float]) -> float | None:
    """Standardabweichung der taeglichen log-Renditen ueber 126 Tage (127 Schluesse)."""
    if len(schluesse) < 127 or any(x <= 0 for x in schluesse[-127:]):
        return None
    w = schluesse[-127:]
    r = [math.log(b / a) for a, b in zip(w[:-1], w[1:])]
    m = sum(r) / len(r)
    return math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1))


def prozentrang(werte: dict[str, float]) -> dict[str, float]:
    """Prozentrang 0 bis 1 (hoeher = besser), Gleichstand = mittlerer Rang. Ein Wert allein: 0,5."""
    n = len(werte)
    if n == 0:
        return {}
    if n == 1:
        return {s: 0.5 for s in werte}
    sortiert = sorted(werte.items(), key=lambda kv: kv[1])
    aus, i = {}, 0
    while i < n:
        j = i
        while j + 1 < n and sortiert[j + 1][1] == sortiert[i][1]:
            j += 1
        mittel = (i + j) / 2.0
        for x in range(i, j + 1):
            aus[sortiert[x][0]] = mittel / (n - 1)
        i = j + 1
    return aus


@dataclass
class Eintrag:
    symbol: str
    punkte: float
    umsatz20: float
    schluss: float
    atr: float | None
    q_fehlt: bool
    rang: int = 0


def rangliste(kurse: Kurse, kandidaten: list[Kandidat], q_je_symbol: dict[str, float | None], d: date,
              mit_q: bool = True) -> list[Eintrag]:
    """Punktzahl A = (Rang M + Rang Q + Rang -V) / 3 (ohne Q: (Rang M + Rang -V) / 2). Fehlt Q: 0,5 (gezaehlt, nur mit Q).
    Fehlt M oder V: nicht waehlbar. Gleichstand: hoeherer Umsatz. Prozentraenge nur innerhalb der Auswahlmenge von d."""
    m, vol, atrs = {}, {}, {}
    for c in kandidaten:
        reihe = bereinigte_reihen(kurse, c.symbol, d, MIN_SCHLUESSE)
        if reihe is None:
            continue
        schl = [x[4] for x in reihe]
        mm, vv = momentum_12_1(schl), schwankung_126(schl)
        if mm is None or vv is None:
            continue
        m[c.symbol], vol[c.symbol] = mm, vv
        tage = [Tag(date.fromordinal(x[0]), x[1], x[2], x[3], x[4], x[5], x[5] * x[4]) for x in reihe[-15:]]
        atrs[c.symbol] = _atr(tage, 14)
    rm = prozentrang(m)
    rv = prozentrang({s: -v for s, v in vol.items()})
    qs = {s: q for s, q in q_je_symbol.items() if s in m and q is not None}
    rq = prozentrang(qs)
    eintraege = []
    for c in kandidaten:
        if c.symbol not in m:
            continue
        s = c.symbol
        if mit_q:
            punkte = (rm[s] + rq.get(s, 0.5) + rv[s]) / 3.0
        else:
            punkte = (rm[s] + rv[s]) / 2.0
        eintraege.append(Eintrag(s, punkte, c.umsatz20, c.schluss, atrs[s], s not in rq))
    eintraege.sort(key=lambda e: (-e.punkte, -e.umsatz20, e.symbol))
    for r, e in enumerate(eintraege, 1):
        e.rang = r
    return eintraege


# ---------------------------------------------------------------- Zaehl-Mechanik (Variante A, Tagesbasis)
def verkaufsgrund(status: str, rang: int | None, regel: str) -> str | None:
    """Verkaufsgrund fuer eine gehaltene Aktie am Termin-Verkaufstag (Stand Schluss K-2). Haltepuffer: Rang 1 bis 10 bleibt.
    Halal: nicht erlaubt = Verkauf (am naechsten Handelstag, siehe Simulation); unbekannt = Verkauf am Termin (Regel
    'termin', Vorschlag des Konzepts) bzw. schon am naechsten Handelstag (Regel 'sofort', nicht hier). None = halten."""
    if status == NICHT_ERLAUBT:
        return "Halal nicht erlaubt"
    if status == UNBEKANNT and regel == "termin":
        return "Halal unbekannt"
    if rang is None or rang > HALTE_RANG:
        return "Rang"
    return None


def kaufkandidaten(rl: list[Eintrag], gehalten: set[str], gesperrt: set[str]) -> list[Eintrag]:
    """Reihenfolge der Kaufversuche: Rang 1 bis 5, bei Nichtbezahlbarkeit weiter bis Rang 10 (der Aufrufer bricht ab, wenn
    alle Plaetze voll sind). Gehaltene Werte entfallen. Nach einem Stop seit dem letzten Termin: nur mit Rang 1 bis 5."""
    aus = []
    for e in rl[:HALTE_RANG]:
        if e.symbol in gehalten:
            continue
        if e.rang > KAUF_RANG and e.symbol in gesperrt:
            continue
        aus.append(e)
    return aus


@dataclass
class Position:
    symbol: str
    stueck: float
    kosten: float                  # Einstandswert (nur fuer Barbestand und Quote, nie fuer Ergebnisse)
    stop: float
    tag_ein: date
    ohne_kurs: int = 0


def _naechster(handelstage: list[date], t: date) -> date | None:
    i = bisect.bisect_right(handelstage, t)
    return handelstage[i] if i < len(handelstage) else None


def zaehle_variante_a(kurse: Kurse, mitgl: Mitgliedschaft, halal, q_tabelle: dict[str, list[dict]], kalender,
                      handelstage: list[date], k: float, risiko: float = RISIKO_PRO_TRADE, kapital: float = 5000.0,
                      mit_q: bool = True, unbekannt_regel: str = "termin",
                      fenster: tuple[date, date] = ABSCHNITT_A) -> dict:
    """Zaehlt Trades und Ausstiege von Variante A im Fenster (NUR Abschnitt A erlaubt). Keine Rendite, kein Kontostand:
    Das Kapital ist ein fester Ansatz (`kapital`), der Barbestand ist `kapital - Summe Einstandskosten`. Rueckgabe: nur Zaehler."""
    if fenster[0] < ABSCHNITT_A[0] or fenster[1] > ABSCHNITT_A[1]:
        raise ValueError("Mechanik-Zaehlung nur auf Abschnitt A (2018-07-19 bis 2019-12-31)")
    if unbekannt_regel not in ("termin", "sofort"):
        raise ValueError("unbekannt_regel")
    tage = [t for t in handelstage if fenster[0] <= t <= fenster[1]]
    termine, entfallen = termin_tage(handelstage, kalender, fenster[0], fenster[1])
    pos: dict[str, Position] = {}
    pending: dict[date, dict[str, str]] = {}
    plan: dict[date, dict] = {}
    gestoppt: set[str] = set()
    ausstiege = {g: 0 for g in EINSTIEGSGRUENDE}
    einstiege: list[tuple[date, str, int]] = []
    unb_start: dict[str, date] = {}
    z = {"nicht_bezahlbar": 0, "kauf_aus_rang_6_10": 0, "kauf_gesperrt_nach_stop": 0, "q_fehlt_in_rangliste": 0,
         "rangliste_eintraege": 0, "freie_plaetze_nach_kauf": 0, "termine_mit_kauf_versuch": 0,
         "termine_ohne_kandidat": 0, "kein_kurs_am_kauftag": 0, "ohne_atr": 0, "halal_unbekannt_episoden": 0,
         "halal_unbekannt_vor_termin_erledigt": 0, "halal_unbekannt_beim_termin_verkauft": 0}
    quote_summe, quote_tage, quote_ab_kauf_summe, quote_ab_kauf_tage, erster_kauf = 0.0, 0, 0.0, 0, False
    q_cache: dict[tuple[str, date], float | None] = {}

    def q_von(s: str, dd: date):
        key = (s, dd)
        if key not in q_cache:
            zl = q_tabelle.get(s)
            q_cache[key] = q_am(zl, dd)[0] if zl else None
        return q_cache[key]

    def schliessen(s: str, grund: str, wann: date) -> None:
        pos.pop(s, None)
        ausstiege[grund] += 1
        if grund == "Stop":
            gestoppt.add(s)
        if s in unb_start:
            del unb_start[s]

    def termin_zustand(dd: date):
        kand = auswahlmenge(kurse, mitgl, halal, dd)
        qs = {c.symbol: q_von(c.symbol, dd) for c in kand} if mit_q else {}
        return rangliste(kurse, kand, qs, dd, mit_q)

    d2_von: dict[date, date] = {}
    d1_von: dict[date, date] = {}
    for kt in termine:
        d1 = vorheriger_handelstag(kt)
        d2 = vorheriger_handelstag(d1)
        d2_von[d2] = kt
        d1_von[d1] = kt
    erster_termin = termine[0] if termine else None
    for t in tage:
        # 0. Splits an diesem Tag auf gehaltene Positionen anwenden (Stueck x Faktor, Stop / Faktor)
        for s, p in pos.items():
            f = kurse.split_faktor(s, _o(t) - 1, _o(t))
            if f != 1.0:
                p.stueck *= f
                p.stop /= f
        # 1. Eroeffnung: geplante Verkaeufe
        for s, grund in sorted(pending.pop(t, {}).items()):
            if s in pos:
                schliessen(s, grund, t)
        # 2. Eroeffnung: Kauftag
        if t in plan:
            pl = plan.pop(t)
            z["termine_mit_kauf_versuch"] += 1
            bar = 0
            z["kauf_gesperrt_nach_stop"] += sum(1 for e in pl["rangliste"][:HALTE_RANG]
                                                if e.rang > KAUF_RANG and e.symbol in pl["gesperrt"] and e.symbol not in pos)
            for e in kaufkandidaten(pl["rangliste"], set(pos), pl["gesperrt"]):
                if len(pos) >= MAX_POSITIONEN:
                    break
                i = kurse.index_am(e.symbol, t)
                if i is None:
                    z["kein_kurs_am_kauftag"] += 1
                    continue
                if e.atr is None or e.atr <= 0:
                    z["ohne_atr"] += 1
                    continue
                preis = kurse.o[e.symbol][i]
                atr_roh = e.atr / kurse.split_faktor(e.symbol, _o(t) - 1, _o(t))
                abstand = k * atr_roh
                bargeld = kapital - sum(p.kosten for p in pos.values())
                n = min(math.floor(risiko * kapital / abstand), math.floor(MAX_ANTEIL_POSITION * kapital / preis),
                        math.floor(bargeld / preis)) if preis > 0 and abstand > 0 else 0
                if n < 1:
                    z["nicht_bezahlbar"] += 1
                    continue
                pos[e.symbol] = Position(e.symbol, float(n), n * preis, preis - abstand, t)
                einstiege.append((t, e.symbol, e.rang))
                bar += 1
                if e.rang > KAUF_RANG:
                    z["kauf_aus_rang_6_10"] += 1
            if bar == 0 and not pl["rangliste"]:
                z["termine_ohne_kandidat"] += 1
            z["freie_plaetze_nach_kauf"] += MAX_POSITIONEN - len(pos)
            gestoppt.clear()
        # 3. Tagesverlauf: Stop, wenn Tagestief <= Stop; fehlende Kurse zaehlen
        for s in sorted(pos):
            p = pos[s]
            i = kurse.index_am(s, t)
            if i is None:
                p.ohne_kurs += 1
                if p.ohne_kurs >= KEIN_KURS_TAGE:
                    nxt = _naechster(handelstage, t)
                    if nxt:
                        pending.setdefault(nxt, {}).setdefault(s, "Kein Kurs")
                continue
            p.ohne_kurs = 0
            if kurse.l[s][i] <= p.stop:
                schliessen(s, "Stop", t)
        # 4. Schluss: Halal-Pruefung gehaltener Werte (Abbau am naechsten Handelstag bzw. Termin)
        nxt = _naechster(handelstage, t)
        for s in sorted(pos):
            st = halal.pruefe(s, t).status
            if st == NICHT_ERLAUBT and nxt:
                pending.setdefault(nxt, {}).setdefault(s, "Halal nicht erlaubt")
                unb_start.pop(s, None)
            elif st == UNBEKANNT:
                if s not in unb_start:
                    unb_start[s] = t
                    z["halal_unbekannt_episoden"] += 1
                if unbekannt_regel == "sofort" and nxt:
                    pending.setdefault(nxt, {}).setdefault(s, "Halal unbekannt")
            elif s in unb_start:                      # wieder erlaubt
                del unb_start[s]
                z["halal_unbekannt_vor_termin_erledigt"] += 1
        # 5. Schluss: Terminvorbereitung (K-2: Verkaufsliste, K-1: Kaufliste und Stop anheben)
        if t in d2_von and nxt:
            rl = termin_zustand(t)
            rang = {e.symbol: e.rang for e in rl}
            for s in sorted(pos):
                grund = verkaufsgrund(halal.pruefe(s, t).status, rang.get(s), unbekannt_regel)
                if grund is None:
                    continue
                if grund == "Halal unbekannt":
                    z["halal_unbekannt_beim_termin_verkauft"] += 1
                pending.setdefault(nxt, {}).setdefault(s, grund)
        if t in d1_von:
            rl = termin_zustand(t)
            z["rangliste_eintraege"] += len(rl)
            z["q_fehlt_in_rangliste"] += sum(1 for e in rl if e.q_fehlt)
            kt = d1_von[t]
            plan[kt] = {"rangliste": rl, "gesperrt": set(gestoppt)}
            geplant_verkauf = pending.get(kt, {})
            for s, p in pos.items():                  # Stop anheben (nie senken), nur Positionen, die nicht verkauft werden
                if s in geplant_verkauf:
                    continue
                e = next((x for x in rl if x.symbol == s), None)
                i = kurse.index_am(s, t)
                if i is None:
                    continue
                atr_s = e.atr if e else _atr_von(kurse, s, t)
                if atr_s:
                    p.stop = max(p.stop, kurse.c[s][i] - k * atr_s)
        # 6. Quote (Einstandswerte / festes Kapital)
        q_tag = sum(p.kosten for p in pos.values()) / kapital
        quote_summe += q_tag
        quote_tage += 1
        if einstiege:
            erster_kauf = True
        if erster_kauf:
            quote_ab_kauf_summe += q_tag
            quote_ab_kauf_tage += 1
    for s in sorted(pos):                              # Ende des Fensters
        schliessen(s, "Ende", tage[-1])
    # Auswertung der Zaehler
    kauf_termine = sorted({t for t, _, _ in einstiege})
    erster = kauf_termine[0] if kauf_termine else None
    spaeter = [t for t in termine if erster and t > erster]
    spaetere_einstiege = sum(1 for t, _, _ in einstiege if erster and t > erster)
    return {
        "k": k, "risiko": risiko, "kapital_ansatz": kapital, "mit_q": mit_q, "unbekannt_regel": unbekannt_regel,
        "termine": len(termine), "termine_entfallen": len(entfallen), "erster_kauftermin": erster.isoformat() if erster else None,
        "weitere_termine": len(spaeter), "trades": len(einstiege), "einstiege_erster_termin": len(einstiege) - spaetere_einstiege,
        "einstiege_weitere_termine": spaetere_einstiege,
        "wechsel_je_termin": (spaetere_einstiege / len(spaeter)) if spaeter else None,
        "ausstiege": ausstiege, "quote_mittel_alle_tage": quote_summe / quote_tage if quote_tage else None,
        "quote_mittel_ab_erstem_kauf": quote_ab_kauf_summe / quote_ab_kauf_tage if quote_ab_kauf_tage else None,
        "zaehler": z,
    }


def _atr_von(kurse: Kurse, s: str, d: date) -> float | None:
    reihe = bereinigte_reihen(kurse, s, d, 15)
    if reihe is None:
        return None
    return _atr([Tag(date.fromordinal(x[0]), x[1], x[2], x[3], x[4], x[5], x[5] * x[4]) for x in reihe], 14)
