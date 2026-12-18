"""Paper-Probelauf: Ausgabe fuer das Dashboard (`data/trading.json`) und Kennzahlen.

Geschrieben werden NUR `kurven.paper`, `kennzahlen.paper` (beide fuer das Hauptkonto), `paperKonten` (alle Konten), die Eintraege mit
quelle "paper" in `trades` (mit Varianten-ID) und der Paper-Absatz in `hinweis`. Alles andere in der Datei bleibt unveraendert. Kurven als Index (Start = 100), Kennzahlen in Prozent: keine
Kontostaende, keine Schluessel, keine Kontodaten. Atomar geschrieben (temporaere Datei, dann ersetzen), UTF-8.
Die Trade-Liste enthaelt wie das Schema verlangt Kurs und Gebuehr der einzelnen Order (Spielgeld, kein Kontostand).
"""
from __future__ import annotations

import json
import math
import os
import sqlite3
from datetime import date
from pathlib import Path

MARKE = "[PAPER-PROBELAUF]"
MAX_TRADES = 300


def kennzahlen(punkte: list[dict], handel: list[dict], periode: str) -> dict:
    """punkte: [{datum, bot, benchmark}] (Index), handel: [{ergebnis}] geschlossene Trades (Ergebnis nach Kosten, $-Vorzeichen)."""
    if not punkte:
        return {}
    bot = [p["bot"] for p in punkte]
    spitze, dd = bot[0], 0.0
    for v in bot:
        spitze = max(spitze, v)
        dd = max(dd, 1 - v / spitze)
    r = [b / a - 1 for a, b in zip(bot, bot[1:])]
    sharpe = None
    if len(r) >= 20:
        m = sum(r) / len(r)
        s = math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1))
        sharpe = round(m / s * math.sqrt(252), 2) if s > 0 else None
    gew = [h["ergebnis"] for h in handel if h["ergebnis"] > 0]
    verl = [-h["ergebnis"] for h in handel if h["ergebnis"] < 0]
    return {"periode": periode, "rendite": round(bot[-1] - 100, 2), "benchmarkRendite": round(punkte[-1]["benchmark"] - 100, 2),
            "maxDrawdown": round(dd * 100, 2), "sharpe": sharpe, "trades": len(handel),
            "trefferquote": round(100 * len(gew) / len(handel), 1) if handel else None,
            "profitFaktor": round(sum(gew) / sum(verl), 2) if verl else None}


def lese_punkte(db: Path, kurse_db: Path, start_kapital: float, basis_tag: str) -> list[dict]:
    """Index-Kurve ab `basis_tag` (= Tag vor dem ersten Handelstag, Schlusskurs): Bot und SPUS (mit Dividenden)."""
    c = sqlite3.connect(f"file:{Path(db).as_posix()}?mode=ro", uri=True)
    k = sqlite3.connect(f"file:{Path(kurse_db).as_posix()}?mode=ro", uri=True)
    try:
        zeilen = c.execute("SELECT tag,kapital FROM tageslauf WHERE tag>=? ORDER BY tag", (basis_tag,)).fetchall()
        spus = dict(k.execute("SELECT tag,c FROM tag_gesamt WHERE symbol='SPUS' AND tag>=? ORDER BY tag", (basis_tag,)).fetchall())
    finally:
        c.close()
        k.close()
    if not zeilen or basis_tag not in spus or zeilen[0][0] != basis_tag:
        return []
    aus = []
    for tag, kap in zeilen:
        if tag not in spus:
            break
        aus.append({"datum": tag, "bot": round(kap / zeilen[0][1] * 100, 3), "benchmark": round(spus[tag] / spus[basis_tag] * 100, 3)})
    return aus


