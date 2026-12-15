"""Zeitmaschine: ein Backtest-Lauf (Paper-Simulator, alle Limits, Kostenmodell, T+1) fuer EINE Strategie-Instanz.

Nur Backtest. Kein Broker, kein Netz. Alles laeuft ueber die Engine: Signal -> Order -> Risiko-Modul (Vetorecht, zweites Tor
bei der Fuellung) -> Simulator -> Journal. Die Strategie sieht nur Daten bis `jetzt`.

Festlegungen der Zeitmaschine (fuer die Pruefung durch den risiko-manager):
- SWING (STRATEGIE-T1 5.7): Die Strategie entscheidet nach Schluss von Tag D mit Tagesbalken bis D. Die Order geht am
  naechsten Handelstag D+1 erst NACH dem ersten Minutenbalken raus (Engine-Uhr 9:31, Entscheidungszeit = Engine-Uhr,
  weil das Risiko-Modul nur regulaere Handelszeit akzeptiert und die Engine Zurueckdatieren verbietet) und wird nach
  Engine-Regel (Entscheidungszeit < Balkenbeginn) zur Eroeffnung des uebernaechsten Minutenbalkens (9:32) gefuellt,
  plus Slippage. Das ist bewusst spaeter als die Eroeffnungsauktion. Anfangs-Stops und die Kosten laufen auf echten
  Minutenbalken des Ausfuehrungstags (Stop-Fuellung zur Eroeffnung des Balkens nach der Beruehrung, schlechterer Wert).
  Die Menge wird zu dem Zeitpunkt aus dem Kurs des 9:30-Balkens gerechnet (wie ein echter Bot), der Stop bleibt der
  vom Vorabend.
- DAYTRADING: Die Strategie laeuft zu jedem Minutenende, an dem sie ueberhaupt etwas finden KANN (Vorfilter: ein
  abgeschlossener Minutenbalken ueber dem Hoch der Eroeffnungsspanne, Spanne positiv: eine Obermenge dessen, was die
  Strategie annimmt, also dieselben Entscheidungen, nur schneller). Fuellung zwei Balken nach dem Signal (Engine-Regel).
- Die Engine bekommt Minutenbalken nur fuer das Referenzsymbol (Uhr) und fuer Symbole mit Position oder offener Order.
  Tageswerte der Engine (ATR, 20-Tage-Volumen/-Umsatz, R1) kommen aus den Tagesbalken (TagesTracker).
- Kein Auffuellen fehlender Minuten: Eine Order wird nur auf einem tatsaechlich vorhandenen Balken gefuellt.
- Splits: Positionen werden am Ex-Tag angepasst (Engine.split_anwenden), die Historie der Strategie ist zum
  Stichtag rueckwaerts bereinigt (zm_daten).
- Fensterende: offene Positionen werden zum letzten Tagesschluss mit Kosten verkauft (Grund "fensterende").
"""
from __future__ import annotations

import dataclasses
import math
import shutil
import tempfile
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

from .daten import Balken
from .engine import Bot
from .journal import Journal
from .konstanten import GEBUEHR_MIN, LIMITS, MAX_ANTEIL_TAGESVOLUMEN, Modus, Variante
from .markt import MarktdatenTracker
from .melder import Melder
from .risiko import Kalender, KontoZustand, Order, effektive_max_positionsgroesse, effektives_risiko
from .simulator import PaperKonto
from .strategie import Kontext, PositionsSicht
from .zeit import ist_handelstag, naechster_handelstag, schluss_et, vorheriger_handelstag, zu_et
from .zm_daten import Daten, TagMinuten, minute_utc
from .zm_register import Freigabe, pruefe_zugriff
from .zm_speicher import SKALA, minute_zu_balken

ARBEITSORDNER = Path(r"D:\Firma\trading-daten\lauf-tmp")
OEFFNUNG_MIN = 9 * 60 + 30
GROESSEN_PUFFER = 0.98          # Menge x 0,98: Spielraum fuer Kursbewegung zwischen Berechnung und Fuellung
BARGELD_RESERVE = 2.0           # Gebuehr kaufen + verkaufen als Mindestreserve (Mindestgebuehr je 1 $)


