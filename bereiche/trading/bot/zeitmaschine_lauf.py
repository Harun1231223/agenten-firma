"""Zeitmaschine bedienen (nur Backtest, nur Paper-Simulator, kein Netz, kein Broker).

  funktionstest   kleiner Ausschnitt aus Abschnitt A (In-Sample), EINE Variante mit Grundeinstellung. Zeigt nur, dass die
                  Maschine laeuft. Es werden keine Renditen ausgegeben.
  walkforward     Abschnitt B (10 Fenster) fuer EINE registrierte Variante. Verbraucht Varianten-Kontingent!
                  Nur nach Pruefung durch den risiko-manager und mit echter Halal-Historie.
  tresor          der einzige Tresor-Lauf je Haltedauer. Nur nach Pruefung und Bestaetigung durch Harun/risiko-manager.
  qualitaet       Datenqualitaets-Bericht der Ablage.

Aufruf:  D:\\Programme\\python312\\python.exe zeitmaschine_lauf.py funktionstest [--variante S01] [--von 2017-03-01] [--bis 2017-06-30]
"""
import argparse
import json
import os
import sys
import time
from datetime import date

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

from tradingbot import zm_walkforward as wf  # noqa: E402
from tradingbot.konstanten import Variante as Haltedauer  # noqa: E402
from tradingbot.risiko import Kalender  # noqa: E402
from tradingbot.strategie_varianten import VARIANTEN  # noqa: E402
from tradingbot.zm_daten import Daten  # noqa: E402
from tradingbot.zm_halal import laden as halal_laden, test_historie  # noqa: E402
from tradingbot.zm_kandidaten import BENCHMARK, REFERENZ, alle  # noqa: E402
from tradingbot.zm_lauf import Lauf  # noqa: E402
from tradingbot.zm_speicher import BASIS_STANDARD, Speicher  # noqa: E402

KALENDER = r"D:\Firma\trading-daten\terminkalender.json"
ERGEBNISSE = r"D:\Firma\trading-daten\ergebnisse"


def universum(sp: Speicher) -> list[str]:
    """Symbole mit fertigen Tages- UND Minutendaten (alles andere wird ehrlich ausgelassen)."""
    return [s for s in alle() if s not in (BENCHMARK, REFERENZ) and sp.fertig(s, "tage") and sp.fertig(s, "minuten")]


def funktionstest(a) -> int:
    sp = Speicher(a.basis)
    v = VARIANTEN[a.variante]
    syms = universum(sp)
    von, bis = date.fromisoformat(a.von), date.fromisoformat(a.bis)
    daten = Daten(sp, syms)
    # NUR Funktionstest: alle Symbole als "erlaubt" eingetragen. Das ist KEINE Halal-Pruefung.
    halal = test_historie(syms, date(2015, 12, 1), bis)
    kal = Kalender.laden(KALENDER)
    strat = v.baue({}, termine=kal)
    t = time.time()
    e = Lauf(daten, strat, Haltedauer(v.haltedauer), von, bis, a.kapital, halal, kal, name=strat.name).run()
    out = {"hinweis": "Funktionstest auf Abschnitt A, Halal = Testdaten (alle erlaubt), Grundeinstellung. Keine Kennzahl ist ein Ergebnis.",
           "variante": v.id, "von": str(von), "bis": str(bis), "symbole_im_universum": len(daten.symbole),
           "handelstage_gerechnet": len(e.equity), "trades": len(e.handel), "laufzeit_s": round(time.time() - t, 1),
           "zaehler": e.zaehler, "blockiert_gruende": e.blockiert_gruende, "notstopp": str(e.notstopp_tag),
           "ausstiegsgruende": {g: sum(1 for h in e.handel if h.grund == g) for g in {h.grund for h in e.handel}}}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


def qualitaet(a) -> int:
    from tradingbot.zm_qualitaet import speichern
    sp = Speicher(a.basis)
    b = speichern(sp, os.path.join(a.basis, "qualitaet.json"))
    print(json.dumps(b["zusammenfassung"], indent=1, ensure_ascii=False))
    return 0


