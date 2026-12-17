"""Zeitmaschine: S&P-500-Universum mit Mitgliedschafts-Historie (Paket 1 vom 2026-12-17). Reine Rechenlogik, kein Netz.

Quelle (kostenlos, ohne Konto, oeffentlich lesbar): Wikipedia, Seiten `List_of_S&P_500_companies` (heutige Mitglieder mit
Beitrittsdatum) und `Historical_components_of_the_S&P_500` (Tabelle `changes`: Wirksamkeitsdatum, aufgenommenes und
entferntes Kuerzel mit Firmenname). Lizenz: CC BY-SA 4.0 (Namensnennung, Weitergabe unter gleichen Bedingungen). Die Daten
werden nur fuer die eigene Auswertung genutzt und liegen ausserhalb des Repos.

Rekonstruktion: Ausgehend von den HEUTIGEN Mitgliedern werden die Aenderungen rueckwaerts zurueckgenommen. Jede Aenderung
wird gegen den Zustand geprueft (`aufgenommen` muss Mitglied sein, `entfernt` darf es nicht sein); Widersprueche werden
gezaehlt und im Bericht genannt, nie stillschweigend repariert. Aenderungen NACH dem Stand der Seite (zukuenftig) werden
nicht zurueckgenommen. Ein Kuerzel gilt ab dem Wirksamkeitsdatum als Mitglied, ein entferntes am Wirksamkeitsdatum schon nicht
mehr (Unsicherheit +-1 Handelstag, wird im Bericht genannt).

Grenzen (siehe Bericht): Die Tabelle enthaelt nur, was Wikipedia-Autoren eingetragen haben; nicht eingetragene Aenderungen
fallen ueber Widerspruchszaehler und die Groessenkurve (Soll rund 500 bis 505) auf. Kuerzel sind die zum Zeitpunkt der
Aenderung genannten; spaetere Umbenennungen (FB -> META) sind darin nicht verfolgt.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from html import unescape
from html.parser import HTMLParser

MONATE = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"], 1)}


# ------------------------------------------------------------------ HTML-Tabellen
class _Tabellen(HTMLParser):
    """Liest <table id=...> in Listen von Zeilen aus Zelltexten (colspan/rowspan werden aufgeloest)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tabellen: dict[str, list[list[str]]] = {}
        self._id = None
        self._tiefe = 0
        self._zeilen: list[list[str]] = []
        self._zeile: list[tuple[str, int, int]] | None = None
        self._zelle: list[str] | None = None
        self._span = (1, 1)
        self._offen: dict[int, tuple[int, str]] = {}      # Spalte -> (verbleibende Zeilen, Text)
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "table":
            if self._id is None and a.get("id"):
                self._id, self._tiefe, self._zeilen, self._offen = a["id"], 1, [], {}
            elif self._id is not None:
                self._tiefe += 1
        elif self._id is None:
            return
        elif tag == "tr":
            self._zeile = []
        elif tag in ("td", "th") and self._zeile is not None:
            self._zelle = []
            self._span = (int(a.get("colspan", 1) or 1), int(a.get("rowspan", 1) or 1))
        elif tag in ("sup", "style", "script") and self._zelle is not None:
            self._skip += 1

    def handle_endtag(self, tag):
        if self._id is None:
            return
        if tag == "table":
            self._tiefe -= 1
            if self._tiefe == 0:
                self.tabellen[self._id] = self._zeilen
                self._id = None
        elif tag in ("td", "th") and self._zelle is not None and self._zeile is not None:
            text = re.sub(r"\s+", " ", unescape("".join(self._zelle))).strip()
            self._zeile.append((text, *self._span))
            self._zelle = None
        elif tag == "tr" and self._zeile is not None:
            voll, spalte, it = [], 0, iter(self._zeile)
            rest = list(self._zeile)
            while rest or any(k >= spalte for k in self._offen):
                if spalte in self._offen:
                    n, t = self._offen[spalte]
                    voll.append(t)
                    if n > 1:
                        self._offen[spalte] = (n - 1, t)
                    else:
                        del self._offen[spalte]
                    spalte += 1
                    continue
                if not rest:
                    break
                t, cs, rs = rest.pop(0)
                for _ in range(cs):
                    voll.append(t)
                    if rs > 1:
                        self._offen[spalte] = (rs - 1, t)
                    spalte += 1
            if voll:
                self._zeilen.append(voll)
            self._zeile = None
        elif tag in ("sup", "style", "script") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if self._zelle is not None and not self._skip:
            self._zelle.append(data)


