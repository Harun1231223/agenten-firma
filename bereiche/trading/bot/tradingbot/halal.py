"""Halal-Screening nach halal/STANDARD.md (AAOIFI VORLAEUFIG). Unbekannt = nicht erlaubt.

Schwellen: Zinsschulden < 30 % Marktkapitalisierung, Zinsanlagen < 30 %, unerlaubte Einnahmen < 5 %.
Offen laut T0 (nicht erfunden): Mittelung der Marktkapitalisierung, Forderungstest.
Bis Harun entscheidet gilt die strengere Auslegung: bei mehreren Marktkap.-Werten der KLEINSTE
(= hoechste Quote). Forderungstest wird nicht angewendet, aber in der Liste mitgefuehrt (Pflicht-Frage offen).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date, datetime

from .branchen import ERLAUBT_BRANCHE, VERBOTEN_BRANCHE, klassifiziere
from .zeit import naechster_handelstag
from .konstanten import (HALAL_LISTE_MAX_ALTER_TAGE, HALAL_MAX_SCHULDEN,
                         HALAL_MAX_UNERLAUBTE_EINNAHMEN, HALAL_MAX_ZINSANLAGEN)

ERLAUBT, NICHT_ERLAUBT, UNBEKANNT = "erlaubt", "nicht_erlaubt", "unbekannt"

@dataclass(frozen=True)
class Fundamentaldaten:
    symbol: str
    branche: str | None
    zinsschulden: float | None
    zinsanlagen: float | None
    marktkap: list[float] = field(default_factory=list)   # Stichtag und/oder 36-Monats-Mittel
    umsatz: float | None = None
    unerlaubte_einnahmen: float | None = None
    veroeffentlicht: date | None = None                   # Einreichungsdatum (kein Look-Ahead)
    sic: str | None = None                                # SIC-Code aus EDGAR (4 Ziffern)


def bewerte(d: Fundamentaldaten | None) -> tuple[str, str]:
    """(Status, Grund). Jede fehlende Angabe -> unbekannt."""
    if d is None:
        return UNBEKANNT, "keine Daten"
    if not d.branche and not d.sic:
        return UNBEKANNT, "Branche fehlt"
    erg, kat = klassifiziere(d.sic, d.branche)       # Weissliste: nur "erlaubt" kommt weiter (M5)
    if erg == VERBOTEN_BRANCHE:
        return NICHT_ERLAUBT, f"Branche verboten: {kat}"
    if erg != ERLAUBT_BRANCHE:
        return UNBEKANNT, f"Branche unklar: {kat}"
    mk = [m for m in d.marktkap if m and m > 0]
    if None in (d.zinsschulden, d.zinsanlagen, d.umsatz, d.unerlaubte_einnahmen) or not mk or not d.umsatz or d.umsatz <= 0:
        return UNBEKANNT, "Kennzahl fehlt"
    kap = min(mk)
    if d.zinsschulden / kap >= HALAL_MAX_SCHULDEN:
        return NICHT_ERLAUBT, "Zinsschulden"
    if d.zinsanlagen / kap >= HALAL_MAX_ZINSANLAGEN:
        return NICHT_ERLAUBT, "Zinsanlagen"
    if d.unerlaubte_einnahmen / d.umsatz >= HALAL_MAX_UNERLAUBTE_EINNAHMEN:
        return NICHT_ERLAUBT, "unerlaubte Einnahmen"
    return ERLAUBT, "alle Pruefungen bestanden"


@dataclass(frozen=True)
class HalalPruefung:
    symbol: str
    status: str
    grund: str
    listendatum: date | None


class HalalListe:
    """Eine Liste mit Stand-Datum. Jeder Eintrag kennt sein Einreichungsdatum (Veroeffentlichung der Quelldaten).
    Zeit-Regeln (kein Look-Ahead, M4): vor dem Stand der Liste und vor dem Einreichungsdatum des Eintrags
    gilt der Wert als UNBEKANNT; aelter als 120 Tage ebenfalls.
    `datiert = False`: die Liste hat nur EIN Stand-Datum, kein belegtes Einreichungsdatum je Wert. Die Zeitmaschine
    (Backtest-Modus) lehnt sie ab (R3), nur HalalHistorie ist dort erlaubt."""
    datiert = False

    def __init__(self, stand: date | None, eintraege: dict[str, tuple[str, str]] | None = None,
                 veroeffentlicht: dict[str, date | None] | None = None):
        self.stand = stand
        self._e = dict(eintraege or {})
        self._v = {k.upper(): v for k, v in (veroeffentlicht or {}).items()}

    @classmethod
    def aus_fundamentaldaten(cls, stand: date, daten: list[Fundamentaldaten]) -> "HalalListe":
        """Ohne Einreichungsdatum kann Look-Ahead nicht ausgeschlossen werden: Eintrag wird UNBEKANNT."""
        e, v = {}, {}
        for d in daten:
            sym = d.symbol.upper()
            if d.veroeffentlicht is None:
                e[sym] = (UNBEKANNT, "Einreichungsdatum fehlt")
            else:
                e[sym] = bewerte(d)
                v[sym] = d.veroeffentlicht
        return cls(stand, e, v)

    @classmethod
    def laden(cls, pfad) -> "HalalListe":
        """Format: {"stand": "JJJJ-MM-TT", "werte": {"AAPL": {"status": "erlaubt", "grund": "...",
        "veroeffentlicht": "JJJJ-MM-TT"}}}. "veroeffentlicht" ist optional (Einreichungsdatum)."""
        try:
            with open(pfad, encoding="utf-8") as f:
                j = json.load(f)
            stand = date.fromisoformat(j["stand"])
            e = {k.upper(): (v.get("status", UNBEKANNT), v.get("grund", "")) for k, v in j["werte"].items()}
            vd = {k.upper(): (date.fromisoformat(v["veroeffentlicht"]) if v.get("veroeffentlicht") else None)
                  for k, v in j["werte"].items()}
            return cls(stand, e, vd)
        except Exception:
            return cls(None, {})   # kaputt/fehlt -> alles unbekannt

    def pruefe(self, symbol: str, jetzt: datetime | date) -> HalalPruefung:
        heute = jetzt.date() if isinstance(jetzt, datetime) else jetzt
        if self.stand is None:
            return HalalPruefung(symbol, UNBEKANNT, "keine Liste", None)
        if heute < self.stand:
            return HalalPruefung(symbol, UNBEKANNT, "Liste stammt aus der Zukunft (Look-Ahead)", self.stand)
        if (heute - self.stand).days > HALAL_LISTE_MAX_ALTER_TAGE:
            return HalalPruefung(symbol, UNBEKANNT, "Liste veraltet", self.stand)
        sym = symbol.upper()
        veroeff = self._v.get(sym)
        if veroeff is not None and heute < veroeff:
            return HalalPruefung(symbol, UNBEKANNT, "Quelldaten noch nicht veroeffentlicht (Look-Ahead)", self.stand)
        status, grund = self._e.get(sym, (UNBEKANNT, "nicht in Liste"))
        if status != ERLAUBT:
            status = NICHT_ERLAUBT if status == NICHT_ERLAUBT else UNBEKANNT
        return HalalPruefung(symbol, status, grund, self.stand)


class HalalHistorie:
    """Halal-Status je Stichtag aus EINZELNEN Einreichungen (EDGAR 10-K/10-Q mit Einreichungsdatum).
    Fuer Tag D zaehlt je Symbol die juengste Einreichung, die an D schon GILT (frueheestens ab dem naechsten
    Handelstag nach dem Einreichungsdatum, Z2: die meisten 10-Q/10-K kommen nach Boersenschluss, am Einreichungstag
    war der Status im Handel noch nicht bekannt), und hoechstens 120 Tage alt (gemessen ab Einreichungsdatum).
    Keine passende Einreichung = UNBEKANNT = nicht erlaubt. Das ist der Weg fuer die Zeitmaschine."""
    datiert = True

    def __init__(self, daten: list[Fundamentaldaten]):
        self._h: dict[str, list[tuple[date, str, str, date]]] = {}
        for d in daten:
            if d.veroeffentlicht is None:
                continue                      # ohne Einreichungsdatum nie verwendbar
            status, grund = bewerte(d)
            self._h.setdefault(d.symbol.upper(), []).append(
                (d.veroeffentlicht, status, grund, naechster_handelstag(d.veroeffentlicht)))
        for v in self._h.values():
            v.sort(key=lambda x: x[0])

    @property
    def stand(self):
        return None

    def pruefe(self, symbol: str, jetzt: datetime | date) -> HalalPruefung:
        heute = jetzt.date() if isinstance(jetzt, datetime) else jetzt
        kand = [x for x in self._h.get(symbol.upper(), []) if x[3] <= heute]      # gilt ab dem naechsten Handelstag (Z2)
        if not kand:
            return HalalPruefung(symbol, UNBEKANNT, "keine Einreichung bis zu diesem Tag", None)
        veroeff, status, grund, _ = kand[-1]
        if (heute - veroeff).days > HALAL_LISTE_MAX_ALTER_TAGE:
            return HalalPruefung(symbol, UNBEKANNT, "juengste Einreichung veraltet", veroeff)
        if status != ERLAUBT:
            status = NICHT_ERLAUBT if status == NICHT_ERLAUBT else UNBEKANNT
        return HalalPruefung(symbol, status, grund, veroeff)
