"""Zeitmaschine: Datenqualitaets-Bericht (KRITERIEN Abschnitt 4: Datenluecken, Survivorship-Grenze, Split-Abgleich).

Misst nur, was in der Ablage steht. Nichts wird aufgefuellt oder korrigiert. Liest nur lokale Dateien (kein Netz).
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from .zeit import schluss_et, zu_et
from .zm_speicher import Speicher

SPRUNG = 0.35                 # Tagesbewegung roh ueber 35 % ohne Split-Eintrag gilt als unerklaerter Sprung
ENDE_DATEN = date(2026, 11, 30)


def erwartete_minuten(tag: date) -> int:
    h, m = schluss_et(tag)
    return h * 60 + m - (9 * 60 + 30)


def bericht(sp: Speicher, symbole: list[str] | None = None, referenz: str = "SPY") -> dict:
    splits = sp.splits()
    ref_daten = sorted({zu_et(b.zeit).date() for b in sp.tage(referenz)})
    symbole = symbole or sp.symbole_mit_tagen()
    aus: dict = {"stichtag_ende": str(ENDE_DATEN), "symbole": {}, "feed": sp.meta("feed")}
    for s in symbole:
        tage = sp.tage(s)
        if not tage:
            aus["symbole"][s] = {"tage": 0}
            continue
        ds = [zu_et(b.zeit).date() for b in tage]
        erst, letzt = ds[0], ds[-1]
        soll = [d for d in ref_daten if erst <= d <= letzt]
        fehlt = len(set(soll) - set(ds))
        sprung = []
        ex = {d for d, _ in splits.get(s, [])}
        for a, b, d in zip(tage, tage[1:], ds[1:]):
            if a.schluss > 0 and abs(b.eroeffnung / a.schluss - 1) > SPRUNG and d not in ex:
                sprung.append(str(d))
        mt = sp.minuten_tage(s)
        mq = {}
        if mt:
            tage_mit = [d for d in ds if d.isoformat() in mt]
            quoten = [min(1.0, mt[d.isoformat()] / erwartete_minuten(d)) for d in tage_mit if erwartete_minuten(d) > 0]
            mq = {"minuten_tage": len(mt), "tage_ohne_minuten": len(ds) - len(tage_mit),
                  "minuten_abdeckung_mittel": round(sum(quoten) / len(quoten), 4) if quoten else None,
                  "tage_unter_90_prozent": sum(1 for q in quoten if q < 0.9)}
        aus["symbole"][s] = {"tage": len(ds), "erster": str(erst), "letzter": str(letzt), "fehlende_handelstage": fehlt,
                             "delistet_oder_beendet": letzt < date(2026, 11, 20), "splits": len(ex),
                             "unerklaerte_spruenge": sprung[:10], "anzahl_unerklaerte_spruenge": len(sprung), **mq}
    sy = aus["symbole"]
    mit = [v for v in sy.values() if v.get("tage")]
    aus["zusammenfassung"] = {
        "symbole": len(sy), "mit_tagesdaten": len(mit),
        "delistet_oder_beendet": [s for s, v in sy.items() if v.get("delistet_oder_beendet")],
        "symbole_mit_unerklaerten_spruengen": {s: v["anzahl_unerklaerte_spruenge"] for s, v in sy.items()
                                               if v.get("anzahl_unerklaerte_spruenge")},
        "symbole_mit_minuten": sum(1 for v in sy.values() if v.get("minuten_tage")),
        "minuten_abdeckung_mittel": (round(sum(v["minuten_abdeckung_mittel"] for v in sy.values()
                                               if v.get("minuten_abdeckung_mittel")) /
                                           max(1, sum(1 for v in sy.values() if v.get("minuten_abdeckung_mittel"))), 4)),
        "survivorship": "NICHT messbar: es fehlt die Aktienliste 'wie sie damals war' (EDGAR/Alpaca-Assets inaktiv). "
                        "Die Kandidatenliste stammt aus heutiger Sicht (zm_kandidaten.py); nur die DELISTET-Gegenprobe "
                        "zeigt, dass Alpaca Kurse bis zum Handelsende liefert.",
    }
    return aus


def speichern(sp: Speicher, pfad: str | Path, **kw) -> dict:
    b = bericht(sp, **kw)
    Path(pfad).write_text(json.dumps(b, indent=1, ensure_ascii=False), encoding="utf-8")
    return b