def walkforward(a, register_pfad=None) -> int:
    from concurrent.futures import ProcessPoolExecutor
    from tradingbot.zm_register import Register, lauf_einstellungen
    if not a.bestaetigt_durch_risiko_manager:
        print("Abbruch: Abschnitt B verbraucht Varianten-Kontingent. Erst nach Pruefung durch den risiko-manager "
              "(--bestaetigt-durch-risiko-manager).")
        return 2
    if not a.halal_datei:
        print("Abbruch: echte Halal-Historie noetig (--halal-datei, aus EDGAR). Test-Historie ist fuer B nicht erlaubt.")
        return 2
    sp = Speicher(a.basis)
    v = VARIANTEN[a.variante]
    reg = Register(register_pfad) if register_pfad else Register()
    freigabe = reg.freigabe_b(v)          # Wiederholung ohne Register-Eintrag bricht HIER ab, vor dem Rechnen (Z6)
    syms = universum(sp)
    lauf = lauf_einstellungen(a.halal_datei, syms, KALENDER)
    cfg = {"basis": a.basis, "symbole": syms, "halal": {"art": "datei", "pfad": a.halal_datei}, "kalender": KALENDER}
    wf.kontext_aus_konfig(cfg)
    daten = wf._CTX["daten"]
    with ProcessPoolExecutor(max_workers=a.prozesse, initializer=wf.kontext_aus_konfig, initargs=(cfg,)) as ex:
        res = wf.walk_forward(v, a.kapital, freigabe, ex, fortschritt=print)
        # 1.11 und 1.14 (Z-Vorgabe risiko-manager 2026-12-17): im Lauf mitrechnen und in der Ergebnisdatei speichern
        print("Parameter-Stabilitaet (1.11) ...")
        stabil = wf.nachbar_stabilitaet(v, res, a.kapital, freigabe, daten, ex)
        print("Kapital-Staffel (1.14) ...")
        staffel = wf.kapital_staffel(v, res, wf.KAPITAL_STAFFEL, freigabe, daten, ex)
    n_versuche = reg.anzahl_ausgewertet(v.haltedauer) + (0 if reg.eintrag(v.id).get("ausgewertet_b") else 1)
    aus = wf.auswerten(res, daten, a.kapital, n_versuche)
    aus["parameter_stabilitaet"] = stabil
    aus["kapital_staffel"] = {str(int(k)): x for k, x in staffel.items()}
    aus["kriterien_rechnerisch"] = wf.kriterien(aus, v.haltedauer)
    os.makedirs(ERGEBNISSE, exist_ok=True)
    pfad = os.path.join(ERGEBNISSE, f"B-{v.id}-{date.today()}.json")
    n = 1
    while os.path.exists(pfad):            # nie eine fruehere Ergebnisdatei ueberschreiben
        n += 1
        pfad = os.path.join(ERGEBNISSE, f"B-{v.id}-{date.today()}-lauf{n}.json")
    with open(pfad, "w", encoding="utf-8") as f:
        json.dump(aus, f, indent=1, ensure_ascii=False, default=str)
    reg.b_eintragen(v, str(date.today()), {"datei": pfad, "vorsprung_pp": aus["gesamt"].get("vorsprung_pp"),
                                           "trades": aus["gesamt"].get("trades"),
                                           "max_drawdown": aus["gesamt"].get("max_drawdown")}, lauf)
    print("fertig:", pfad)
    return 0


def main(argv) -> int:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("funktionstest", "walkforward", "qualitaet"):
        s = sub.add_parser(name)
        s.add_argument("--basis", default=str(BASIS_STANDARD))
        s.add_argument("--variante", default="S01", choices=sorted(VARIANTEN))
        s.add_argument("--von", default="2017-03-01")
        s.add_argument("--bis", default="2017-06-30")
        s.add_argument("--kapital", type=float, default=5000.0)
        s.add_argument("--halal-datei")
        s.add_argument("--prozesse", type=int, default=3)
        s.add_argument("--bestaetigt-durch-risiko-manager", action="store_true")
    a = p.parse_args(argv)
    return {"funktionstest": funktionstest, "walkforward": walkforward, "qualitaet": qualitaet}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
