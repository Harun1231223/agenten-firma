"""Zeitmaschine: S&P-500-Universum (Paket 1, 2026-12-17). Nur lesende Abrufe, nur Tagesdaten, keine Minutendaten, keine Orders.

  liste     Wikipedia-Seiten (CC BY-SA 4.0) holen und Mitgliedschafts-Historie 2016-01 bis 2026-11 bauen
            -> D:\\Firma\\trading-daten\\sp500\\mitglieder.json
  kurse     Tagesdaten und Splits der Symbole in EIGENER Datenbank D:\\Firma\\trading-daten\\sp500\\kurse\\kurse.sqlite
            (die vorhandene kurse.sqlite wird nicht angefasst), Alpaca nur lesend, setzt fort
  cik       CIK je Symbol (SEC-Liste, Namenspruefung; fuer Entfernte: SEC-Namensliste)
  abrufen   EDGAR-Rohdaten (submissions, companyfacts) holen, 5 Anfragen/s, eigener Ordner sp500\\edgar\\roh
  bauen     Halal-Historie (streng, gleiche Regeln) -> sp500\\halal-historie-sp500.json und Zaehlung
  zaehlen   Zahlen fuer den Bericht -> sp500\\zaehlung.json

Aufruf: D:\\Programme\\python312\\python.exe bereiche\\trading\\bot\\zeitmaschine_sp500.py <schritt>
Schluessel und User-Agent nur aus bot/.env, werden nie ausgegeben oder gespeichert.
"""
import hashlib
import json
import sys
import time
import urllib.request
from datetime import date, datetime
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))

from tradingbot import zm_sp500 as Z  # noqa: E402

BASIS = Path(r"D:\Firma\trading-daten\sp500")
ROH = BASIS / "roh"
SEITEN = {"heute": "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies",
          "aenderungen": "https://en.wikipedia.org/wiki/Historical_components_of_the_S%26P_500"}
START, ENDE = date(2016, 1, 1), date(2026, 11, 30)
STAND_HEUTE = date(2026, 12, 7)          # Stand der Seite `List_of_S&P_500_companies` (letzte Bearbeitung laut Seite)
UA_WIKI = "Mozilla/5.0 (Forschungsskript, nur lesend, ein Abruf je Seite)"
LOG = BASIS / "sp500.log"


def log(text: str) -> None:
    z = f"{datetime.now():%H:%M:%S} {text}"
    print(z, flush=True)
    BASIS.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(z + "\n")


def holen(url: str, ziel: Path) -> None:
    ROH.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA_WIKI})
    with urllib.request.urlopen(req, timeout=60) as r:
        ziel.write_bytes(r.read())


def seite(name: str) -> str:
    return (ROH / ("wiki-heute.html" if name == "heute" else "wiki-aenderungen.html")).read_text(encoding="utf-8")


def liste(neu_holen: bool) -> dict:
    for k, url in SEITEN.items():
        ziel = ROH / ("wiki-heute.html" if k == "heute" else "wiki-aenderungen.html")
        if neu_holen or not ziel.exists():
            holen(url, ziel)
            log(f"abgerufen: {url} ({ziel.stat().st_size} Bytes)")
            time.sleep(2)
    heute = Z.parse_heutige(seite("heute"))
    ae = Z.parse_aenderungen(seite("aenderungen"))
    h = Z.rekonstruiere(heute, ae, STAND_HEUTE, START)
    kurve = Z.groessenkurve(h, START, ENDE, 91)
    plus = {}
    for a in ae:
        if a.plus:
            plus.setdefault(h.alias.get(a.plus, a.plus), []).append(a.tag)
    beitritt_abw = [(m.symbol, str(m.beitritt), [str(t) for t in plus.get(m.symbol, [])]) for m in heute
                    if m.beitritt and m.beitritt >= START and (not plus.get(m.symbol) or max(plus[m.symbol]) != m.beitritt)]
    ber = {
        "quelle": SEITEN, "abruf": str(date.today()), "lizenz": "CC BY-SA 4.0 (Wikipedia)",
        "sha256": {k: hashlib.sha256((ROH / n).read_bytes()).hexdigest()
                   for k, n in (("heute", "wiki-heute.html"), ("aenderungen", "wiki-aenderungen.html"))},
        "stand_seite_heute": str(STAND_HEUTE), "zeitraum": [str(START), str(ENDE)],
        "heutige_mitglieder": len(heute), "aenderungen_gesamt": len(ae),
        "aenderungen_nach_stand": [f"{a.tag} +{a.plus} -{a.minus}" for a in h.zukuenftig],
        "umbenennungen": h.alias, "widersprueche": h.widersprueche,
        "beitritt_abweichungen_liste_gegen_tabelle": beitritt_abw,
        "groesse": {str(t): n for t, n in kurve},
        "symbole": sorted(h.alle_symbole()),
        "intervalle": {s: [[str(v), str(b) if b else None] for v, b in iv] for s, iv in sorted(h.intervalle.items())},
        "namen": {s: sorted(n) for s, n in sorted(h.namen.items()) if s in h.intervalle},
        "cik_heute": {m.symbol: m.cik for m in heute if m.cik},
    }
    (BASIS / "mitglieder.json").write_text(json.dumps(ber, indent=1, ensure_ascii=False), encoding="utf-8")
    log(f"Mitglieder: {len(ber['symbole'])} Symbole, Widersprueche {len(h.widersprueche)}, Umbenennungen {len(h.alias)}")
    return ber


def kurse(grenze=None) -> None:
    from tradingbot.zm_download import Herunterlader
    from tradingbot.zm_speicher import Speicher
    syms = json.loads((BASIS / "mitglieder.json").read_text(encoding="utf-8"))["symbole"]
    if grenze:
        syms = syms[:grenze]
    basis = BASIS / "kurse"
    basis.mkdir(parents=True, exist_ok=True)
    assert str(basis).lower() != r"d:\firma\trading-daten\kurse"
    logd = open(basis / "download.log", "a", encoding="utf-8", buffering=1)
    Herunterlader(basis=basis, env_pfad=str(HIER / ".env"), log=lambda t: logd.write(t + "\n")).phase_tage(syms)
    sp = Speicher(basis)
    try:
        n = sp.db.execute("SELECT COUNT(*) FROM fortschritt WHERE art='tage' AND fertig=1").fetchone()[0]
        log(f"Kurse: {n} von {len(syms)} Symbolen fertig, {sp.groesse_bytes() / 1e6:.1f} MB")
    finally:
        sp.schliessen()


if __name__ == "__main__":
    schritt = sys.argv[1] if len(sys.argv) > 1 else ""
    if schritt == "liste":
        liste("--neu" in sys.argv)
    elif schritt == "kurse":
        kurse(int(sys.argv[sys.argv.index("--grenze") + 1]) if "--grenze" in sys.argv else None)
    else:
        from zeitmaschine_sp500_halal import main  # noqa: E402
        sys.exit(main(schritt, sys.argv[2:]))
