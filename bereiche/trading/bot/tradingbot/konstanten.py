"""Harte Limits aus bereiche/trading/risiko/KRITERIEN.md (Abschnitte 2 und 3).

Absichtlich KONSTANTEN im Code: keine Konfigdatei, keine Umgebungsvariable,
kein Parameter kann sie lockern. Aenderung nur durch neue Freigabe von Harun
und Aenderung dieser Datei (der Test test_konstanten_unveraendert haelt die Werte fest).
Alle Datenklassen sind frozen.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType


class Variante(str, Enum):
    DAYTRADING = "daytrading"
    SWING = "swing"


class Modus(str, Enum):
    """Es gibt absichtlich KEINEN Modus fuer Echtgeld."""
    BACKTEST = "backtest"
    PAPER = "paper"


@dataclass(frozen=True)
class Limits:
    risiko_pro_trade: float          # Anteil des Kapitals
    min_stop_atr: float              # Mindest-Stopabstand in ATR
    max_positionsgroesse: float      # Anteil des Kapitals
    max_offene_positionen: int
    max_summe_risiko: float          # Anteil des Kapitals
    tagesverlust: float              # Anteil des Kapitals bei Tagesbeginn
    slippage_bp: float               # Basis
    slippage_stress_bp: float


LIMITS = MappingProxyType({
    Variante.DAYTRADING: Limits(0.005, 1.0, 0.25, 4, 0.02, 0.015, 10.0, 20.0),
    Variante.SWING: Limits(0.010, 1.0, 0.20, 5, 0.05, 0.03, 5.0, 10.0),
})

# Gleich fuer beide Varianten
HALBIERUNG_DRAWDOWN = 0.075       # Risiko pro Trade halbiert bis neuer Hoechststand
MAX_DRAWDOWN_NOTSTOPP = 0.15      # alles schliessen, Stopp, Neustart nur durch Harun
HALAL_LISTE_MAX_ALTER_TAGE = 120
DAYTRADING_SCHLUSS_ET = (15, 50)  # Daytrading schliesst spaetestens 15:50 ET, danach keine Kaeufe
BOERSE_OEFFNUNG_ET = (9, 30)
BOERSE_SCHLUSS_ET = (16, 0)

# Pause-Fenster (ET)
FOMC_DAY_FENSTER = ((13, 30), (15, 0))   # Daytrading: keine Kaeufe in diesem Fenster
FOMC_SWING_BIS = (15, 0)                 # Swing: am FOMC-Tag keine Kaeufe vor 15:00
DATEN_TERMIN_BIS = (10, 0)               # CPI/Arbeitsmarkt: keine Kaeufe vor 10:00
VORTAG_RISIKO_FAKTOR = 0.5               # Swing, Handelstag vor Termin: halbe Positionsgroesse

# Kostenmodell (Abschnitt 2)
GEBUEHR_PRO_AKTIE = 0.005
GEBUEHR_MIN = 1.0
GEBUEHR_MAX_ANTEIL = 0.01
REGULATORISCH_VERKAUF = 0.0001           # 0,01 % des Verkaufswerts
MAX_ANTEIL_TAGESVOLUMEN = 0.005          # 0,5 % des 20-Tage-Durchschnittsvolumens
MIN_KURS = 5.0
MIN_TAGESUMSATZ = 10_000_000.0
PAPER_STARTKAPITAL = 5000.0

# Technische Plausibilitaet (KEIN Wert aus KRITERIEN, nur Schutz gegen falsche Eingaben, bewusst eng)
REFERENZKURS_MAX_ABWEICHUNG = 0.05       # Referenzkurs einer Order darf hoechstens 5 % vom Marktkurs der Engine abweichen

# Waechter-Schwellen (Abschnitt 8, S10-S13)
KURS_VERALTET_SEKUNDEN = 60
BALKEN_LUECKE_MINUTEN = 3
AUSREISSER_SPRUNG = 0.08
VERBINDUNG_WEG_SEKUNDEN = 60
EINZELVERLUST_FAKTOR = 2.0               # Verlust > 2 x geplantes Risiko
SCHNELLVERLUST_ANTEIL = 2.0 / 3.0        # 2/3 des Tagesverlust-Limits ...
SCHNELLVERLUST_MINUTEN = 30              # ... innerhalb von 30 Minuten
KONTO_ABWEICHUNG = 0.005
MELDER_AUSFALL_MINUTEN = 10
NTFY_TOPIC_MIN_LAENGE = 32

# Halal (AAOIFI, VORLAEUFIG, Harun hat Standard noch nicht endgueltig bestaetigt)
HALAL_MAX_SCHULDEN = 0.30
HALAL_MAX_ZINSANLAGEN = 0.30
HALAL_MAX_UNERLAUBTE_EINNAHMEN = 0.05

# Es gibt nur diese Paper-URL. Keine Live-URL im Code.
ALPACA_PAPER_URL = "https://paper-api.alpaca.markets"
ALPACA_DATEN_URL = "https://data.alpaca.markets"
