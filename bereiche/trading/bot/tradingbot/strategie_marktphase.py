"""Bot-Agent Marktphase: erkennt aus Tageswerten eines Referenz-Index Trend, Seitwaerts, hohe Schwankung, Crash.

Referenz ist nur eine DATENquelle (Standard "SPY" als breiter US-Markt, auch fuer 2016-2019, als SPUS noch nicht
existierte). Sie wird nie gekauft. Alle Schwellen sind feste, vorher gesetzte Werte, nicht auf Daten eingestellt.
"""
from __future__ import annotations

from dataclasses import dataclass

from .strategie_indikatoren import Tag, sma, volatilitaet

AUFWAERTS = "aufwaerts"
SEITWAERTS = "seitwaerts"
ABWAERTS = "abwaerts"
HOHE_SCHWANKUNG = "hohe_schwankung"
CRASH = "crash"
UNBEKANNT = "unbekannt"
PHASEN = (AUFWAERTS, SEITWAERTS, ABWAERTS, HOHE_SCHWANKUNG, CRASH, UNBEKANNT)


@dataclass(frozen=True)
class PhasenParameter:
    trend_lang: int = 200          # 200-Tage-Linie: verbreitete, nicht optimierte Trendgrenze
    trend_kurz: int = 50           # 50 ueber 200 bestaetigt den Trend (weniger Fehlwechsel als Kurs allein)
    vol_tage: int = 20             # ein Boersenmonat
    vol_hoch: float = 0.25         # 25 % p. a.: deutlich ueber dem langjaehrigen Mittel des US-Markts (um 15-16 %)
    vol_crash: float = 0.40        # 40 % p. a.: Niveau von Krisen (2008, 2020)
    crash_fenster: int = 10        # zwei Wochen
    crash_rueckgang: float = 0.10  # 10 % unter dem Hoch der letzten zwei Wochen = Ausverkauf


@dataclass(frozen=True)
class Marktphase:
    phase: str
    schluss: float | None = None
    sma_kurz: float | None = None
    sma_lang: float | None = None
    vol: float | None = None
    rueckgang: float | None = None
    begruendung: str = ""

    def werte(self) -> dict:
        return {"phase": self.phase, "ref_schluss": self.schluss, "ref_sma_kurz": self.sma_kurz,
                "ref_sma_lang": self.sma_lang, "ref_vol": self.vol, "ref_rueckgang": self.rueckgang}


def bestimme_marktphase(tage: list[Tag], p: PhasenParameter = PhasenParameter()) -> Marktphase:
    """Reihenfolge: Crash vor hoher Schwankung vor Trend. Zu wenig Daten = unbekannt (dann keine neuen Kaeufe)."""
    if len(tage) < max(p.trend_lang, p.vol_tage + 1, p.crash_fenster):
        return Marktphase(UNBEKANNT, begruendung=f"zu wenig Referenzdaten ({len(tage)} Tage)")
    s = [t.schluss for t in tage]
    c = s[-1]
    kurz, lang = sma(s, p.trend_kurz), sma(s, p.trend_lang)
    vol = volatilitaet(s, p.vol_tage)
    hoch = max(s[-p.crash_fenster:])
    rueck = 1 - c / hoch if hoch > 0 else 0.0
    if vol is None:
        return Marktphase(UNBEKANNT, c, kurz, lang, None, rueck, "Schwankung nicht berechenbar")
    w = dict(schluss=c, sma_kurz=kurz, sma_lang=lang, vol=vol, rueckgang=rueck)
    if vol >= p.vol_crash or rueck >= p.crash_rueckgang:
        return Marktphase(CRASH, **w, begruendung=f"Crash: Schwankung {vol:.0%}, {rueck:.1%} unter 10-Tage-Hoch")
    if vol >= p.vol_hoch:
        return Marktphase(HOHE_SCHWANKUNG, **w, begruendung=f"hohe Schwankung {vol:.0%} p. a.")
    if c > lang and kurz > lang:
        return Marktphase(AUFWAERTS, **w, begruendung="Referenz ueber 200-Tage-Linie, 50 ueber 200")
    if c < lang and kurz < lang:
        return Marktphase(ABWAERTS, **w, begruendung="Referenz unter 200-Tage-Linie, 50 unter 200")
    return Marktphase(SEITWAERTS, **w, begruendung="Trendsignale widerspruechlich")


# Was in welcher Phase erlaubt ist: (erlaubte Setups, Risiko-Faktor). Fest vorgegeben, nicht eingestellt.
# Swing: Long-only im Abwaertsmarkt und Crash hat einen schlechten Erwartungswert, dort keine neuen Kaeufe.
# Ausbrueche brauchen Trend, darum nur in Aufwaerts. Unruhige Phasen: halbes Risiko.
REGELN_SWING = {
    AUFWAERTS: (frozenset({"ruecksetzer", "ausbruch"}), 1.0),
    SEITWAERTS: (frozenset({"ruecksetzer"}), 0.5),
    HOHE_SCHWANKUNG: (frozenset({"ruecksetzer"}), 0.5),
    ABWAERTS: (frozenset(), 0.0),
    CRASH: (frozenset(), 0.0),
    UNBEKANNT: (frozenset(), 0.0),
}
# Daytrading haelt nicht ueber Nacht, haengt weniger am Trend: nur Crash/unbekannt sperren, unruhig halbes Risiko.
REGELN_DAYTRADING = {
    AUFWAERTS: (frozenset({"orb"}), 1.0),
    SEITWAERTS: (frozenset({"orb"}), 1.0),
    HOHE_SCHWANKUNG: (frozenset({"orb"}), 0.5),
    ABWAERTS: (frozenset({"orb"}), 0.5),
    CRASH: (frozenset(), 0.0),
    UNBEKANNT: (frozenset(), 0.0),
}