def lese_tabellen(html: str) -> dict[str, list[list[str]]]:
    p = _Tabellen()
    p.feed(html)
    return p.tabellen


def parse_datum(text: str) -> date | None:
    t = (text or "").strip()
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", t)
    if m:
        return date(int(m[1]), int(m[2]), int(m[3]))
    m = re.match(r"^([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", t)
    if m and m[1] in MONATE:
        return date(int(m[3]), MONATE[m[1]], int(m[2]))
    return None


def norm_symbol(s: str) -> str:
    return (s or "").strip().upper().replace(" ", "")


@dataclass(frozen=True)
class Mitglied:
    symbol: str
    name: str
    sektor: str
    beitritt: date | None
    cik: int | None


@dataclass(frozen=True)
class Aenderung:
    tag: date
    plus: str | None
    plus_name: str
    minus: str | None
    minus_name: str
    grund: str


def parse_heutige(html: str) -> list[Mitglied]:
    z = lese_tabellen(html).get("constituents") or []
    if not z:
        raise ValueError("Tabelle constituents fehlt")
    kopf = [c.lower() for c in z[0]]
    ix = {n: kopf.index(n) for n in ("symbol", "security", "gics sector", "date added", "cik")}
    aus = []
    for r in z[1:]:
        if len(r) < len(kopf):
            continue
        cik = re.sub(r"\D", "", r[ix["cik"]])
        aus.append(Mitglied(norm_symbol(r[ix["symbol"]]), r[ix["security"]], r[ix["gics sector"]],
                            parse_datum(r[ix["date added"]]), int(cik) if cik else None))
    return aus


def parse_aenderungen(html: str) -> list[Aenderung]:
    z = lese_tabellen(html).get("changes") or []
    if not z:
        raise ValueError("Tabelle changes fehlt")
    aus = []
    for r in z:
        if len(r) < 6:
            continue
        d = parse_datum(r[0])
        if d is None:
            continue                     # Kopfzeilen
        plus, minus = norm_symbol(r[1]), norm_symbol(r[3])
        aus.append(Aenderung(d, plus or None, r[2], minus or None, r[4], r[5]))
    return aus


# ------------------------------------------------------------------ Rekonstruktion
@dataclass
class Historie:
    """Mitgliedschaftsintervalle je Kuerzel: [von, bis) (bis None = noch Mitglied), plus Widerspruchsliste."""
    intervalle: dict[str, list[tuple[date, date | None]]] = field(default_factory=dict)
    widersprueche: list[str] = field(default_factory=list)
    zukuenftig: list[Aenderung] = field(default_factory=list)
    stand_seite: date | None = None
    start: date | None = None
    namen: dict[str, set[str]] = field(default_factory=dict)       # Kuerzel -> Firmennamen laut Tabellen
    alias: dict[str, str] = field(default_factory=dict)             # altes Kuerzel -> heutiges (Umbenennung)

    def mitglieder(self, tag: date) -> set[str]:
        return {s for s, iv in self.intervalle.items() if any(v <= tag and (b is None or tag < b) for v, b in iv)}

    def alle_symbole(self) -> set[str]:
        return set(self.intervalle)


# AUS DEM GEDAECHTNIS DES ENTWICKLERS (nicht aus den Quellen belegbar, daher gekennzeichnet): Ceridian (CDAY) hiess ab 2024
# Dayforce (DAY). Wird nur benutzt, wenn DAY spaeter in den Tabellen vorkommt (Abfrage in `finde_umbenennungen`).
MANUELLE_UMBENENNUNGEN = {"CDAY": "DAY"}


