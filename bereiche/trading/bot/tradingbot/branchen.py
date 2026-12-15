"""Branchenfilter nach halal/STANDARD.md: WEISSLISTE, englisch, ueber SIC-Codes (SEC EDGAR) oder GICS-artige Namen.

Ergebnis je Branche: ERLAUBT_BRANCHE, VERBOTEN_BRANCHE oder UNKLAR_BRANCHE. Nur ERLAUBT_BRANCHE darf weiter zur
Finanzkennzahlen-Pruefung. UNKLAR = nicht erlaubt (unbekannt ist nicht erlaubt). Keine Wortliste auf Deutsch:
Bezeichnungen, die die Tabelle nicht kennt (auch deutsche), sind UNKLAR.

SIC-Regeln: Liste von (von, bis, Ergebnis, Kategorie). Es gilt die ENGSTE passende Spanne (kleinste Breite).
Kein Treffer = UNKLAR. Die Einstufung der UNKLAR-Faelle ist eine Frage an Harun (STANDARD.md "Offen").
Quelle der SIC-Codes: SEC "Standard Industrial Classification Code List" (EDGAR), gilt als [Annahme] fuer
die Zuordnung zu Haruns Verbotsliste (Zinsgeschaeft, Alkohol, Schweinefleisch, Gluecksspiel, Erwachsenen-
unterhaltung, Tabak, Waffen/Ruestung). Zweifelsfaelle sind bewusst UNKLAR statt ERLAUBT.
"""
from __future__ import annotations

import re

ERLAUBT_BRANCHE = "erlaubt"
VERBOTEN_BRANCHE = "verboten"
UNKLAR_BRANCHE = "unklar"

_E, _V, _U = ERLAUBT_BRANCHE, VERBOTEN_BRANCHE, UNKLAR_BRANCHE

# (von, bis, Ergebnis, Kategorie). Breite Spannen zuerst gedacht, Ausnahmen als engere Spannen.
SIC_REGELN: tuple[tuple[int, int, str, str], ...] = (
    # --- Land- und Forstwirtschaft, Fischerei, Bergbau, Bau
    (100, 199, _E, "Agriculture - crops"),
    (200, 299, _U, "Agriculture - livestock (hogs: pork)"),
    (700, 999, _E, "Agricultural services, forestry, fishing"),
    (1000, 1499, _E, "Mining, oil and gas extraction"),
    (1500, 1799, _E, "Construction"),
    # --- Herstellung
    (2000, 2099, _E, "Food and kindred products"),
    (2010, 2019, _U, "Meat packing (pork)"),
    (2013, 2013, _U, "Sausages and prepared meat (pork)"),
    (2080, 2080, _U, "Beverages (alcohol or soft drinks)"),
    (2082, 2085, _V, "Malt beverages, malt, wine, distilled spirits (alcohol)"),
    (2086, 2087, _E, "Soft drinks, flavoring"),
    (2100, 2199, _V, "Tobacco products"),
    (2200, 2699, _E, "Textiles, apparel, lumber, furniture, paper"),
    (2700, 2799, _U, "Printing and publishing (mixed content)"),
    (2800, 3399, _E, "Chemicals, pharma, rubber, leather, glass, metals"),
    (3400, 3479, _E, "Fabricated metal products"),
    (3480, 3489, _V, "Ordnance and accessories, ammunition, small arms (weapons)"),
    (3490, 3719, _E, "Machinery, computers, electronics, motor vehicles"),
    (3720, 3739, _U, "Aircraft, aircraft parts, ship building (defense share unclear)"),
    (3740, 3759, _E, "Railroad equipment, motorcycles"),
    (3760, 3769, _V, "Guided missiles and space vehicles (weapons)"),
    (3770, 3794, _E, "Misc transportation equipment"),
    (3795, 3795, _V, "Tanks and tank components (weapons)"),
    (3796, 3811, _E, "Misc transportation equipment, instruments"),
    (3812, 3812, _U, "Search, detection, navigation, guidance systems (defense share unclear)"),
    (3813, 3999, _E, "Instruments, medical devices, photographic, misc manufacturing"),
    # --- Verkehr, Kommunikation, Versorger
    (4000, 4799, _E, "Transportation"),
    (4800, 4899, _E, "Communications (telephone, radio)"),
    (4830, 4841, _U, "Radio/TV broadcasting and cable TV (media, mixed content)"),
    (4900, 4991, _E, "Utilities"),
    # --- Handel
    (5000, 5179, _E, "Wholesale trade"),
    (5147, 5147, _U, "Wholesale meats (pork)"),
    (5180, 5182, _V, "Wholesale beer, wine, distilled alcoholic beverages"),
    (5183, 5193, _E, "Wholesale trade"),
    (5194, 5194, _V, "Wholesale tobacco"),
    (5195, 5199, _E, "Wholesale trade"),
    (5200, 5399, _E, "Retail - building materials, general merchandise"),
    (5400, 5499, _U, "Retail food stores (alcohol, pork)"),
    (5500, 5799, _E, "Retail - auto, apparel, furniture, electronics"),
    (5810, 5819, _U, "Eating and drinking places (alcohol, pork)"),
    (5900, 5999, _E, "Retail - misc"),
    (5921, 5921, _V, "Retail liquor stores"),
    (5993, 5993, _V, "Retail tobacco stores"),
    # --- Finanzen, Versicherung, Immobilien: Zinsgeschaeft (Division H, 6000-6799)
    (6000, 6099, _V, "Depository institutions (banks, savings institutions)"),
    (6100, 6199, _V, "Non-depository credit institutions (lenders, mortgage)"),
    (6200, 6299, _U, "Security and commodity brokers, exchanges, investment advice"),
    (6300, 6499, _V, "Insurance carriers, agents and brokers"),
    (6500, 6599, _U, "Real estate"),
    (6700, 6799, _U, "Holding and other investment offices, REITs, blank check"),
    # --- Dienstleistungen
    (7000, 7099, _U, "Hotels and lodging (casino hotels, alcohol)"),
    (7200, 7299, _E, "Personal services"),
    (7300, 7399, _E, "Business services (software, IT, advertising)"),
    (7500, 7699, _E, "Auto repair, misc repair"),
    (7800, 7899, _U, "Motion pictures and video (mixed content)"),
    (7900, 7999, _U, "Amusement and recreation (casinos, betting)"),
    (7948, 7948, _V, "Racing, including track operation (betting)"),
    (7990, 7990, _V, "Misc amusement and recreation (casinos, gaming)"),
    (7993, 7993, _V, "Coin-operated amusement devices (slot machines)"),
    (8000, 8999, _E, "Health, legal, education, engineering, management services"),
    (9100, 9999, _U, "Public administration, non-classifiable"),
)

