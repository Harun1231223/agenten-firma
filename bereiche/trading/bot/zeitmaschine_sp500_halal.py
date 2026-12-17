"""S&P-500-Universum, Schritte cik / abrufen / bauen / zaehlen (Aufruf ueber zeitmaschine_sp500.py).

EDGAR: nur lesend, nur www.sec.gov / data.sec.gov, 5 Anfragen/s (edgar.MIN_ABSTAND_SEKUNDEN), User-Agent nur aus bot/.env.
Eigener Zwischenspeicher D:\\Firma\\trading-daten\\sp500\\edgar\\roh; vorhandene Rohdateien des alten Baus
(D:\\Firma\\trading-daten\\edgar\\roh) werden nur GELESEN. Die alte halal-historie.json und die alte kurse.sqlite werden nie
geschrieben. Halal-Regeln: exakt die des alten Baus (zm_halal_bau.baue_symbol, halal.bewerte), nichts gelockert.
"""
import gzip
import hashlib
import json
import sys
import time
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))

from tradingbot import edgar, zm_halal_bau as B, zm_sp500 as Z  # noqa: E402
from tradingbot.halal import ERLAUBT, NICHT_ERLAUBT, UNBEKANNT, HalalHistorie  # noqa: E402
from tradingbot.zm_halal import laden as halal_laden  # noqa: E402

BASIS = Path(r"D:\Firma\trading-daten\sp500")
EDG = BASIS / "edgar"
ALT_EDGAR = Path(r"D:\Firma\trading-daten\edgar")
KURSE_NEU = BASIS / "kurse" / "kurse.sqlite"
KURSE_ALT = Path(r"D:\Firma\trading-daten\kurse\kurse.sqlite")
ENV = HIER / ".env"
LOG = BASIS / "sp500.log"
ZEITRAUM = (date(2020, 1, 1), date(2024, 12, 31))
STICHTAG = date(2026, 11, 30)


