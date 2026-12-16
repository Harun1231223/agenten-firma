"""Vorab registrierte Strategie-Varianten fuer T1 (KRITERIEN Abschnitt 4, "Hoechstzahl getesteter Varianten").

Jede Variante = feste Regeln + festes Einstell-Raster + festes Zielmass. Der Fingerabdruck (SHA-256 ueber Regeln
und Raster) steht in bereiche/trading/varianten-register.json. Ein Test vergleicht beide: Wer Regeln oder Raster
aendert, aendert den Fingerabdruck und muss eine NEUE Variante registrieren (zaehlt gegen die Hoechstzahl 20).

Einstell-Methode (fuer alle Varianten gleich, vor jedem Walk-Forward festgelegt):
- Im 36-Monats-Einstellfenster jeden Rasterpunkt einmal rechnen (mit allen Kosten und Limits).
- Zielmass je Punkt: Sharpe-Quote der taeglichen Kapitalrenditen nach Kosten, ohne Zins. Ungueltig (None), wenn
  der groesste Drawdown > 15 % ist oder weniger Trades als MIN_TRADES_EINSTELLFENSTER entstehen.
- Gewaehlt wird der Punkt, dessen SCHWAECHSTER Wert in der Nachbarschaft (er selbst und die direkten Nachbarn
  im Raster) am besten ist (Maximin: Plateau statt Nadelspitze, passend zu Kriterium 1.11). Ungueltige Nachbarn
  zaehlen als sehr schlecht.
- Gleichstand: naeher an der Rastermitte (Randpunkte haben unbekannte Nachbarn), dann hoeheres Mittel, dann der erste.
- Variante mit Chancen-Tabelle: danach mit dem gewaehlten Punkt die Trades des Einstellfensters sammeln,
  Tabelle bauen (ChancenTabelle.aus_trades), eingefroren im Testfenster benutzen.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
from dataclasses import dataclass, field, fields, is_dataclass, replace
from typing import Mapping

from .strategie_bewertung import ChancenTabelle
from .strategie_daytrading import DaytradingParameter, DaytradingStrategie
from .strategie_swing import SwingParameter, SwingStrategie

MIN_TRADES_EINSTELLFENSTER = {"daytrading": 300, "swing": 120}   # 500 bzw. 200 Trades in 60 Monaten, anteilig 36
HOECHSTZAHL_VARIANTEN = 20
ZIELMASS = "sharpe_taeglich_nach_kosten; ungueltig bei max_dd > 0.15 oder trades < MIN_TRADES_EINSTELLFENSTER"
AUSWAHL = "maximin_nachbarschaft; gleichstand: naeher an rastermitte, dann mittel der nachbarschaft, dann erster"

# Z8 (Festlegung vor B, 2026-12-16, STRATEGIE-T1.md Abschnitt 8): Einstellfenster mit Luecken im Halal-Universum
# (F1-F3, erste erlaubte Aktie 2018-07-19) verlangen die Mindestzahl ANTEILIG, also dieselbe Trade-Rate je Handelstag
# mit Daten wie ein volles Fenster. anteil = Handelstage im Einstellfenster mit mindestens einer handelbaren Aktie
# (Halal erlaubt UND im Universum) / alle Handelstage des Einstellfensters. Unter MIN_ANTEIL_EINSTELLFENSTER gibt es
# keine gueltige Einstellung (Fenster = Bargeld). Gilt fuer alle Fenster und Varianten gleich. Die Basiswerte oben
# (und damit die Fingerabdruecke) bleiben unveraendert.
MIN_ANTEIL_EINSTELLFENSTER = 0.25            # entspricht 9 von 36 Monaten


def min_trades_einstellen(haltedauer: str, anteil: float) -> int | None:
    """Mindestzahl Trades fuer ein Einstellfenster, in dem nur der Anteil `anteil` der Handelstage Daten hat.
    Aufgerundet (nie lockerer als die exakte Rate). None = Fenster hat zu wenig Daten fuer jede Einstellung."""
    if not 0.0 <= anteil <= 1.0 or math.isnan(anteil):
        raise ValueError("anteil muss zwischen 0 und 1 liegen")
    if anteil < MIN_ANTEIL_EINSTELLFENSTER:
        return None
    return math.ceil(MIN_TRADES_EINSTELLFENSTER[haltedauer] * anteil - 1e-9)


@dataclass(frozen=True)
class Variante:
    id: str
    haltedauer: str                                   # "daytrading" | "swing"
    titel: str
    parameter: object                                 # SwingParameter | DaytradingParameter (Grundwerte)
    raster: Mapping[str, tuple] = field(default_factory=dict)
    chancen_tabelle: bool = False

    def __post_init__(self):
        if self.haltedauer not in ("daytrading", "swing"):
            raise ValueError("haltedauer")
        for k, werte in self.raster.items():
            if k not in {f.name for f in fields(self.parameter)}:
                raise ValueError(f"Rasterparameter {k} unbekannt")
            if getattr(self.parameter, k) not in werte:
                raise ValueError(f"Grundwert von {k} muss im Raster liegen")

    def beschreibung(self) -> dict:
        return {"id": self.id, "haltedauer": self.haltedauer, "parameter": _plain(self.parameter),
                "raster": {k: list(v) for k, v in self.raster.items()}, "chancen_tabelle": self.chancen_tabelle,
                "zielmass": ZIELMASS, "auswahl": AUSWAHL,
                "min_trades_einstellfenster": MIN_TRADES_EINSTELLFENSTER[self.haltedauer]}

    def fingerabdruck(self) -> str:
        text = json.dumps(self.beschreibung(), sort_keys=True, ensure_ascii=True)
        return hashlib.sha256(text.encode("ascii")).hexdigest()

    def rasterpunkte(self) -> list[dict]:
        namen = list(self.raster)
        return [dict(zip(namen, werte)) for werte in itertools.product(*(self.raster[n] for n in namen))]

    def baue(self, einstellung: Mapping | None = None, termine=None, chancen: ChancenTabelle | None = None):
        """Strategie mit einem Rasterpunkt. Nur Rasterparameter mit Rasterwerten sind erlaubt."""
        einstellung = dict(einstellung or {})
        for k, v in einstellung.items():
            if k not in self.raster:
                raise ValueError(f"{k} ist kein Rasterparameter von {self.id}")
            if v not in self.raster[k]:
                raise ValueError(f"{k}={v!r} liegt nicht im Raster {self.raster[k]}")
        if chancen is not None and not self.chancen_tabelle:
            raise ValueError(f"{self.id} ist ohne Chancen-Tabelle registriert")
        p = replace(self.parameter, **einstellung)
        name = f"{self.id}:" + ",".join(f"{k}={einstellung[k]}" for k in sorted(einstellung))
        if self.haltedauer == "swing":
            return SwingStrategie(p, termine=termine, chancen=chancen, name=name)
        return DaytradingStrategie(p, termine=termine, chancen=chancen, name=name)


def _plain(x):
    if is_dataclass(x):
        return {f.name: _plain(getattr(x, f.name)) for f in fields(x)}
    if isinstance(x, (tuple, list)):
        return [_plain(v) for v in x]
    if isinstance(x, frozenset):
        return sorted(x)
    return x


def waehle_einstellung(raster: Mapping[str, tuple], bewertung: Mapping[tuple, float | None]) -> dict:
    """Plateau-Auswahl. `bewertung`: Schluessel = Tupel der Werte in Reihenfolge der Rasterparameter."""
    namen = list(raster)
    stufen = [len(raster[n]) for n in namen]
    schlecht = -1e9
    def wert(idx):
        v = bewertung.get(tuple(raster[n][i] for n, i in zip(namen, idx)))
        return schlecht if v is None else v
    bester = None
    for idx in itertools.product(*(range(s) for s in stufen)):
        if bewertung.get(tuple(raster[n][i] for n, i in zip(namen, idx))) is None:
            continue
        nachbarn = [idx]
        for d in range(len(idx)):
            for schritt in (-1, 1):
                j = list(idx)
                j[d] += schritt
                if 0 <= j[d] < stufen[d]:
                    nachbarn.append(tuple(j))
        werte = [wert(n) for n in nachbarn]
        mitte = sum(abs(i - (s - 1) / 2) for i, s in zip(idx, stufen))
        kand = (min(werte), -mitte, sum(werte) / len(werte))
        if bester is None or kand > bester[0]:
            bester = (kand, idx)
    if bester is None:
        raise ValueError("kein gueltiger Rasterpunkt (alle ungueltig): Variante im Fenster nicht handelbar")
    return {n: raster[n][i] for n, i in zip(namen, bester[1])}


_SW = SwingParameter
_DT = DaytradingParameter

VARIANTEN: dict[str, Variante] = {v.id: v for v in (
    Variante("S01", "swing", "Ruecksetzer im Aufwaertstrend, mit Marktphase",
             _SW(setups=("ruecksetzer",)), {"rsi_schwelle": (5.0, 10.0, 15.0), "stop_atr": (2.5, 3.0, 3.5)}),
    Variante("S02", "swing", "Ausbruch 50-Tage-Hoch mit Trend, mit Marktphase",
             _SW(setups=("ausbruch",)), {"ausbruch_tage": (20, 50, 100), "stop_atr": (2.5, 3.0, 3.5)}),
    Variante("S03", "swing", "Ruecksetzer + Ausbruch, Rangfolge ueber Chancen-Tabelle, mit Marktphase",
             _SW(setups=("ruecksetzer", "ausbruch")), {"stop_atr": (2.5, 3.0, 3.5)}, chancen_tabelle=True),
    Variante("S04", "swing", "wie S01 ohne Marktphasenfilter (Gegenprobe: bringt der Filter etwas?)",
             _SW(setups=("ruecksetzer",), marktphase_filter=False),
             {"rsi_schwelle": (5.0, 10.0, 15.0), "stop_atr": (2.5, 3.0, 3.5)}),
    Variante("S05", "swing", "wie S02 ohne Marktphasenfilter (Gegenprobe)",
             _SW(setups=("ausbruch",), marktphase_filter=False),
             {"ausbruch_tage": (20, 50, 100), "stop_atr": (2.5, 3.0, 3.5)}),
    Variante("D01", "daytrading", "Eroeffnungsspannen-Ausbruch, mit Marktphase und Kostenhuerde",
             _DT(), {"or_minuten": (5, 15, 30)}),
    Variante("D02", "daytrading", "wie D01 ohne Marktphasenfilter (Gegenprobe)",
             _DT(marktphase_filter=False), {"or_minuten": (5, 15, 30)}),
    Variante("D03", "daytrading", "wie D01 ohne Kostenhuerde (mehr Trades, Kosten werden trotzdem voll berechnet)",
             _DT(max_kostenanteil=0.0), {"or_minuten": (5, 15, 30)}),
)}
