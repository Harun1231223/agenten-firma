"""Bot-Agent Nachrichten (Stufe T1): Risiko-Signal normal / vorsichtig / pause.

Quellen in T1:
1. Terminkalender (FOMC, CPI, Arbeitsmarkt), nur Termine, die zum Entscheidungszeitpunkt BEKANNT waren. Objekt mit
   den Methoden arten(tag, ab) und arten_vortag(tag) wie risiko.Kalender (Datei D:/Firma/trading-daten/terminkalender.json,
   die Zeitmaschine laedt und uebergibt sie). Unangekuendigte Fed-Aktionen wirken so erst ab ihrer Bekanntgabe (Z3):
   Daytrading fragt mit der Uhrzeit des Aufrufs, Swing (Entscheidung nach Schluss von D) mit arten_vortag(D).
2. Kursschock des Referenz-Index als Ersatz fuer unangekuendigte Nachrichten (kein Nachrichten-Feed in T1).
   Ein Schock wird nur aus abgeschlossenen Balken erkannt, also erst NACH der Bewegung (kein Look-Ahead).

Die festen Pause-Fenster setzt das Risiko-Modul durch. Dieses Modul kann nur zusaetzlich bremsen, nie lockern.
Status "pause" soll die Zeitmaschine als KontoZustand.nachrichten_pause = True weitergeben.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, time

from .daten import Balken
from .strategie_indikatoren import Tag
from .zeit import naechster_handelstag

NORMAL, VORSICHTIG, PAUSE = "normal", "vorsichtig", "pause"


@dataclass(frozen=True)
class NachrichtenParameter:
    vorsicht_faktor: float = 0.5        # an Termintagen halbes Risiko (Haruns Wunsch: Risiko senken)
    swing_schock_tag: float = -0.03     # Referenz faellt an einem Tag um 3 % oder mehr: am Folgetag keine Kaeufe
    day_schock_tag: float = -0.02       # Referenz heute 2 % unter Vortagesschluss: Pause fuer den Rest der Bewegung
    day_schock_30min: float = -0.01     # Referenz faellt 1 % innerhalb von 30 Minuten: Pause, bis es sich beruhigt
    day_schock_fenster: int = 30        # Minuten


@dataclass(frozen=True)
class NachrichtenLage:
    status: str
    risiko_faktor: float
    gruende: tuple[str, ...] = ()

    def werte(self) -> dict:
        return {"nachrichten": self.status, "nachrichten_faktor": self.risiko_faktor,
                "nachrichten_gruende": list(self.gruende)}


def _arten(termine, tag: date, uhr: time | None = None) -> set[str]:
    """Termine am `tag`, die um `uhr` (ET) am `tag` schon bekannt waren. `uhr=None`: Tagesbeginn."""
    if termine is None:
        return set()
    return set(termine.arten(tag, uhr))


def _arten_vortag(termine, signal_tag: date) -> set[str]:
    """Termine am Handelstag nach `signal_tag`, die am Ende von `signal_tag` schon bekannt waren."""
    if termine is None:
        return set()
    return set(termine.arten_vortag(signal_tag))


def lage_swing(ref_tage: list[Tag], termine, ausfuehrungstag: date,
               p: NachrichtenParameter = NachrichtenParameter(), signal_tag: date | None = None) -> NachrichtenLage:
    """Nach Schluss von Tag D fuer Kaeufe zur Eroeffnung am `ausfuehrungstag` (naechster Handelstag).
    Mit `signal_tag` (= D, so ruft es die Strategie) zaehlen nur Termine, die am Ende von D schon bekannt waren
    (kein Wissen ueber unangekuendigte Termine von D+1). Ohne `signal_tag`: alle Termine am Ausfuehrungstag, die zu
    dessen Beginn bekannt waren (nur fuer direkte Aufrufe).
    Termin am Ausfuehrungstag: Pause, weil das Risiko-Modul Kaeufe zur Eroeffnung an diesem Tag ohnehin sperrt
    (FOMC vor 15:00, CPI/Arbeitsmarkt vor 10:00). Termin am Tag danach: halbiert bereits das Risiko-Modul."""
    gruende: list[str] = []
    status, faktor = NORMAL, 1.0
    if termine is None:
        gruende.append("kein Terminkalender uebergeben")
    if signal_tag is not None and naechster_handelstag(signal_tag) != ausfuehrungstag:
        raise ValueError("ausfuehrungstag muss der Handelstag nach signal_tag sein")
    arten = _arten_vortag(termine, signal_tag) if signal_tag is not None else _arten(termine, ausfuehrungstag)
    if arten:
        status, faktor = PAUSE, 0.0
        gruende.append(f"Termin am Ausfuehrungstag {ausfuehrungstag}: {sorted(arten)}")
    if len(ref_tage) >= 2 and ref_tage[-2].schluss > 0:
        r = ref_tage[-1].schluss / ref_tage[-2].schluss - 1
        if r <= p.swing_schock_tag:
            status, faktor = PAUSE, 0.0
            gruende.append(f"Kursschock Referenz {r:.1%} am {ref_tage[-1].tag}")
    return NachrichtenLage(status, faktor, tuple(gruende))


def lage_daytrading(ref_vortage: list[Tag], ref_minuten: list[Balken], termine, heute: date,
                    p: NachrichtenParameter = NachrichtenParameter(), uhr: time | None = None) -> NachrichtenLage:
    """`uhr` = Uhrzeit des Aufrufs (ET). Ein FOMC-Termin zaehlt erst, wenn er um diese Zeit bekannt war (angekuendigte
    Termine ab Tagesbeginn, unangekuendigte ab ihrer Bekanntgabe, Z3)."""
    gruende: list[str] = []
    status, faktor = NORMAL, 1.0
    if termine is None:
        gruende.append("kein Terminkalender uebergeben")
    arten = _arten(termine, heute, uhr)
    if "FOMC" in arten:
        status, faktor = VORSICHTIG, p.vorsicht_faktor
        gruende.append("FOMC-Tag: halbes Risiko fuer den Rest des Tages")
    if ref_vortage and ref_minuten and ref_vortage[-1].tag < heute:
        vortag = ref_vortage[-1].schluss
        letzter = ref_minuten[-1].schluss
        if vortag > 0 and letzter / vortag - 1 <= p.day_schock_tag:
            status, faktor = PAUSE, 0.0
            gruende.append(f"Referenz {letzter / vortag - 1:.1%} unter Vortagesschluss")
        fenster = ref_minuten[-p.day_schock_fenster:]
        hoch = max(b.schluss for b in fenster)
        if hoch > 0 and letzter / hoch - 1 <= p.day_schock_30min:
            status, faktor = PAUSE, 0.0
            gruende.append(f"Referenz {letzter / hoch - 1:.1%} in {p.day_schock_fenster} Minuten")
    return NachrichtenLage(status, faktor, tuple(gruende))


def ausfuehrungstag_swing(signal_tag: date) -> date:
    return naechster_handelstag(signal_tag)