def lese_trades(db: Path, vid: str | None = None) -> tuple[list[dict], list[dict]]:
    """(Trades fuers Dashboard, geschlossene Trades fuer Kennzahlen). `vid` = Variante des Kontos (z. B. "S05")."""
    c = sqlite3.connect(f"file:{Path(db).as_posix()}?mode=ro", uri=True)
    try:
        rows = c.execute("SELECT zeit,symbol,richtung,menge,preis,gebuehr,begruendung,ergebnis FROM trades ORDER BY id").fetchall()
    finally:
        c.close()
    liste, geschlossen, einsatz = [], [], {}
    for zeit, sym, ri, m, p, g, b, erg in rows:
        proz = None
        if ri == "kauf":
            einsatz[sym] = p * m
        elif erg is not None:
            geschlossen.append({"ergebnis": erg})
            proz = round(100 * erg / einsatz[sym], 2) if einsatz.get(sym) else None
        z = {"zeit": zeit, "quelle": "paper", "symbol": sym, "richtung": ri, "menge": m, "preis": round(p, 4),
             "gebuehr": round(g, 4), "ergebnis": proz, "begruendung": b}
        if vid:
            z["variante"] = vid
        liste.append(z)
    return liste[-MAX_TRADES:], geschlossen


def offene_positionen(positionen: list[dict], offen: dict) -> list[dict]:
    """Offene Positionen OHNE Betraege: Symbol, seit wann, Ergebnis und Stop-Abstand in Prozent vom Einstieg."""
    aus = []
    for p in positionen:
        e = p["einstieg"]
        seit = str(offen.get(p["symbol"], {}).get("zeit", ""))[:10]
        aus.append({"symbol": p["symbol"], "seit": seit or None, "ergebnisProzent": round(100 * (p["letzter_kurs"] / e - 1), 2),
                    "stopAbstandProzent": round(100 * (1 - p["stop"] / e), 2) if p.get("stop") else None})
    return aus


def schreibe_dashboard(json_pfad: Path, konten: list[dict], kurse_db: Path, status_satz: str, primaer: str | None = None) -> dict:
    """konten: [{id, db, start, basis_tag, letzter_lauf, positionen}] (Reihenfolge = Anzeige). `kurven.paper`/`kennzahlen.paper`
    fassen nur das Konto `primaer` (Standard: das erste), `paperKonten` enthaelt alle, jeder Trade traegt die Varianten-ID."""
    pfad = Path(json_pfad)
    d = json.loads(pfad.read_text(encoding="utf-8"))
    alle_trades, eintraege = [], []
    for k in konten:
        punkte = lese_punkte(k["db"], kurse_db, 0, k["basis_tag"])
        trades, geschl = lese_trades(k["db"], k["id"])
        alle_trades += trades
        kz = kennzahlen(punkte, geschl, f"{k['start']} bis {punkte[-1]['datum']}") if punkte else None
        eintraege.append({"id": k["id"], "start": k["start"], "letzterLauf": k.get("letzter_lauf"), "kurve": punkte,
                          "kennzahlen": kz or None, "offenePositionen": k.get("positionen", [])}
                        | ({"status": k["status"], "statusGrund": k.get("status_grund")} if k.get("status") else {}))
    prim = next((e for e in eintraege if e["id"] == primaer), eintraege[0] if eintraege else None)
    d.setdefault("kurven", {"backtest": [], "paper": []})["paper"] = prim["kurve"] if prim else []
    d.setdefault("kennzahlen", {"backtest": None, "paper": None, "live": None})["paper"] = prim["kennzahlen"] if prim else None
    d["paperKonten"] = eintraege
    d["trades"] = [t for t in d.get("trades", []) if t.get("quelle") != "paper"] + sorted(alle_trades, key=lambda t: t["zeit"])
    alt = d.get("hinweis", "")
    if MARKE in alt:
        alt = alt.split(MARKE)[0].rstrip()
    d["hinweis"] = (alt + " " if alt else "") + f"{MARKE} {status_satz}"
    text = json.dumps(d, ensure_ascii=False, indent=2) + "\n"
    tmp = Path(str(pfad) + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, pfad)
    return {"konten": len(eintraege), "trades": len(alle_trades)}
