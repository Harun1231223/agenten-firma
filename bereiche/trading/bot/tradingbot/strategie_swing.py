"""Swing-Strategie (Haltedauer >= 1 Handelstag), Tagesbalken. Entscheidung nach Boersenschluss von Tag D,
Ausfuehrung durch die Engine zur Eroeffnung des naechsten Handelstags.

Zwei Setups (Bot-Agent Scanner sucht beide in allen uebergebenen Aktien):
- "ruecksetzer": kurzer Ruecksetzer im langfristigen Aufwaertstrend (Schluss ueber 200-Tage-Linie, RSI(2) tief).
  Ziel: Rueckkehr ueber die 5-Tage-Linie. Zeitstopp nach 10 Handelstagen.
- "ausbruch": neues 50-Tage-Schlusshoch im Aufwaertstrend (50 ueber 200). Ausstieg ueber nachgezogenen Stop
  (hoechster Schluss seit Einstieg minus k x ATR, auf Schlusskurs-Basis).

Fester Anfangs-Stop fuer beide: Schluss minus k x ATR(14). Er liegt als Stop-Order im Simulator. Nachziehen und
Ziel laufen ueber Verkaufs-Signale (Schlusskurs-Basis, Ausfuehrung zur naechsten Eroeffnung).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time

from .daten import Balken
from .strategie import Kontext, PositionsSicht, Signal
from .strategie_bewertung import (ChancenTabelle, Kandidat, KostenAnnahme, kosten_ok, rangfolge,
                                  schaetze_positionswert)
from .strategie_indikatoren import Tag, abgeschlossene_tage, atr, rsi, sma, umsatz_schnitt
from .strategie_marktphase import REGELN_SWING, UNBEKANNT, Marktphase, PhasenParameter, bestimme_marktphase
from .strategie_nachrichten import PAUSE, NachrichtenLage, NachrichtenParameter, lage_swing
from .zeit import ist_handelstag, naechster_handelstag, schluss_et, vorheriger_handelstag, zu_et

SETUPS_SWING = ("ruecksetzer", "ausbruch")


@dataclass(frozen=True)
class SwingParameter:
    setups: tuple[str, ...] = ("ruecksetzer",)   # Reihenfolge = Vorrang ohne Chancen-Tabelle
    marktphase_filter: bool = True
    referenz: str = "SPY"                         # nur Daten, wird nie gekauft
    atr_tage: int = 14                            # Standard nach Wilder, gleiche Laenge wie die Engine
    stop_atr: float = 3.0                         # Anfangs-Stop und Nachzieh-Abstand in ATR
    trend_tage: int = 200                         # langfristiger Trend
    trend_kurz: int = 50
    rsi_laenge: int = 2                           # sehr kurzer RSI misst Ueberverkauft-Sein ueber 1-3 Tage
    rsi_schwelle: float = 10.0
    ziel_sma: int = 5                             # Ruecksetzer-Ziel: zurueck ueber die 5-Tage-Linie
    max_haltetage: int = 10                       # Ruecksetzer, der nach 2 Wochen nicht dreht, ist gescheitert
    ausbruch_tage: int = 50
    momentum_tage: int = 126                      # Halbjahres-Momentum fuer die Rangfolge der Ausbrueche
    min_kurs: float = 5.0                         # Kopie KRITERIEN Abschnitt 2 (Test haelt gleich)
    min_umsatz: float = 10_000_000.0
    umsatz_tage: int = 20
    max_kostenanteil: float = 0.25                # Kosten duerfen hoechstens ein Viertel der erwarteten Bewegung fressen
    kosten: KostenAnnahme = field(default_factory=lambda: KostenAnnahme(slippage_bp=5.0))
    phasen: PhasenParameter = field(default_factory=PhasenParameter)
    nachrichten: NachrichtenParameter = field(default_factory=NachrichtenParameter)

    def __post_init__(self):
        if not self.setups or any(s not in SETUPS_SWING for s in self.setups):
            raise ValueError(f"Setups nur aus {SETUPS_SWING}")
        if self.stop_atr < 1.0:
            raise ValueError("stop_atr < 1 widerspricht dem Mindest-Stop (1 x ATR) aus KRITERIEN")

    @property
    def rueckblick(self) -> int:
        return max(self.trend_tage, self.momentum_tage + 1, self.ausbruch_tage + 1, self.atr_tage + 1,
                   self.umsatz_tage, self.phasen.trend_lang) + 5


@dataclass(frozen=True)
class SwingLage:
    signal_tag: date | None
    marktphase: Marktphase
    nachrichten: NachrichtenLage
    erlaubte_setups: frozenset[str]
    risiko_faktor: float

    @property
    def kaeufe_erlaubt(self) -> bool:
        return bool(self.erlaubte_setups) and self.risiko_faktor > 0 and self.nachrichten.status != PAUSE


def letzter_abgeschlossener_handelstag(jetzt: datetime) -> date:
    j = zu_et(jetzt)
    d = j.date()
    if ist_handelstag(d) and j.time() >= time(*schluss_et(d)):
        return d
    return vorheriger_handelstag(d)


class SwingStrategie:
    def __init__(self, p: SwingParameter = SwingParameter(), termine=None, chancen: ChancenTabelle | None = None,
                 name: str = "swing"):
        self.p, self.termine, self.chancen, self.name = p, termine, chancen, name

    # ---- Lage (Marktphase + Nachrichten) ----
    def lage(self, jetzt: datetime, historie: dict[str, list[Balken]]) -> SwingLage:
        p = self.p
        tag = letzter_abgeschlossener_handelstag(jetzt)
        ref = abgeschlossene_tage(historie.get(p.referenz.upper(), historie.get(p.referenz, [])), jetzt,
                                  p.rueckblick)
        if ref and ref[-1].tag == tag:
            phase = bestimme_marktphase(ref, p.phasen)
        else:
            phase = Marktphase(UNBEKANNT, begruendung=f"Referenz {p.referenz} ohne Schlusskurs vom {tag}")
        nachr = lage_swing(ref if (ref and ref[-1].tag == tag) else [], self.termine, naechster_handelstag(tag),
                           p.nachrichten, signal_tag=tag)
        if p.marktphase_filter:
            erlaubt, faktor = REGELN_SWING[phase.phase]
            erlaubt = erlaubt & frozenset(p.setups)
        else:
            erlaubt, faktor = frozenset(p.setups), 1.0
        return SwingLage(tag, phase, nachr, erlaubt, faktor * nachr.risiko_faktor)

    # ---- Hauptaufruf ----
    def signale(self, jetzt: datetime, historie: dict[str, list[Balken]], kontext: Kontext | None = None) -> list[Signal]:
        k = kontext or Kontext()
        lage = self.lage(jetzt, historie)
        aus = self._ausstiege(jetzt, historie, k.positionen, lage)
        if not lage.kaeufe_erlaubt or (k.freie_plaetze is not None and k.freie_plaetze <= 0):
            return aus
        kandidaten = []
        ref = self.p.referenz.upper()
        for sym in sorted(historie):
            s = sym.upper()
            if s == ref or s in k.positionen or (k.handelbar is not None and s not in k.handelbar):
                continue
            kd = self._kandidat(s, historie[sym], jetzt, lage, k)
            if kd is not None:
                kandidaten.append(kd)
        sortiert = rangfolge(kandidaten, lage.marktphase.phase, self.chancen, self.p.setups)
        if k.freie_plaetze is not None:
            sortiert = sortiert[:k.freie_plaetze]
        basis = {"strategie": self.name, "variante": "swing", **lage.marktphase.werte(), **lage.nachrichten.werte(),
                 "phasen_faktor": lage.risiko_faktor}
        for rang, (kd, erw) in enumerate(sortiert, 1):
            w = {**basis, **kd.werte, "setup": kd.setup, "score": round(kd.score, 6), "rang": rang,
                 "kosten_anteil": round(kd.kosten_anteil, 6), "erwartete_bewegung": round(kd.erwartete_bewegung, 6),
                 "erwartung_r": erw, "signal_tag": str(lage.signal_tag)}
            aus.append(Signal(kd.symbol, "kauf", stop=kd.stop, atr=kd.atr, begruendung=kd.begruendung, werte=w,
                              kurs=kd.kurs, risiko_faktor=lage.risiko_faktor, setup=kd.setup, rang=rang))
        return aus

    # ---- Einstieg ----
    def _tage(self, balken, jetzt, tag) -> list[Tag] | None:
        tage = abgeschlossene_tage(balken, jetzt, self.p.rueckblick)
        if not tage or tage[-1].tag != tag:      # kein frischer Schlusskurs: nicht auf alten Kursen handeln
            return None
        return tage

    def _kandidat(self, sym: str, balken, jetzt, lage: SwingLage, k: Kontext) -> Kandidat | None:
        p = self.p
        tage = self._tage(balken, jetzt, lage.signal_tag)
        if tage is None or len(tage) < p.rueckblick - 5:
            return None
        s = [t.schluss for t in tage]
        c = s[-1]
        a = atr(tage, p.atr_tage)
        umsatz = umsatz_schnitt(tage, p.umsatz_tage)
        if c < p.min_kurs or a is None or a <= 0 or umsatz is None or umsatz < p.min_umsatz:
            return None
        lang = sma(s, p.trend_tage)
        if lang is None or c <= lang:
            return None                           # beide Setups nur im Aufwaertstrend der Aktie
        for setup in p.setups:
            if setup not in lage.erlaubte_setups:
                continue
            kd = self._ruecksetzer(sym, s, c, a, lang, umsatz) if setup == "ruecksetzer" \
                else self._ausbruch(sym, s, c, a, lang, umsatz)
            if kd is None:
                continue
            setup_, score, stop, bewegung, werte, text = kd
            pw = schaetze_positionswert(c, c - stop, a, k.kapital, k.risiko_pro_trade, k.max_positionsanteil)
            pw *= max(lage.risiko_faktor, 1e-9)
            kosten = p.kosten.rundreise_anteil(c, pw)
            if not kosten_ok(kosten, bewegung, p.max_kostenanteil):
                continue
            return Kandidat(sym, setup_, score, c, stop, a, kosten, bewegung, werte, text)
        return None

    def _ruecksetzer(self, sym, s, c, a, lang, umsatz):
        p = self.p
        r = rsi(s, p.rsi_laenge)
        ziel = sma(s, p.ziel_sma)
        if r is None or ziel is None or r >= p.rsi_schwelle or ziel <= c:
            return None
        stop = c - p.stop_atr * a
        if stop <= 0:
            return None
        werte = {"schluss": c, "atr": a, "sma_trend": lang, "rsi": r, "ziel_sma": ziel, "stop": stop,
                 "umsatz_20": umsatz}
        text = (f"Swing Ruecksetzer {sym}: RSI({p.rsi_laenge}) {r:.1f} < {p.rsi_schwelle:g}, Schluss {c:.2f} ueber "
                f"{p.trend_tage}-Tage-Linie {lang:.2f}, Ziel {p.ziel_sma}-Tage-Linie {ziel:.2f}, "
                f"Stop {stop:.2f} ({p.stop_atr:g} x ATR {a:.2f})")
        return "ruecksetzer", (ziel - c) / a, stop, (ziel - c) / c, werte, text

    def _ausbruch(self, sym, s, c, a, lang, umsatz):
        p = self.p
        kurz = sma(s, p.trend_kurz)
        vorher = s[-p.ausbruch_tage - 1:-1]
        if kurz is None or kurz <= lang or len(vorher) < p.ausbruch_tage or c <= max(vorher):
            return None
        if len(s) < p.momentum_tage + 1 or s[-p.momentum_tage - 1] <= 0:
            return None
        mom = c / s[-p.momentum_tage - 1] - 1
        stop = c - p.stop_atr * a
        if stop <= 0:
            return None
        werte = {"schluss": c, "atr": a, "sma_trend": lang, "sma_kurz": kurz, "hoch_vorher": max(vorher),
                 "momentum": mom, "stop": stop, "umsatz_20": umsatz}
        text = (f"Swing Ausbruch {sym}: Schluss {c:.2f} ueber {p.ausbruch_tage}-Tage-Hoch {max(vorher):.2f}, "
                f"Trend 50>200, Momentum {mom:.1%}, Stop {stop:.2f} ({p.stop_atr:g} x ATR {a:.2f})")
        return "ausbruch", mom / (a / c), stop, p.stop_atr * a / c, werte, text

    # ---- Ausstieg ----
    def _ausstiege(self, jetzt, historie, positionen: dict[str, PositionsSicht], lage: SwingLage) -> list[Signal]:
        p = self.p
        aus = []
        for sym in sorted(positionen):
            offen = positionen[sym]
            balken = historie.get(sym) or historie.get(sym.upper()) or []
            tage = self._tage(balken, jetzt, lage.signal_tag)
            if tage is None:
                continue                          # keine frischen Daten: der Anfangs-Stop im Simulator schuetzt
            einstieg_tag = zu_et(offen.einstiegszeit).date()
            seit = [t for t in tage if t.tag >= einstieg_tag]
            gehalten = len([t for t in seit if t.tag > einstieg_tag])
            if gehalten < 1:
                continue                          # Swing: mindestens 1 Handelstag halten
            s = [t.schluss for t in tage]
            c = s[-1]
            a = atr(tage, p.atr_tage)
            grund, werte = None, {"schluss": c, "atr": a, "gehalten_tage": gehalten, "einstieg": offen.einstiegskurs}
            if offen.setup == "ruecksetzer":
                ziel = sma(s, p.ziel_sma)
                werte["ziel_sma"] = ziel
                if ziel is not None and c > ziel:
                    grund = f"Ziel: Schluss {c:.2f} ueber {p.ziel_sma}-Tage-Linie {ziel:.2f}"
                elif gehalten >= p.max_haltetage:
                    grund = f"Zeitstopp nach {gehalten} Handelstagen"
            else:                                 # "ausbruch" und unbekanntes Setup: nachgezogener Stop
                if a is not None and seit:
                    hoch = max(t.schluss for t in seit)
                    linie = hoch - p.stop_atr * a
                    werte.update(hoechster_schluss=hoch, nachzieh_linie=linie)
                    if c < linie:
                        grund = (f"Nachzieh-Stop: Schluss {c:.2f} unter {linie:.2f} "
                                 f"(Hoch {hoch:.2f} - {p.stop_atr:g} x ATR {a:.2f})")
            if grund:
                w = {"strategie": self.name, "variante": "swing", "setup": offen.setup, "ausstieg": grund, **werte,
                     **lage.marktphase.werte()}
                aus.append(Signal(sym.upper(), "verkauf", begruendung=f"Swing Ausstieg {sym}: {grund}", werte=w,
                                  kurs=c, setup=offen.setup))
        return aus
