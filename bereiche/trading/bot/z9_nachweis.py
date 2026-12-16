"""Z9-Nachweis (automatisch): neue Halal-Datei gegen die alte (Pruefsumme d213c275...), je Einreichung und je Tag.
Pflicht: (a) ORCL 2019-2022 nicht erlaubt (10-K und alle Tage), (b) ADI 2020-02-19 erlaubt, Schuld ~5,49 Mrd., (c) KEINE Einreichung
und KEIN Tag wird lockerer (lockerer = neu 'erlaubt', vorher nicht). Aufruf:  python z9_nachweis.py [--neu PFAD] [--alt PFAD]; Exit 0 = Nachweis erbracht.
Liest nur Dateien, schreibt nichts (ausser auf die Konsole). Keine Strategie, kein Register."""
import argparse
import hashlib
import json
import os
import sys
from datetime import date, timedelta

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

from tradingbot.halal import ERLAUBT, HalalHistorie, bewerte  # noqa: E402
from tradingbot.zm_halal import laden  # noqa: E402

BASIS = r"D:\Firma\trading-daten\edgar"
NEU = os.path.join(BASIS, "halal-historie.json")
ALT = os.path.join(BASIS, "archiv", "halal-historie.vor-Z9.json")
ALT_SHA256 = "d213c275adf727edc89aa5a555c2c44efa3b6fd2e2227ed5a3858f59f0dc128c"
RANG = {"nicht_erlaubt": 0, "unbekannt": 1, "erlaubt": 2}


def sha(pfad) -> str:
    h = hashlib.sha256()
    with open(pfad, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def pruefe(neu_pfad=NEU, alt_pfad=ALT) -> dict:
    fehler = []
    alt_sha = sha(alt_pfad)
    if alt_sha != ALT_SHA256:
        fehler.append(f"alte Datei hat nicht die erwartete Pruefsumme ({alt_sha[:8]}...)")
    zn, za = json.load(open(neu_pfad, encoding="utf-8")), json.load(open(alt_pfad, encoding="utf-8"))
    if len(zn) != len(za):
        fehler.append(f"Zeilenzahl verschieden: neu {len(zn)}, alt {len(za)}")
    # je Einreichung: gleiche Reihenfolge, gleicher Schluessel
    wechsel, lockerer, strenger, schuld_kleiner = {}, [], 0, 0
    for n, a in zip(zn, za):
        if (n["symbol"], n["veroeffentlicht"], n["umsatz"]) != (a["symbol"], a["veroeffentlicht"], a["umsatz"]):
            fehler.append("Reihenfolge/Schluessel der Einreichungen verschieden")
            break
    for n, a in zip(zn, za):
        sn = bewerte(_fd(n))[0]
        sa = bewerte(_fd(a))[0]
        if n["zinsschulden"] is not None and a["zinsschulden"] is not None and n["zinsschulden"] < a["zinsschulden"] - 0.5:
            schuld_kleiner += 1
        if sn != sa:
            wechsel[(sa, sn)] = wechsel.get((sa, sn), 0) + 1
            if sn == ERLAUBT:
                lockerer.append((n["symbol"], n["veroeffentlicht"], sa, sn))
            else:
                strenger += 1
    # je Tag (Wochentage 2016-01-01 bis 2026-11-30, alle Symbole): Tagesstatus aus der HalalHistorie
    laden(neu_pfad)      # Dateiformat wie im Lauf lesbar (zm_halal.laden), sonst Fehler
    hn, ha = HalalHistorie([_fd(z) for z in zn]), HalalHistorie([_fd(z) for z in za])
    syms = sorted({z["symbol"] for z in zn})
    tag_lockerer, tag_strenger, tage_gesamt = 0, 0, 0
    t0, t1 = date(2016, 1, 1), date(2026, 11, 30)
    tage = [t0 + timedelta(days=i) for i in range((t1 - t0).days + 1) if (t0 + timedelta(days=i)).weekday() < 5]
    for s in syms:
        for t in tage:
            tage_gesamt += 1
            x, y = hn.pruefe(s, t).status, ha.pruefe(s, t).status
            if x != y:
                if x == ERLAUBT:
                    tag_lockerer += 1
                else:
                    tag_strenger += 1
    orcl = {z["veroeffentlicht"]: z for z in zn if z["symbol"] == "ORCL"}
    orcl_jahre = {}
    for j in (2019, 2020, 2021, 2022):
        tg = [t for t in tage if t.year == j]
        orcl_jahre[j] = sum(1 for t in tg if hn.pruefe("ORCL", t).status == ERLAUBT)
    for tag, minimum in (("2019-06-21", None), ("2020-06-22", 71.5e9), ("2021-06-21", None), ("2022-06-21", None)):
        z = orcl.get(tag)
        if z is None or bewerte(_fd(z))[0] == ERLAUBT:
            fehler.append(f"ORCL {tag} nicht 'nicht erlaubt'")
        elif minimum and z["zinsschulden"] < minimum:
            fehler.append(f"ORCL {tag} Schuld unter {minimum:.3g}")
    if any(orcl_jahre.values()):
        fehler.append(f"ORCL an erlaubten Tagen 2019-2022: {orcl_jahre} (muss 0 sein)")
    adi = next((z for z in zn if z["symbol"] == "ADI" and z["veroeffentlicht"] == "2020-02-19"), None)
    if adi is None or bewerte(_fd(adi))[0] != ERLAUBT or not (5.4e9 <= adi["zinsschulden"] <= 5.6e9):
        fehler.append("ADI 2020-02-19: nicht erlaubt oder Schuld nicht ~5,49 Mrd.")
    if lockerer:
        fehler.append(f"{len(lockerer)} Einreichungen lockerer: {lockerer[:5]}")
    if tag_lockerer:
        fehler.append(f"{tag_lockerer} Wertpapier-Tage lockerer")
    return {"ok": not fehler, "fehler": fehler, "alt_sha256": alt_sha, "neu_sha256": sha(neu_pfad),
            "einreichungen": len(zn), "statuswechsel_einreichung": {f"{k[0]} -> {k[1]}": v for k, v in sorted(wechsel.items())},
            "einreichungen_lockerer": len(lockerer), "einreichungen_strenger": strenger,
            "einreichungen_mit_hoeherer_schuld_unterschied_nach_unten": schuld_kleiner,
            "tage_geprueft_wertpapier_tage": tage_gesamt, "tage_lockerer": tag_lockerer, "tage_strenger": tag_strenger,
            "orcl_erlaubte_tage_2019_2022": orcl_jahre}


def _fd(z):
    from tradingbot.halal import Fundamentaldaten
    return Fundamentaldaten(symbol=z["symbol"], branche=z.get("branche"), zinsschulden=z.get("zinsschulden"),
                            zinsanlagen=z.get("zinsanlagen"), marktkap=list(z.get("marktkap") or []), umsatz=z.get("umsatz"),
                            unerlaubte_einnahmen=z.get("unerlaubte_einnahmen"),
                            veroeffentlicht=date.fromisoformat(z["veroeffentlicht"]), sic=z.get("sic"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--neu", default=NEU)
    ap.add_argument("--alt", default=ALT)
    a = ap.parse_args()
    r = pruefe(a.neu, a.alt)
    print(json.dumps(r, indent=1, ensure_ascii=False))
    sys.exit(0 if r["ok"] else 1)
