"""Daytrading-Strategie: Ausbruch aus der Eroeffnungsspanne (Opening Range Breakout, nur Long), Minutenbalken.

Regeln (Setup "orb"):
- Eroeffnungsspanne = Hoch/Tief der ersten `or_minuten` Minuten ab 9:30 ET. Sie muss "positiv" sein
  (Schluss der Spanne ueber ihrer Eroeffnung): Kaeufer haben den Tag eroeffnet.
- Einstieg: ein abgeschlossener Minutenbalken schliesst ueber dem Hoch der Spanne, zwischen Ende der Spanne und
  `einstieg_bis` (11:30 ET). Ausfuehrung durch die Engine zur Eroeffnung des naechsten Minutenbalkens.
- Stop: Tief der Spanne (Struktur-Stop). Das Risiko-Modul rechnet mit mindestens 1 x Tages-ATR.
- Ausstieg: Stop oder Zwangsschluss 15:50 ET (macht die Engine). Kein Ziel, kein Nachziehen (einfach, wenige
  Parameter; Gewinner laufen bis zum Tagesende).
- Tageswerte (ATR, Umsatz, Vortagesschluss) nur aus Tagen VOR heute (KRITERIEN Abschnitt 4).
- Pro Aktie hoechstens ein Signal pro Tag.

Erwarteter Vertrag fuer `historie[symbol]`: Tagesbalken der Vortage (mind. 25) plus Minutenbalken des laufenden
Tages bis `jetzt`. Minutenbalken der Vortage gehen auch, sind aber langsam.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta

from .daten import Balken
from .strategie import Kontext, Signal
from .strategie_bewertung import ChancenTabelle, Kandidat, KostenAnnahme, kosten_ok, rangfolge, schaetze_positionswert
from .strategie_indikatoren import Tag, abgeschlossene_tage, atr, heutige_minuten, umsatz_schnitt
from .strategie_marktphase import (REGELN_DAYTRADING, UNBEKANNT, Marktphase, PhasenParameter,
                                   bestimme_marktphase)
from .strategie_nachrichten import PAUSE, NachrichtenLage, NachrichtenParameter, lage_daytrading
from .zeit import ist_handelstag, vorheriger_handelstag, zu_et

OEFFNUNG = time(9, 30)


@dataclass(frozen=True)
class DaytradingParameter:
    or_minuten: int = 15                     # Spanne: lang genug gegen Rauschen in IEX-Minuten, frueh genug fuer den Tag
    einstieg_bis: tuple[int, int] = (11, 30) # spaete Ausbrueche haben weniger Tag uebrig, um Kosten zu verdienen
    marktphase_filter: bool = True
    referenz: str = "SPY"                    # nur Daten, wird nie gekauft
    atr_tage: int = 14
    min_kurs: float = 5.0                    # Kopie KRITERIEN Abschnitt 2 (Test haelt gleich)
    min_umsatz: float = 10_000_000.0
    umsatz_tage: int = 20
    erwartete_bewegung_atr: float = 0.5      # grobe Groessenordnung einer Tagesbewegung nach dem Ausbruch [Annahme]
    max_kostenanteil: float = 0.25           # 0 = Kostenhuerde aus (nur als registrierte Variante)
    or_min_abdeckung: float = 0.8            # fehlen mehr als 20 % der Minuten in der Spanne: Aktie heute auslassen
    max_alter_minuten: int = 2               # letzter Balken aelter: keine Entscheidung auf alten Kursen
    kosten: KostenAnnahme = field(default_factory=lambda: KostenAnnahme(slippage_bp=10.0))
    phasen: PhasenParameter = field(default_factory=PhasenParameter)
    nachrichten: NachrichtenParameter = field(default_factory=NachrichtenParameter)

    def __post_init__(self):
        if not 1 <= self.or_minuten <= 60:
            raise ValueError("or_minuten 1..60")

    @property
    def rueckblick(self) -> int:
        return max(self.atr_tage + 1, self.umsatz_tage, self.phasen.trend_lang) + 5


@dataclass(frozen=True)
class _Vortag:
    schluss: float
    atr: float
    umsatz: float


@dataclass(frozen=True)
class _Spanne:
    hoch: float
    tief: float
    eroeffnung: float
    schluss: float
    balken: int


@dataclass(frozen=True)
class DaytradingLage:
    tag: date
    marktphase: Marktphase
    nachrichten: NachrichtenLage
    erlaubt: bool
    risiko_faktor: float

    @property
    def kaeufe_erlaubt(self) -> bool:
        return self.erlaubt and self.risiko_faktor > 0 and self.nachrichten.status != PAUSE


class DaytradingStrategie:
    def __init__(self, p: DaytradingParameter = DaytradingParameter(), termine=None,
                 chancen: ChancenTabelle | None = None, name: str = "daytrading"):
        self.p, self.termine, self.chancen, self.name = p, termine, chancen, name
        self._tag: date | None = None
        self._vortage: dict[str, _Vortag | None] = {}
        self._spannen: dict[str, _Spanne | None] = {}
        self._gesignalt: set[str] = set()
        self._phase: Marktphase | None = None
        self._ref_vortage: list[Tag] = []

    # ---- Tageswechsel und Caches (nur Daten vor heute) ----
    def _neuer_tag(self, heute: date, jetzt: datetime, historie) -> None:
        if self._tag == heute:
            return
        self._tag = heute
        self._vortage, self._spannen, self._gesignalt = {}, {}, set()
        p = self.p
        ref = historie.get(p.referenz.upper(), historie.get(p.referenz, []))
        self._ref_vortage = abgeschlossene_tage(ref, jetzt, p.rueckblick, vor_tag=heute)
        if self._ref_vortage and self._ref_vortage[-1].tag == vorheriger_handelstag(heute):
            self._phase = bestimme_marktphase(self._ref_vortage, p.phasen)
        else:
            self._phase = Marktphase(UNBEKANNT, begruendung="Referenz ohne Vortagesschluss")

    def _vortag(self, sym: str, balken, jetzt, heute) -> _Vortag | None:
        if sym in self._vortage:
            return self._vortage[sym]
        p = self.p
        tage = abgeschlossene_tage(balken, jetzt, max(p.atr_tage + 1, p.umsatz_tage) + 2, vor_tag=heute)
        v = None
        if tage and tage[-1].tag == vorheriger_handelstag(heute):
            a = atr(tage, p.atr_tage)
            u = umsatz_schnitt(tage, p.umsatz_tage)
            if a is not None and a > 0 and u is not None:
                v = _Vortag(tage[-1].schluss, a, u)
        self._vortage[sym] = v
        return v

    def _spanne(self, sym: str, balken, jetzt, heute) -> _Spanne | None:
        if sym in self._spannen:
            return self._spannen[sym]
        p = self.p
        ende = (datetime.combine(heute, OEFFNUNG) + timedelta(minutes=p.or_minuten)).time()
        drin = [b for b in heutige_minuten(balken, jetzt) if OEFFNUNG <= zu_et(b.zeit).time() < ende]
        s = None
        if len(drin) >= math.ceil(p.or_min_abdeckung * p.or_minuten):
            s = _Spanne(max(b.hoch for b in drin), min(b.tief for b in drin), drin[0].eroeffnung, drin[-1].schluss,
                        len(drin))
        self._spannen[sym] = s
        return s

    def lage(self, jetzt: datetime, historie: dict[str, list[Balken]]) -> DaytradingLage:
        p = self.p
        heute = zu_et(jetzt).date()
        self._neuer_tag(heute, jetzt, historie)
        ref = historie.get(p.referenz.upper(), historie.get(p.referenz, []))
        nachr = lage_daytrading(self._ref_vortage, heute_minuten_ref(ref, jetzt), self.termine, heute, p.nachrichten,
                                uhr=zu_et(jetzt).time())
        if p.marktphase_filter:
            setups, faktor = REGELN_DAYTRADING[self._phase.phase]
            erlaubt = "orb" in setups
        else:
            erlaubt, faktor = True, 1.0
        return DaytradingLage(heute, self._phase, nachr, erlaubt, faktor * nachr.risiko_faktor)

    # ---- Hauptaufruf ----
    def signale(self, jetzt: datetime, historie: dict[str, list[Balken]], kontext: Kontext | None = None) -> list[Signal]:
        k = kontext or Kontext()
        p = self.p
        j = zu_et(jetzt)
        heute = j.date()
        if not ist_handelstag(heute):
            return []
        ende_spanne = (datetime.combine(heute, OEFFNUNG) + timedelta(minutes=p.or_minuten)).time()
        bis = time(*p.einstieg_bis)
        if j.time() <= ende_spanne or j.time() > bis:
            return []                                   # Spanne noch offen oder Einstiegsfenster vorbei
        lage = self.lage(jetzt, historie)
        if not lage.kaeufe_erlaubt or (k.freie_plaetze is not None and k.freie_plaetze <= 0):
            return []
        ref = p.referenz.upper()
        kandidaten = []
        for sym in sorted(historie):
            s = sym.upper()
            if s == ref or s in self._gesignalt or s in k.positionen \
                    or (k.handelbar is not None and s not in k.handelbar):
                continue
            kd = self._kandidat(s, historie[sym], jetzt, heute, ende_spanne, bis, lage, k)
            if kd is not None:
                kandidaten.append(kd)
        sortiert = rangfolge(kandidaten, lage.marktphase.phase, self.chancen, ("orb",))
        if k.freie_plaetze is not None:
            sortiert = sortiert[:k.freie_plaetze]
        basis = {"strategie": self.name, "variante": "daytrading", **lage.marktphase.werte(),
                 **lage.nachrichten.werte(), "phasen_faktor": lage.risiko_faktor}
        aus = []
        for rang, (kd, erw) in enumerate(sortiert, 1):
            self._gesignalt.add(kd.symbol)
            w = {**basis, **kd.werte, "setup": kd.setup, "score": round(kd.score, 6), "rang": rang,
                 "kosten_anteil": round(kd.kosten_anteil, 6), "erwartete_bewegung": round(kd.erwartete_bewegung, 6),
                 "erwartung_r": erw}
            aus.append(Signal(kd.symbol, "kauf", stop=kd.stop, atr=kd.atr, begruendung=kd.begruendung, werte=w,
                              kurs=kd.kurs, risiko_faktor=lage.risiko_faktor, setup=kd.setup, rang=rang))
        return aus

    def _kandidat(self, sym, balken, jetzt, heute, ende_spanne, bis, lage: DaytradingLage, k: Kontext):
        p = self.p
        letzter = _letzter_abgeschlossener(balken, jetzt)
        if letzter is None:
            return None
        t = zu_et(letzter.zeit)
        if t.date() != heute or not (ende_spanne <= t.time() < bis):
            return None
        if letzter.zeit + timedelta(minutes=letzter.dauer_min) < jetzt - timedelta(minutes=p.max_alter_minuten):
            return None
        sp = self._spanne(sym, balken, jetzt, heute)
        if sp is None or sp.schluss <= sp.eroeffnung or letzter.schluss <= sp.hoch:
            return None
        v = self._vortag(sym, balken, jetzt, heute)
        if v is None or v.schluss < p.min_kurs or v.umsatz < p.min_umsatz:
            return None
        c = letzter.schluss
        if c < p.min_kurs or not sp.tief < c:
            return None
        stop = sp.tief
        bewegung = p.erwartete_bewegung_atr * v.atr / c
        pw = schaetze_positionswert(c, c - stop, v.atr, k.kapital, k.risiko_pro_trade, k.max_positionsanteil)
        pw *= max(lage.risiko_faktor, 1e-9)
        kosten = p.kosten.rundreise_anteil(c, pw)
        if not kosten_ok(kosten, bewegung, p.max_kostenanteil):
            return None
        score = (sp.schluss - v.schluss) / v.atr
        werte = {"schluss": c, "spanne_hoch": sp.hoch, "spanne_tief": sp.tief, "spanne_eroeffnung": sp.eroeffnung,
                 "spanne_schluss": sp.schluss, "spanne_balken": sp.balken, "vortag_schluss": v.schluss,
                 "atr_vortag": v.atr, "umsatz_20": v.umsatz, "stop": stop, "balken_zeit": letzter.zeit.isoformat()}
        text = (f"Daytrading ORB {sym}: Minutenschluss {c:.2f} ueber {p.or_minuten}-Min-Spanne {sp.hoch:.2f}, "
                f"Spanne positiv ({sp.eroeffnung:.2f} -> {sp.schluss:.2f}), Stop Spannen-Tief {stop:.2f}, "
                f"Tages-ATR {v.atr:.2f}")
        return Kandidat(sym, "orb", score, c, stop, v.atr, kosten, bewegung, werte, text)


def _letzter_abgeschlossener(balken: list[Balken], jetzt: datetime) -> Balken | None:
    heute = zu_et(jetzt).date()
    for b in reversed(balken):
        if b.dauer_min >= 1440:
            if zu_et(b.zeit).date() < heute:
                return None                   # bei den Vortagen angekommen: heute noch kein Minutenbalken
            continue
        if b.zeit + timedelta(minutes=b.dauer_min) <= jetzt:
            return b
    return None


def heute_minuten_ref(balken: list[Balken], jetzt: datetime) -> list[Balken]:
    return heutige_minuten(balken, jetzt)
