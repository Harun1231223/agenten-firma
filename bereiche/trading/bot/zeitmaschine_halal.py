"""Zeitmaschine: echte Halal-Historie aus SEC EDGAR bauen (wiederaufnehmbar). Nur lesende Abrufe von sec.gov / data.sec.gov.

  abrufen   EDGAR-Daten je Kandidat holen und unter D:\\Firma\\trading-daten\\edgar\\roh\\ zwischenspeichern (setzt fort)
  bauen     aus Zwischenspeicher + Kursen halal-historie.json und halal-statistik.json bauen (kein Netz)
  alles     abrufen, dann bauen (Standard)

Der User-Agent kommt nur aus bot/.env (SEC_USER_AGENT) und wird nie ausgegeben, geloggt oder gespeichert.
Aufruf: D:\\Programme\\python312\\python.exe bereiche\\trading\\bot\\zeitmaschine_halal.py [abrufen|bauen|alles] [--grenze N]
"""
import argparse
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))

from tradingbot import zm_halal_bau as B  # noqa: E402
from tradingbot.edgar import EdgarFehler, EdgarQuelle, parse_submissions  # noqa: E402
from tradingbot.zm_kandidaten import alle  # noqa: E402

ENV = HIER / ".env"
LOG = B.BASIS / "halal-bau.log"
STICHTAGE = [date(2019, 1, 2), date(2020, 1, 2), date(2022, 1, 3), date(2024, 1, 2), date(2025, 12, 1), date(2026, 11, 30)]


def log(text: str) -> None:
    zeile = f"{datetime.now():%H:%M:%S} {text}"
    print(zeile, flush=True)
    B.BASIS.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(zeile + "\n")


def kandidaten() -> list[str]:
    return [s for s in alle() if s not in B.AUSGENOMMEN]


def abrufen(grenze: int | None) -> dict:
    q = EdgarQuelle(ENV)                                   # wirft, wenn SEC_USER_AGENT fehlt (Text ohne Wert)
    syms = kandidaten()[:grenze] if grenze else kandidaten()
    tick = B.BASIS / "company_tickers.json"
    if tick.exists():
        tj = json.loads(tick.read_text(encoding="utf-8"))
    else:
        tj = q.ticker_liste()
        tick.parent.mkdir(parents=True, exist_ok=True)
        tick.write_text(json.dumps(tj), encoding="utf-8")
    ciks = B.cik_tabelle(tj, syms)
    status: dict[str, dict] = {}
    for i, s in enumerate(syms, 1):
        if s not in ciks:
            status[s] = {"stand": "ohne_cik"}
            log(f"{i}/{len(syms)} {s}: keine CIK gefunden")
            continue
        cik, quelle = ciks[s]
        try:
            sub = B.hole(q, B.BASIS, cik, "submissions", melde=log)
            name = (sub or {}).get("name", "")
            if not B.name_passt(s, name, quelle, B.fruehere_namen(sub)):
                status[s] = {"stand": "name_passt_nicht", "cik": cik, "name": name}
                log(f"{i}/{len(syms)} {s}: Name '{name}' passt nicht zur manuellen CIK, uebersprungen")
                continue
            facts = B.hole(q, B.BASIS, cik, "companyfacts", melde=log)
            for zc in B.ZUSATZ_CIK.get(s, ()):
                B.hole(q, B.BASIS, zc, "submissions", melde=log)
                B.hole(q, B.BASIS, zc, "companyfacts", melde=log)
            status[s] = {"stand": "ok" if facts else "keine_companyfacts", "cik": cik, "quelle": quelle, "name": name}
            log(f"{i}/{len(syms)} {s}: {status[s]['stand']} ({name})")
        except EdgarFehler as e:
            status[s] = {"stand": "fehler", "cik": cik, "text": str(e)}
            log(f"{i}/{len(syms)} {s}: FEHLER {e}")
    (B.BASIS / "abruf-status.json").write_text(json.dumps(status, indent=1, ensure_ascii=False), encoding="utf-8")
    return status


def zusatz_daten(s: str) -> list:
    aus = []
    for zc in B.ZUSATZ_CIK.get(s, ()):
        zs, zf = B.lies_roh(B.BASIS, zc, "submissions"), B.lies_roh(B.BASIS, zc, "companyfacts")
        if zs and zf and B.ZUSATZ_NAMEN.get(s, "\0") in (zs.get("name") or "").lower():
            aus.append((zs, zf))
    return aus


def handelstage() -> list[date]:
    import sqlite3
    c = sqlite3.connect(f"file:{B.KURSE_DB.as_posix()}?mode=ro", uri=True, timeout=120)
    try:
        return [date.fromisoformat(t) for (t,) in c.execute("SELECT tag FROM tag WHERE symbol='SPY' ORDER BY tag")]
    finally:
        c.close()