def finde_umbenennungen(heute: list[Mitglied], aenderungen: list[Aenderung], stand_seite: date, start: date) -> dict[str, str]:
    """Kuerzel-Umbenennungen (FLT -> CPAY, RE -> EG ...): Eine Aufnahme X, die rueckwaerts nicht zum Zustand passt, wird
    einem Kuerzel Y zugeordnet, das EINDEUTIG denselben Firmennamen hat (heutiges Mitglied oder spaeter entfernt unter neuem
    Kuerzel). Nur eindeutige Treffer; der Rest bleibt Widerspruch. Gibt {X: Y} zurueck."""
    h = rekonstruiere(heute, aenderungen, stand_seite, start, {})
    alias: dict[str, str] = {}
    for a in aenderungen:
        if not a.plus or a.tag > stand_seite or a.tag <= start:
            continue
        if not any(w.startswith(f"{a.tag} plus {a.plus}:") for w in h.widersprueche):
            continue
        spaeter = [b for b in aenderungen if b.minus and b.minus != a.plus and a.tag < b.tag <= stand_seite]
        kand = {m.symbol for m in heute if m.symbol != a.plus and m.name == a.plus_name}      # 1. gleicher Name
        kand |= {b.minus for b in spaeter if b.minus_name == a.plus_name}
        if len(kand) != 1:       # 2. gleicher Name nach Normierung
            kand = {m.symbol for m in heute if m.symbol != a.plus and name_passt(a.plus_name, m.name)}
            kand |= {b.minus for b in spaeter if name_passt(a.plus_name, b.minus_name)}
        if len(kand) != 1:       # 3. heutiges Mitglied mit demselben Beitrittsdatum, das selbst keine Aufnahme an dem Tag hat
            eigene = {b.plus for b in aenderungen if b.tag == a.tag}
            kand = {m.symbol for m in heute if m.beitritt == a.tag and m.symbol != a.plus and m.symbol not in eigene}
        if len(kand) != 1 and a.plus in MANUELLE_UMBENENNUNGEN:
            y = MANUELLE_UMBENENNUNGEN[a.plus]
            if any(b.minus == y and b.tag > a.tag for b in spaeter) or any(m.symbol == y for m in heute):
                kand = {y}       # nur wenn das Ziel-Kuerzel spaeter in den Daten auftaucht
        if len(kand) == 1:
            alias[a.plus] = next(iter(kand))
    return alias


def rekonstruiere(heute: list[Mitglied], aenderungen: list[Aenderung], stand_seite: date, start: date,
                  alias: dict[str, str] | None = None) -> Historie:
    """Zustand am `start` durch Zuruecknehmen aller Aenderungen mit Datum > start und <= stand_seite, dann vorwaerts
    Intervalle bauen (bis zum letzten Aenderungsdatum <= stand_seite). `alias=None`: Umbenennungen automatisch finden
    (`finde_umbenennungen`), `{}`: keine."""
    if alias is None:
        alias = finde_umbenennungen(heute, aenderungen, stand_seite, start)
    if alias:
        aenderungen = [Aenderung(a.tag, alias.get(a.plus, a.plus), a.plus_name, alias.get(a.minus, a.minus), a.minus_name,
                                 a.grund) for a in aenderungen]
    h = Historie(stand_seite=stand_seite, start=start)
    h.alias = dict(alias)
    namen: dict[str, set[str]] = {}
    for m in heute:
        namen.setdefault(m.symbol, set()).add(m.name)
    for a in aenderungen:
        if a.plus:
            namen.setdefault(a.plus, set()).add(a.plus_name)
        if a.minus:
            namen.setdefault(a.minus, set()).add(a.minus_name)
    h.namen = namen
    zustand = {m.symbol for m in heute}
    gueltig = sorted((a for a in aenderungen if a.tag <= stand_seite), key=lambda a: a.tag)
    h.zukuenftig = [a for a in aenderungen if a.tag > stand_seite]
    # rueckwaerts bis start
    for a in sorted((a for a in gueltig if a.tag > start), key=lambda a: a.tag, reverse=True):
        if a.plus:
            if a.plus in zustand:
                zustand.discard(a.plus)
            else:
                h.widersprueche.append(f"{a.tag} plus {a.plus}: war nach Rueckwaerts-Rechnung nicht Mitglied")
        if a.minus:
            if a.minus in zustand:
                h.widersprueche.append(f"{a.tag} minus {a.minus}: war schon Mitglied (Doppel/Widerspruch)")
            zustand.add(a.minus)
    offen: dict[str, date] = {s: start for s in zustand}
    iv: dict[str, list[tuple[date, date | None]]] = {}
    for a in sorted((a for a in gueltig if a.tag > start), key=lambda a: a.tag):
        # erst Entfernung, dann Aufnahme (gleiches Kuerzel am selben Tag = Austausch derselben Firma bleibt Mitglied)
        if a.minus and a.minus in offen and not (a.plus == a.minus):
            iv.setdefault(a.minus, []).append((offen.pop(a.minus), a.tag))
        if a.plus and a.plus not in offen:
            offen[a.plus] = a.tag
    for s, v in offen.items():
        iv.setdefault(s, []).append((v, None))
    for s in iv:
        iv[s].sort()
    h.intervalle = iv
    return h


