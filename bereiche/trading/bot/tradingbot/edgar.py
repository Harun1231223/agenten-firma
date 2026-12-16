"""SEC EDGAR: Fundamentaldaten und SIC-Codes MIT Einreichungsdatum (kein Look-Ahead, KRITERIEN Abschnitt 4).

Nutzungsbedingungen der SEC (sec.gov/os/accessing-edgar-data): Pflicht-Header User-Agent mit Kontakt, hoechstens
10 Anfragen pro Sekunde (hier: 5), automatisierter Abruf nur von data.sec.gov / www.sec.gov. Der User-Agent
kommt AUSSCHLIESSLICH aus `.env` (SEC_USER_AGENT), nie aus dem Code. Fehlt er oder ist er der Platzhalter,
wirft die Quelle EdgarFehler und fragt nichts an.

Die Parser (`parse_*`) arbeiten auf JSON-Dateien im SEC-Format und laufen offline (Tests mit Fixtures).
Marktkapitalisierung steht nicht in den Geschaeftsberichten (Kurs x Aktienzahl): sie wird mit
`mit_marktkap` aus den Kursdaten ergaenzt, bis dahin ist die Kennzahl fehlend und der Wert UNBEKANNT.
"""
from __future__ import annotations

import gzip
import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, replace
from datetime import date, datetime

from .daten import lade_env
from .halal import Fundamentaldaten

SEC_DATEN_URL = "https://data.sec.gov"
PLATZHALTER_AGENT = "hier_name_und_kontakt"
MIN_ABSTAND_SEKUNDEN = 0.2          # 5 Anfragen/s, weit unter dem SEC-Limit von 10/s
FORMULARE = ("10-K", "10-Q", "10-K/A", "10-Q/A")

# XBRL-Tags (us-gaap). Zinstragende Schulden und Zinsanlagen werden je Einreichung aufsummiert.
# Z1 (2026-12-16): KEINE Summe aller Tags (Teilsummen und Doppelzaehlung), sondern Rangfolge, siehe `_schulden_wert`.
SCHULDEN_GESAMT_TAGS = ("LongTermDebt", "LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities")
SCHULDEN_LANG_TAGS = ("LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations")
SCHULDEN_LANG_FAELLIG_TAGS = ("LongTermDebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent")
SCHULDEN_KURZ_TAGS = ("ShortTermBorrowings", "CommercialPaper", "DebtCurrent")
# Z9 (2026-12-16): weitere Schulden-Angaben (Oracle meldet unter LongTermNotesPayable/NotesPayableCurrent bzw. dem Gesamt-Tag,
# ADI unter UnsecuredLongTermDebt). Sie gehen NUR als Maximum ein (nie addiert mit dem Rest), Gesamt- und Langfrist-Tags zaehlen als Langfrist-Angabe (die Kurzfrist-Tags NotesPayableCurrent/UnsecuredDebtCurrent nicht).
SCHULDEN_Z9_EINZEL_TAGS = ("DebtLongtermAndShorttermCombinedAmount", "DebtAndCapitalLeaseObligations",
                           "DebtInstrumentCarryingAmount")
SCHULDEN_Z9_LANG_TAGS = ("LongTermNotesPayable", "UnsecuredLongTermDebt")       # gehen in die Langfrist-Rangfolge (Maximum)
SCHULDEN_Z9_KURZ_TAGS = ("NotesPayableCurrent", "UnsecuredDebtCurrent")          # gehen in die Kurzfrist-Rangfolge (Maximum)
SCHULDEN_Z9_PAARE = tuple(zip(SCHULDEN_Z9_LANG_TAGS, SCHULDEN_Z9_KURZ_TAGS))
SCHULDEN_Z9_TAGS = SCHULDEN_Z9_EINZEL_TAGS + tuple(t for paar in SCHULDEN_Z9_PAARE for t in paar)
SCHULDEN_TAGS = (SCHULDEN_GESAMT_TAGS + SCHULDEN_LANG_TAGS + SCHULDEN_LANG_FAELLIG_TAGS + SCHULDEN_KURZ_TAGS
                 + SCHULDEN_Z9_TAGS)
