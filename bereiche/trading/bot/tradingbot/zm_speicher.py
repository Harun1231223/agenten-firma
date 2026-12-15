"""Zeitmaschine: Ablage der Kurshistorie (SQLite, kompakt, AUSSERHALB des Repos).

Aufbau unter `D:\\Firma\\trading-daten\\kurse\\`:
- `kurse.sqlite`: Tagesbalken roh (`tag`), Tagesbalken mit Dividenden-/Split-Bereinigung fuer den Benchmark
  (`tag_gesamt`), Splits (`splits`), Download-Fortschritt (`fortschritt`), Metadaten (`meta`).
- `minuten/<SYMBOL>.sqlite`: ein Eintrag je Handelstag, Minutenbalken der REGULAEREN Handelszeit (9:30-16:00 ET,
  Halbtage bis 13:00) als zlib-gepackte Feldfolge. Vor- und Nachboerse werden nicht gespeichert (Strategie und
  Risiko-Modul kennen nur die regulaere Zeit). Preise als ganze Zahlen in 1/10000 $ (verlustfrei bei 4 Nachkommastellen).

Es werden KEINE Luecken aufgefuellt (KRITERIEN Abschnitt 4): was Alpaca nicht liefert, fehlt auch hier.
Diese Datei enthaelt keine Schluessel und keine Netzwerkzugriffe.
"""
from __future__ import annotations

import functools
import sqlite3
import struct
import zlib
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .daten import Balken
from .zeit import et_offset_stunden, ist_handelstag, schluss_et, von_et, zu_et

BASIS_STANDARD = Path(r"D:\Firma\trading-daten\kurse")
SKALA = 10_000
_ST = struct.Struct("<HIIIII")          # Minute des Tages (ET), O, H, L, C (1/10000 $), Volumen

SCHEMA = """
CREATE TABLE IF NOT EXISTS tag (symbol TEXT NOT NULL, tag TEXT NOT NULL, o REAL, h REAL, l REAL, c REAL, v REAL,
  PRIMARY KEY (symbol, tag)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS tag_gesamt (symbol TEXT NOT NULL, tag TEXT NOT NULL, o REAL, h REAL, l REAL, c REAL, v REAL,
  PRIMARY KEY (symbol, tag)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS splits (symbol TEXT NOT NULL, ex_datum TEXT NOT NULL, art TEXT NOT NULL,
  faktor REAL NOT NULL, quelle TEXT, PRIMARY KEY (symbol, ex_datum, art)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS fortschritt (symbol TEXT NOT NULL, art TEXT NOT NULL, naechster_start TEXT,
  fertig INTEGER NOT NULL DEFAULT 0, balken INTEGER NOT NULL DEFAULT 0, seiten INTEGER NOT NULL DEFAULT 0,
  fehler TEXT, PRIMARY KEY (symbol, art)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT) WITHOUT ROWID;
"""


def kodiere_tag(bars: list[tuple[int, int, int, int, int, int]]) -> bytes:
    """bars: (minute_des_tages, o, h, l, c, v) als ganze Zahlen, aufsteigend nach Minute."""
    return zlib.compress(b"".join(_ST.pack(*b) for b in bars), 6)


def dekodiere_tag(blob: bytes) -> list[tuple[int, int, int, int, int, int]]:
    return list(_ST.iter_unpack(zlib.decompress(blob)))


def _ganzzahl(x: float) -> int:
    return int(round(x * SKALA))


@functools.lru_cache(maxsize=8192)
def _fenster(tag: date) -> tuple[int, int] | None:
    """Regulaere Handelszeit des Tages in Minuten ab 0:00 ET: (Beginn, Ende) oder None (kein Handelstag)."""
    if not ist_handelstag(tag):
        return None
    h, m = schluss_et(tag)
    return 9 * 60 + 30, h * 60 + m


@functools.lru_cache(maxsize=8192)
def _offset(utc_tag: date) -> int:
    return et_offset_stunden(datetime(utc_tag.year, utc_tag.month, utc_tag.day, 12, tzinfo=timezone.utc))


def regulaer(zeit: datetime) -> tuple[date, int] | None:
    """(ET-Tag, Minute des Tages) wenn `zeit` in der regulaeren Handelszeit liegt, sonst None. Schnell (zwischengespeichert)."""
    u = zeit.astimezone(timezone.utc)
    et = u + timedelta(hours=_offset(u.date()))
    f = _fenster(et.date())
    if f is None:
        return None
    m = et.hour * 60 + et.minute
    return (et.date(), m) if f[0] <= m < f[1] else None


