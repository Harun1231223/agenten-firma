"""Paper-Probelauf: Abgleich der Indexliste mit der aktuellen Wikipedia-Seite (nur Bericht, aendert NICHTS).

Die Liste in `paper/mitglieder-paper.json` bestimmt, welche Aktien neu gekauft werden duerfen (zusammen mit Halal 'erlaubt').
Aenderungen im Index werden nicht automatisch uebernommen: Differenzen stehen im Bericht, Harun/die rechte Hand tragen sie nach.
Ein Verkauf wegen Indexaustritt gibt es nicht (nur Halal-Abbau und Strategie-Ausstiege). Lizenz der Quelle: CC BY-SA 4.0.
"""
from __future__ import annotations

import urllib.request
from datetime import date

from . import zm_sp500 as Z

URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"


def abgleich(betrieb, html: str | None = None, heute: date | None = None) -> dict:
    heute = heute or date.today()
    if html is None:
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (Forschungsskript, nur lesend, ein Abruf)"})
        with urllib.request.urlopen(req, timeout=60) as r:
            html = r.read().decode("utf-8", errors="replace")
    web = {m.symbol for m in Z.parse_heutige(html)}
    meins = {s for s, iv in betrieb._mitglieder().items() if any(v <= heute and (b is None or heute < b) for v, b in iv)}
    return {"nur_auf_wikipedia": sorted(web - meins), "nur_in_meiner_liste": sorted(meins - web),
            "anzahl_wikipedia": len(web), "anzahl_meine_liste": len(meins)}
