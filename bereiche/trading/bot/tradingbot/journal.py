"""Journal in SQLite. Jeder Trade mit allen Feldern aus KRITERIEN Abschnitt 3 ("Jeder Trade im Log").
Zusaetzlich werden blockierte Orders protokolliert (Nachweis der Limit-Pruefung).
Keine Kontodaten: nur Prozentwerte und Orderdaten.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime

from .konstanten import Modus, Variante

SCHEMA = """
CREATE TABLE IF NOT EXISTS trades (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  zeit TEXT NOT NULL,
  symbol TEXT NOT NULL,
  richtung TEXT NOT NULL CHECK (richtung IN ('kauf','verkauf')),
  menge INTEGER NOT NULL CHECK (menge > 0),
  preis REAL NOT NULL CHECK (preis > 0),
  gebuehr REAL NOT NULL CHECK (gebuehr >= 0),
  slippage_bp REAL NOT NULL,
  begruendung TEXT NOT NULL CHECK (length(trim(begruendung)) > 0),
  signal_werte TEXT NOT NULL,
  modus TEXT NOT NULL CHECK (modus IN ('backtest','paper')),
  variante TEXT NOT NULL CHECK (variante IN ('daytrading','swing')),
  halal_status TEXT NOT NULL,
  halal_listendatum TEXT,
  geplantes_risiko_pct REAL,
  stop REAL,
  limit_pruefungen TEXT NOT NULL,
  ergebnis REAL
);
CREATE TABLE IF NOT EXISTS blockierte_orders (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  zeit TEXT NOT NULL, symbol TEXT NOT NULL, richtung TEXT NOT NULL, menge INTEGER,
  modus TEXT NOT NULL, variante TEXT NOT NULL, gruende TEXT NOT NULL, limit_pruefungen TEXT NOT NULL
);
"""


class Journal:
    def __init__(self, pfad=":memory:"):
        self.db = sqlite3.connect(str(pfad))
        self.db.executescript(SCHEMA)

    def trade(self, *, zeit: datetime, symbol: str, richtung: str, menge: int, preis: float, gebuehr: float,
              slippage_bp: float, begruendung: str, signal_werte: dict, modus: Modus, variante: Variante,
              halal_status: str, halal_listendatum, geplantes_risiko_pct: float | None, stop: float | None,
              limit_pruefungen: list, ergebnis: float | None = None) -> int:
        cur = self.db.execute(
            "INSERT INTO trades (zeit,symbol,richtung,menge,preis,gebuehr,slippage_bp,begruendung,signal_werte,modus,"
            "variante,halal_status,halal_listendatum,geplantes_risiko_pct,stop,limit_pruefungen,ergebnis) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (zeit.isoformat(), symbol, richtung, menge, preis, gebuehr, slippage_bp, begruendung,
             json.dumps(signal_werte, default=str), Modus(modus).value, Variante(variante).value, halal_status,
             str(halal_listendatum) if halal_listendatum else None, geplantes_risiko_pct, stop,
             json.dumps(limit_pruefungen, default=str), ergebnis))
        self.db.commit()
        return cur.lastrowid

    def blockiert(self, *, zeit: datetime, symbol: str, richtung: str, menge: int | None, modus: Modus,
                  variante: Variante, gruende: list[str], limit_pruefungen: list) -> None:
        self.db.execute(
            "INSERT INTO blockierte_orders (zeit,symbol,richtung,menge,modus,variante,gruende,limit_pruefungen) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (zeit.isoformat(), symbol, richtung, menge, Modus(modus).value, Variante(variante).value,
             json.dumps(gruende), json.dumps(limit_pruefungen, default=str)))
        self.db.commit()

    def alle_trades(self) -> list[dict]:
        cur = self.db.execute("SELECT * FROM trades ORDER BY id")
        spalten = [c[0] for c in cur.description]
        return [dict(zip(spalten, z)) for z in cur.fetchall()]

    def anzahl_blockiert(self) -> int:
        return self.db.execute("SELECT COUNT(*) FROM blockierte_orders").fetchone()[0]
