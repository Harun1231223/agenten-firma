"""Risiko-Modul: Vetorecht VOR jeder Order. Alle Pruefungen laufen immer, jede Pruefung wird protokolliert.

Eine Order kann nur ausgefuehrt werden, wenn sie hier ein GeprueftOrder-Objekt bekommt.
Der Simulator akzeptiert nichts anderes. Halal-Pruefung (S5) sitzt hier, nicht in der Strategie.

Wichtig (Maengel M1-M3, M8): Diese Pruefung gilt bei der EINREICHUNG und wird bei der FUELLUNG mit dem dann
aktuellen Konto, dem echten Eroeffnungskurs und der Fuellzeit WIEDERHOLT (engine.Bot._fuell_pruefer). Erst das
zweite Tor stellt sicher, dass Teilorders im selben Balken, ein falscher Referenzkurs oder eine veraltete
Order keine Limits umgehen.
"""
from __future__ import annotations

import hashlib
import hmac
import math
import os
import secrets
from dataclasses import dataclass, field
from datetime import date, datetime, time, timezone

from . import notaus as _notaus
from .halal import ERLAUBT, HalalPruefung
from .konstanten import (DATEN_TERMIN_BIS, FOMC_DAY_FENSTER, FOMC_SWING_BIS, HALBIERUNG_DRAWDOWN, LIMITS,
                         MAX_ANTEIL_TAGESVOLUMEN, MAX_DRAWDOWN_NOTSTOPP, MIN_KURS, MIN_TAGESUMSATZ,
                         REFERENZKURS_MAX_ABWEICHUNG, Variante, VORTAG_RISIKO_FAKTOR)
from .markt import Marktdaten
from .zeit import (daytrading_schluss_et, ist_aware, ist_handelstag, ist_regulaere_handelszeit,
                   naechster_handelstag, zu_et)

_GEHEIM = secrets.token_bytes(32)   # nur dieses Modul kann ein gueltiges Siegel fuer GeprueftOrder erzeugen


@dataclass(frozen=True)
class Order:
    symbol: str
    richtung: str                    # "kauf" | "verkauf"
    menge: int
    referenzkurs: float              # letzter bekannter Kurs (Engine prueft gegen Marktkurs und Fuellkurs)
    zeit: datetime                   # Zeitpunkt der Entscheidung (aware). Die Engine verlangt: nicht vor ihrer Uhr
    stop: float | None = None
    atr: float | None = None         # ATR der Strategie; die Engine rechnet mit dem GROESSEREN von Strategie und Daten
    instrument: str = "aktie"        # alles ausser "aktie" wird blockiert
    begruendung: str = ""
    signal_werte: dict = field(default_factory=dict)
    tagesvolumen_20: float | None = None      # Durchschnittsvolumen (Stueck). Fehlt es: kein Kauf (M12)
    tagesumsatz_20: float | None = None       # Durchschnittsumsatz in $. Fehlt es: kein Kauf (M12)

    def __post_init__(self):
        if isinstance(self.symbol, str):
            object.__setattr__(self, "symbol", self.symbol.upper())     # M18: eine Schreibweise ueberall


@dataclass
class Position:
    symbol: str
    menge: int
    einstieg: float
    stop: float | None
    risiko_anteil: float             # geplantes Risiko in % des Kapitals (Anteil)
    letzter_kurs: float
    mit_unabgerechnetem_geld: bool = False
    kaufgebuehr: float = 0.0         # bezahlte Kaufgebuehr dieser Position (M14: Ergebnis je Trade)
    stop_ausgeloest: bool = False    # Stop im Balken beruehrt, Fuellung zur Eroeffnung des NAECHSTEN Balkens (M15)

    def __post_init__(self):
        self.symbol = self.symbol.upper()


class KalenderFehler(Exception):
    pass


TERMIN_ARTEN = ("FOMC", "CPI", "ARBEITSMARKT")