class TagesTracker(MarktdatenTracker):
    """Engine-Marktdaten (ATR, Volumen, Umsatz) nur aus Tagesbalken. Minutenbalken aktualisieren nur den letzten Kurs."""

    def __init__(self):
        super().__init__()
        self._basis: dict = {}          # (Symbol, Tag, Version) -> Marktdaten ohne letzten Kurs
        self._version = 0

    def daten(self, sym, heute=None):
        """Tageswerte aendern sich nur, wenn ein Tagesbalken dazukommt: zwischenspeichern (Geschwindigkeit)."""
        k = (sym, heute, self._version)
        d = self._basis.get(k)
        if d is None:
            if len(self._basis) > 5000:
                self._basis.clear()
            d = self._basis[k] = super().daten(sym, None if heute is None else heute)
        return dataclasses.replace(d, letzter_kurs=self._kurs.get(sym))

    def fuettere(self, b) -> None:
        if b.dauer_min < 1440:
            self._kurs[b.symbol] = b.schluss
            return
        self._version += 1
        vorher = self._kurs.get(b.symbol)
        super().fuettere(b)
        if vorher is None:
            self._kurs.pop(b.symbol, None)          # Tagesbalken allein setzen keinen "letzten Kurs" (Speicher klein)
        else:
            self._kurs[b.symbol] = vorher


@dataclass
class Handel:
    symbol: str
    setup: str
    phase: str
    einstieg_zeit: datetime
    ausstieg_zeit: datetime
    menge: int
    einstieg_preis: float
    ausstieg_preis: float
    ergebnis: float               # nach allen Kosten, in $
    risiko_usd: float
    grund: str                    # Ausstiegsgrund der Engine: order | stop | schluss | notaus | fensterende
    signal_tag: str = ""          # Tag der Strategie-Entscheidung (Swing: Handelstag D der Tagesbalken)

    @property
    def r(self) -> float:
        return self.ergebnis / self.risiko_usd if self.risiko_usd > 0 else 0.0

    @property
    def am_einstiegstag(self) -> bool:
        return zu_et(self.einstieg_zeit).date() == zu_et(self.ausstieg_zeit).date()


@dataclass
class LaufErgebnis:
    variante: str
    name: str
    von: date
    bis: date
    startkapital: float
    slippage_faktor: float
    equity: dict[date, float] = field(default_factory=dict)
    handel: list[Handel] = field(default_factory=list)
    gebuehren: float = 0.0
    slippage_usd: float = 0.0
    slippage_tag: dict[date, float] = field(default_factory=dict)
    blockiert: int = 0
    notstopp_tag: date | None = None
    zaehler: dict[str, int] = field(default_factory=dict)
    blockiert_gruende: dict[str, int] = field(default_factory=dict)      # Name der Pruefung -> Anzahl (Journal)

    def endkapital(self) -> float:
        return self.equity[max(self.equity)] if self.equity else self.startkapital


