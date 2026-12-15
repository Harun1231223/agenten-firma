"""Kandidatenliste fuer die Kurshistorie der Zeitmaschine (T1). KEINE Handelsfreigabe und KEIN Halal-Urteil.

Wie die Liste entstand (ehrlich): Handgepflegte Auswahl liquider US-Aktien (grosse Namen, die 2016-2026 durchgehend
mehr als 10 Mio. $ Tagesumsatz hatten), nach Reihenfolge der erwarteten Handelbarkeit fuer Daytrading (Schwankung und
Umsatz) sortiert, damit ein abgebrochener Download zuerst die wichtigsten Werte liefert. Ausgelassen wurden nur
Branchen, die der Halal-Standard ohnehin verbietet (konventionelle Banken/Versicherungen/Broker, Alkohol, Tabak,
Gluecksspiel, Ruestungs-Hauptgeschaeft). Welche Werte erlaubt sind, entscheidet allein das Halal-Screening zum
jeweiligen Tag (S5 im Risiko-Modul), nicht diese Liste.

GRENZE (Survivorship): Die Liste wurde HEUTE aus dem Gedaechtnis des Entwicklers zusammengestellt. Sie ist also
nicht die Aktienliste "wie sie damals war". Dagegen helfen nur (a) die Gegenprobe mit spaeter delisteten Firmen unten
(`DELISTET`, Alpaca liefert fuer sie Kurse bis zum Handelsende, gemessen 2026-12-15) und (b) eine echte Liste aus
EDGAR (Form 25) bzw. Alpaca-Assets (inaktiv), siehe `universum.py`. Beides fehlt noch (SEC_USER_AGENT leer). Ergebnisse
auf dieser Liste sind deshalb zu optimistisch, bis die Survivorship-Pruefung aus KRITERIEN Abschnitt 4 gelaufen ist.
"""
from __future__ import annotations

# Referenz und Benchmark: nur Daten, nie kaufbar (Instrument "ETF")
REFERENZ = "SPY"
BENCHMARK = "SPUS"

HAUPT = (
    # Plattformen, Halbleiter, Software (hohe Schwankung, hoher Umsatz)
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "AMD", "NFLX", "AVGO", "INTC", "MU", "QCOM", "CRM",
    "ADBE", "ORCL", "CSCO", "UBER", "SHOP", "SNAP", "ROKU", "TTD", "PLTR", "ABNB", "BKNG", "EBAY", "ETSY", "PINS",
    "ZM", "DOCU", "OKTA", "CRWD", "DDOG", "NET", "SNOW", "TWLO", "NOW", "PANW", "FTNT", "WDAY", "TEAM", "INTU",
    "SNPS", "CDNS", "ADSK", "ANET", "TXN", "AMAT", "LRCX", "KLAC", "ADI", "NXPI", "MCHP", "ON", "SWKS", "MPWR",
    "TER", "WDC", "STX", "NTAP", "HPQ", "DELL", "IBM", "GLW", "APH", "KEYS", "ROP", "SPOT",
    # Gesundheit
    "JNJ", "PFE", "MRK", "LLY", "ABBV", "AMGN", "GILD", "MRNA", "REGN", "VRTX", "BMY", "BIIB", "TMO", "DHR", "ABT",
    "MDT", "ISRG", "SYK", "BSX", "EW", "ZBH", "BDX", "IDXX", "ILMN", "DXCM", "ALGN", "IQV", "A", "HCA", "UNH",
    "CVS", "ELV", "CI", "HUM", "MCK", "CAH",
    # Konsum
    "WMT", "COST", "HD", "LOW", "TGT", "NKE", "SBUX", "MCD", "PG", "KO", "PEP", "MDLZ", "CL", "KMB", "EL", "TJX",
    "ROST", "DG", "DLTR", "LULU", "ORLY", "AZO", "YUM", "CMG", "DIS", "GM", "F", "MAR", "HLT",
    # Industrie, Transport
    "CAT", "DE", "HON", "GE", "UNP", "UPS", "FDX", "MMM", "EMR", "ETN", "ITW", "PH", "ROK", "CSX", "NSC", "WM",
    "RSG", "BA", "DAL", "UAL", "LUV",
    # Energie, Rohstoffe
    "XOM", "CVX", "COP", "SLB", "EOG", "OXY", "MPC", "PSX", "VLO", "HAL", "LIN", "APD", "SHW", "ECL", "FCX", "NEM",
    # Versorger, Kommunikation
    "NEE", "DUK", "SO", "T", "VZ", "TMUS", "CMCSA",
)

# Spaeter delistet oder uebernommen (Gegenprobe Survivorship; Kurse bis zum Handelsende lieferbar).
# Symbole, die spaeter neu vergeben wurden (z. B. MON, FB), stehen bewusst NICHT hier.
DELISTET = (
    "TWTR", "XLNX", "ATVI", "CERN", "ALXN", "CELG", "AGN", "ESRX", "CA", "RTN", "LLTC", "MYL", "WYN", "DISCA",
)


def alle() -> list[str]:
    """Referenz, Benchmark, Hauptliste, Delistete (ohne Doppelte, Reihenfolge = Download-Prioritaet)."""
    gesehen: list[str] = []
    for s in (REFERENZ, BENCHMARK, *HAUPT, *DELISTET):
        if s not in gesehen:
            gesehen.append(s)
    return gesehen