@dataclass
class Kalender:
    """Vorher angekuendigte Termine. Art: 'FOMC' | 'CPI' | 'ARBEITSMARKT' (Tag = Entscheidungs-/Veroeffentlichungstag).
    `abdeckung` = (von, bis): Zeitraum, fuer den die Liste VOLLSTAENDIG sein soll. Liegt ein Tag ausserhalb, weiss der
    Kalender nichts (R4): mit `kalender_pflicht` blockiert das Risiko-Modul dann jeden Kauf, statt still "kein Termin"
    anzunehmen."""
    termine: dict[date, set[str]] = field(default_factory=dict)
    abdeckung: tuple[date, date] | None = None
    quelle: str = ""
    # Z3: Bekanntgabe je Termin und Art, nur fuer UNANGEKUENDIGTE Termine (Fed-Notfall- und Sonderaktionen):
    # {Termintag: {Art: (Bekanntgabe-Tag, Uhrzeit ET oder None)}}. Ohne Eintrag = lange vorher angekuendigt (wirkt ab Vortag
    # und ganztaegig, wie bisher). Uhrzeit None = Zeit nicht belegt: gilt ab 00:00 des Bekanntgabetags, nie am Vortag.
    bekanntgabe: dict[date, dict[str, tuple[date, time | None]]] = field(default_factory=dict)

    def _bekannt(self, tag: date, art: str, stichtag: date, uhr: time) -> bool:
        """War der Termin `art` am `tag` zum Zeitpunkt (stichtag, uhr ET) schon bekannt?"""
        b = self.bekanntgabe.get(tag, {}).get(art)
        if b is None:
            return True
        b_tag, b_uhr = b
        return (b_tag, b_uhr or time(0, 0)) <= (stichtag, uhr)

    def arten(self, tag: date, ab: time | None = None) -> set[str]:
        """Termine am `tag`, die zum Zeitpunkt (`tag`, `ab` ET) schon bekannt waren. `ab=None`: Tagesbeginn 00:00."""
        return {a for a in self.termine.get(tag, set()) if self._bekannt(tag, a, tag, ab or time(0, 0))}

    def arten_vortag(self, tag: date) -> set[str]:
        """Termine am NAECHSTEN Handelstag, die schon am Ende von `tag` bekannt waren (Vortag-Regeln). Unangekuendigte
        Termine zaehlen nie (Bekanntgabe fruehestens am Termintag selbst)."""
        n = naechster_handelstag(tag)
        return {a for a in self.termine.get(n, set()) if self._bekannt(n, a, tag, time(23, 59))}

    def deckt(self, tag: date) -> bool:
        return self.abdeckung is not None and self.abdeckung[0] <= tag <= self.abdeckung[1]

    @classmethod
    def laden(cls, pfad) -> "Kalender":
        """Format (JSON): {"quelle": "...", "von": "JJJJ-MM-TT", "bis": "JJJJ-MM-TT",
        "termine": {"JJJJ-MM-TT": ["FOMC", "CPI"], ...}}. Fehler jeder Art -> KalenderFehler (kein stilles Leer)."""
        import json
        try:
            with open(pfad, encoding="utf-8") as f:
                j = json.load(f)
            von, bis = date.fromisoformat(j["von"]), date.fromisoformat(j["bis"])
            if von > bis:
                raise ValueError("von nach bis")
            termine: dict[date, set[str]] = {}
            for k, arten in j["termine"].items():
                tag = date.fromisoformat(k)
                arten = set(arten)
                if not arten <= set(TERMIN_ARTEN):
                    raise ValueError(f"unbekannte Art {sorted(arten - set(TERMIN_ARTEN))}")
                if not von <= tag <= bis:
                    raise ValueError(f"{k} ausserhalb von/bis")
                termine[tag] = arten
            quelle = str(j.get("quelle", ""))
            if not quelle:
                raise ValueError("quelle fehlt")
            bek: dict[date, dict[str, tuple[date, time | None]]] = {}
            for k, je_art in (j.get("bekanntgabe") or {}).items():
                tag = date.fromisoformat(k)
                for art, wert in je_art.items():
                    if art not in termine.get(tag, set()):
                        raise ValueError(f"Bekanntgabe {k}/{art} ohne passenden Termin")
                    b_tag = date.fromisoformat(str(wert)[:10])
                    b_uhr = time.fromisoformat(str(wert)[11:]) if len(str(wert)) > 10 else None
                    if b_tag > tag:
                        raise ValueError(f"Bekanntgabe {k}/{art} nach dem Termin")
                    bek.setdefault(tag, {})[art] = (b_tag, b_uhr)
            return cls(termine, (von, bis), quelle, bek)
        except Exception as e:
            raise KalenderFehler(f"Terminkalender unbrauchbar: {type(e).__name__}: {e}") from None