# GICS-artige Branchen (Industry-Ebene), Name in Kleinbuchstaben, "&" als "and". Quelle der Namen: MSCI/S&P GICS.
_GICS: dict[str, str] = {}
for _n in ("energy equipment and services", "oil, gas and consumable fuels", "chemicals", "construction materials",
           "containers and packaging", "metals and mining", "paper and forest products", "building products",
           "construction and engineering", "electrical equipment", "industrial conglomerates", "machinery",
           "trading companies and distributors", "commercial services and supplies", "professional services",
           "air freight and logistics", "airlines", "passenger airlines", "marine transportation",
           "ground transportation", "transportation infrastructure", "automobile components", "automobiles",
           "household durables", "leisure products", "textiles, apparel and luxury goods", "distributors",
           "broadline retail", "specialty retail", "diversified consumer services", "household products",
           "personal care products", "health care equipment and supplies", "health care providers and services",
           "health care technology", "biotechnology", "pharmaceuticals", "life sciences tools and services",
           "software", "it services", "communications equipment", "technology hardware, storage and peripherals",
           "electronic equipment, instruments and components", "semiconductors and semiconductor equipment",
           "diversified telecommunication services", "wireless telecommunication services", "electric utilities",
           "gas utilities", "multi-utilities", "water utilities", "independent power and renewable electricity producers"):
    _GICS[_n] = _E
for _n in ("hotels, restaurants and leisure", "consumer staples distribution and retail", "beverages",
           "food products", "media", "entertainment", "interactive media and services", "equity reits",
           "real estate management and development", "aerospace and defense"):
    _GICS[_n] = _U

# Schluesselwoerter (ENGLISCH), die eine Branche sicher ausschliessen. Hat Vorrang vor der GICS-Tabelle.
_VERBOTS_WOERTER = (
    "bank", "insurance", "assurance", "credit", "lender", "lending", "mortgage", "loan", "financ", "brokerage",
    "brewer", "brewing", "winery", "wineries", "wine", "distill", "spirits", "alcohol", "liquor", "beer", "tobacco",
    "cigarette", "cigar", "casino", "gaming", "gambl", "lottery", "betting", "wagering", "pork", "swine", "hog ",
    "adult entertainment", "pornograph", "defense", "defence", "weapon", "firearm", "ammunition", "ordnance",
    "missile", "military",
)


def _norm(text: str) -> str:
    t = text.strip().lower().replace("&", " and ")
    return re.sub(r"\s+", " ", t)


def sic_klasse(sic: str | int | None) -> tuple[str, str]:
    """(Ergebnis, Kategorie) fuer einen SIC-Code. Engste passende Spanne gewinnt. Ungueltig/unbekannt: UNKLAR."""
    try:
        code = int(str(sic).strip())
    except (TypeError, ValueError):
        return _U, "SIC ungueltig"
    treffer = [(bis - von, erg, kat) for von, bis, erg, kat in SIC_REGELN if von <= code <= bis]
    if not treffer:
        return _U, f"SIC {code} nicht in der Tabelle"
    _, erg, kat = min(treffer, key=lambda x: x[0])
    return erg, kat


def text_klasse(text: str) -> tuple[str, str]:
    t = _norm(text)
    for w in _VERBOTS_WOERTER:
        if w in t + " ":
            return _V, f"Schluesselwort '{w.strip()}'"
    if t in _GICS:
        return _GICS[t], f"GICS {t}"
    return _U, "Bezeichnung nicht in der Weissliste"


_STRENG = {_E: 0, _U: 1, _V: 2}


def klassifiziere(sic: str | int | None, branche: str | None) -> tuple[str, str]:
    """Einstufung einer Branche. Ist ein SIC-Code da, entscheidet er; die Textbezeichnung (z. B. sicDescription
    aus EDGAR) kann dann nur noch ausschliessen (Schluesselwort), nie freigeben. Ohne SIC: strengere Einstufung von
    eingebettetem SIC am Textanfang ("6021 National Commercial Banks") und Text. Nichts angegeben: UNKLAR."""
    hat_sic = sic not in (None, "")
    if hat_sic:
        erg = sic_klasse(sic)
        if branche:
            t = text_klasse(branche)
            if t[0] == _V:
                return t
        return erg
    if not branche:
        return _U, "keine Branche angegeben"
    quellen = [text_klasse(branche)]
    m = re.match(r"\s*(\d{4})\b", branche)
    if m:
        quellen.append(sic_klasse(m.group(1)))
    return max(quellen, key=lambda q: _STRENG[q[0]])