def balken_zu_zeile(b: Balken) -> tuple[int, int, int, int, int, int]:
    et = zu_et(b.zeit)
    return (et.hour * 60 + et.minute, _ganzzahl(b.eroeffnung), _ganzzahl(b.hoch), _ganzzahl(b.tief),
            _ganzzahl(b.schluss), max(0, min(int(b.volumen), 2 ** 32 - 1)))


class Speicher:
    """Eine Instanz je Thread (eigene Datenbankverbindungen)."""

    def __init__(self, basis: str | Path = BASIS_STANDARD):
        self.basis = Path(basis)
        (self.basis / "minuten").mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.basis / "kurse.sqlite"), timeout=120)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(SCHEMA)
        self._minuten: dict[str, sqlite3.Connection] = {}

    def schliessen(self) -> None:
        for c in self._minuten.values():
            c.close()
        self._minuten.clear()
        self.db.close()

    # ---- Metadaten und Fortschritt ----
    def meta_setzen(self, k: str, v: str) -> None:
        self.db.execute("INSERT OR REPLACE INTO meta VALUES (?,?)", (k, v))
        self.db.commit()

    def meta(self, k: str) -> str | None:
        r = self.db.execute("SELECT v FROM meta WHERE k=?", (k,)).fetchone()
        return r[0] if r else None

    def fortschritt(self, symbol: str, art: str) -> dict | None:
        r = self.db.execute("SELECT naechster_start,fertig,balken,seiten,fehler FROM fortschritt WHERE symbol=? AND art=?",
                            (symbol.upper(), art)).fetchone()
        return None if r is None else dict(zip(("naechster_start", "fertig", "balken", "seiten", "fehler"), r))

    def fortschritt_setzen(self, symbol: str, art: str, naechster_start: str | None, fertig: bool, balken: int,
                           seiten: int, fehler: str | None = None) -> None:
        self.db.execute("INSERT OR REPLACE INTO fortschritt VALUES (?,?,?,?,?,?,?)",
                        (symbol.upper(), art, naechster_start, int(fertig), balken, seiten, fehler))
        self.db.commit()

    def fertig(self, symbol: str, art: str) -> bool:
        f = self.fortschritt(symbol, art)
        return bool(f and f["fertig"])

    # ---- Tagesbalken ----
    def tage_schreiben(self, symbol: str, balken: list[Balken], tabelle: str = "tag") -> int:
        if tabelle not in ("tag", "tag_gesamt"):
            raise ValueError("tabelle")
        zeilen = [(symbol.upper(), zu_et(b.zeit).date().isoformat(), b.eroeffnung, b.hoch, b.tief, b.schluss,
                   b.volumen) for b in balken]
        self.db.executemany(f"INSERT OR REPLACE INTO {tabelle} VALUES (?,?,?,?,?,?,?)", zeilen)
        self.db.commit()
        return len(zeilen)

    def tage(self, symbol: str, tabelle: str = "tag", bis: date | None = None) -> list[Balken]:
        """Tagesbalken roh (unbereinigt), Beginn 00:00 ET wie bei Alpaca, aufsteigend."""
        if tabelle not in ("tag", "tag_gesamt"):
            raise ValueError("tabelle")
        q = f"SELECT tag,o,h,l,c,v FROM {tabelle} WHERE symbol=?"
        par: list = [symbol.upper()]
        if bis is not None:
            q += " AND tag<=?"
            par.append(bis.isoformat())
        q += " ORDER BY tag"
        aus = []
        for tag, o, h, l, c, v in self.db.execute(q, par):
            d = date.fromisoformat(tag)
            aus.append(Balken(symbol.upper(), von_et(datetime(d.year, d.month, d.day)), o, h, l, c, v, 1440, "sip"))
        return aus

    def symbole_mit_tagen(self) -> list[str]:
        return [r[0] for r in self.db.execute("SELECT DISTINCT symbol FROM tag ORDER BY symbol")]

    # ---- Splits ----
    def splits_schreiben(self, zeilen: list[dict], quelle: str) -> int:
        """Alpaca-Zeilen mit symbol, ex_date, new_rate, old_rate, art. faktor = Stueckzahl-Vervielfacher (4:1 = 4,
        1:10 Reverse = 0,1). Der Preis wird durch den Faktor geteilt."""
        n = 0
        for z in zeilen:
            try:
                f = float(z["new_rate"]) / float(z["old_rate"])
            except (KeyError, ValueError, ZeroDivisionError, TypeError):
                continue
            if f <= 0 or abs(f - 1) < 1e-9 or not z.get("ex_date"):
                continue
            self.db.execute("INSERT OR REPLACE INTO splits VALUES (?,?,?,?,?)",
                            (z["symbol"].upper(), z["ex_date"], z.get("art", "split"), f, quelle))
            n += 1
        self.db.commit()
        return n

    def splits(self, symbol: str | None = None) -> dict[str, list[tuple[date, float]]]:
        q, par = "SELECT symbol,ex_datum,faktor FROM splits", []
        if symbol:
            q += " WHERE symbol=?"
            par.append(symbol.upper())
        aus: dict[str, list[tuple[date, float]]] = {}
        for s, d, f in self.db.execute(q + " ORDER BY symbol,ex_datum", par):
            aus.setdefault(s, []).append((date.fromisoformat(d), f))
        return aus

    # ---- Minuten ----
    def _min_db(self, symbol: str, anlegen: bool) -> sqlite3.Connection | None:
        s = symbol.upper()
        if s in self._minuten:
            return self._minuten[s]
        pfad = self.basis / "minuten" / f"{s}.sqlite"
        if not anlegen and not pfad.exists():
            return None
        c = sqlite3.connect(str(pfad), timeout=120)
        c.execute("PRAGMA journal_mode=WAL")
        c.execute("CREATE TABLE IF NOT EXISTS m (tag TEXT PRIMARY KEY, n INTEGER NOT NULL, blob BLOB NOT NULL) WITHOUT ROWID")
        self._minuten[s] = c
        return c

    def minuten_schreiben(self, symbol: str, balken: list[Balken]) -> tuple[int, int]:
        """Nur regulaere Handelszeit. Gleiche Tage werden zusammengefuehrt (Seitengrenzen mitten im Tag).
        Rueckgabe: (gespeichert, verworfen als Vor-/Nachboerse)."""
        c = self._min_db(symbol, True)
        je_tag: dict[str, dict[int, tuple]] = {}
        verworfen = 0
        for b in balken:
            r = regulaer(b.zeit)
            if r is None:
                verworfen += 1
                continue
            z = (r[1], _ganzzahl(b.eroeffnung), _ganzzahl(b.hoch), _ganzzahl(b.tief), _ganzzahl(b.schluss),
                 max(0, min(int(b.volumen), 2 ** 32 - 1)))
            je_tag.setdefault(r[0].isoformat(), {})[z[0]] = z
        gespeichert = 0
        for tag, neu in je_tag.items():
            r = c.execute("SELECT blob FROM m WHERE tag=?", (tag,)).fetchone()
            if r:
                for z in dekodiere_tag(r[0]):
                    neu.setdefault(z[0], z)
            zeilen = [neu[k] for k in sorted(neu)]
            c.execute("INSERT OR REPLACE INTO m VALUES (?,?,?)", (tag, len(zeilen), kodiere_tag(zeilen)))
            gespeichert += len(zeilen)
        c.commit()
        return gespeichert, verworfen

    def minutentag(self, symbol: str, tag: date) -> list[tuple[int, int, int, int, int, int]] | None:
        c = self._min_db(symbol, False)
        if c is None:
            return None
        r = c.execute("SELECT blob FROM m WHERE tag=?", (tag.isoformat(),)).fetchone()
        return dekodiere_tag(r[0]) if r else None

    def minuten_tage(self, symbol: str) -> dict[str, int]:
        c = self._min_db(symbol, False)
        return {} if c is None else {t: n for t, n in c.execute("SELECT tag,n FROM m")}

    def minuten_symbole(self) -> list[str]:
        return sorted(p.stem for p in (self.basis / "minuten").glob("*.sqlite"))

    def groesse_bytes(self) -> int:
        return sum(p.stat().st_size for p in self.basis.rglob("*") if p.is_file())


@functools.lru_cache(maxsize=4096)
def _tag_basis(tag: date) -> datetime:
    return von_et(datetime(tag.year, tag.month, tag.day))


def minute_zu_balken(symbol: str, tag: date, z: tuple, feed: str = "sip") -> Balken:
    """Eine gespeicherte Zeile -> Balken (Zeit = Balkenbeginn, UTC aware)."""
    zeit = _tag_basis(tag) + timedelta(minutes=z[0])
    return Balken(symbol, zeit, z[1] / SKALA, z[2] / SKALA, z[3] / SKALA, z[4] / SKALA, float(z[5]), 1, feed)