@dataclass
class KontoZustand:
    kapital: float
    kapital_tagesbeginn: float
    hoechststand: float
    abgerechnetes_bargeld: float
    positionen: dict[str, Position] = field(default_factory=dict)
    variante: Variante = Variante.DAYTRADING
    halal: object = None             # HalalListe oder HalalHistorie (Methode pruefe(symbol, zeit))
    kalender: Kalender = field(default_factory=Kalender)
    nachrichten_pause: bool = False
    waechter_pause: list[str] = field(default_factory=list)
    melder_ausgefallen: bool = False
    stop_datei: str | os.PathLike | None = None
    notstopp_markierung: str | os.PathLike | None = None
    hoechststand_datei: str | os.PathLike | None = None
    hoechststand_defekt: bool = False
    halbierung_aktiv: bool = False
    marktdaten: dict[str, Marktdaten] = field(default_factory=dict)
    # Strenge fuer die Zeitmaschine (der Bot setzt sie im Backtest-Modus, R1/R3/R4)
    aufwaermung_pflicht: bool = False    # R1: Kauf nur mit eigenen ATR-/Volumendaten der Engine
    halal_nur_datiert: bool = False      # R3: nur Halal-Quelle mit Einreichungsdaten (HalalHistorie)
    kalender_pflicht: bool = False       # R4: Kauf nur an Tagen, die der Terminkalender abdeckt

    def __post_init__(self):
        if self.halal is None:
            from .halal import HalalListe
            self.halal = HalalListe(None)

    @property
    def drawdown(self) -> float:
        return max(0.0, 1 - self.kapital / self.hoechststand) if self.hoechststand > 0 else 0.0

    @property
    def tagesverlust(self) -> float:
        return max(0.0, 1 - self.kapital / self.kapital_tagesbeginn) if self.kapital_tagesbeginn > 0 else 0.0

    @property
    def offenes_risiko(self) -> float:
        return sum(p.risiko_anteil for p in self.positionen.values())

    def halbierung_nachziehen(self) -> None:
        """Halbierung ab 7,5 % Drawdown, gilt bis zum NEUEN Hoechststand (M6)."""
        if self.drawdown >= HALBIERUNG_DRAWDOWN:
            self.halbierung_aktiv = True
        elif self.kapital >= self.hoechststand:
            self.halbierung_aktiv = False


@dataclass(frozen=True)
class Pruefung:
    name: str
    ok: bool
    detail: str = ""


def _siegel(order, variante, pruefungen, risiko: float) -> bytes:
    inhalt = repr((order, variante, pruefungen, round(risiko, 12))).encode("utf-8")
    return hmac.new(_GEHEIM, inhalt, hashlib.sha256).digest()


@dataclass(frozen=True)
class GeprueftOrder:
    order: Order
    variante: Variante
    pruefungen: tuple[Pruefung, ...]
    halal: HalalPruefung
    geplantes_risiko_pct: float
    _token: object = field(default=None, repr=False)

    def __post_init__(self):
        # Siegel ueber den INHALT: dataclasses.replace mit fremder Order oder anderen Werten stimmt nicht mehr (M17)
        erwartet = _siegel(self.order, self.variante, self.pruefungen, self.geplantes_risiko_pct)
        if not isinstance(self._token, bytes) or not hmac.compare_digest(self._token, erwartet):
            raise TypeError("GeprueftOrder darf nur vom Risiko-Modul erzeugt werden")


@dataclass(frozen=True)
class Ergebnis:
    erlaubt: bool
    gruende: tuple[str, ...]
    pruefungen: tuple[Pruefung, ...]
    geprueft: GeprueftOrder | None


def _vortag_termin(k: Kalender, tag: date) -> bool:
    return bool(k.arten_vortag(tag))


def effektives_risiko(z: KontoZustand, tag: date) -> float:
    """Erlaubtes Risiko pro Trade (Anteil) inkl. Halbierung (bis neuer Hoechststand) und Swing-Vortag-Regel."""
    z.halbierung_nachziehen()
    r = LIMITS[z.variante].risiko_pro_trade
    if z.halbierung_aktiv:
        r *= 0.5
    if z.variante is Variante.SWING and _vortag_termin(z.kalender, tag):
        r *= VORTAG_RISIKO_FAKTOR
    return r