class Lauf:
    def __init__(self, daten: Daten, strategie, variante: Variante, von: date, bis: date, kapital: float,
                 halal, kalender: Kalender, slippage_faktor: float = 1.0, universum=None, aufwaermen_tage: int = 45,
                 name: str = "lauf", freigabe: Freigabe | None = None):
        pruefe_zugriff(von, bis, freigabe, str(getattr(strategie, "name", "")).split(":")[0])   # Abschnitt B/C nur mit Register
        if variante not in (Variante.DAYTRADING, Variante.SWING):
            raise ValueError("variante")
        self.daten, self.strategie, self.variante = daten, strategie, variante
        self.von, self.bis, self.kapital = von, bis, float(kapital)
        self.halal, self.kalender, self.universum = halal, kalender, universum
        self.slip, self.aufwaermen, self.name = slippage_faktor, aufwaermen_tage, name
        self.lim = LIMITS[variante]

    # ------------------------------------------------------------------ Aufbau
    def _bauen(self) -> None:
        ARBEITSORDNER.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="lauf-", dir=ARBEITSORDNER))
        konto = PaperKonto(self.kapital, self.variante, self.slip)
        z = KontoZustand(kapital=self.kapital, kapital_tagesbeginn=self.kapital, hoechststand=self.kapital,
                         abgerechnetes_bargeld=self.kapital, variante=self.variante, halal=self.halal,
                         kalender=self.kalender, stop_datei=str(self.tmp / "STOP"),
                         notstopp_markierung=str(self.tmp / "NOTSTOPP.json"),
                         hoechststand_datei=str(self.tmp / "HOECHSTSTAND.json"))
        self.bot = Bot(konto, z, Journal(":memory:"), Melder(), Modus.BACKTEST,
                       hoechststand_datei_nur_bei_aenderung=True)     # Melder ohne Topic: nur Log
        self.bot.tracker = TagesTracker()
        self.konto, self.z = konto, z
        self.erg = LaufErgebnis(self.variante.value, self.name, self.von, self.bis, self.kapital, self.slip)
        self.zaehler = self.erg.zaehler
        for k in ("signale_kauf", "signale_verkauf", "orders_gesendet", "orders_blockiert", "orders_ohne_fuellung",
                  "verworfen_bei_fuellung", "tage_ohne_referenz", "splits_auf_positionen", "ohne_eroeffnungsbalken",
                  "stop_am_einstiegstag", "tage_gehandelt", "aufrufe_strategie"):
            self.zaehler[k] = 0
        self._fi = 0                           # verarbeitete Fuellungen
        self.offen: dict[str, dict] = {}       # Einstiegsdaten je offene Position
        self.sig_info: dict[str, dict] = {}    # setup/phase des zuletzt gesendeten Kauf-Signals je Symbol
        self.pending: list = []                # Swing: Signale von gestern
        self.pending_pause = False
        self.stichtag_phase: dict[str, str] = {}

    def _aufraeumen(self) -> None:
        self.bot.journal.db.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ------------------------------------------------------------------ Hilfen
    def _handelbar(self, tag: date, vorhanden: set[str]) -> frozenset[str]:
        """Halal-erlaubt zum Zeitpunkt UND (falls Aktienliste vorhanden) an diesem Tag notiert UND Daten vorhanden."""
        aktiv = None
        if self.universum is not None:
            aktiv = {p.symbol for p in self.universum.am(tag)}
        aus = []
        for s in self.daten.symbole:
            if s not in vorhanden or (aktiv is not None and s not in aktiv):
                continue
            if self.halal.pruefe(s, tag).status == "erlaubt":
                aus.append(s)
        return frozenset(aus)

    def _fuellungen_verarbeiten(self) -> None:
        fs = self.konto.fuellungen
        while self._fi < len(fs):
            f = fs[self._fi]
            self._fi += 1
            self.erg.gebuehren += f.gebuehr
            kosten = f.preis * f.menge * f.slippage_bp / 10000
            self.erg.slippage_usd += kosten
            tag = zu_et(f.zeit).date()
            self.erg.slippage_tag[tag] = self.erg.slippage_tag.get(tag, 0.0) + kosten
            if f.richtung == "kauf":
                info = self.sig_info.get(f.symbol, {})
                stop = f.geprueft.order.stop if f.geprueft else None
                self.offen[f.symbol] = {"zeit": f.zeit, "preis": f.preis, "menge": f.menge, "stop": stop,
                                        "setup": info.get("setup", ""), "phase": info.get("phase", ""),
                                        "signal_tag": info.get("signal_tag", "")}
            else:
                o = self.offen.pop(f.symbol, None)
                if o is None:
                    continue
                risiko = o["menge"] * (o["preis"] - o["stop"]) if o["stop"] else 0.0
                h = Handel(f.symbol, o["setup"], o["phase"], o["zeit"], f.zeit, f.menge, o["preis"], f.preis,
                           f.ergebnis or 0.0, risiko, f.grund, o.get("signal_tag", ""))
                self.erg.handel.append(h)
                if self.variante is Variante.SWING and f.grund == "stop" and h.am_einstiegstag:
                    self.zaehler["stop_am_einstiegstag"] += 1       # STRATEGIE-T1 5.8: mitzaehlen

    def _kontext(self, tag: date, handelbar: frozenset[str]) -> Kontext:
        pos = {}
        for s, p in self.konto.positionen.items():
            o = self.offen.get(s, {})
            pos[s] = PositionsSicht(s, p.menge, p.einstieg, o.get("zeit", self.bot.uhr), p.stop, o.get("setup", ""))
        belegt = len(self.konto.positionen) + sum(1 for g in self.konto.offene_orders if g.order.richtung == "kauf")
        self.bot.sync_zustand()
        return Kontext(positionen=pos, handelbar=handelbar, freie_plaetze=max(0, self.lim.max_offene_positionen - belegt),
                       kapital=self.z.kapital, risiko_pro_trade=effektives_risiko(self.z, tag),
                       max_positionsanteil=effektive_max_positionsgroesse(self.z, tag))

    def _volumen20(self, symbol: str) -> tuple[float | None, float | None]:
        v = self.daten.verlauf.get(symbol)
        if v is None or len(v.liste) < 20:
            return None, None
        letzte = v.liste[-20:]
        return sum(b.volumen for b in letzte) / 20, sum(b.volumen * b.schluss for b in letzte) / 20

    def _nicht(self, grund: str) -> None:
        k = f"order_nicht_gebaut:{grund}"
        self.zaehler[k] = self.zaehler.get(k, 0) + 1

    def _order(self, sig, zeit: datetime, kurs: float, tag: date) -> Order | None:
        """Signal -> Order nach STRATEGIE-T1 Abschnitt 5, Punkt 5 (Menge, groesserer ATR, Begruendung unveraendert)."""
        werte = dict(sig.werte)
        if sig.richtung == "verkauf":
            pos = self.konto.positionen.get(sig.symbol)
            if pos is None:
                self._nicht("verkauf_ohne_position")
                return None
            return Order(sig.symbol, "verkauf", pos.menge, kurs, zeit, begruendung=sig.begruendung, signal_werte=werte)
        if sig.stop is None or not kurs > sig.stop:
            self._nicht("kurs_unter_stop")
            return None
        self.bot.sync_zustand()
        md = self.z.marktdaten.get(sig.symbol)
        atr = max(sig.atr or 0.0, (md.atr if md and md.atr else 0.0))
        if atr <= 0:
            self._nicht("atr")
            return None
        vol20, umsatz20 = self._volumen20(sig.symbol)
        if vol20 is None:
            self._nicht("volumen")
            return None
        k = self.z.kapital
        abstand = max(kurs - sig.stop, self.lim.min_stop_atr * atr)
        reserviert = sum(g.order.menge * g.order.referenzkurs * 1.01 + BARGELD_RESERVE
                         for g in self.konto.offene_orders if g.order.richtung == "kauf")
        slip = self.lim.slippage_bp * self.slip / 10000
        verfuegbar = max(0.0, self.z.abgerechnetes_bargeld - reserviert - BARGELD_RESERVE)
        m = min(k * effektives_risiko(self.z, tag) * sig.risiko_faktor / abstand,
                effektive_max_positionsgroesse(self.z, tag) * k / kurs,
                verfuegbar / (kurs * (1 + slip)),
                MAX_ANTEIL_TAGESVOLUMEN * vol20)
        menge = int(math.floor(m * GROESSEN_PUFFER))
        if menge < 1:
            self._nicht("menge_unter_1")
            return None
        werte.update(menge_berechnet=menge, atr_engine=md.atr if md else None, vol20=vol20)
        return Order(sig.symbol, "kauf", menge, kurs, zeit, stop=sig.stop, atr=atr, begruendung=sig.begruendung,
                     signal_werte=werte, tagesvolumen_20=vol20, tagesumsatz_20=umsatz20)

    def _senden(self, sig, zeit: datetime, kurs: float, tag: date) -> None:
        if sig.richtung == "kauf":
            self.zaehler["signale_kauf"] += 1
        else:
            self.zaehler["signale_verkauf"] += 1
        o = self._order(sig, zeit, kurs, tag)
        if o is None:
            self.zaehler["orders_blockiert"] += 1
            return
        if sig.richtung == "kauf":
            self.sig_info[sig.symbol] = {"setup": sig.setup, "phase": sig.werte.get("phase", ""),
                                         "signal_tag": str(sig.werte.get("signal_tag", tag))}
        if self.bot.order(o):
            self.zaehler["orders_gesendet"] += 1
        else:
            self.zaehler["orders_blockiert"] += 1

    def _bar_in_engine(self, b: Balken) -> None:
        self.bot.balken(b)
        self._fuellungen_verarbeiten()

    def _verwerfe_offene_orders(self, tag: date, zeit: datetime) -> None:
        for g in list(self.konto.offene_orders):
            self.zaehler["orders_ohne_fuellung"] += 1
            self.bot.journal.blockiert(zeit=zeit, symbol=g.order.symbol, richtung=g.order.richtung,
                                       menge=g.order.menge, modus=Modus.BACKTEST, variante=self.variante,
                                       gruende=["tagesende: nicht gefuellt (kein Balken oder Order verfallen)"],
                                       limit_pruefungen=[])
        self.konto.alle_orders_stornieren()

    # ------------------------------------------------------------------ Tagesablauf
    def run(self) -> LaufErgebnis:
        self._bauen()
        try:
            tage = self.daten.handelstage(date(2000, 1, 1), self.bis)
            warm = [t for t in tage if t < self.von][-self.aufwaermen:]
            lauf_tage = [t for t in tage if self.von <= t <= self.bis]
            if not lauf_tage:
                raise ValueError("keine Handelstage im Zeitraum")
            # Aufwaermen: Tageswerte der Engine (R1), keine Orders
            for t in warm:
                self._tageswerte_zufuettern(t)
            vor = warm[-1] if warm else None
            for tag in lauf_tage:
                self._tag(tag, vor)
                vor = tag
            self._fensterende(lauf_tage[-1])
            return self.erg
        finally:
            self._aufraeumen()

    def _tageswerte_zufuettern(self, tag: date) -> None:
        for s in list(self.daten.symbole) + [self.daten.referenz]:
            b = self.daten.tagesbalken_roh(s, tag)
            if b is not None:
                self.bot.tracker.fuettere(b)

    def _tag(self, tag: date, vor: date | None) -> None:
        ref = self.daten.referenz
        # Splits auf gehaltene Positionen (Ex-Tag)
        if vor is not None:
            for s in list(self.konto.positionen):
                for f in self.daten.splits_zwischen(s, vor, tag):
                    self.bot.split_anwenden(s, f)
                    self.zaehler["splits_auf_positionen"] += 1
                    o = self.offen.get(s)
                    if o is not None and s in self.konto.positionen:
                        o["menge"] = self.konto.positionen[s].menge
                        o["preis"] /= f
                        if o["stop"]:
                            o["stop"] /= f
        spy = self.daten.minuten(ref, tag)
        schluss_min = schluss_et(tag)[0] * 60 + schluss_et(tag)[1]
        if spy is None or not spy.zeilen:
            self.zaehler["tage_ohne_referenz"] += 1      # keine Uhr: an diesem Tag wird nicht gehandelt
            self.pending = []
        else:
            if self.variante is Variante.SWING:
                self._swing_tag(tag, spy, schluss_min)
            else:
                self._daytrading_tag(tag, vor, spy, schluss_min)
        self._tagesabschluss(tag, schluss_min)
        if self.variante is Variante.SWING:
            self._swing_signale(tag, schluss_min)

    # ---- Swing ----
    def _swing_tag(self, tag: date, spy: TagMinuten, schluss_min: int) -> None:
        sp_bars = spy.balken
        self._bar_in_engine(sp_bars[0])                 # Uhr, Tageswechsel, T+1-Freigabe
        sigs, pause = self.pending, self.pending_pause
        self.pending = []
        self.z.nachrichten_pause = pause
        symbole = set(self.konto.positionen) | {s.symbol for s in sigs}
        tm = {s: self.daten.minuten(s, tag) for s in symbole}
        tm = {s: t for s, t in tm.items() if t is not None and t.zeilen}
        # Schritt 1: erster Balken der betroffenen Symbole (9:30), damit der Kurs und die Stops bekannt sind
        erste: dict[str, float] = {}
        for s, t in tm.items():
            for i, z in enumerate(t.zeilen):
                if z[0] <= OEFFNUNG_MIN + 1:          # 9:30 und 9:31 (falls der erste Balken fehlt)
                    self._bar_in_engine(t.balken[i])
                    erste[s] = z[4] / SKALA
        zeit = self.bot.uhr
        for sig in sorted(sigs, key=lambda x: (x.richtung != "verkauf", x.rang or 0, x.symbol)):
            kurs = erste.get(sig.symbol)
            if kurs is None:
                self.zaehler["ohne_eroeffnungsbalken"] += 1
                continue
            self._senden(sig, zeit, kurs, tag)
        # Schritt 2: restliche Balken in Zeitfolge, nur fuer Symbole mit Position oder offener Order
        rest = []
        for s, t in tm.items():
            for i, z in enumerate(t.zeilen):
                if z[0] > OEFFNUNG_MIN + 1:
                    rest.append((z[0], s, t, i))
        rest.sort(key=lambda x: (x[0], x[1]))
        for minute, s, t, i in rest:
            if s in self.konto.positionen or any(g.order.symbol == s for g in self.konto.offene_orders):
                self._bar_in_engine(t.balken[i])
        self.z.nachrichten_pause = False
        self._verwerfe_offene_orders(tag, minute_utc(tag, schluss_min))

    def _swing_signale(self, tag: date, schluss_min: int) -> None:
        """Entscheidung nach Boersenschluss von `tag`. Nur Daten bis einschliesslich `tag`."""
        if tag >= self.bis:
            return
        jetzt = minute_utc(tag, schluss_min)
        historie = {}
        for s in self.daten.symbole + [self.daten.referenz]:
            liste = self.daten.verlauf[s].stelle(tag, tag)
            if liste:
                historie[s] = liste
        vorhanden = {s for s, l in historie.items() if l and zu_et(l[-1].zeit).date() == tag}
        kontext = self._kontext(naechster_handelstag(tag), self._handelbar(tag, vorhanden))
        self.zaehler["aufrufe_strategie"] += 1
        lage = self.strategie.lage(jetzt, historie)
        self.pending_pause = lage.nachrichten.status == "pause"
        self.pending = self.strategie.signale(jetzt, historie, kontext)

    # ---- Daytrading ----
    def _daytrading_tag(self, tag: date, vor: date | None, spy: TagMinuten, schluss_min: int) -> None:
        d, p = self.daten, self.strategie.p
        if vor is None:
            return
        or_ende = OEFFNUNG_MIN + p.or_minuten
        bis_min = p.einstieg_bis[0] * 60 + p.einstieg_bis[1]
        refv = d.verlauf[self.daten.referenz]
        refv.stelle(vor, tag)
        vorhanden = set()
        tm: dict[str, TagMinuten] = {}
        ereignis: dict[int, list[str]] = {}
        for s in d.symbole:
            liste = d.verlauf[s].stelle(vor, tag)
            if not liste or zu_et(liste[-1].zeit).date() != vor:
                continue
            vorhanden.add(s)
        handelbar = self._handelbar(tag, vorhanden)
        for s in handelbar:
            liste = d.verlauf[s].liste
            if len(liste) < 20 or liste[-1].schluss < p.min_kurs:
                continue
            if sum(b.volumen * b.schluss for b in liste[-20:]) / 20 < p.min_umsatz:
                continue
            t = d.minuten(s, tag)
            if t is None:
                continue
            tm[s] = t
            spanne = [z for z in t.zeilen if OEFFNUNG_MIN <= z[0] < or_ende]
            if len(spanne) < math.ceil(p.or_min_abdeckung * p.or_minuten) or spanne[-1][4] <= spanne[0][1]:
                continue
            hoch = max(z[2] for z in spanne)
            for z in t.zeilen:
                if or_ende <= z[0] < bis_min and z[4] > hoch:
                    ereignis.setdefault(z[0], []).append(s)
        spy_map = {z[0]: spy.balken[i] for i, z in enumerate(spy.zeilen)}
        gesignalt: set[str] = set()
        self.zaehler["tage_gehandelt"] += 1
        for m in range(OEFFNUNG_MIN, schluss_min):
            b = spy_map.get(m)
            if b is not None:
                self._bar_in_engine(b)
            aktiv = set(self.konto.positionen) | {g.order.symbol for g in self.konto.offene_orders}
            for s in sorted(aktiv):
                t = tm.get(s) or d.minuten(s, tag)
                z = t.zeile(m) if t else None
                if z is not None:
                    self._bar_in_engine(minute_zu_balken(s, tag, z))
            evs = [s for s in ereignis.get(m, []) if s not in gesignalt and s not in self.konto.positionen]
            if not evs:
                continue
            kontext = self._kontext(tag, handelbar)
            if not kontext.freie_plaetze:
                continue
            jetzt = minute_utc(tag, m + 1)
            historie = {d.referenz: list(refv.liste) + spy.bis(m + 1)}
            for s in evs:
                historie[s] = list(d.verlauf[s].liste) + tm[s].bis(m + 1)
            self.zaehler["aufrufe_strategie"] += 1
            lage = self.strategie.lage(jetzt, historie)
            self.z.nachrichten_pause = lage.nachrichten.status == "pause"
            for sig in self.strategie.signale(jetzt, historie, kontext):
                gesignalt.add(sig.symbol)
                letzte = tm[sig.symbol].bis(m + 1)
                if letzte:                      # Engine kennt den aktuellen Kurs des Symbols (Referenzkurs-Pruefung)
                    self._bar_in_engine(letzte[-1])
                self._senden(sig, self.bot.uhr, sig.kurs, tag)
        self.z.nachrichten_pause = False
        self._verwerfe_offene_orders(tag, minute_utc(tag, schluss_min))

    # ---- Tagesende ----
    def _tagesabschluss(self, tag: date, schluss_min: int) -> None:
        kurse = {}
        for s in self.konto.positionen:
            b = self.daten.tagesbalken_roh(s, tag)
            kurse[s] = b.schluss if b is not None else self.konto.positionen[s].letzter_kurs
        self.bot.sync_zustand(kurse, vertraut=True)
        jetzt = minute_utc(tag, schluss_min)
        self.bot.pruefe_notfaelle(jetzt, {})
        self._fuellungen_verarbeiten()
        self.erg.equity[tag] = self.z.kapital
        self.bot.kurse_vergessen(set(self.konto.positionen))
        if self.erg.notstopp_tag is None and Path(self.z.notstopp_markierung).exists():
            self.erg.notstopp_tag = tag
        self._tageswerte_zufuettern(tag)

    def _gruende_sammeln(self) -> None:
        import json
        self.erg.blockiert = self.bot.journal.anzahl_blockiert()
        for (g,) in self.bot.journal.db.execute("SELECT gruende FROM blockierte_orders"):
            for text in json.loads(g):
                name = text.split(":")[0].split(" ")[0]
                self.erg.blockiert_gruende[name] = self.erg.blockiert_gruende.get(name, 0) + 1

    def _fensterende(self, letzter: date) -> None:
        if not self.konto.positionen:
            self._gruende_sammeln()
            return
        kurse = {}
        for s, p in self.konto.positionen.items():
            b = self.daten.tagesbalken_roh(s, letzter)
            kurse[s] = b.schluss if b is not None else p.letzter_kurs
        self.konto.alles_schliessen(kurse, minute_utc(letzter, schluss_et(letzter)[0] * 60 + schluss_et(letzter)[1]),
                                    "fensterende")
        self._fuellungen_verarbeiten()
        self.bot.sync_zustand(vertraut=False)
        self.konto.tag_abschluss(naechster_handelstag(letzter))      # Erloese gelten am Ende als verfuegbar
        self.erg.equity[letzter] = self.konto.kapital()
        self._gruende_sammeln()
