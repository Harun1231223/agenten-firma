"""Vor-B-Trockenlauf: berechnet NUR die Einstell-Anteile je Fenster (Z8) und die Pruefsummen fuer den B-Start.
Keine Strategie, kein Abschnitt B, schreibt nichts ins Register.  Aufruf: python vor_b_trockenlauf.py"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

from tradingbot import zm_walkforward as wf  # noqa: E402
from tradingbot.strategie_varianten import min_trades_einstellen  # noqa: E402
from tradingbot.zm_halal import laden  # noqa: E402
from tradingbot.zm_register import lauf_einstellungen  # noqa: E402
from tradingbot.zm_speicher import BASIS_STANDARD, Speicher  # noqa: E402
from zeitmaschine_lauf import KALENDER, universum  # noqa: E402

HALAL = r"D:\Firma\trading-daten\edgar\halal-historie.json"

sp = Speicher(BASIS_STANDARD)
syms = universum(sp)
h = laden(HALAL)
t = time.time()
aus = []
for fw in wf.fenster_b():
    a = wf.anteil_einstellfenster(h, syms, fw.einstell_von, fw.einstell_bis)
    aus.append({"fenster": fw.nr, "einstell_von": str(fw.einstell_von), "einstell_bis": str(fw.einstell_bis),
                "mit": a["tage_mit_handelbarer_aktie"], "gesamt": a["tage_gesamt"], "anteil": round(a["anteil"], 4),
                "daytrading": min_trades_einstellen("daytrading", a["anteil"]),
                "swing": min_trades_einstellen("swing", a["anteil"])})
le = lauf_einstellungen(HALAL, syms, KALENDER)
print(json.dumps({"fenster": aus, "rechenzeit_s": round(time.time() - t, 1), "symbole_anzahl": len(syms),
                  "halal_sha256": le["halal_sha256"], "symbole_sha256": le["symbole_sha256"],
                  "kalender_sha256": le["kalender_sha256"], "commit": le["commit"],
                  "arbeitsstand_sauber": le["arbeitsstand_sauber"], "spus_tage": bool(sp.fertig("SPUS", "tage"))},
                 indent=1))