def groessenkurve(h: Historie, von: date, bis: date, schritt: int = 30) -> list[tuple[date, int]]:
    aus, t = [], von
    while t <= bis:
        aus.append((t, len(h.mitglieder(t))))
        t += timedelta(days=schritt)
    return aus


# ------------------------------------------------------------------ Namensabgleich (CIK-Zuordnung)
_SUFFIX = {"inc", "incorporated", "corp", "corporation", "co", "company", "ltd", "limited", "plc", "holdings", "holding",
           "group", "the", "class", "a", "b", "c", "de", "sa", "nv", "lp", "llc", "trust", "cl", "new", "common", "stock"}


def norm_name(n: str) -> list[str]:
    t = re.sub(r"[^a-z0-9 ]", " ", (n or "").lower().replace("&", " and ").replace("'", "").replace("\u2019", ""))
    w = [x for x in t.split() if x]
    k = [x for x in w if x not in _SUFFIX]
    return k or w


def name_passt(a: str, b: str) -> bool:
    """Gleich nach Normierung, oder einer ist ein Wort-Anfang des anderen (mindestens 5 Zeichen in Summe der gemeinsamen
    Woerter, damit 'American' nicht reicht)."""
    x, y = norm_name(a), norm_name(b)
    if not x or not y:
        return False
    if x == y or "".join(x) == "".join(y):          # "V F Corp" gegen "VF Corporation"
        return True
    kurz, lang = (x, y) if len(x) <= len(y) else (y, x)
    return lang[:len(kurz)] == kurz and len("".join(kurz)) >= 5


# ------------------------------------------------------------------ CIK-Zuordnung
def lese_namensliste(text: str) -> dict[tuple, list[int]]:
    """SEC `cik-lookup-data.txt` (Zeilen `NAME:CIK:`) -> {normierter Name: [CIK, ...]} (alle Registranten, auch Fonds)."""
    aus: dict[tuple, list[int]] = {}
    for zeile in text.splitlines():
        teile = zeile.rsplit(":", 2)
        if len(teile) != 3 or not teile[1].strip().isdigit():
            continue
        k = tuple(norm_name(teile[0]))
        if k:
            lst = aus.setdefault(k, [])
            if int(teile[1]) not in lst:
                lst.append(int(teile[1]))
    return aus


def kandidaten_cik(symbol: str, namen: set[str], cik_heute: dict[str, int], sec_ticker: dict[str, tuple[int, str]],
                   namensliste: dict[tuple, list[int]], manuell: dict[str, int], grenze: int = 4) -> list[tuple[int, str]]:
    """Reihenfolge der Kandidaten: (1) CIK-Spalte der heutigen Mitgliederliste, (2) SEC-Kuerzelliste (heutige Firma mit diesem
    Kuerzel), (3) feste Tabelle aus dem Halal-Bau (gekennzeichnet), (4) SEC-Namensliste (gleicher normierter Name). Jeder
    Kandidat ausser (1) wird NACH dem Abruf von `submissions` gegen die Namen geprueft (Aufrufer)."""
    aus: list[tuple[int, str]] = []

    def add(cik, quelle):
        if cik and all(c != cik for c, _ in aus):
            aus.append((int(cik), quelle))
    if symbol in cik_heute:
        add(cik_heute[symbol], "wikipedia-liste")
    for variante in (symbol, symbol.replace(".", "-")):
        if variante in sec_ticker:
            add(sec_ticker[variante][0], "sec-kuerzelliste")
    if symbol in manuell:
        add(manuell[symbol], "manuell-gedaechtnis")
    for n in sorted(namen):
        for c in namensliste.get(tuple(norm_name(n)), []):
            add(c, "sec-namensliste")
    return aus[:grenze]


def geprueft(quelle: str, namen: set[str], sec_name: str, frueher=()) -> bool:
    """Wikipedia-CIK der heutigen Liste gilt ohne Namenspruefung, alle anderen brauchen einen passenden Namen."""
    if quelle == "wikipedia-liste":
        return True
    return any(name_passt(a, b) for a in namen for b in (sec_name, *frueher) if b)


