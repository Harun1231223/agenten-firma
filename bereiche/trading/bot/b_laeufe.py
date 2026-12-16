"""Abschnitt B: die 8 registrierten Varianten nacheinander rechnen (Anweisung des risiko-managers, NACHPRUEFUNG-ZEITMASCHINE
2026-12-16, Abschnitt 5). Dieses Skript startet NUR `zeitmaschine_lauf.py walkforward`, kein Tresor, keine neue Variante.

Reihenfolge fest: S03, S01, S02, S04, S05, D01, D02, D03. Es werden alle 8 gerechnet, egal wie fruehe Ergebnisse aussehen.
Vor jedem Lauf:  Code-Stand sauber (`git status --porcelain -- bereiche/trading/bot` leer), Pruefsummen von Halal-Datei (streng, nach Z9),
                 Kalender und Symbolliste gegen die Vorgaben, Variante noch nicht ausgewertet, keine verwaiste Ergebnisdatei.
Nach jedem Lauf: die drei Pruefsummen im Register-Eintrag gegen die Vorgaben und gegen den ersten Lauf, Commit gleich,
                 `arbeitsstand_sauber` true, Laengen der `rohreihen` gleich. Bei JEDER Abweichung: anhalten, nichts weiterrechnen.
Am Ende: technischer Statusbericht (fertig, Dauer, Pruefsummen, Bargeld-Fenster, Speicher). KEINE Kennzahlen, KEINE Rangfolge.

Wohin was geschrieben wird (alles ausserhalb von `bereiche/trading/bot`, damit die Pruefung "Code-Stand sauber" sinnvoll bleibt):
  Ergebnisdateien   D:\\Firma\\trading-daten\\ergebnisse\\B-<ID>-<Datum>.json   (schreibt zeitmaschine_lauf.py)
  Register          bereiche\\trading\\varianten-register.json                  (im Repo, aber NICHT unter bot/)
  Logs, Status      D:\\Firma\\trading-daten\\b-laeufe\\                          (nicht im Repo)
Nach dem Lauf muss die rechte Hand das Register (und ggf. das Gutachten) committen; das gehoert nicht zu `bot/`.

Aufruf (aus dem Repo-Ordner D:\\Firma\\agenten-firma):
  D:\\Programme\\python312\\python.exe bereiche\\trading\\bot\\b_laeufe.py --nur-pruefen     Trockenlauf, rechnet nichts
  D:\\Programme\\python312\\python.exe bereiche\\trading\\bot\\b_laeufe.py --start           alle 8 Laeufe (ca. 13 Stunden)
Ohne eine der beiden Optionen passiert nichts. Absturz/Abbruch: einfach erneut mit --start; schon im Register eingetragene
Varianten werden nur geprueft und uebersprungen (nie wiederholt). Liegt eine Ergebnisdatei OHNE Register-Eintrag vor, haelt das Skript an
(Anweisung Punkt 7: die rechte Hand traegt nach, ein neuer Start nur mit wiederholung_vormerken und Grund).
Der SEC-User-Agent wird hier nie gebraucht, gelesen oder ausgegeben.
"""
import argparse
import ctypes
import glob
import json
import os
import subprocess
import sys
import threading
import time
from datetime import date, datetime
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))

REPO = HIER.parents[2]
LAUF_SKRIPT = HIER / "zeitmaschine_lauf.py"
REIHENFOLGE = ("S03", "S01", "S02", "S04", "S05", "D01", "D02", "D03")
MAX_PROZESSE = 3
HALAL_DATEI = r"D:\Firma\trading-daten\edgar\halal-historie.json"          # streng, nie die zins-vortragen-Datei (Harun H1)
ERGEBNISSE = r"D:\Firma\trading-daten\ergebnisse"
LOGDIR = r"D:\Firma\trading-daten\b-laeufe"
SOLL = {
    "kalender_sha256": "cb72df3988821313de04ed483646df54b2b378fd32cdf8b9c37be4f7faf51893",
    "symbole_sha256": "ffed310e4540fc9c5315e10a489d54cdd78af526eea8301b272e79b9f4ca4ea5",
    "halal_sha256": "4ee0fa4d10599a3af8e1b2af1a71397bcd219a358e459525e25b1c331291826a",     # nach Z9 (2026-12-16)
}
MIN_FREI_MB = 1500                    # darunter kein Start (8 GB Rechner)


