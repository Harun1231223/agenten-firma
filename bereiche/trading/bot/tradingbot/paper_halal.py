"""Paper-Probelauf: Halal-Daten aktuell halten (SEC EDGAR, nur lesend, 5 Anfragen/s, User-Agent nur aus bot/.env).

Statt alle Firmen jeden Tag abzufragen, liest das Modul den EDGAR-TAGESINDEX (`daily-index/.../form.JJJJMMTT.idx`, eine Datei je
Handelstag) und holt nur fuer Firmen mit einer NEUEN 10-K/10-Q (auch /A) `submissions` und `companyfacts` neu. Danach werden die
Zeilen dieser Firma mit demselben Code und denselben strengen Regeln neu gebaut (`zm_halal_bau.baue_symbol`, `halal.bewerte`).
Nichts wird gelockert: fehlende Kennzahl = unbekannt, veraltet (> 120 Tage) = unbekannt.

Zeitpunkt: Der Index eines Tages D steht erst nach D bereit. `halal.HalalHistorie` laesst eine Einreichung ohnehin erst ab dem
naechsten Handelstag gelten (Z2). Fuer die Verarbeitung von Tag D muss der Index bis zum Vortag eingelesen sein; sonst
`HalalAktualisierungFehler` (Folge im Aufrufer: keine neuen Kaeufe, Verkaeufe wegen Halal-Abbau bleiben moeglich).
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from . import zm_halal_bau as B
from .edgar import FORMULARE, EdgarFehler, EdgarQuelle
from .halal import HalalHistorie
from .zeit import ist_handelstag, vorheriger_handelstag
from .zm_halal import laden as halal_laden

SP500 = Path(r"D:\Firma\trading-daten\sp500")
INDEX_URL = "https://www.sec.gov/Archives/edgar/daily-index/{j}/QTR{q}/form.{d}.idx"
ZEILE = re.compile(r"^(?P<form>\S+(?: /A)?)[ \t]+.*?[ \t](?P<cik>\d{1,10})[ \t]+(?P<datum>\d{8})[ \t]+edgar/data/", re.M)


class HalalAktualisierungFehler(Exception):
    pass


class IndexQuelle(EdgarQuelle):
    def text(self, url: str) -> str | None:
        """Text einer sec.gov-Datei, None bei 404."""
        import gzip
        import time
        from .edgar import MIN_ABSTAND_SEKUNDEN
        warte = MIN_ABSTAND_SEKUNDEN - (time.monotonic() - self._letzte)
        if warte > 0:
            time.sleep(warte)
        self._letzte = time.monotonic()
        if not url.startswith("https://www.sec.gov/"):
            raise EdgarFehler("nur sec.gov erlaubt")
        req = urllib.request.Request(url, headers={"User-Agent": self._ua, "Accept-Encoding": "gzip"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                roh = r.read()
                if r.headers.get("Content-Encoding", "").lower() == "gzip":
                    roh = gzip.decompress(roh)
                return roh.decode("latin-1")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise EdgarFehler(f"EDGAR HTTP {e.code}", e.code) from None
        except Exception as e:
            raise EdgarFehler(f"EDGAR nicht erreichbar: {type(e).__name__}") from None


def ciks_aus_index(text: str) -> dict[int, set[str]]:
    """CIK -> Formulartypen mit 10-K/10-Q (auch /A) in einem Tagesindex."""
    aus: dict[int, set[str]] = {}
    for m in ZEILE.finditer(text):
        form = m["form"].replace(" /A", "/A")
        if form in FORMULARE:
            aus.setdefault(int(m["cik"]), set()).add(form)
    return aus


def _atomar(pfad: Path, inhalt: str) -> None:
    tmp = Path(str(pfad) + ".tmp")
    tmp.write_text(inhalt, encoding="utf-8")
    os.replace(tmp, pfad)


class HalalDaten:
    def __init__(self, basis: Path, env_pfad: Path, kurse_db: Path, quelle_factory=None, log=print):
        self.basis, self.env, self.kurse_db, self.log = Path(basis), env_pfad, Path(kurse_db), log
        self.pfad_historie = self.basis / "halal-historie.json"
        self.pfad_stand = self.basis / "halal-stand.json"
        self.edgar = self.basis / "edgar"
        self._factory = quelle_factory or (lambda: IndexQuelle(self.env))

    # ---- Einrichtung ----
    def einrichten(self, index_bis: date) -> None:
        if self.pfad_stand.exists():
            return
        self.basis.mkdir(parents=True, exist_ok=True)
        (self.edgar / "roh").mkdir(parents=True, exist_ok=True)
        _atomar(self.pfad_historie, (SP500 / "halal-historie-sp500.json").read_text(encoding="utf-8"))
        status = json.loads((SP500 / "edgar" / "cik-status.json").read_text(encoding="utf-8"))
        cik_symbole: dict[str, list[str]] = {}
        for s, v in status.items():
            g = v.get("gewaehlt")
            if g:
                cik_symbole.setdefault(str(g["cik"]), []).append(s)
        for s, zl in B.ZUSATZ_CIK.items():
            for zc in zl:
                if s in status and status[s].get("gewaehlt"):
                    cik_symbole.setdefault(str(zc), []).append(s)
        _atomar(self.pfad_stand, json.dumps({"index_bis": index_bis.isoformat(), "cik_symbole": cik_symbole,
                                             "fehlgeschlagen": {}}, indent=1))

    def stand(self) -> dict:
        return json.loads(self.pfad_stand.read_text(encoding="utf-8"))

    def historie(self) -> HalalHistorie:
        return halal_laden(self.pfad_historie)

    def alter_index_tage(self, heute: date) -> int:
        return (heute - date.fromisoformat(self.stand()["index_bis"])).days

    # ---- Aktualisierung ----
    def aktualisieren(self, bis_tag: date) -> dict:
        """Liest Tagesindizes bis einschliesslich `bis_tag` (ein Handelstag vor dem zu verarbeitenden Tag)."""
        stand = self.stand()
        von = date.fromisoformat(stand["index_bis"])
        q = self._factory()
        berichte = {"tage": 0, "firmen_neu": []}
        d = von + timedelta(days=1)
        while d <= bis_tag:
            if not ist_handelstag(d):
                stand["index_bis"] = d.isoformat()
                d += timedelta(days=1)
                continue
            text = q.text(INDEX_URL.format(j=d.year, q=(d.month - 1) // 3 + 1, d=d.strftime("%Y%m%d")))
            if text is None:
                _atomar(self.pfad_stand, json.dumps(stand, indent=1))
                raise HalalAktualisierungFehler(f"EDGAR-Tagesindex vom {d} nicht verfuegbar")
            for cik, _ in ciks_aus_index(text).items():
                syms = stand["cik_symbole"].get(str(cik))
                if syms:
                    self._firma_neu(q, cik, sorted(set(syms)), stand, berichte)
            berichte["tage"] += 1
            stand["index_bis"] = d.isoformat()
            _atomar(self.pfad_stand, json.dumps(stand, indent=1))      # nach jedem Tag: Abbruch kostet hoechstens einen Tag
            d += timedelta(days=1)
        _atomar(self.pfad_stand, json.dumps(stand, indent=1))
        return berichte

    def _firma_neu(self, q, cik: int, symbole: list[str], stand: dict, bericht: dict) -> None:
        try:
            sub, facts = q.submissions(cik), q.companyfacts(cik)
        except EdgarFehler as e:
            stand["fehlgeschlagen"][str(cik)] = f"{e}"
            raise HalalAktualisierungFehler(f"CIK {cik}: neuer Bericht, Abruf misslungen ({e})") from None
        B._gz_schreiben(B.pfad_roh(self.edgar, cik, "submissions"), sub)
        B._gz_schreiben(B.pfad_roh(self.edgar, cik, "companyfacts"), facts)
        stand["fehlgeschlagen"].pop(str(cik), None)
        zeilen = json.loads(self.pfad_historie.read_text(encoding="utf-8"))
        kurse, splits = B.lade_kurse(symbole, self.kurse_db)
        for s in symbole:
            # Hauptfirma des Symbols (nicht Zusatz-CIK wie XOM alt): nur dann neu bauen
            if cik in B.ZUSATZ_CIK.get(s, ()):
                continue
            daten, _ = B.baue_symbol(s, sub, facts, kurse.get(s, []), splits.get(s, []), zusatz=self._zusatz(s))
            if not daten:
                continue
            zeilen = [z for z in zeilen if z["symbol"].upper() != s] + [B.zeile(d) for d in daten]
            bericht["firmen_neu"].append(s)
        _atomar(self.pfad_historie, json.dumps(zeilen, ensure_ascii=False, separators=(",", ":")))

    def _zusatz(self, s: str) -> list:
        aus = []
        for zc in B.ZUSATZ_CIK.get(s, ()):
            zs, zf = B.lies_roh(SP500 / "edgar", zc, "submissions"), B.lies_roh(SP500 / "edgar", zc, "companyfacts")
            if zs and zf and B.ZUSATZ_NAMEN.get(s, "\0") in (zs.get("name") or "").lower():
                aus.append((zs, zf))
        return aus