def hat_berichte_im_zeitraum(sub: dict | None, intervalle: list[tuple[date, date | None]], puffer_tage: int = 400) -> bool:
    """Mindestens ein 10-K/10-Q wurde in (Mitgliedschaft +- Puffer) eingereicht (Schutz gegen gleichnamige Registranten)."""
    rec = ((sub or {}).get("filings") or {}).get("recent") or {}
    formen, tage = rec.get("form") or [], rec.get("filingDate") or []
    for f, t in zip(formen, tage):
        if not str(f).startswith(("10-K", "10-Q")):
            continue
        try:
            d = date.fromisoformat(t)
        except ValueError:
            continue
        for v, b in intervalle:
            if v - timedelta(days=puffer_tage) <= d <= ((b or date(2100, 1, 1)) + timedelta(days=puffer_tage)):
                return True
    return False


# ------------------------------------------------------------------ Zaehlung
def halbjahr(d: date) -> str:
    return f"{d.year}-H{1 if d.month <= 6 else 2}"


def zaehle_tage(tage: list[date], menge_am, status_von) -> list[dict]:
    """Je Tag die Symbole, die laut `menge_am(tag)` zaehlen, nach Status (`status_von(symbol, tag) -> (status, grund)`)."""
    aus = []
    for t in tage:
        e, n, u, gr = set(), set(), set(), {}
        for s in menge_am(t):
            st, g = status_von(s, t)
            (e if st == "erlaubt" else n if st == "nicht_erlaubt" else u).add(s)
            if st != "erlaubt":
                gr[(st, g)] = gr.get((st, g), 0) + 1
        aus.append({"tag": t, "erlaubt": e, "nicht_erlaubt": n, "unbekannt": u, "gruende": gr})
    return aus


def mittel_je_halbjahr(tageszahlen: list[dict]) -> dict[str, dict]:
    je: dict[str, list[dict]] = {}
    for z in tageszahlen:
        je.setdefault(halbjahr(z["tag"]), []).append(z)
    aus = {}
    for k, zs in sorted(je.items()):
        n = len(zs)
        aus[k] = {"tage": n, "erlaubt_mittel": sum(len(z["erlaubt"]) for z in zs) / n,
                  "nicht_erlaubt_mittel": sum(len(z["nicht_erlaubt"]) for z in zs) / n,
                  "unbekannt_mittel": sum(len(z["unbekannt"]) for z in zs) / n,
                  "verschiedene_erlaubt": len(set().union(*(z["erlaubt"] for z in zs)))}
    return aus


def gesamt_mittel(tageszahlen: list[dict]) -> dict:
    n = len(tageszahlen) or 1
    return {"tage": len(tageszahlen), "erlaubt_mittel": sum(len(z["erlaubt"]) for z in tageszahlen) / n,
            "nicht_erlaubt_mittel": sum(len(z["nicht_erlaubt"]) for z in tageszahlen) / n,
            "unbekannt_mittel": sum(len(z["unbekannt"]) for z in tageszahlen) / n}


def vereinigung(a: list[dict], b: list[dict]) -> list[dict]:
    """Tagesweise Vereinigung zweier Zaehlungen (gleiche Tage): erlaubt = Vereinigung der erlaubten; nicht erlaubt = Rest der
    nicht erlaubten, unbekannt = Rest der unbekannten (jedes Symbol hoechstens einmal, erlaubt vor nicht erlaubt vor unbekannt)."""
    aus = []
    for x, y in zip(a, b):
        assert x["tag"] == y["tag"]
        e = x["erlaubt"] | y["erlaubt"]
        n = (x["nicht_erlaubt"] | y["nicht_erlaubt"]) - e
        u = (x["unbekannt"] | y["unbekannt"]) - e - n
        aus.append({"tag": x["tag"], "erlaubt": e, "nicht_erlaubt": n, "unbekannt": u, "gruende": {}})
    return aus


def kurs_vorhanden(daten_je_symbol: dict[str, list[date]], symbol: str, tag: date, max_luecke_tage: int = 7) -> bool:
    """Hat das Symbol am Tag oder in den `max_luecke_tage` Kalendertagen davor einen Tagesbalken? (Handelspausen zaehlen nicht
    als fehlend, eine fehlende Historie oder ein Ende vor dem Tag schon.)"""
    import bisect
    ds = daten_je_symbol.get(symbol)
    if not ds:
        return False
    i = bisect.bisect_right(ds, tag)
    return i > 0 and (tag - ds[i - 1]).days <= max_luecke_tage