ANLAGEN_GESAMT_TAGS = ("CashCashEquivalentsAndShortTermInvestments",)
ANLAGEN_KASSE_TAGS = ("CashAndCashEquivalentsAtCarryingValue",)
ANLAGEN_PAPIER_TAGS = ("ShortTermInvestments", "MarketableSecuritiesCurrent",
                       "AvailableForSaleSecuritiesDebtSecuritiesCurrent")
ANLAGEN_TAGS = ANLAGEN_GESAMT_TAGS + ANLAGEN_KASSE_TAGS + ANLAGEN_PAPIER_TAGS
UMSATZ_TAGS = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
               "RevenueFromContractWithCustomerIncludingAssessedTax")       # letzter ab 2026-12-16 (VLO, CRWD)
# ab 2026-12-16 um weitere BRUTTO-Zinsertrags-Tags erweitert (mehr Firmen mit Wert statt "fehlt"); Netto-Tags
# (InterestIncomeExpenseNet) und Tags mit Kursgewinnen (InvestmentIncomeNonoperating) bleiben bewusst draussen.
ZINSEINNAHMEN_TAGS = ("InvestmentIncomeInterest", "InterestIncomeOther", "InterestAndOtherIncome",
                      "InvestmentIncomeInterestAndDividend", "InterestIncomeOperating",
                      "InterestIncomeDepositsWithFinancialInstitutions", "InterestAndDividendIncomeOperating")


class EdgarFehler(Exception):
    """Abruffehler. `code` = HTTP-Statuscode, falls es einen gab (404 = keine Daten, 429 = zu schnell)."""

    def __init__(self, text: str = "", code: int | None = None):
        super().__init__(text)
        self.code = code


def lade_user_agent(env_pfad) -> str:
    """User-Agent nur aus .env (SEC_USER_AGENT). Platzhalter oder leer = Fehler."""
    ua = lade_env(env_pfad).get("SEC_USER_AGENT", "").strip()
    if not ua or ua.startswith(PLATZHALTER_AGENT) or "@" not in ua:
        raise EdgarFehler("SEC_USER_AGENT fehlt oder ist der Platzhalter (bot/.env, Format: 'Name kontakt@adresse')")
    return ua


def _cik10(cik: int | str) -> str:
    return f"{int(cik):010d}"