def effektive_max_positionsgroesse(z: KontoZustand, tag: date) -> float:
    """Swing am Handelstag vor einem Termin: halbe POSITIONSGROESSE (M7), nicht nur halbes Risiko."""
    m = LIMITS[z.variante].max_positionsgroesse
    if z.variante is Variante.SWING and _vortag_termin(z.kalender, tag):
        m *= VORTAG_RISIKO_FAKTOR
    return m


def _in(t: time, von: tuple[int, int], bis: tuple[int, int]) -> bool:
    return time(*von) <= t < time(*bis)


def daytrading_schluss_erreicht(jetzt: datetime) -> bool:
    et = zu_et(jetzt)
    return ist_handelstag(et.date()) and et.time() >= time(*daytrading_schluss_et(et.date()))


def erforderliche_aktionen(z: KontoZustand, jetzt: datetime | None = None) -> list[str]:
    """Aktionen, die der Bot ausfuehren MUSS (Tagesverlust, Not-Stopp, Not-Aus, Daytrading-Zwangsschluss)."""
    a: list[str] = []
    lim = LIMITS[z.variante]
    if z.drawdown >= MAX_DRAWDOWN_NOTSTOPP:
        a.append("NOTSTOPP_ALLES_SCHLIESSEN")
    if z.tagesverlust >= lim.tagesverlust and z.variante is Variante.DAYTRADING:
        a.append("TAGESVERLUST_ALLES_SCHLIESSEN")
    if _notaus.stop_aktiv(z.stop_datei):
        a.extend(_notaus.aktionen(z.variante))
    if jetzt is not None and z.variante is Variante.DAYTRADING and ist_aware(jetzt) and daytrading_schluss_erreicht(jetzt):
        a.append("DAYTRADING_SCHLUSS_ALLES_SCHLIESSEN")      # M9: kein Daytrading-Bestand ueber Nacht
    return a


