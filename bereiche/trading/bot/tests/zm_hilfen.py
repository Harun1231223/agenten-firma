"""Synthetische Kursdaten fuer die Zeitmaschinen-Tests (keine echten Kurse). Nicht als Test gesammelt."""
from __future__ import annotations

import random
from datetime import date, datetime, timedelta

from tradingbot.daten import Balken
from tradingbot.zeit import ist_handelstag, schluss_et, von_et
from tradingbot.zm_speicher import Speicher


def handelstage(von: date, bis: date) -> list[date]:
    d, aus = von, []
    while d <= bis:
        if ist_handelstag(d):
            aus.append(d)
        d += timedelta(days=1)
    return aus


def bauen(basis, symbole=("AAA", "BBB", "CCC"), von=date(2017, 1, 3), bis=date(2019, 12, 31),
          minuten_ab=date(2018, 9, 1), drift=0.0004, vol=0.0009, seed=7, split=None, ohne_minuten=(), spy_luecken=()):
    """SPY (Referenz), SPUS (nur tag_gesamt), Aktien mit Minuten ab `minuten_ab`. split = (symbol, ex_datum, faktor)."""
    sp = Speicher(basis)
    tage = handelstage(von, bis)
    rng = random.Random(seed)
    for sym in ("SPY", *symbole):
        kurs = 100.0 + (sum(map(ord, sym)) % 40)
        tag_roh = []
        for d in tage:
            if d < minuten_ab:                       # nur Tagesbalken (schnell)
                o = kurs
                kurs = max(1.0, o * (1 + rng.gauss(drift, 0.011)))
                tag_roh.append(Balken(sym, von_et(datetime(d.year, d.month, d.day)), o, max(o, kurs) * 1.004,
                                      min(o, kurs) * 0.996, kurs, float(rng.randint(2_000_000, 3_000_000)), 1440, "sip"))
                continue
            schluss_min = schluss_et(d)[0] * 60 + schluss_et(d)[1]
            tag_drift = rng.gauss(drift, 0.004)
            zeilen, bars = [], []
            f_split = 1.0
            if split and sym == split[0] and d >= split[1]:
                f_split = split[2]
            if split and sym == split[0] and d == split[1]:
                kurs = kurs / split[2]
            for m in range(570, schluss_min):
                o = kurs
                c = max(1.0, o * (1 + tag_drift / 390 + rng.gauss(0, vol)))
                h, l = max(o, c) * (1 + abs(rng.gauss(0, 0.0003))), min(o, c) * (1 - abs(rng.gauss(0, 0.0003)))
                z = von_et(datetime(d.year, d.month, d.day)) + timedelta(minutes=m)
                bars.append(Balken(sym, z, round(o, 4), round(h, 4), round(l, 4), round(c, 4),
                                   float(rng.randint(4000, 9000)) * (1 / f_split if f_split < 1 else 1), 1, "sip"))
                kurs = c
            tag_roh.append(Balken(sym, von_et(datetime(d.year, d.month, d.day)), bars[0].eroeffnung,
                                  max(b.hoch for b in bars), min(b.tief for b in bars), bars[-1].schluss,
                                  sum(b.volumen for b in bars), 1440, "sip"))
            if sym not in ohne_minuten and not (sym == "SPY" and d in spy_luecken):
                sp.minuten_schreiben(sym, bars)
        sp.tage_schreiben(sym, tag_roh)
    spus = []
    k = 50.0
    for d in tage:
        k *= 1 + rng.gauss(0.0004, 0.008)
        spus.append(Balken("SPUS", von_et(datetime(d.year, d.month, d.day)), k, k, k, k, 1e6, 1440, "sip"))
    sp.tage_schreiben("SPUS", spus, "tag_gesamt")
    if split:
        sp.splits_schreiben([{"symbol": split[0], "ex_date": split[1].isoformat(), "new_rate": split[2],
                              "old_rate": 1, "art": "forward_splits"}], "test")
    for sym in symbole + ("SPY",):
        sp.fortschritt_setzen(sym, "minuten", None, True, 1, 1)
    return sp


def register_vorlage(ziel) -> None:
    """Kopie des Repo-Registers mit ZURUECKGESETZTEN Auswertungen (kein B-Ergebnis, keine Wiederholung, Tresor unberuehrt).
    Die Tests der Register-Regeln brauchen einen unausgewerteten Zustand; das echte Register enthaelt seit 2026-12-16 die
    8 B-Ergebnisse und wird von keinem Test veraendert."""
    import json
    from pathlib import Path
    quelle = Path(__file__).resolve().parents[2] / "varianten-register.json"
    d = json.loads(quelle.read_text(encoding="utf-8"))
    for v in d["varianten"]:
        v["ausgewertet_b"] = None
        v["ergebnis_b"] = None
        v["lauf_b"] = None
        v["tresor"] = None
        v.pop("wiederholungen", None)
    d["tresor_versuche"] = {"daytrading": 0, "swing": 0}
    Path(ziel).write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