class EdgarQuelle:
    """Abruf von data.sec.gov. In Tests nie benutzt (nur Parser). Kein Konto noetig, kostenlos."""

    def __init__(self, env_pfad, abruf=None):
        self._ua = lade_user_agent(env_pfad)
        self._abruf = abruf or self._http
        self._letzte = 0.0

    def _http(self, url: str) -> dict:
        warte = MIN_ABSTAND_SEKUNDEN - (time.monotonic() - self._letzte)
        if warte > 0:
            time.sleep(warte)
        self._letzte = time.monotonic()
        if not url.startswith((SEC_DATEN_URL + "/", "https://www.sec.gov/")):
            raise EdgarFehler("nur sec.gov / data.sec.gov erlaubt")
        req = urllib.request.Request(url, headers={"User-Agent": self._ua, "Accept-Encoding": "gzip"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                roh = r.read()
                if r.headers.get("Content-Encoding", "").lower() == "gzip":
                    roh = gzip.decompress(roh)
                return json.loads(roh)
        except urllib.error.HTTPError as e:
            raise EdgarFehler(f"EDGAR HTTP {e.code}", e.code) from None
        except Exception as e:
            raise EdgarFehler(f"EDGAR nicht erreichbar: {type(e).__name__}") from None

    def submissions(self, cik) -> dict:
        return self._abruf(f"{SEC_DATEN_URL}/submissions/CIK{_cik10(cik)}.json")

    def companyfacts(self, cik) -> dict:
        return self._abruf(f"{SEC_DATEN_URL}/api/xbrl/companyfacts/CIK{_cik10(cik)}.json")

    def ticker_liste(self) -> dict:
        """Aktuelle Zuordnung Kuerzel -> CIK (www.sec.gov/files/company_tickers.json). Enthaelt keine delisteten Firmen."""
        return self._abruf("https://www.sec.gov/files/company_tickers.json")

    def fundamentaldaten(self, symbol: str, cik) -> list[Fundamentaldaten]:
        return parse_companyfacts(symbol, self.companyfacts(cik), parse_submissions(self.submissions(cik)))


@dataclass(frozen=True)
class Stammdaten:
    cik: str
    name: str
    sic: str | None
    sic_beschreibung: str | None
    boersen: tuple[str, ...]
    einreichungen: tuple[tuple[str, date, str], ...]      # (Formular, Einreichungsdatum, Zugangsnummer)


def parse_submissions(j: dict) -> Stammdaten:
    """Aus submissions/CIK##########.json. Einreichungsdatum = `filingDate` (nicht das Ende des Berichtsquartals)."""
    r = j.get("filings", {}).get("recent", {})
    formen, daten, nummern = r.get("form", []), r.get("filingDate", []), r.get("accessionNumber", [])
    einr = tuple((f, date.fromisoformat(d), a) for f, d, a in zip(formen, daten, nummern) if f in FORMULARE)
    return Stammdaten(_cik10(j.get("cik", 0)), j.get("name", ""), (str(j["sic"]) if j.get("sic") else None),
                      j.get("sicDescription"), tuple(j.get("exchanges") or ()), einr)


def _fakten(j: dict, tags) -> list[dict]:
    """Alle Datenpunkte (USD) der Tags, jeweils mit `filed` (Einreichungsdatum) und `accn`."""
    gaap = j.get("facts", {}).get("us-gaap", {})
    aus = []
    for tag in tags:
        for p in gaap.get(tag, {}).get("units", {}).get("USD", []):
            if "filed" in p and p.get("form") in FORMULARE:
                aus.append({**p, "tag": tag})
    return aus


def _schulden_wert(w: dict) -> tuple[float | None, bool]:
    """Zinsschulden einer Einreichung aus den Stichtagswerten `w` (Tag -> Wert). Rangfolge statt Summe (Z1):
    langfristig = max(Gesamt-Tag, Teile langfristig + faellige Teile); kurzfristig (ohne die faellige Langfrist-Schuld) =
    max(ShortTermBorrowings, CommercialPaper, DebtCurrent - faellige Langfrist-Schuld); Summe langfristig + kurzfristig.
    Z9: weitere Angaben (siehe SCHULDEN_Z9_*) gehen nur als Maximum ein, der Wert ist nie kleiner als vor Z9.
    Hat die Einreichung nach den Z1-Tags gar keine Angabe, bleibt der Wert None (Z9 macht nie etwas lockerer).
    Rueckgabe (Wert, langfrist_vorhanden). `langfrist_vorhanden` bleibt bewusst nach der ALTEN Tag-Liste definiert (nur Z1-Tags):
    So wird nie eine Einreichung 'bekannt', die vor Z9 'unbekannt' war (Regel 'frueher vorhanden, jetzt fehlt'). Die neuen Tags
    zaehlen fuer die Vorgeschichte (`hat_langfrist_angabe`), nicht fuer die aktuelle Einreichung.
    Ohne jede Langfrist-Angabe: nur kurzfristiger Teil (oder None)."""
    def rang(lang_tags, kurz_tags):
        gesamt = [w[t] for t in SCHULDEN_GESAMT_TAGS if t in w]
        lang = [w[t] for t in lang_tags if t in w]
        faellig = max((w[t] for t in SCHULDEN_LANG_FAELLIG_TAGS if t in w), default=0.0)
        kurz = [w[t] for t in kurz_tags if t in w]
        if "DebtCurrent" in w:
            kurz.append(w["DebtCurrent"] - faellig)
        kurz_wert = max(kurz + [0.0])
        kandidaten = gesamt + ([max(lang) + faellig] if lang else [])
        if kandidaten:
            return max(kandidaten) + kurz_wert
        if kurz or any(t in w for t in SCHULDEN_LANG_FAELLIG_TAGS):
            return kurz_wert + faellig
        return None

    alt = rang(SCHULDEN_LANG_TAGS, ("ShortTermBorrowings", "CommercialPaper"))
    lang_da = any(t in w for t in SCHULDEN_GESAMT_TAGS + SCHULDEN_LANG_TAGS)
    if alt is None:
        return None, lang_da        # ohne Angabe nach den Z1-Tags bleibt es unbekannt (Z9 macht nie etwas lockerer)
    wert = max(alt, rang(SCHULDEN_LANG_TAGS + SCHULDEN_Z9_LANG_TAGS,
                         ("ShortTermBorrowings", "CommercialPaper") + SCHULDEN_Z9_KURZ_TAGS))
    # Z9: Gesamt-Angaben und die Summe aus Langfrist- plus Kurzfrist-Tag, nur als Kandidat fuer das Maximum (nie addiert).
    z9 = [w[t] for t in SCHULDEN_Z9_EINZEL_TAGS if t in w]
    z9 += [sum(w.get(t, 0.0) for t in paar) for paar in SCHULDEN_Z9_PAARE if any(t in w for t in paar)]
    if z9:
        wert = max(wert, max(z9))
    return wert, lang_da


def hat_langfrist_angabe(w: dict) -> bool:
    """Fuer die Vorgeschichte ('frueher vorhanden, jetzt fehlt = unbekannt'): jede Gesamt- und Langfrist-Angabe, auch die
    Z9-Tags (nicht die reinen Kurzfrist-Tags)."""
    return any(t in w for t in SCHULDEN_GESAMT_TAGS + SCHULDEN_LANG_TAGS + SCHULDEN_Z9_EINZEL_TAGS + SCHULDEN_Z9_LANG_TAGS)


def hat_belastbare_langfrist_angabe(w: dict) -> bool:
    """Ob die Einreichung selbst eine belastbare Langfrist-/Gesamt-Angabe hat (Z1-Tags plus Z9-Gesamt-/Langfrist-Tags). NICHT
    `DebtInstrumentCarryingAmount`: das kann ein einzelnes Papier sein (ORCL 2022-12: 7 Mrd. von ~90 Mrd.) und geht nur ins Maximum."""
    return any(t in w for t in SCHULDEN_GESAMT_TAGS + SCHULDEN_LANG_TAGS + SCHULDEN_Z9_LANG_TAGS
               + ("DebtLongtermAndShorttermCombinedAmount", "DebtAndCapitalLeaseObligations"))


def _anlagen_wert(w: dict) -> tuple[float | None, bool]:
    """Zinsanlagen: max(Gesamt-Tag, Kasse + max(Wertpapier-Tags)) (keine Summe ueberlappender Tags). Rueckgabe
    (Wert, kasse_vorhanden). Ohne Kasse: nur Papiere/Gesamt-Tag (oder None)."""
    kasse = [w[t] for t in ANLAGEN_KASSE_TAGS if t in w]
    papier = max((w[t] for t in ANLAGEN_PAPIER_TAGS if t in w), default=0.0)
    gesamt = [w[t] for t in ANLAGEN_GESAMT_TAGS if t in w]
    teile = (max(kasse) + papier) if kasse else (papier if any(t in w for t in ANLAGEN_PAPIER_TAGS) else None)
    kand = gesamt + ([teile] if teile is not None else [])
    return (max(kand) if kand else None), bool(kasse)


def parse_companyfacts(symbol: str, j: dict, stamm: Stammdaten | None = None) -> list[Fundamentaldaten]:
    """Ein Fundamentaldaten-Satz je Einreichung (10-K/10-Q), `veroeffentlicht` = Einreichungsdatum.
    Schulden/Anlagen: Stichtagswerte (end == Berichtsende) der Einreichung. Umsatz und Zinseinnahmen: der
    laengste Zeitraum der Einreichung (Jahr bzw. Jahr-bis-heute), Zinseinnahmen nur mit gleichem Zeitraum."""
    schulden, anlagen = _fakten(j, SCHULDEN_TAGS), _fakten(j, ANLAGEN_TAGS)
    umsaetze, zinsen = _fakten(j, UMSATZ_TAGS), _fakten(j, ZINSEINNAHMEN_TAGS)
    zugaenge = sorted({p["accn"] for p in schulden + anlagen + umsaetze if "accn" in p})
    sic = stamm.sic if stamm else None
    beschr = stamm.sic_beschreibung if stamm else None
    aus: list[Fundamentaldaten] = []
    zeilen: list = []
    for accn in zugaenge:
        def je_accn(liste):
            return [p for p in liste if p.get("accn") == accn]
        u = je_accn(umsaetze)
        if not u:
            continue
        bericht_ende = max(p["end"] for p in u)
        gleiche = [p for p in u if p["end"] == bericht_ende and "start" in p]
        if not gleiche:
            continue
        lang = max(gleiche, key=lambda p: (date.fromisoformat(p["end"]) - date.fromisoformat(p["start"])).days)
        z = [p for p in je_accn(zinsen) if p.get("start") == lang["start"] and p["end"] == lang["end"]]

        def stichtag(liste):
            werte = {}
            for p in je_accn(liste):
                if p["end"] == bericht_ende and "start" not in p:
                    werte[p["tag"]] = p["val"]
            return werte

        sw = stichtag(schulden)
        schuld, lang_da = _schulden_wert(sw)
        anl, kasse_da = _anlagen_wert(stichtag(anlagen))
        zeilen.append((date.fromisoformat(lang["filed"]), accn, Fundamentaldaten(
            symbol=symbol, branche=beschr, zinsschulden=schuld, zinsanlagen=anl,
            marktkap=[], umsatz=lang["val"], unerlaubte_einnahmen=(sum(p["val"] for p in z) if z else None),
            veroeffentlicht=date.fromisoformat(lang["filed"]), sic=sic), lang_da, kasse_da, hat_langfrist_angabe(sw),
                       hat_belastbare_langfrist_angabe(sw)))
    # Fehlt die Langfrist-Angabe (bzw. die Kasse), obwohl eine fruehere Einreichung sie hatte: UNBEKANNT, nie 0 (Z1).
    # Z9: (1) wie vor Z9 (nur die alten Tags) -> nie lockerer als vorher; (2) zusaetzlich strenger: hatte eine fruehere Einreichung
    # irgendeine Langfrist-Angabe (auch Z9-Tags) und die aktuelle hat keine belastbare, ist sie unbekannt.
    hatte_alt = hatte_irgendwas = hatte_kasse = False
    for _, _, d, lang_da, kasse_da, lang_hist, lang_neu in sorted(zeilen, key=lambda x: (x[0], x[1])):
        if (hatte_alt and not lang_da) or (hatte_irgendwas and not (lang_da or lang_neu)):
            d = replace(d, zinsschulden=None)
        if hatte_kasse and not kasse_da:
            d = replace(d, zinsanlagen=None)
        hatte_alt = hatte_alt or lang_da
        hatte_irgendwas = hatte_irgendwas or lang_da or lang_hist
        hatte_kasse = hatte_kasse or kasse_da
        aus.append(d)
    return sorted(aus, key=lambda d: d.veroeffentlicht)


def mit_marktkap(d: Fundamentaldaten, marktkap: list[float]) -> Fundamentaldaten:
    """Ergaenzt die Marktkapitalisierung (Kurs x Aktienzahl zum Stichtag, ggf. 36-Monats-Mittel) aus den Kursdaten."""
    return replace(d, marktkap=list(marktkap))
