"""Verdrahtung: Order -> Risiko-Pruefung -> Simulator -> Journal -> Melder.
Das ist der einzige Weg, wie eine Order zum Simulator kommt. Nur Paper/Backtest.

Die Engine besitzt die UHR (letzter verarbeiteter Balken, M11), die MARKTDATEN (aus den Balken, M3/M12/M13),
den TAGESWECHSEL (M19) und das zweite Tor bei der FUELLUNG (M1, M2, M3, M8).
"""
from __future__ import annotations

import dataclasses
import math
import time as _time
from datetime import date, datetime, timedelta

from . import notaus
from .journal import Journal
from .konstanten import LIMITS, MAX_DRAWDOWN_NOTSTOPP, Modus, Variante
from .markt import Marktdaten, MarktdatenTracker
from .melder import Melder, formatiere_trade
from .risiko import KontoZustand, Order, erforderliche_aktionen, pruefe_order
from .simulator import Fuellung, PaperKonto
from .zeit import ist_aware, naechster_handelstag, zu_et


class Bot:
    def __init__(self, konto: PaperKonto, zustand: KontoZustand, journal: Journal, melder: Melder,
                 modus: Modus = Modus.PAPER, strikt: bool | None = None, hoechststand_datei_nur_bei_aenderung: bool = False):
        if modus not in (Modus.PAPER, Modus.BACKTEST):
            raise ValueError("Nur Paper oder Backtest. Kein Echtgeld-Pfad.")
        self.konto, self.z, self.journal, self.melder, self.modus = konto, zustand, journal, melder, modus
        self.variante = konto.variante
        assert zustand.variante is konto.variante
        self.tracker = MarktdatenTracker()
        self.uhr: datetime | None = None            # Zeit des letzten verarbeiteten Balkenendes (nur aus Balken, N1)
        self._balken_dauer = timedelta(minutes=1)
        self._eff_kurse: dict[str, float] = {}      # Kurse fuer Kapital/Schliessen: Balkenkurse, vom Aufrufer nur nach unten (N2)
        # Strenge der Zeitmaschine (R1 Aufwaermzeit, R3 nur datierte Halal-Quelle, R4 Terminkalender): im
        # Backtest Pflicht, im Paper-Betrieb aus (Broker-Daten haben Historie, Halal-Liste hat Stand-Datum).
        strikt = (modus is Modus.BACKTEST) if strikt is None else strikt
        if modus is Modus.BACKTEST and not strikt:
            raise ValueError("Backtest nur mit strikten Pruefungen (R1/R3/R4)")
        zustand.aufwaermung_pflicht = zustand.halal_nur_datiert = zustand.kalender_pflicht = bool(strikt)
        # Zeitmaschine (Geschwindigkeit): Hoechststand-Datei nur lesen/schreiben, wenn sich der Wert aendert. Im Paper-Betrieb
        # bleibt es bei False (Datei wird bei jedem Abgleich geprueft).
        self._hs_nur_aenderung = bool(hoechststand_datei_nur_bei_aenderung)
        self._hs_zuletzt: tuple | None = None
        self._tag: date | None = None               # laufender Handelstag (ET)
        self._tagesverlust_gemeldet: date | None = None
        self._kurse: dict[str, float] = {}
        self._fuell_pruefungen: dict[int, list[dict]] = {}
        self._hoechststand_laden()

    # ---- Hoechststand (M16/M20) ----
    def _hoechststand_laden(self) -> None:
        z = self.z
        if not z.hoechststand_datei:
            return
        try:
            gespeichert = notaus.hoechststand_lesen(z.hoechststand_datei)
        except notaus.HoechststandFehler:
            z.hoechststand_defekt = True            # Zustand unbekannt: keine Kaeufe
            return
        if gespeichert is not None:
            wert, halbierung = gespeichert
            z.hoechststand = max(z.hoechststand, wert)
            z.halbierung_aktiv = z.halbierung_aktiv or halbierung
        else:
            notaus.hoechststand_schreiben(z.hoechststand_datei, z.hoechststand, z.halbierung_aktiv)

    def _hoechststand_speichern(self) -> None:
        z = self.z
        if self._hs_nur_aenderung and self._hs_zuletzt == (z.hoechststand, z.halbierung_aktiv):
            return
        if z.hoechststand_datei and not z.hoechststand_defekt:
            try:
                alt = notaus.hoechststand_lesen(z.hoechststand_datei)
            except notaus.HoechststandFehler:
                z.hoechststand_defekt = True
                return
            if alt != (z.hoechststand, z.halbierung_aktiv):
                notaus.hoechststand_schreiben(z.hoechststand_datei, z.hoechststand, z.halbierung_aktiv)
            self._hs_zuletzt = (z.hoechststand, z.halbierung_aktiv)

    def neustart_pruefen(self, jetzt: datetime) -> bool:
        """Hat Harun NEUSTART-FREIGABE abgelegt? Dann gilt das Kapital beim Neustart als neuer Hoechststand
        (Entscheidung Harun 2026-12-15). Ohne Freigabe bleibt der Not-Stopp."""
        self.sync_zustand()
        if not notaus.neustart_nach_freigabe(self.z.notstopp_markierung, self.z.hoechststand_datei, self.z.kapital):
            return False
        self.z.hoechststand = self.z.kapital
        self.z.halbierung_aktiv = False
        self.z.hoechststand_defekt = False
        self._melde("NEUSTART nach Not-Stopp freigegeben, Hoechststand neu gesetzt", jetzt)
        return True

    # ---- Zustand ----
    def sync_zustand(self, kurse: dict[str, float] | None = None, vertraut: bool = False) -> None:
        """Zustand des Risiko-Moduls aus dem Konto ableiten.
        N2: Kurse vom Aufrufer (`kurse`) duerfen nichts aufblasen. Fuer Kapital und Hoechststand zaehlen Balkenkurse;
        ein Aufruferkurs wirkt dort nur, wenn er NIEDRIGER ist. In den Marktdaten (Groessenrechnung) zaehlt der
        HOEHERE Wert, ebenfalls nur strenger. `vertraut=True` nur fuer Kurse aus verarbeiteten Balken (Engine selbst)."""
        z = self.z
        verschaerfung: dict[str, float] = {}
        eff = dict(self._kurse)
        if kurse:
            for sym, v in kurse.items():
                if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) or v <= 0:
                    continue
                sym = sym.upper() if isinstance(sym, str) else sym
                if vertraut:
                    self._kurse[sym] = eff[sym] = float(v)
                    continue
                pos = self.konto.positionen.get(sym)
                basis = self._kurse.get(sym, pos.letzter_kurs if pos else None)
                verschaerfung[sym] = float(v)
                if basis is not None:
                    eff[sym] = min(basis, float(v))
        self._eff_kurse = eff
        z.positionen = self.konto.positionen
        z.abgerechnetes_bargeld = self.konto.abgerechnet
        z.kapital = self.konto.kapital(eff or None)
        if z.kapital > z.hoechststand:
            z.hoechststand = z.kapital
        z.halbierung_nachziehen()
        heute = zu_et(self.uhr).date() if self.uhr else None
        md = {}
        for s in set(self._kurse) | set(self.tracker._kurs) | set(verschaerfung):
            d = self.tracker.daten(s, heute)
            kurs = self._kurse.get(s, d.letzter_kurs)
            if s in verschaerfung:
                kurs = verschaerfung[s] if kurs is None else max(kurs, verschaerfung[s])
            md[s] = dataclasses.replace(d, letzter_kurs=kurs)
        z.marktdaten = md
        self._hoechststand_speichern()

    def _tageswechsel(self, zeit: datetime) -> None:
        """Neuer Handelstag (ET): T+1-Erloese freigeben, Tagesverlust-Bezug neu setzen (M19)."""
        if not ist_aware(zeit):
            return
        tag = zu_et(zeit).date()
        if self._tag is not None and tag <= self._tag:
            return
        neu = self._tag is not None
        self._tag = tag
        self.konto.tag_abschluss(tag)
        self.sync_zustand()
        if neu:
            self.z.kapital_tagesbeginn = self.z.kapital

    def _uhr_vor(self, zeit: datetime) -> None:
        if ist_aware(zeit) and (self.uhr is None or zeit > self.uhr):
            self.uhr = zeit

    def kurse_vergessen(self, behalten: set[str]) -> None:
        """Zeitmaschine (Geschwindigkeit): letzte Kurse von Symbolen ohne Position/Order aus dem Zwischenspeicher
        nehmen. Die Tageswerte (ATR, Volumen) bleiben. Vor einer Order wird der Kurs per Balken neu gesetzt."""
        for k in [s for s in self._kurse if s not in behalten]:
            del self._kurse[k]
        for k in [s for s in self.tracker._kurs if s not in behalten]:
            del self.tracker._kurs[k]

    # ---- Corporate Actions ----
    def split_anwenden(self, symbol: str, faktor: float) -> float:
        """Aktiensplit am Ex-Tag (Zeitmaschine/Paper): Stueckzahl x Faktor, Kurs, Einstieg und Stop / Faktor.
        Bruchteile werden als Bargeld in abgerechnetes Guthaben gutgeschrieben (Barausgleich, wie beim Broker).
        Gibt den Barausgleich zurueck. Aendert nur den Bestand, erzeugt keine Order und kein Trade-Journal."""
        symbol = symbol.upper()
        if not isinstance(faktor, (int, float)) or isinstance(faktor, bool) or not math.isfinite(faktor) or faktor <= 0:
            raise ValueError("Split-Faktor muss positiv und endlich sein")
        for kurse in (self._kurse, self.tracker._kurs):
            if symbol in kurse:
                kurse[symbol] = kurse[symbol] / faktor
        pos = self.konto.positionen.get(symbol)
        if pos is None:
            return 0.0
        neu_menge = pos.menge * faktor
        ganz = int(neu_menge + 1e-9)
        bar = (neu_menge - ganz) * (pos.letzter_kurs / faktor) if neu_menge - ganz > 1e-9 else 0.0
        pos.einstieg /= faktor
        pos.letzter_kurs /= faktor
        if pos.stop is not None:
            pos.stop /= faktor
        if ganz <= 0:
            del self.konto.positionen[symbol]
        else:
            pos.menge = ganz
        self.konto.abgerechnet += bar
        return bar

    # ---- Notfaelle ----
    def pruefe_notfaelle(self, jetzt: datetime, kurse: dict[str, float]) -> list[str]:
        """Setzt Not-Stopp bei 15 %, fuehrt Not-Aus/Schliessen und den Daytrading-Zwangsschluss aus.
        Gibt ausgefuehrte Aktionen zurueck. N1: `jetzt` vom Aufrufer stellt weder Uhr noch Tageswechsel (es kann nur
        Schliessen ausloesen, also nur strenger wirken); `kurse` vom Aufrufer wirken nur nach unten (N2)."""
        self.sync_zustand(kurse)
        return self._notfaelle(jetzt)

    def _notfaelle(self, jetzt: datetime) -> list[str]:
        if self.z.drawdown >= MAX_DRAWDOWN_NOTSTOPP and self.z.notstopp_markierung \
                and not notaus.notstopp_aktiv(self.z.notstopp_markierung):
            notaus.notstopp_setzen(self.z.notstopp_markierung, f"Drawdown {self.z.drawdown:.1%}")
        aktionen = erforderliche_aktionen(self.z, jetzt)
        if notaus.notstopp_aktiv(self.z.notstopp_markierung):
            aktionen.append("NOTSTOPP_ALLES_SCHLIESSEN")
        hart = {"NOTSTOPP_ALLES_SCHLIESSEN", "TAGESVERLUST_ALLES_SCHLIESSEN", "ALLE_POSITIONEN_SCHLIESSEN"}
        if hart & set(aktionen):
            for f in self.konto.alles_schliessen(self._eff_kurse, jetzt, "notaus"):
                self._protokolliere(f, [], "Not-Aus/Limit: Positionen schliessen")
                self._melde_fuellung(f)
            self._melde(f"NOT-AUS {sorted(set(aktionen))}", jetzt)
        elif "DAYTRADING_SCHLUSS_ALLES_SCHLIESSEN" in aktionen:
            for f in self.konto.alles_schliessen(self._eff_kurse, jetzt, "schluss"):
                self._protokolliere(f, [], "Daytrading-Schluss: keine Position ueber Nacht")
                self._melde_fuellung(f)
        elif "KEINE_NEUEN_KAEUFE" in aktionen:
            self.konto.alle_orders_stornieren()   # offene Kauforders raus, Stops bleiben
        tag = self._tag or (zu_et(jetzt).date() if ist_aware(jetzt) else None)
        if self.variante is Variante.SWING and self.z.tagesverlust >= LIMITS[self.variante].tagesverlust \
                and self._tagesverlust_gemeldet != tag:
            self._tagesverlust_gemeldet = tag           # M24: Swing-Tagesverlust meldet an Harun
            self._melde("TAGESVERLUST-LIMIT Swing erreicht: keine neuen Kaeufe, Stops bleiben", jetzt)
        return sorted(set(aktionen))

    def _melde(self, text: str, zeit: datetime) -> None:
        """Ein Fehler im Melder darf nie Orders oder den Not-Aus verhindern."""
        try:
            self.melder.melde(text, zeit)
        except Exception:
            pass

    def _melde_fuellung(self, f: Fuellung) -> None:
        """M21: auch Verkauf, Stop, Not-Aus und Schluss werden gemeldet (nur Symbol, Richtung, Menge, Grund)."""
        self._melde(formatiere_trade(f.symbol, f.richtung, f.menge, f.grund, (f.geprueft.geplantes_risiko_pct * 100
                                                                              if f.geprueft else 0.0)), f.zeit)

    def not_aus_ausfuehren(self, jetzt: datetime, kurse: dict[str, float]) -> float:
        """Misst die Dauer (S9: <= 60 s)."""
        t0 = _time.monotonic()
        self.pruefe_notfaelle(jetzt, kurse)
        return _time.monotonic() - t0

    # ---- Orders ----
    def _blockiere(self, o: Order, gruende: list[str], pruefungen: list[dict]) -> None:
        self.journal.blockiert(zeit=o.zeit, symbol=o.symbol, richtung=o.richtung, menge=o.menge,
                               modus=self.modus, variante=self.variante, gruende=gruende,
                               limit_pruefungen=pruefungen)

    def order(self, o: Order, kurse: dict[str, float] | None = None) -> bool:
        """Pruefen, protokollieren, einreichen. Gibt True zurueck, wenn eingereicht. Die Pruefung wird bei der
        Fuellung mit dem dann aktuellen Zustand wiederholt (siehe _fuell_pruefer)."""
        # N1: kein Tageswechsel und keine Uhr aus der Orderzeit des Aufrufers (nur Balken stellen die Uhr)
        self.sync_zustand(kurse)
        self.z.melder_ausgefallen = self.melder.ausgefallen(o.zeit) if ist_aware(o.zeit) else False
        erg = pruefe_order(o, self.z)
        pr = [vars(p) for p in erg.pruefungen]
        gruende = list(erg.gruende)
        if erg.erlaubt and self.uhr is not None and o.zeit < self.uhr:
            # M11: Die Entscheidungszeit kommt nicht frei vom Aufrufer. Zurueckdatieren (Look-Ahead) ist verboten.
            gruende.append(f"zeit_zurueckdatiert: Order {o.zeit.isoformat()} vor Engine-Uhr {self.uhr.isoformat()}")
            erg = None
        if erg is not None and erg.erlaubt and self.uhr is not None and ist_aware(o.zeit) \
                and o.zeit > self.uhr + self._balken_dauer:
            # N1: Zukunftsdatierte Orders gibt es nicht; die Entscheidungszeit ist hoechstens ein Balken nach der Uhr
            gruende.append(f"zeit_in_zukunft: Order {o.zeit.isoformat()} nach Engine-Uhr {self.uhr.isoformat()} + 1 Balken")
            erg = None
        if erg is None or not erg.erlaubt:
            self._blockiere(o, gruende, pr)
            return False
        self._melde(formatiere_trade(o.symbol, o.richtung, o.menge, o.begruendung or "Signal",
                                     erg.geprueft.geplantes_risiko_pct * 100), o.zeit)   # Melder VOR dem Abschluss
        self.konto.einreichen(erg.geprueft)
        return True

    def _fuell_pruefer(self, g, b):
        """Zweites Tor: Pruefung zur Fuellung mit aktuellem Konto, echtem Eroeffnungskurs und Fuellzeit."""
        o = g.order
        if o.richtung != "kauf":
            return g                                       # Schliessen bleibt immer moeglich
        # Verfall: Daytrading nur am Tag der Entscheidung, Swing bis zum naechsten Handelstag (M8)
        tag_order = zu_et(o.zeit).date()
        tag_fuell = zu_et(b.zeit).date()
        letzter = tag_order if self.variante is Variante.DAYTRADING else naechster_handelstag(tag_order)
        if tag_fuell > letzter:
            return f"order_verfallen: Entscheidung {tag_order}, Fuellung {tag_fuell}"
        self.sync_zustand({b.symbol: b.eroeffnung}, vertraut=True)
        md = self.z.marktdaten.get(b.symbol, Marktdaten())
        self.z.marktdaten[b.symbol] = dataclasses.replace(md, letzter_kurs=b.eroeffnung)
        self.z.melder_ausgefallen = self.melder.ausgefallen(b.zeit)
        neu = dataclasses.replace(o, zeit=b.zeit, referenzkurs=b.eroeffnung)
        erg = pruefe_order(neu, self.z)
        if not erg.erlaubt:
            self._fuell_pruefungen[id(g)] = [vars(p) for p in erg.pruefungen]
            return "bei_fuellung abgelehnt: " + "; ".join(erg.gruende)
        return erg.geprueft            # neu gepruefte Order (echter Fuellkurs, Fuellzeit) wird gefuellt und protokolliert

    def balken(self, b) -> list[Fuellung]:
        self._tageswechsel(b.zeit)
        self._kurse.setdefault(b.symbol, b.eroeffnung)
        fs = self.konto.bar_verarbeiten(b, self._fuell_pruefer)
        self._kurse[b.symbol] = b.schluss
        self.tracker.fuettere(b)                 # erst NACH der Verarbeitung: ATR/Volumen nur aus Tagen davor
        ende = b.zeit + timedelta(minutes=b.dauer_min)
        self._balken_dauer = timedelta(minutes=b.dauer_min)
        self._uhr_vor(ende)
        for f in fs:
            self._protokolliere(f)
            if f.grund != "order" or f.richtung == "verkauf":
                self._melde_fuellung(f)
        for g, grund in self.konto.verworfen:      # M22: nichts verschwindet still
            self.journal.blockiert(zeit=b.zeit, symbol=g.order.symbol, richtung=g.order.richtung, menge=g.order.menge,
                                   modus=self.modus, variante=self.variante, gruende=[grund],
                                   limit_pruefungen=self._fuell_pruefungen.pop(id(g), None)
                                   or [vars(p) for p in g.pruefungen])
        self.konto.verworfen.clear()
        self._fuell_pruefungen.clear()
        # Daytrading-Zwangsschluss am Ende des Balkens (M9); die Zeitmaschine muss pruefe_notfaelle nicht extra rufen
        if self.variante is Variante.DAYTRADING and (self.konto.positionen or self.konto.offene_orders):
            self.sync_zustand()
            self._notfaelle(ende)
        return fs

    def _protokolliere(self, f: Fuellung, pr: list | None = None, grund: str | None = None) -> None:
        g = f.geprueft
        o = g.order if g else None
        pr = [vars(p) for p in g.pruefungen] if g else (pr or [])
        halal = self.z.halal.pruefe(f.symbol, f.zeit)
        self.journal.trade(
            zeit=f.zeit, symbol=f.symbol, richtung=f.richtung, menge=f.menge, preis=f.preis, gebuehr=f.gebuehr,
            slippage_bp=f.slippage_bp, begruendung=(o.begruendung if o and o.begruendung else (grund or f.grund)),
            signal_werte=(o.signal_werte if o else {"ausloeser": f.grund}), modus=self.modus, variante=self.variante,
            halal_status=halal.status, halal_listendatum=halal.listendatum,
            geplantes_risiko_pct=(g.geplantes_risiko_pct * 100 if g else None), stop=(o.stop if o else None),
            limit_pruefungen=(pr if g else [{"name": "systemaktion", "ok": True, "detail": f.grund}]),
            ergebnis=f.ergebnis)