def log(text: str) -> None:
    z = f"{datetime.now():%H:%M:%S} {text}"
    print(z, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(z + "\n")


def mitglieder() -> dict:
    return json.loads((BASIS / "mitglieder.json").read_text(encoding="utf-8"))


def historie_aus(m: dict) -> Z.Historie:
    h = Z.Historie()
    h.intervalle = {s: [(date.fromisoformat(v), date.fromisoformat(b) if b else None) for v, b in iv]
                    for s, iv in m["intervalle"].items()}
    h.namen = {s: set(n) for s, n in m["namen"].items()}
    return h


# ------------------------------------------------------------------ Rohdaten holen (neu oder alt lesen)
def hole2(q, cik: int, art: str, melde=log) -> dict | None:
    neu, alt = B.pfad_roh(EDG, cik, art), B.pfad_roh(ALT_EDGAR, cik, art)
    if neu.exists():
        return B.hole(q, EDG, cik, art, melde=melde)
    if alt.exists():                                   # nur lesen, in den neuen Speicher uebernehmen
        j = B._gz_lesen(alt)
        B._gz_schreiben(neu, j)
        return None if j.get("_keine_daten") else j
    return B.hole(q, EDG, cik, art, melde=melde)


def namensliste_holen() -> str:
    pfad = EDG / "cik-lookup-data.txt"
    if not pfad.exists():
        ua = edgar.lade_user_agent(ENV)
        req = urllib.request.Request("https://www.sec.gov/Archives/edgar/cik-lookup-data.txt",
                                     headers={"User-Agent": ua, "Accept-Encoding": "gzip"})
        with urllib.request.urlopen(req, timeout=300) as r:
            roh = r.read()
            if r.headers.get("Content-Encoding", "").lower() == "gzip":
                roh = gzip.decompress(roh)
        EDG.mkdir(parents=True, exist_ok=True)
        pfad.write_bytes(roh)
        log(f"SEC-Namensliste geholt: {len(roh) / 1e6:.1f} MB")
    return pfad.read_text(encoding="latin-1")


def ticker_liste() -> dict[str, tuple[int, str]]:
    """Aktuelle SEC-Kuerzelliste (aus dem alten Bau gelesen, kein neuer Abruf noetig)."""
    tj = json.loads((ALT_EDGAR / "company_tickers.json").read_text(encoding="utf-8"))
    aus = {}
    for v in tj.values():
        aus.setdefault(str(v["ticker"]).upper(), (int(v["cik_str"]), v.get("title", "")))
    return aus


# ------------------------------------------------------------------ Schritt: abrufen (CIK finden und Rohdaten holen)
def abrufen(grenze: int | None = None) -> dict:
    m = mitglieder()
    h = historie_aus(m)
    syms = m["symbole"][:grenze] if grenze else m["symbole"]
    q = edgar.EdgarQuelle(ENV)                              # wirft ohne User-Agent (Text ohne Wert)
    namensliste = Z.lese_namensliste(namensliste_holen())
    tick = ticker_liste()
    manuell = dict(B.MANUELLE_CIK)
    status = {}
    for i, s in enumerate(syms, 1):
        namen = set(m["namen"].get(s, []))
        kand = Z.kandidaten_cik(s, namen, m["cik_heute"], tick, namensliste, manuell)
        gewaehlt = None
        versuche = []
        for cik, quelle in kand:
            try:
                sub = hole2(q, cik, "submissions")
            except edgar.EdgarFehler as e:
                versuche.append({"cik": cik, "quelle": quelle, "ergebnis": f"fehler {e.code}"})
                continue
            if sub is None:
                versuche.append({"cik": cik, "quelle": quelle, "ergebnis": "keine submissions"})
                continue
            if not Z.geprueft(quelle, namen, sub.get("name", ""), B.fruehere_namen(sub)):
                versuche.append({"cik": cik, "quelle": quelle, "ergebnis": "name_passt_nicht"})
                continue
            if quelle != "wikipedia-liste" and not Z.hat_berichte_im_zeitraum(sub, h.intervalle.get(s, [])):
                versuche.append({"cik": cik, "quelle": quelle, "ergebnis": "keine_berichte_im_zeitraum"})
                continue
            try:
                facts = hole2(q, cik, "companyfacts")
            except edgar.EdgarFehler as e:
                versuche.append({"cik": cik, "quelle": quelle, "ergebnis": f"companyfacts fehler {e.code}"})
                continue
            if not facts:
                versuche.append({"cik": cik, "quelle": quelle, "ergebnis": "keine companyfacts"})
                continue
            gewaehlt = {"cik": cik, "quelle": quelle, "name": sub.get("name", "")}
            versuche.append({"cik": cik, "quelle": quelle, "ergebnis": "ok"})
            break
        status[s] = {"gewaehlt": gewaehlt, "versuche": versuche}
        if i % 25 == 0 or i == len(syms):
            log(f"abrufen {i}/{len(syms)}")
    # Zusatz-CIK (XOM) wie im alten Bau
    for s, zl in B.ZUSATZ_CIK.items():
        if s in status and status[s]["gewaehlt"]:
            for zc in zl:
                hole2(q, zc, "submissions")
                hole2(q, zc, "companyfacts")
    EDG.mkdir(parents=True, exist_ok=True)
    (EDG / "cik-status.json").write_text(json.dumps(status, indent=1, ensure_ascii=False), encoding="utf-8")
    ok = sum(1 for v in status.values() if v["gewaehlt"])
    log(f"abrufen fertig: {ok} von {len(syms)} mit CIK und companyfacts")
    return status


# ------------------------------------------------------------------ Schritt: bauen
def zusatz(s: str) -> list:
    aus = []
    for zc in B.ZUSATZ_CIK.get(s, ()):
        zs, zf = B.lies_roh(EDG, zc, "submissions"), B.lies_roh(EDG, zc, "companyfacts")
        if zs and zf and B.ZUSATZ_NAMEN.get(s, "\0") in (zs.get("name") or "").lower():
            aus.append((zs, zf))
    return aus


def bauen() -> dict:
    m = mitglieder()
    status = json.loads((EDG / "cik-status.json").read_text(encoding="utf-8"))
    syms = [s for s in m["symbole"] if status.get(s, {}).get("gewaehlt")]
    kurse, splits = B.lade_kurse(syms, KURSE_NEU)
    alle, infos, ohne = [], {}, {}
    for s in m["symbole"]:
        g = status.get(s, {}).get("gewaehlt")
        if not g:
            ohne[s] = "keine CIK/companyfacts gefunden: " + ", ".join(v["ergebnis"] for v in status.get(s, {}).get("versuche", [])) \
                if status.get(s, {}).get("versuche") else "keine CIK-Kandidaten"
            continue
        sub, facts = B.lies_roh(EDG, g["cik"], "submissions"), B.lies_roh(EDG, g["cik"], "companyfacts")
        daten, info = B.baue_symbol(s, sub, facts, kurse.get(s, []), splits.get(s, []), zusatz=zusatz(s))
        if not daten:
            ohne[s] = "keine 10-K/10-Q mit Umsatzdaten (Auslandsfirma?)"
            continue
        infos[s] = info
        alle += daten
    ziel = BASIS / "halal-historie-sp500.json"
    B.schreibe_historie(ziel, alle)
    sha = hashlib.sha256(ziel.read_bytes()).hexdigest()
    ber = {"erstellt": datetime.now().isoformat(timespec="seconds"), "symbole_gesamt": len(m["symbole"]),
           "mit_edgar_daten": len(infos), "ohne_edgar_daten": ohne, "einreichungen": len(alle),
           "marktkap_leer": sum(i["marktkap_leer"] for i in infos.values()), "sha256_historie": sha}
    (BASIS / "halal-bau-sp500.json").write_text(json.dumps(ber, indent=1, ensure_ascii=False), encoding="utf-8")
    log(f"gebaut: {len(infos)} Symbole mit Daten, {len(ohne)} ohne, {len(alle)} Einreichungen, sha256 {sha[:12]}")
    return ber


# ------------------------------------------------------------------ Schritt: zaehlen
def handelstage() -> list[date]:
    import sqlite3
    c = sqlite3.connect(f"file:{KURSE_ALT.as_posix()}?mode=ro", uri=True, timeout=120)
    try:
        return [date.fromisoformat(t) for (t,) in c.execute("SELECT tag FROM tag WHERE symbol='SPY' ORDER BY tag")]
    finally:
        c.close()


def kurstage(symbole: list[str]) -> dict[str, list[date]]:
    import sqlite3
    c = sqlite3.connect(f"file:{KURSE_NEU.as_posix()}?mode=ro", uri=True, timeout=120)
    try:
        return {s: [date.fromisoformat(t) for (t,) in c.execute("SELECT tag FROM tag WHERE symbol=? AND c IS NOT NULL ORDER BY tag", (s,))]
                for s in symbole}
    finally:
        c.close()


def fehlende_felder(d) -> list[str]:
    """Welche Kennzahlen fehlen einer Einreichung (gleiche Pruefung wie halal.bewerte, Reihenfolge der Felder)."""
    f = []
    if d.zinsschulden is None:
        f.append("zinsschulden")
    if d.zinsanlagen is None:
        f.append("zinsanlagen")
    if d.umsatz is None or (d.umsatz or 0) <= 0:
        f.append("umsatz")
    if d.unerlaubte_einnahmen is None:
        f.append("zinsertrag")
    if not [x for x in d.marktkap if x and x > 0]:
        f.append("marktkap")
    return f


def zaehlen() -> dict:
    m = mitglieder()
    h = historie_aus(m)
    ziel = BASIS / "halal-historie-sp500.json"
    neu = halal_laden(ziel)
    alt = halal_laden(ALT_EDGAR / "halal-historie.json")
    zeilen = {}
    for z in json.loads(ziel.read_text(encoding="utf-8")):
        zeilen[(z["symbol"].upper(), z["veroeffentlicht"])] = z
    from tradingbot.halal import Fundamentaldaten
    alt_syms = [s for s in __import__("zeitmaschine_halal").kandidaten()]            # die 191 des alten Baus
    tage_alle = handelstage()
    tage = [t for t in tage_alle if ZEITRAUM[0] <= t <= ZEITRAUM[1]]
    snap = [STICHTAG] if STICHTAG in tage_alle else [max(t for t in tage_alle if t <= STICHTAG)]
    tage_z = tage + snap

    def status_neu(s, t):
        p = neu.pruefe(s, t)
        g = p.grund
        if p.status == UNBEKANNT and g == "Kennzahl fehlt" and p.listendatum:
            z = zeilen.get((s, p.listendatum.isoformat()))
            if z:
                d = Fundamentaldaten(z["symbol"], z.get("branche"), z.get("zinsschulden"), z.get("zinsanlagen"),
                                     list(z.get("marktkap") or []), z.get("umsatz"), z.get("unerlaubte_einnahmen"),
                                     p.listendatum, z.get("sic"))
                g = "Kennzahl fehlt: " + "+".join(fehlende_felder(d))
        return p.status, g

    def status_alt(s, t):
        p = alt.pruefe(s, t)
        return p.status, p.grund

    mit = lambda t: h.mitglieder(t)                                     # noqa: E731
    z_neu = Z.zaehle_tage(tage_z, mit, status_neu)
    z_alt = Z.zaehle_tage(tage_z, lambda t: set(alt_syms), status_alt)
    z_alt_im = Z.zaehle_tage(tage_z, lambda t: set(alt_syms) & h.mitglieder(t), status_alt)
    # Vereinigung: Mitglieder, fuer die der alte Bau Daten hat, zaehlen mit dem ALTEN Status (identisch laut Abgleich unten)
    z_neu_ohne_alt = Z.zaehle_tage(tage_z, lambda t: h.mitglieder(t) - set(alt_syms), status_neu)
    z_vereinigung = Z.vereinigung(z_alt, z_neu_ohne_alt)
    # Abgleich Ueberschneidung alt gegen neu (gleiche Symbole, gleicher Tag)
    abw, geprueft_n, beispiele = 0, 0, []
    for t in tage_z[::5]:
        for s in h.mitglieder(t) & set(alt_syms):
            a, n = status_alt(s, t)[0], status_neu(s, t)[0]
            geprueft_n += 1
            if a != n:
                abw += 1
                if len(beispiele) < 15:
                    beispiele.append(f"{s} {t}: alt {a}, neu {n}")
    # Gruende (2020-2024, Mitglieder)
    n_tage = len(tage)
    gr: Counter = Counter()
    for z in z_neu[:n_tage]:
        for k, v in z["gruende"].items():
            gr[k] += v
    nur_zins_tage = sum(v for (st, g), v in gr.items() if g == "Kennzahl fehlt: zinsertrag")
    fehlt_gesamt = sum(v for (st, g), v in gr.items() if g.startswith("Kennzahl fehlt"))
    # je Symbol: Tage, an denen nur der Zinsertrag fehlte, und alle gesperrten Tage
    nz: Counter = Counter()
    gesperrt: Counter = Counter()
    from dataclasses import replace as _ers
    from tradingbot.halal import bewerte as _bewerte
    ob_tage = 0                                    # NUR STATISTIK (Obergrenze): Zinsertrag dort = 0 gesetzt, nichts gespeichert
    ob_je_hj: Counter = Counter()
    for t in tage:
        for s in h.mitglieder(t):
            st, g = status_neu(s, t)
            if st != ERLAUBT:
                gesperrt[s] += 1
                if g == "Kennzahl fehlt: zinsertrag":
                    nz[s] += 1
                    p = neu.pruefe(s, t)
                    z = zeilen.get((s, p.listendatum.isoformat())) if p.listendatum else None
                    if z:
                        d0 = Fundamentaldaten(z["symbol"], z.get("branche"), z.get("zinsschulden"), z.get("zinsanlagen"),
                                              list(z.get("marktkap") or []), z.get("umsatz"), 0.0, p.listendatum, z.get("sic"))
                        if _bewerte(d0)[0] == ERLAUBT:
                            ob_tage += 1
                            ob_je_hj[Z.halbjahr(t)] += 1
    # Kursdaten-Anteil (Survivorship K1)
    kt = kurstage(sorted(h.alle_symbole()))
    kurs = {}
    fehlen_tage = ges_tage = 0
    je_hj: dict[str, list[int]] = {}
    erlaubt_ohne_kurs = erlaubt_ges = 0
    z_by_day = {z["tag"]: z for z in z_neu}
    for t in tage:
        mm = h.mitglieder(t)
        ohne = [s for s in mm if not Z.kurs_vorhanden(kt, s, t)]
        fehlen_tage += len(ohne)
        ges_tage += len(mm)
        a = je_hj.setdefault(Z.halbjahr(t), [0, 0])
        a[0] += len(ohne)
        a[1] += len(mm)
        er = z_by_day[t]["erlaubt"]
        erlaubt_ges += len(er)
        erlaubt_ohne_kurs += sum(1 for s in er if not Z.kurs_vorhanden(kt, s, t))
    # Symbole ohne jeden Kurs
    ohne_jeden = sorted(s for s in h.alle_symbole() if not kt.get(s))
    ohne_im_zeitraum = sorted(s for s in h.alle_symbole()
                              if not any(ZEITRAUM[0] <= d <= ZEITRAUM[1] for d in kt.get(s, [])) and
                              any((b is None or b > ZEITRAUM[0]) and v <= ZEITRAUM[1] for v, b in h.intervalle[s]))
    # Mitglieder-Zahl und Stichtag-Details
    def snap_zeile(z):
        return {"erlaubt": len(z["erlaubt"]), "nicht_erlaubt": len(z["nicht_erlaubt"]), "unbekannt": len(z["unbekannt"])}
    s_tag = snap[0]
    ber = {
        "erstellt": datetime.now().isoformat(timespec="seconds"), "zeitraum": [str(ZEITRAUM[0]), str(ZEITRAUM[1])],
        "momentaufnahme_tag": str(s_tag),
        "alt_191": {"symbole": len(alt_syms), "halbjahre": Z.mittel_je_halbjahr(z_alt[:n_tage]),
                    "gesamt": Z.gesamt_mittel(z_alt[:n_tage]), "momentaufnahme": snap_zeile(z_alt[-1])},
        "alt_nur_indexmitglieder": {"halbjahre": Z.mittel_je_halbjahr(z_alt_im[:n_tage]), "gesamt": Z.gesamt_mittel(z_alt_im[:n_tage]),
                                    "momentaufnahme": snap_zeile(z_alt_im[-1])},
        "neu_index": {"halbjahre": Z.mittel_je_halbjahr(z_neu[:n_tage]), "gesamt": Z.gesamt_mittel(z_neu[:n_tage]),
                      "momentaufnahme": snap_zeile(z_neu[-1]), "mitglieder_momentaufnahme": len(h.mitglieder(s_tag))},
        "vereinigung_alt_neu": {"halbjahre": Z.mittel_je_halbjahr(z_vereinigung[:n_tage]), "gesamt": Z.gesamt_mittel(z_vereinigung[:n_tage]),
                                "momentaufnahme": snap_zeile(z_vereinigung[-1])},
        "abgleich_ueberschneidung": {"geprueft_symbol_tage": geprueft_n, "abweichend": abw, "beispiele": beispiele},
        "sperrgruende_neu_2020_2024_wertpapier_tage": [
            {"status": st, "grund": g, "tage": v, "anteil_aller_mitglieder_tage": v / ges_tage if ges_tage else None}
            for (st, g), v in gr.most_common(25)],
        "mitglieder_tage_2020_2024": ges_tage,
        "nur_zinsertrag_fehlt": {
            "wertpapier_tage": nur_zins_tage, "anteil_der_kennzahl_fehlt_tage": nur_zins_tage / fehlt_gesamt if fehlt_gesamt else None,
            "aktien_mit_mindestens_einem_tag": len(nz),
            "aktien_ueber_haelfte_ihrer_gesperrten_tage": sum(1 for s, v in nz.items() if v * 2 > gesperrt[s]),
            "aktien_mit_gesperrten_tagen": len(gesperrt),
            "obergrenze_statistik": {"hinweis": "NUR Statistik: Zinsertrag = 0 gesetzt, uebrige Pruefungen unveraendert; keine Datei, kein Standard",
                                     "zusaetzlich_erlaubte_wertpapier_tage": ob_tage,
                                     "zusaetzlich_erlaubt_im_mittel_je_tag": ob_tage / n_tage,
                                     "je_halbjahr_mittel": {k: v / sum(1 for t in tage if Z.halbjahr(t) == k)
                                                            for k, v in sorted(ob_je_hj.items())}}},
        "ohne_kursdaten": {
            "mitglieder_tage_ohne_kurs": fehlen_tage, "anteil": fehlen_tage / ges_tage if ges_tage else None,
            "je_halbjahr": {k: v[0] / v[1] for k, v in sorted(je_hj.items())},
            "erlaubte_tage_ohne_kurs": erlaubt_ohne_kurs, "erlaubte_tage": erlaubt_ges,
            "symbole_ohne_jeden_kurs": ohne_jeden, "symbole_ohne_kurs_im_zeitraum": ohne_im_zeitraum,
            "symbole_im_index_2016_2026": len(h.alle_symbole())},
    }
    (BASIS / "zaehlung.json").write_text(json.dumps(ber, indent=1, ensure_ascii=False), encoding="utf-8")
    log("Zaehlung geschrieben")
    return ber


def main(schritt: str, args: list[str]) -> int:
    grenze = int(args[args.index("--grenze") + 1]) if "--grenze" in args else None
    if schritt == "abrufen":
        abrufen(grenze)
    elif schritt == "bauen":
        bauen()
    elif schritt == "zaehlen":
        zaehlen()
    else:
        print(__doc__)
        return 2
    return 0