def pruefe_order(order: Order, z: KontoZustand) -> Ergebnis:
    """Fuehrt ALLE Pruefungen aus. Verkaeufe (Schliessen) sind erlaubt, wenn sie nicht ueber den Bestand gehen."""
    lim = LIMITS[z.variante]
    p: list[Pruefung] = []
    kauf = order.richtung == "kauf"

    def add(name, ok, detail=""):
        p.append(Pruefung(name, bool(ok), detail))

    # Zeit: nur mit Zeitzone (M11). Naive Zeit blockiert alles; zum Weiterrechnen wird UTC angenommen
    zeit_ok = isinstance(order.zeit, datetime) and ist_aware(order.zeit)
    add("zeit_mit_zeitzone", zeit_ok, "" if zeit_ok else "Zeitstempel ohne Zeitzone")
    zeit = order.zeit if zeit_ok else order.zeit.replace(tzinfo=timezone.utc)
    et = zu_et(zeit)

    # Grundform
    add("richtung_gueltig", order.richtung in ("kauf", "verkauf"), order.richtung)
    zahlen_ok = isinstance(order.referenzkurs, (int, float)) and math.isfinite(order.referenzkurs)
    add("menge_positiv", isinstance(order.menge, int) and not isinstance(order.menge, bool) and order.menge > 0)
    add("kurs_positiv", zahlen_ok and order.referenzkurs > 0)

    # S7 nur Aktien
    add("S7_nur_aktie", order.instrument == "aktie", order.instrument)

    # S5 Halal: nur fuer Kaeufe relevant (Abbau/Schliessen bleibt moeglich), aber immer protokolliert
    h = z.halal.pruefe(order.symbol, zeit)
    if kauf:
        add("S5_halal", h.status == ERLAUBT, f"{h.status}: {h.grund}")
    else:
        add("S5_halal", True, f"Verkauf, Status {h.status}")

    if kauf and z.halal_nur_datiert:
        add("R3_halal_datierte_quelle", getattr(z.halal, "datiert", False) is True,
            "Zeitmaschine: nur Halal-Historie aus Einreichungen mit Datum, keine Liste mit Stand-Datum")

    md = z.marktdaten.get(order.symbol)
    # Preis fuer alle Groessenrechnungen: der HOEHERE von Referenzkurs und Marktkurs der Engine (M3)
    kurs = order.referenzkurs if zahlen_ok else float("nan")
    if kauf and md is not None and md.letzter_kurs and zahlen_ok:
        abw = abs(order.referenzkurs - md.letzter_kurs) / md.letzter_kurs
        add("referenzkurs_nah_am_marktkurs", abw <= REFERENZKURS_MAX_ABWEICHUNG,
            f"Referenz {order.referenzkurs:.4f} gegen Marktkurs {md.letzter_kurs:.4f} ({abw:.1%})")
        kurs = max(order.referenzkurs, md.letzter_kurs)

    # S6 nur Long / kein Margin / kein Free-Riding
    pos = z.positionen.get(order.symbol)
    if not kauf:
        bestand = pos.menge if pos else 0
        add("S6_nur_long", order.menge <= bestand, f"Bestand {bestand}")
        add("S6_kein_free_riding", not (pos and pos.mit_unabgerechnetem_geld), "")
    else:
        kosten = order.menge * kurs if zahlen_ok else float("inf")
        add("S6_kein_margin", kosten <= z.abgerechnetes_bargeld, "Kauf nur mit abgerechnetem Bargeld")
        add("kein_nachkaufen_im_verlust", not (pos and zahlen_ok and order.referenzkurs < pos.einstieg), "")

    # S7 Handelszeit
    add("S7_regulaere_handelszeit", ist_regulaere_handelszeit(zeit), et.strftime("%Y-%m-%d %H:%M ET"))
    if z.variante is Variante.DAYTRADING and kauf:
        ds = daytrading_schluss_et(et.date())
        add("daytrading_schlusszeit", et.time() < time(*ds), f"keine Kaeufe ab {ds[0]}:{ds[1]:02d} ET")

    risiko = 0.0
    if kauf:
        # S9 Not-Aus, S4 Not-Stopp, Pausen: blockieren nur neue Kaeufe
        pfade = bool(z.stop_datei) and bool(z.notstopp_markierung) and bool(z.hoechststand_datei)
        add("S9_pfade_konfiguriert", pfade, "STOP-Datei, Not-Stopp-Markierung und Hoechststand-Datei muessen gesetzt sein")
        add("S4_hoechststand_gueltig", not z.hoechststand_defekt, "gespeicherter Hoechststand lesbar")
        add("S9_not_aus_datei", not _notaus.stop_aktiv(z.stop_datei), "STOP-Datei")
        add("S4_notstopp", z.drawdown < MAX_DRAWDOWN_NOTSTOPP and not _notaus.notstopp_aktiv(z.notstopp_markierung),
            f"Drawdown {z.drawdown:.1%}")
        add("S3_tagesverlust", z.tagesverlust < lim.tagesverlust, f"Tagesverlust {z.tagesverlust:.2%}")
        add("waechter_pause", not z.waechter_pause, ";".join(z.waechter_pause))
        add("nachrichten_pause", not z.nachrichten_pause)
        add("S13_melder_erreichbar", not z.melder_ausgefallen, "Melder > 10 Min. weg: keine neuen Kaeufe")

        # R1: Aufwaermzeit: ohne eigene ATR-/Volumendaten der Engine kein Kauf (nur Zeitmaschine)
        if z.aufwaermung_pflicht:
            voll = md is not None and None not in (md.atr, md.tagesvolumen_20, md.tagesumsatz_20)
            add("R1_aufwaermzeit", voll, "Engine hat noch keine 15/20 Tage Historie fuer ATR und Volumen")

        # S8 Pause-Fenster
        if z.kalender_pflicht:
            add("R4_kalender_deckt_tag", z.kalender.deckt(et.date()),
                "Terminkalender deckt diesen Tag nicht ab (kein stilles 'kein Termin')")
        arten = z.kalender.arten(et.date(), et.time())           # nur was zu dieser Uhrzeit schon bekannt war (Z3)
        t = et.time()
        pause = ""
        if "FOMC" in arten:
            if z.variante is Variante.DAYTRADING and _in(t, *FOMC_DAY_FENSTER):
                pause = "FOMC-Fenster"
            if z.variante is Variante.SWING and t < time(*FOMC_SWING_BIS):
                pause = "FOMC-Tag vor 15:00"
        if arten & {"CPI", "ARBEITSMARKT"} and t < time(*DATEN_TERMIN_BIS):
            pause = "CPI/Arbeitsmarkt vor 10:00"
        add("S8_pause_fenster", not pause, pause)

        # Kursfilter / Liquiditaet: fehlende Werte = kein Kauf (M12). Engine-Daten verschaerfen, lockern nie
        add("min_kurs", zahlen_ok and kurs >= MIN_KURS, f">= {MIN_KURS}")
        umsatz = order.tagesumsatz_20
        volumen = order.tagesvolumen_20
        if md is not None and md.tagesumsatz_20 is not None and umsatz is not None:
            umsatz = min(umsatz, md.tagesumsatz_20)
        if md is not None and md.tagesvolumen_20 is not None and volumen is not None:
            volumen = min(volumen, md.tagesvolumen_20)
        add("min_tagesumsatz", umsatz is not None and umsatz >= MIN_TAGESUMSATZ,
            "Tagesumsatz fehlt: kein Kauf" if umsatz is None else f"{umsatz:,.0f} $")
        add("max_anteil_tagesvolumen", volumen is not None and order.menge <= MAX_ANTEIL_TAGESVOLUMEN * volumen,
            "Tagesvolumen fehlt: kein Kauf" if volumen is None else f"{volumen:,.0f} Stueck")

        # ATR: die Engine rechnet mit dem GROESSEREN Wert aus Strategie und eigenen Daten (M13)
        atr = order.atr
        quelle = "Strategie"
        if md is not None and md.atr is not None and md.atr > 0:
            if atr is None or not math.isfinite(atr) or md.atr > atr:
                quelle = "Engine-Daten"
            atr = md.atr if (atr is None or not math.isfinite(atr) or md.atr > atr) else atr
        add("atr_pruefung", atr is not None and math.isfinite(atr) and atr > 0, f"ATR {atr} aus {quelle}")

        # S1 Risiko pro Trade, Mindest-Stop
        stop = order.stop
        stop_ok = (stop is not None and math.isfinite(stop) and zahlen_ok and 0 < stop < kurs
                   and atr is not None and math.isfinite(atr) and atr > 0)
        add("stop_und_atr_vorhanden", stop_ok, "Kauf braucht Stop unter Kurs und ATR")
        if stop_ok:
            # N3: beim Aufstocken behaelt die Position ihren ALTEN Stop (Simulator): Risiko mit dem tieferen Stop rechnen
            gilt = stop if not (pos and pos.stop is not None and math.isfinite(pos.stop)) else min(stop, pos.stop)
            abstand = max(kurs - gilt, lim.min_stop_atr * atr)
            risiko = order.menge * abstand / z.kapital
            erlaubt_r = effektives_risiko(z, et.date())
            add("S1_risiko_pro_trade", risiko <= erlaubt_r + 1e-12, f"{risiko:.4%} <= {erlaubt_r:.4%}")
        # S2 Position NACH dem Kauf (M2), Anzahl, Summenrisiko
        vorher = pos.menge if pos else 0
        wert_danach = (vorher + order.menge) * max(kurs, pos.letzter_kurs if pos else 0.0) if zahlen_ok else float("inf")
        max_pos = effektive_max_positionsgroesse(z, et.date())
        add("S2_positionsgroesse", wert_danach <= max_pos * z.kapital + 1e-9, f"max {max_pos:.0%} nach dem Kauf")
        neue_pos = 0 if pos else 1
        add("S2_offene_positionen", len(z.positionen) + neue_pos <= lim.max_offene_positionen,
            f"max {lim.max_offene_positionen}")
        add("S2_summe_risiko", z.offenes_risiko + risiko <= lim.max_summe_risiko + 1e-12,
            f"{z.offenes_risiko + risiko:.4%} <= {lim.max_summe_risiko:.2%}")

    ok = all(x.ok for x in p)
    gruende = tuple(f"{x.name}: {x.detail}" for x in p if not x.ok)
    pr = tuple(p)
    geprueft = GeprueftOrder(order, z.variante, pr, h, risiko, _siegel(order, z.variante, pr, risiko)) if ok else None
    return Ergebnis(ok, gruende, pr, geprueft)