class Halt(Exception):
    """Anhalten und melden. Nichts weiterrechnen."""


# ---------------------------------------------------------------- Hilfen
def jetzt() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(text: str, datei=None) -> None:
    zeile = f"{jetzt()} {text}"
    print(zeile, flush=True)
    if datei:
        datei.write(zeile + "\n")
        datei.flush()


def git(*args) -> str:
    r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise Halt(f"git {' '.join(args[:2])} fehlgeschlagen")
    return r.stdout.strip()


def arbeitsstand() -> tuple[bool, str, str]:
    """(sauber, HEAD, Status-Text). Nur der Code-Ordner bot/ zaehlt (wie lauf_einstellungen)."""
    status = git("status", "--porcelain", "--", "bereiche/trading/bot")
    return (not status), git("rev-parse", "HEAD"), status


class _MemStatus(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong), ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]


def speicher_mb() -> tuple[int, int]:
    """(gesamt MB, verfuegbar MB) des Rechners."""
    m = _MemStatus()
    m.dwLength = ctypes.sizeof(_MemStatus)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return int(m.ullTotalPhys // 2**20), int(m.ullAvailPhys // 2**20)


def python_prozesse() -> tuple[int, int]:
    """(Anzahl, Summe Arbeitsspeicher MB) aller python.exe auf dem Rechner (tasklist)."""
    try:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq python.exe", "/FO", "CSV", "/NH"],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return 0, 0
    n, kb = 0, 0
    for z in out.splitlines():
        teile = [t.strip('"') for t in z.split('","')]
        if len(teile) >= 5 and teile[0].lower().startswith("python"):
            n += 1
            ziffern = "".join(c for c in teile[4].split()[0] if c.isdigit()) if teile[4].split() else ""
            kb += int(ziffern) if ziffern else 0
    return n, kb // 1024


class Speicherwaechter(threading.Thread):
    """Beobachtet alle 30 s den freien Speicher und die python.exe-Prozesse, merkt sich Minimum bzw. Maximum."""

    def __init__(self):
        super().__init__(daemon=True)
        self.stop = threading.Event()
        self.min_frei_mb = 10**9
        self.max_python_mb = 0
        self.max_python_anzahl = 0

    def messen(self):
        _, frei = speicher_mb()
        n, mb = python_prozesse()
        self.min_frei_mb = min(self.min_frei_mb, frei)
        self.max_python_mb = max(self.max_python_mb, mb)
        self.max_python_anzahl = max(self.max_python_anzahl, n)

    def run(self):
        while not self.stop.is_set():
            self.messen()
            self.stop.wait(30)


def sha256_datei(pfad) -> str:
    from tradingbot.zm_register import sha256_datei as s
    return s(pfad)


def ergebnisdateien(vid: str) -> list[str]:
    return sorted(glob.glob(os.path.join(ERGEBNISSE, f"B-{vid}-*.json")))


# ---------------------------------------------------------------- Pruefungen
def pruefsummen_vorab() -> dict:
    """Berechnet die drei Pruefsummen selbst (ohne zu rechnen) und vergleicht mit den Vorgaben. Wirft Halt bei Abweichung."""
    from zeitmaschine_lauf import KALENDER, universum
    from tradingbot.zm_speicher import BASIS_STANDARD, Speicher
    from tradingbot.zm_register import lauf_einstellungen
    syms = universum(Speicher(BASIS_STANDARD))
    ist = lauf_einstellungen(HALAL_DATEI, syms, KALENDER)
    werte = {k: ist[k] for k in SOLL}
    falsch = [k for k in SOLL if werte[k] != SOLL[k]]
    if falsch:
        raise Halt(f"Pruefsumme(n) weichen von den Vorgaben ab: {falsch}")
    return {**werte, "symbole_anzahl": len(syms)}


def vorab(variante_id: str, erster: dict | None, gerechnet: set[str]) -> None:
    """Pruefungen unmittelbar vor einem Lauf."""
    sauber, head, status = arbeitsstand()
    if not sauber:
        raise Halt("Code-Stand nicht sauber (git status --porcelain -- bereiche/trading/bot ist nicht leer):\n" + status)
    if erster and erster["commit"] != head:
        raise Halt(f"HEAD hat sich seit dem ersten Lauf geaendert ({erster['commit'][:8]} -> {head[:8]})")
    pruefsummen_vorab()
    _, frei = speicher_mb()
    if frei < MIN_FREI_MB:
        raise Halt(f"zu wenig freier Speicher ({frei} MB frei, Minimum {MIN_FREI_MB} MB)")
    if not os.path.isdir(os.path.dirname(ERGEBNISSE)):
        raise Halt("D:\\Firma\\trading-daten fehlt")


def register_lesen() -> dict:
    from tradingbot.zm_register import REGISTER_STANDARD
    return {v["id"]: v for v in json.loads(Path(REGISTER_STANDARD).read_text(encoding="utf-8"))["varianten"]}


def nachher(vid: str, erster: dict | None, head: str, ergebnis_vorher: set[str]) -> dict:
    """Prueft das Register und die Ergebnisdatei nach einem Lauf. Gibt die technischen Fakten zurueck oder wirft Halt."""
    reg = register_lesen().get(vid)
    if not reg or not reg.get("ausgewertet_b"):
        neu = sorted(set(ergebnisdateien(vid)) - ergebnis_vorher)
        if neu:
            raise Halt(f"{vid}: Ergebnisdatei {neu[0]} liegt vor, aber B steht NICHT im Register. Die Variante gilt als ausgewertet. "
                       "Die rechte Hand traegt nach; ein neuer Start nur mit wiederholung_vormerken und Grund.")
        raise Halt(f"{vid}: kein Ergebnis und kein Register-Eintrag (Lauf vor der Ergebnisdatei abgestuerzt, Ursache im Log)")
    lauf = reg.get("lauf_b") or {}
    abw = [k for k in SOLL if lauf.get(k) != SOLL[k]]
    if abw:
        raise Halt(f"{vid}: Pruefsumme im Register weicht von den Vorgaben ab: {abw}")
    if erster:
        abw = [k for k in SOLL if lauf.get(k) != erster[k]]
        if abw:
            raise Halt(f"{vid}: Pruefsumme weicht vom ersten Lauf ab: {abw}")
    if lauf.get("commit") != head:
        raise Halt(f"{vid}: Commit im Register ({str(lauf.get('commit'))[:8]}) ist nicht der Start-HEAD ({head[:8]})")
    if lauf.get("arbeitsstand_sauber") is not True:
        raise Halt(f"{vid}: arbeitsstand_sauber ist nicht true, der Lauf ist ungueltig und als ausgewertet zu melden")
    datei = (reg.get("ergebnis_b") or {}).get("datei")
    if not datei or not os.path.exists(datei):
        raise Halt(f"{vid}: Ergebnisdatei fehlt ({datei})")
    with open(datei, encoding="utf-8") as f:
        aus = json.load(f)
    roh = aus.get("rohreihen") or {}
    laengen = {k: len(roh.get(k, [])) for k in ("tage", "bot", "spus", "fenster_nr", "slippage_anteil")}
    if len(set(laengen.values())) != 1 or not laengen["tage"]:
        raise Halt(f"{vid}: Laengen der rohreihen stimmen nicht ueberein: {laengen}")
    fenster = aus.get("fenster") or []
    return {"datei": datei, "datei_groesse_mb": round(os.path.getsize(datei) / 2**20, 1), "commit": lauf["commit"],
            "halal_sha256": lauf["halal_sha256"], "symbole_sha256": lauf["symbole_sha256"],
            "kalender_sha256": lauf["kalender_sha256"], "arbeitsstand_sauber": True,
            "laengen_rohreihen": laengen["tage"], "fenster_anzahl": len(fenster),
            "bargeld_fenster": sum(1 for f in fenster if f.get("bargeld")), "n_versuche": aus.get("n_versuche")}


# ---------------------------------------------------------------- Lauf
def lauf_befehl(vid: str) -> list[str]:
    return [sys.executable, "-u", str(LAUF_SKRIPT), "walkforward", "--variante", vid, "--halal-datei", HALAL_DATEI,
            "--prozesse", str(MAX_PROZESSE), "--bestaetigt-durch-risiko-manager"]


def rechne(vid: str, logpfad: str) -> tuple[int, float, Speicherwaechter]:
    w = Speicherwaechter()
    w.messen()
    w.start()
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    t0 = time.time()
    with open(logpfad, "a", encoding="utf-8") as lf:
        log(f"START {vid}: {' '.join(os.path.basename(x) if i == 0 else x for i, x in enumerate(lauf_befehl(vid)))}", lf)
        p = subprocess.Popen(lauf_befehl(vid), cwd=str(REPO), stdout=lf, stderr=subprocess.STDOUT, env=env)
        rc = p.wait()
        log(f"ENDE {vid}: Rueckgabewert {rc}", lf)
    w.stop.set()
    w.messen()
    return rc, time.time() - t0, w


def stunden(sek: float) -> str:
    return f"{int(sek // 3600)} h {int(sek % 3600 // 60)} min"


def bericht_schreiben(pfad: str, kopf: str, zeilen: list[dict], haltgrund: str | None) -> None:
    t = [f"# Technischer Statusbericht B-Laeufe ({kopf})", "",
         "Nur technischer Stand. Keine Kennzahl bewertet, keine Rangfolge (Anweisung Abschnitt 5, Punkt 8).", ""]
    if haltgrund:
        t += [f"**ANGEHALTEN:** {haltgrund}", ""]
    t += ["| Variante | Stand | Dauer | Pruefsummen (3) | Bargeld-Fenster | Laenge rohreihen | min. freier RAM (MB) | max. python.exe (Anzahl / MB) |",
          "|---|---|---|---|---|---|---|---|"]
    for z in zeilen:
        t.append(f"| {z['id']} | {z['stand']} | {z.get('dauer', '-')} | {z.get('pruefsummen', '-')} | "
                 f"{z.get('bargeld_fenster', '-')} von {z.get('fenster_anzahl', '-')} | {z.get('laengen_rohreihen', '-')} | "
                 f"{z.get('min_frei_mb', '-')} | {z.get('max_python', '-')} |")
    t += ["", "Ergebnisdateien: " + ", ".join(z["datei"] for z in zeilen if z.get("datei")), ""]
    Path(pfad).write_text("\n".join(t), encoding="utf-8")


def alle_laeufe() -> int:
    os.makedirs(LOGDIR, exist_ok=True)
    os.makedirs(ERGEBNISSE, exist_ok=True)
    tag = date.today().isoformat()
    hauptlog = os.path.join(LOGDIR, f"{tag}-b-laeufe.log")
    statuspfad = os.path.join(LOGDIR, f"STATUS-{tag}.md")
    try:                                   # Rechner wach halten (ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    except Exception:
        pass
    zeilen: list[dict] = []
    erster: dict | None = None
    haltgrund = None
    with open(hauptlog, "a", encoding="utf-8") as hl:
        try:
            _, head, _ = arbeitsstand()
            for vid in REIHENFOLGE:
                reg = register_lesen().get(vid)
                if reg is None:
                    raise Halt(f"{vid} steht nicht im Register")
                if reg.get("ausgewertet_b"):
                    pruef = {k: (reg.get("lauf_b") or {}).get(k) for k in SOLL}
                    if any(pruef[k] != SOLL[k] for k in SOLL):
                        raise Halt(f"{vid}: schon im Register, aber Pruefsummen weichen von den Vorgaben ab")
                    log(f"{vid}: steht schon im Register (ausgewertet {reg['ausgewertet_b']}), wird nicht wiederholt", hl)
                    erster = erster or {**pruef, "commit": (reg.get("lauf_b") or {}).get("commit")}
                    zeilen.append({"id": vid, "stand": f"schon im Register ({reg['ausgewertet_b']}), uebersprungen",
                                   "pruefsummen": "gleich den Vorgaben"})
                    continue
                vorhanden = set(ergebnisdateien(vid))
                if vorhanden:
                    raise Halt(f"{vid}: Ergebnisdatei {sorted(vorhanden)[0]} liegt vor, aber B steht nicht im Register "
                               "(Absturz nach der Ergebnisdatei). Die Variante gilt als ausgewertet; die rechte Hand traegt nach.")
                vorab(vid, erster, set())
                log(f"{vid}: Vorab-Pruefungen bestanden (Code sauber, HEAD {head[:8]}, Pruefsummen gleich Vorgaben)", hl)
                logpfad = os.path.join(LOGDIR, f"{tag}-{vid}.log")
                rc, dauer, w = rechne(vid, logpfad)
                log(f"{vid}: Prozess beendet mit {rc} nach {stunden(dauer)}", hl)
                if rc != 0:
                    zeilen.append({"id": vid, "stand": f"Lauf mit Fehler beendet ({rc})", "dauer": stunden(dauer)})
                    # gab es doch eine Ergebnisdatei? dann zaehlt die Variante als ausgewertet (Punkt 7)
                    nach = sorted(set(ergebnisdateien(vid)) - vorhanden)
                    if nach:
                        raise Halt(f"{vid}: Rueckgabewert {rc}, aber Ergebnisdatei {nach[0]} liegt vor. Gilt als ausgewertet.")
                    raise Halt(f"{vid}: Rueckgabewert {rc}, keine Ergebnisdatei (Ursache im Log {logpfad}). Ein neuer Start ist "
                               "ohne Register-Eintrag erlaubt, erst Ursache klaeren.")
                fakten = nachher(vid, erster, head, vorhanden)
                erster = erster or {**{k: fakten[k] for k in SOLL}, "commit": fakten["commit"]}
                zeilen.append({"id": vid, "stand": "fertig", "dauer": stunden(dauer), "pruefsummen": "gleich den Vorgaben",
                               "bargeld_fenster": fakten["bargeld_fenster"], "fenster_anzahl": fakten["fenster_anzahl"],
                               "laengen_rohreihen": fakten["laengen_rohreihen"], "datei": fakten["datei"],
                               "min_frei_mb": w.min_frei_mb, "max_python": f"{w.max_python_anzahl} / {w.max_python_mb}"})
                log(f"{vid}: fertig, {fakten['bargeld_fenster']} Bargeld-Fenster, Datei {fakten['datei']}", hl)
                bericht_schreiben(statuspfad, f"Zwischenstand {jetzt()}", zeilen, None)
        except Halt as h:
            haltgrund = str(h)
            log("ANGEHALTEN: " + haltgrund, hl)
        finally:
            try:
                ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
            except Exception:
                pass
        fertig = sum(1 for z in zeilen if z["stand"].startswith(("fertig", "schon")))
        bericht_schreiben(statuspfad, f"Stand {jetzt()}", zeilen, haltgrund)
        log(f"Statusbericht: {statuspfad} ({fertig} von {len(REIHENFOLGE)} Varianten im Register)", hl)
    print(Path(statuspfad).read_text(encoding="utf-8"))
    return 1 if haltgrund else 0


def nur_pruefen() -> int:
    ok = True

    def zeile(name, gut, text):
        nonlocal ok
        ok = ok and gut
        print(f"[{'OK ' if gut else 'FEHLER'}] {name}: {text}")

    sauber, head, status = arbeitsstand()
    zeile("Code-Stand sauber (git status --porcelain -- bereiche/trading/bot)", sauber,
          f"HEAD {head[:8]}" if sauber else "NICHT sauber, vor dem Start committen:\n" + status)
    try:
        werte = pruefsummen_vorab()
        zeile("Pruefsummen gleich den Vorgaben", True,
              f"halal {werte['halal_sha256'][:8]}..., kalender {werte['kalender_sha256'][:8]}..., "
              f"symbole {werte['symbole_sha256'][:8]}... ({werte['symbole_anzahl']} Symbole)")
    except Halt as h:
        zeile("Pruefsummen gleich den Vorgaben", False, str(h))
    except Exception as e:
        zeile("Pruefsummen gleich den Vorgaben", False, f"nicht berechenbar: {type(e).__name__}")
    try:
        from tradingbot.strategie_varianten import VARIANTEN
        from tradingbot.zm_register import Register
        reg = Register()
        probleme = []
        for vid in REIHENFOLGE:
            try:
                if reg.eintrag(vid).get("ausgewertet_b"):
                    probleme.append(f"{vid} schon ausgewertet")
                else:
                    reg.freigabe_b(VARIANTEN[vid])        # nur Pruefung, schreibt nichts
            except Exception as e:
                probleme.append(f"{vid}: {type(e).__name__}")
            if ergebnisdateien(vid):
                probleme.append(f"{vid}: Ergebnisdatei liegt schon vor")
        zeile("Register: alle 8 freigabefaehig, keine Altlasten", not probleme, "; ".join(probleme) or "S03 S01 S02 S04 S05 D01 D02 D03")
    except Exception as e:
        zeile("Register", False, type(e).__name__)
    ges, frei = speicher_mb()
    zeile("Speicher", frei >= MIN_FREI_MB, f"{frei} MB frei von {ges} MB (Minimum {MIN_FREI_MB})")
    zeile("Halal-Datei", os.path.exists(HALAL_DATEI) and "zins-vortragen" not in HALAL_DATEI, "streng, " + HALAL_DATEI)
    zeile("Ausgabeorte ausserhalb von bot/", all(not str(Path(p).resolve()).lower().startswith(str(HIER).lower())
                                                  for p in (ERGEBNISSE, LOGDIR)), f"{ERGEBNISSE} und {LOGDIR}")
    from tradingbot.zm_register import REGISTER_STANDARD
    zeile("Register liegt nicht unter bot/", not str(Path(REGISTER_STANDARD).resolve()).lower().startswith(str(HIER).lower()),
          str(Path(REGISTER_STANDARD).resolve().relative_to(REPO)))
    print("\nGeplante Befehle (nur Anzeige, es wird nichts gerechnet):")
    for vid in REIHENFOLGE:
        print("  " + " ".join(os.path.basename(x) if i == 0 else x for i, x in enumerate(lauf_befehl(vid))))
    print("\nErgebnis: " + ("bereit zum Start" if ok else "NICHT bereit"))
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--nur-pruefen", action="store_true", help="Trockenlauf: Vorab-Pruefungen, nichts wird gerechnet")
    g.add_argument("--start", action="store_true", help="alle 8 Abschnitt-B-Laeufe nacheinander")
    a = ap.parse_args()
    sys.exit(nur_pruefen() if a.nur_pruefen else alle_laeufe())
