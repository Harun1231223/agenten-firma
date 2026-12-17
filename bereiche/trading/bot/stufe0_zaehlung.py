"""Stufe 0 (nur zaehlen) fuer das Ranglisten-Konzept. Start:
  D:\\Programme\\python312\\python.exe bereiche\\trading\\bot\\stufe0_zaehlung.py

Ein Prozess, nur lesend auf den vorhandenen Daten. Schreibt nach D:\\Firma\\trading-daten\\sp500\\stufe0\\ :
q-tabelle.json (Q je 10-K, kein Ergebnis), stufe0-ergebnis.json, stufe0-tabellen.md. Berechnet und gibt KEINE Rendite aus.
Die Mechanik-Zaehlung (Punkt 4) laeuft nur im Fenster 2018-07-19 bis 2019-12-31 (im Code erzwungen)."""
from __future__ import annotations

import json
import statistics
import sys
import time
from collections import Counter
from datetime import date, datetime
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))

from tradingbot import stufe0 as S  # noqa: E402
from tradingbot.risiko import Kalender  # noqa: E402
from tradingbot.zeit import ist_handelstag  # noqa: E402
from tradingbot.zm_halal import laden as halal_laden  # noqa: E402

BASIS = Path(r"D:\Firma\trading-daten\sp500")
AUS = BASIS / "stufe0"
KALENDER = Path(r"D:\Firma\trading-daten\terminkalender.json")
VON, BIS = date(2018, 7, 1), date(2024, 12, 31)
ERSTER_ERLAUBTER_TAG = date(2018, 7, 19)       # Anfang von Abschnitt A, vorher gibt es keine Marktkapitalisierung


def log(t: str) -> None:
    print(f"{datetime.now():%H:%M:%S} {t}", flush=True)


def halbjahr(d: date) -> str:
    return f"{d.year}-H{1 if d.month <= 6 else 2}"


def med(x):
    return statistics.median(x) if x else None


def halal_uebergaenge(kurse, mitgl, halal, handelstage) -> dict:
    """Reine Datenzaehlung (kein Handel): Wie oft wechselt eine Aktie, die als damaliges Mitglied erlaubt war, auf
    'unbekannt' bzw. 'nicht erlaubt'? Je Jahr, mit Dauer der Unbekannt-Episoden in Handelstagen (Termin-Abstand ca. 10 bis 15)."""
    tage = [t for t in handelstage if t >= ERSTER_ERLAUBTER_TAG]
    je_jahr: dict[int, dict] = {}
    aktien_tage = Counter()
    dauern = []
    for s in mitgl.iv:
        if s not in kurse.tag:
            continue
        zustand, start = None, None
        for i, t in enumerate(tage):
            if not any(v <= S._o(t) < b for v, b in mitgl.iv[s]):
                zustand, start = None, None
                continue
            st = halal.pruefe(s, t).status
            z = je_jahr.setdefault(t.year, {"erlaubt_nach_unbekannt": 0, "erlaubt_nach_nicht_erlaubt": 0,
                                            "unbekannt_wieder_erlaubt": 0})
            if st == "erlaubt":
                aktien_tage[t.year] += 1
            if zustand == "erlaubt" and st == "unbekannt":
                z["erlaubt_nach_unbekannt"] += 1
                start = i
            elif zustand == "erlaubt" and st == "nicht_erlaubt":
                z["erlaubt_nach_nicht_erlaubt"] += 1
            elif zustand == "unbekannt" and st == "erlaubt" and start is not None:
                z["unbekannt_wieder_erlaubt"] += 1
                dauern.append(i - start)
                start = None
            elif zustand == "unbekannt" and st != "unbekannt":
                start = None
            zustand = st
    klassen = {"bis_15_handelstage": sum(1 for d in dauern if d <= 15), "16_bis_60": sum(1 for d in dauern if 15 < d <= 60),
               "ueber_60": sum(1 for d in dauern if d > 60)}
    return {"je_jahr": {str(j): v for j, v in sorted(je_jahr.items())},
            "erlaubte_aktientage_je_jahr": {str(j): n for j, n in sorted(aktien_tage.items())},
            "dauer_unbekannt_episoden_die_endeten": klassen, "episoden_die_endeten": len(dauern)}


