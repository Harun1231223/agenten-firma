"""Aktienliste zu jedem Tag, EINSCHLIESSLICH spaeter delisteter Firmen (Survivorship, KRITERIEN Abschnitt 4).

Datenformat (JSON-Datei oder Liste von Dicts), eine Zeile je Wertpapier:
  {"symbol": "ABCD", "cik": 123456, "name": "...", "sic": "7372", "boerse": "NASDAQ",
   "erste_notierung": "2012-05-18", "letzte_notierung": "2019-03-29" | null}
`letzte_notierung` leer = heute noch notiert. Die Datei liegt unter D:\\Firma\\trading-daten\\ (nicht im Repo).

Quellen (kostenlos), siehe Bericht MAENGEL-BEHOBEN: (1) SEC EDGAR: vierteljaehrliche Formularindizes
(www.sec.gov/Archives/edgar/full-index) und Form 25 (Delisting-Mitteilung) liefern Firmen mit Boerse und Datum,
auch spaeter verschwundene; (2) Alpaca `GET /v2/assets?status=inactive` (braucht das Paper-Konto, das Harun anlegt)
zeigt, welche Symbole frueher handelbar waren. Ob fuer delistete Firmen Kurshistorie vorliegt, ist offen.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date


class UniversumFehler(Exception):
    pass


@dataclass(frozen=True)
class Wertpapier:
    symbol: str
    cik: str | None
    name: str
    sic: str | None
    boerse: str | None
    erste_notierung: date
    letzte_notierung: date | None

    def aktiv_am(self, tag: date) -> bool:
        return self.erste_notierung <= tag and (self.letzte_notierung is None or tag <= self.letzte_notierung)


class Universum:
    def __init__(self, papiere: list[Wertpapier]):
        self.papiere = list(papiere)

    @classmethod
    def aus_dicts(cls, zeilen: list[dict]) -> "Universum":
        ps = []
        for z in zeilen:
            try:
                ps.append(Wertpapier(
                    symbol=str(z["symbol"]).upper(), cik=(str(z["cik"]) if z.get("cik") else None),
                    name=z.get("name", ""), sic=(str(z["sic"]) if z.get("sic") else None), boerse=z.get("boerse"),
                    erste_notierung=date.fromisoformat(z["erste_notierung"]),
                    letzte_notierung=(date.fromisoformat(z["letzte_notierung"]) if z.get("letzte_notierung") else None)))
            except (KeyError, ValueError, TypeError) as e:
                raise UniversumFehler(f"ungueltige Zeile {z!r}: {type(e).__name__}") from None
        return cls(ps)

    @classmethod
    def laden(cls, pfad) -> "Universum":
        try:
            with open(pfad, encoding="utf-8") as f:
                return cls.aus_dicts(json.load(f))
        except UniversumFehler:
            raise
        except Exception as e:
            raise UniversumFehler(f"Aktienliste nicht lesbar: {type(e).__name__}") from None

    def am(self, tag: date) -> list[Wertpapier]:
        """Alle Papiere, die an diesem Tag notiert waren (auch heute nicht mehr existierende)."""
        return [p for p in self.papiere if p.aktiv_am(tag)]

    def anteil_ohne_kursdaten(self, tag: date, symbole_mit_kursdaten: set[str]) -> float:
        """KRITERIEN: Anteil der damaligen Aktien ohne Kursdaten. Ueber 5 %: Strafrechnung (-50 % zum letzten Kurs)."""
        damals = self.am(tag)
        if not damals:
            return 0.0
        fehlt = [p for p in damals if p.symbol not in {s.upper() for s in symbole_mit_kursdaten}]
        return len(fehlt) / len(damals)

    def delistet_bis(self, tag: date) -> list[Wertpapier]:
        return [p for p in self.papiere if p.letzte_notierung is not None and p.letzte_notierung < tag]