def bauen() -> dict:
    syms = kandidaten()
    tj = json.loads((B.BASIS / "company_tickers.json").read_text(encoding="utf-8"))
    ciks = B.cik_tabelle(tj, syms)
    kurse, splits = B.lade_kurse(syms)
    tage = handelstage()
    alle_daten, infos, ohne = [], {}, {}
    for s in syms:
        if s not in ciks:
            ohne[s] = "keine CIK"
            continue
        cik, quelle = ciks[s]
        sub, facts = B.lies_roh(B.BASIS, cik, "submissions"), B.lies_roh(B.BASIS, cik, "companyfacts")
        if sub is None or facts is None:
            ohne[s] = "EDGAR kennt keine Daten (404) oder nicht abgerufen"
            continue
        if not B.name_passt(s, sub.get("name", ""), quelle, B.fruehere_namen(sub)):
            ohne[s] = "Name passt nicht zur manuellen CIK"
            continue
        daten, info = B.baue_symbol(s, sub, facts, kurse.get(s, []), splits.get(s, []), zusatz=zusatz_daten(s))
        if not daten:
            ohne[s] = f"keine 10-K/10-Q mit Umsatzdaten (Auslandsfirma/Fonds?) {info.get('grund', '')}".strip()
            continue
        infos[s] = info
        alle_daten += daten
    B.schreibe_historie(B.BASIS / "halal-historie.json", alle_daten)
    mit = sorted(infos)
    # Statistik: mit Ersatz-Aktienzahl (Standard) und strenger ohne
    st = B.tageweise_statistik(alle_daten, mit, [t for t in tage if t >= date(2016, 1, 1)], STICHTAGE)
    ab19 = B.tageweise_statistik(alle_daten, mit, [t for t in tage if t >= date(2019, 1, 1)], [])
    ab20 = B.tageweise_statistik(alle_daten, mit, [t for t in tage if date(2020, 1, 1) <= t <= date(2024, 12, 31)], [])
    streng = []
    for s in mit:
        d, _ = B.baue_symbol(s, B.lies_roh(B.BASIS, ciks[s][0], "submissions"), B.lies_roh(B.BASIS, ciks[s][0], "companyfacts"),
                             kurse.get(s, []), splits.get(s, []), ersatz_aktien=False,
                             zusatz=zusatz_daten(s))
        streng += d
    ab20_streng = B.tageweise_statistik(streng, mit, [t for t in tage if date(2020, 1, 1) <= t <= date(2024, 12, 31)], [])
    # Szenarien (lockerer als der Standard, nur Schaetzung): Datei nur fuer "zins_vortragen", "obergrenze" nur Statistik
    szen = {}
    zeitraum = [t for t in tage if date(2020, 1, 1) <= t <= date(2024, 12, 31)]
    for name in ("zins_vortragen", "obergrenze"):
        dd = B.szenario_anwenden(alle_daten, name)
        if name == "zins_vortragen":
            B.schreibe_historie(B.BASIS / "halal-historie-zins-vortragen.json", dd)
        r = B.tageweise_statistik(dd, mit, zeitraum, STICHTAGE)
        szen[name] = {k: v for k, v in r.items() if k != "je_symbol"}
    ber = {
        "erstellt": datetime.now().isoformat(timespec="seconds"),
        "kandidaten": len(syms), "mit_edgar_daten": len(mit), "ohne_edgar_daten": ohne,
        "einreichungen_gesamt": len(alle_daten),
        "einreichungen_marktkap_leer": sum(i["marktkap_leer"] for i in infos.values()),
        "einreichungen_marktkap_nur_mit_ersatz": sum(i["marktkap_nur_mit_ersatz_aktienzahl"] for i in infos.values()),
        "symbole_mit_ersatz_aktienzahl": sorted(s for s, i in infos.items() if i["ersatz_aktienzahl_noetig"]),
        "statistik_2016_2026": {k: v for k, v in st.items() if k != "je_symbol"},
        "statistik_ab_2019": {k: v for k, v in ab19.items() if k != "je_symbol"},
        "statistik_2020_2024": {k: v for k, v in ab20.items() if k != "je_symbol"},
        "statistik_2020_2024_ohne_ersatz_aktienzahl": {k: v for k, v in ab20_streng.items() if k != "je_symbol"},
        "szenarien_2020_2024": szen,
        "klassen_2020_2024": B.symbol_klassen(ab20["je_symbol"]),
        "je_symbol_2020_2024": ab20["je_symbol"],
    }
    (B.BASIS / "halal-statistik.json").write_text(json.dumps(ber, indent=1, ensure_ascii=False), encoding="utf-8")
    log(f"gebaut: {len(mit)} Symbole mit Daten, {len(ohne)} ohne, {len(alle_daten)} Einreichungen")
    return ber


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("was", nargs="?", default="alles", choices=["abrufen", "bauen", "alles"])
    ap.add_argument("--grenze", type=int, default=None, help="nur die ersten N Kandidaten (Test)")
    a = ap.parse_args()
    if a.was in ("abrufen", "alles"):
        abrufen(a.grenze)
    if a.was in ("bauen", "alles"):
        bauen()