def main() -> None:
    AUS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    log("lade Kurse (nur bis 2024-12-31) ...")
    kurse = S.lade_kurse(BASIS / "kurse" / "kurse.sqlite")
    mitgl = S.Mitgliedschaft.aus_datei(BASIS / "mitglieder.json")
    halal = halal_laden(BASIS / "halal-historie-sp500.json")
    kal = Kalender.laden(KALENDER)
    log(f"Kurse {len(kurse.tag)} Symbole, {time.time() - t0:.0f}s")

    # Handelstage: Kalender der Boerse, geprueft gegen die Daten (Tage, an denen mindestens 100 Symbole einen Balken haben)
    je_tag = Counter()
    for s in kurse.tag:
        je_tag.update(kurse.tag[s])
    datentage = {date.fromordinal(o) for o, n in je_tag.items() if n >= 100}
    kal_tage = []
    d = date(2016, 1, 4)
    while d <= BIS:
        if ist_handelstag(d):
            kal_tage.append(d)
        d = date.fromordinal(d.toordinal() + 1)
    nur_kal = sorted(set(kal_tage) - datentage)
    nur_daten = sorted(datentage - set(kal_tage))
    handelstage = kal_tage
    log(f"Kalender-Tage {len(kal_tage)}, Datentage {len(datentage)}, nur Kalender {len(nur_kal)}, nur Daten {len(nur_daten)}")

    termine, entfallen = S.termin_tage(handelstage, kal, VON, BIS)
    log(f"Termine {len(termine)}, entfallen {len(entfallen)}")
    idx = {t: i for i, t in enumerate(handelstage)}

    # ---------- Auswahlmenge an D1 = K-1 (Kaufrangliste) und D2 = K-2 (Verkaufsrangliste)
    je_termin = []
    for n, kt in enumerate(termine):
        d1, d2 = handelstage[idx[kt] - 1], handelstage[idx[kt] - 2]
        zz = {}
        a1 = S.auswahlmenge(kurse, mitgl, halal, d1, zz)
        a2 = S.auswahlmenge(kurse, mitgl, halal, d2)
        je_termin.append({"K": kt, "D1": d1, "D2": d2, "a1": a1, "n1": len(a1), "n2": len(a2), "filter": zz})
        if n % 25 == 0:
            log(f"Auswahl Termin {n + 1}/{len(termine)} {kt} N={len(a1)}")

    # ---------- Q (aus dem letzten 10-K, nur Einreichungsdatum und Daten dieser Einreichung)
    cik = json.loads((BASIS / "edgar" / "cik-status.json").read_text(encoding="utf-8"))
    symbole = sorted({c.symbol for t in je_termin for c in t["a1"]})
    qpfad = AUS / "q-tabelle.json"
    q_tab: dict[str, list[dict] | None] = {}
    log(f"extrahiere Q fuer {len(symbole)} Symbole ...")
    for i, s in enumerate(symbole):
        g = (cik.get(s) or {}).get("gewaehlt")
        q_tab[s] = S.lade_q(BASIS / "edgar" / "roh", g["cik"]) if g else None
        if i % 40 == 0:
            log(f"  Q {i + 1}/{len(symbole)}")
    qpfad.write_text(json.dumps(q_tab, ensure_ascii=False), encoding="utf-8")
    ohne_roh = [s for s, z in q_tab.items() if z is None]
    log(f"Q fertig, ohne Rohdaten/CIK: {len(ohne_roh)} Symbole")

    # ---------- Auswertung je Termin
    zeilen = []
    for t in je_termin:
        d1, a1 = t["D1"], t["a1"]
        gruende = Counter()
        gedeckt = gedeckt_pe = 0
        for c in a1:
            zl = q_tab.get(c.symbol)
            if zl is None:
                gruende["keine Rohdaten/CIK"] += 1
                q = None
            else:
                q, gr = S.q_am(zl, d1)
                if q is None:
                    gruende[gr] += 1
            gedeckt += q is not None
            q2 = S.q_am(zl, d1, ab_periodenende=True)[0] if zl is not None else None
            gedeckt_pe += q2 is not None
        z = {"K": t["K"].isoformat(), "D1": d1.isoformat(), "hj": halbjahr(t["K"]), "n1": t["n1"], "n2": t["n2"],
             "q_gedeckt": gedeckt, "q_gedeckt_ab_periodenende": gedeckt_pe, "q_gruende": dict(gruende),
             "filter": t["filter"], "bezahlbar": {str(int(c)): S.anteil_bezahlbar(a1, c) for c in S.KAPITALE}}
        zeilen.append(z)

    def block(sel):
        ns = [z["n1"] for z in sel]
        if not ns:
            return None
        mn = min(sel, key=lambda z: (z["n1"], z["K"]))
        qg = sum(z["q_gedeckt"] for z in sel)
        qp = sum(z["q_gedeckt_ab_periodenende"] for z in sel)
        qn = sum(z["n1"] for z in sel)
        return {"termine": len(sel), "median": med(ns), "min": mn["n1"], "min_datum": mn["K"], "max": max(ns),
                "unter_25": sum(1 for x in ns if x < 25), "unter_30": sum(1 for x in ns if x < 30),
                "n2_min": min(z["n2"] for z in sel), "n2_median": med([z["n2"] for z in sel]),
                "q_abdeckung": qg / qn if qn else None, "q_abdeckung_ab_periodenende": qp / qn if qn else None,
                "q_abdeckung_termin_min": min((z["q_gedeckt"] / z["n1"] for z in sel if z["n1"]), default=None),
                "bezahlbar": {kap: {sk: statistics.mean([z["bezahlbar"][kap][sk] for z in sel if z["n1"]])
                                    for sk in ("voll", "halb", "hoechstposition", "hoechstposition_halb")}
                              for kap in (str(int(c)) for c in S.KAPITALE)},
                "bezahlbar_min": {kap: {sk: min(z["bezahlbar"][kap][sk] for z in sel if z["n1"])
                                        for sk in ("voll", "halb")}
                                  for kap in (str(int(c)) for c in S.KAPITALE)}}

    ab = [z for z in zeilen if date.fromisoformat(z["D1"]) >= ERSTER_ERLAUBTER_TAG]
    vor = [z for z in zeilen if z not in ab]
    je_hj = {}
    for h in sorted({z["hj"] for z in ab}):
        je_hj[h] = block([z for z in ab if z["hj"] == h])
    gesamt = block(ab)
    gruende_ges = Counter()
    for z in ab:
        gruende_ges.update(z["q_gruende"])
    filter_mittel = {}
    for z in ab:
        for k, v in z["filter"].items():
            filter_mittel[k] = filter_mittel.get(k, 0) + v
    filter_mittel = {k: v / len(ab) for k, v in filter_mittel.items()}

    # ---------- Mechanik NUR Abschnitt A
    log("Mechanik Abschnitt A ...")
    q_fuer_sim: dict[str, list[dict]] = {s: (z or []) for s, z in q_tab.items()}
    von_o, bis_o = S._o(S.ABSCHNITT_A[0]), S._o(S.ABSCHNITT_A[1])
    fehlt = [s for s, iv in mitgl.iv.items() if s not in q_fuer_sim and s in kurse.tag
             and any(v <= bis_o and von_o < b for v, b in iv)]
    log(f"Symbole im Fenster ohne Q-Zeilen (nie in der Auswahl der Termine): {len(fehlt)} - lade nach")
    for s in fehlt:
        g = (cik.get(s) or {}).get("gewaehlt")
        q_fuer_sim[s] = (S.lade_q(BASIS / "edgar" / "roh", g["cik"]) if g else None) or []
    sim = []
    for mit_q in (True, False):
        for regel in ("termin", "sofort"):
            for risiko in (S.RISIKO_PRO_TRADE, S.RISIKO_PRO_TRADE / 2.0):
                for k in S.K_RASTER:
                    r = S.zaehle_variante_a(kurse, mitgl, halal, q_fuer_sim, kal, handelstage, k, risiko=risiko,
                                            kapital=5000.0, mit_q=mit_q, unbekannt_regel=regel)
                    sim.append(r)
                    log(f"  q={mit_q} regel={regel} risiko={risiko} k={k}: Trades {r['trades']}, "
                        f"Quote {r['quote_mittel_alle_tage']:.3f}")

    log("Halal-Uebergaenge (Datenzaehlung) ...")
    uebergaenge = halal_uebergaenge(kurse, mitgl, halal, handelstage)
    erg = {"halal_uebergaenge": uebergaenge, "erstellt": datetime.now().isoformat(timespec="seconds"), "termine_gesamt": len(termine),
           "termine_entfallen": entfallen, "kalender_nur": [d.isoformat() for d in nur_kal],
           "daten_nur": [d.isoformat() for d in nur_daten],
           "vor_ersten_erlaubten_tag": [{"K": z["K"], "D1": z["D1"], "n1": z["n1"]} for z in vor],
           "gesamt": gesamt, "je_halbjahr": je_hj, "q_gruende_gesamt": dict(gruende_ges),
           "q_symbole_ohne_rohdaten": ohne_roh, "filter_verlust_mittel_je_termin": filter_mittel,
           "je_termin": zeilen, "mechanik_abschnitt_a": sim}
    (AUS / "stufe0-ergebnis.json").write_text(json.dumps(erg, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"fertig in {time.time() - t0:.0f}s, nach {AUS / 'stufe0-ergebnis.json'}")


if __name__ == "__main__":
    main()
