"""Paper-Probelauf S04 und S05 (je ein Spielgeld-Konto, eigener Simulator, KEINE Orders an einen Broker).

Probelauf der Technik: zaehlt NICHT als T2 (S04 und S05 haben T1 nicht bestanden, KRITERIEN Abschnitt 5).

  python paper_lauf.py                 taeglicher Lauf (verarbeitet alle abgeschlossenen Handelstage, holt Verpasstes nach)
  python paper_lauf.py einrichten      fehlende Konten mit je 5.000 $ Spielgeld anlegen (einmalig)
  python paper_lauf.py daten           nur Daten auffrischen (Kurse, EDGAR), ohne das Konto zu aendern
  python paper_lauf.py status          kurze Uebersicht
  python paper_lauf.py ausgabe         data/trading.json neu schreiben (Paper-Teil)
  python paper_lauf.py testmeldung     genau eine echte Testnachricht aufs Handy (ntfy), sonst nichts
  python paper_lauf.py mitglieder      Indexliste gegen Wikipedia abgleichen (nur Bericht, aendert nichts)

Schluessel und User-Agent stehen nur in bot/.env und werden nie ausgegeben. Handy-Meldungen (ntfy) nur mit gesetztem Topic in .env, ohne Betraege/Kontodaten; Sendefehler stoeren den Lauf nie.
"""
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
for s in (sys.stdout, sys.stderr):
    try:
        s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from tradingbot.paper_betrieb import Betrieb  # noqa: E402
from tradingbot.paper_kern import PaperFehler  # noqa: E402


def main(argv: list[str]) -> int:
    b = Betrieb()
    befehl = argv[0] if argv else "lauf"
    try:
        if befehl == "einrichten":
            r = b.einrichten()
            print(r)
            return 0
        if befehl == "daten":
            print(b.daten_laden())
            return 0
        if befehl == "status":
            print(b.status_text())
            return 0
        if befehl == "ausgabe":
            print(b.dashboard_schreiben())
            return 0
        if befehl == "mitglieder":
            from tradingbot.paper_mitglieder import abgleich
            print(abgleich(b))
            return 0
        if befehl == "testmeldung":
            ok = b.testmeldung()
            print("Testmeldung gesendet." if ok else "Testmeldung NICHT gesendet (kein Topic in .env oder Sendefehler, siehe melder.log).")
            return 0 if ok else 1
        if befehl == "lauf":
            if not b.eingerichtet():
                b.einrichten()
            r = b.lauf()
            print(b.status_text())
            if r["fehler"]:
                print("\nFEHLER: " + r["fehler"])
                return 1
            return 0
    except PaperFehler as e:
        print(f"FEHLER: {e}")
        return 1
    except Exception as e:                     # Absturz: melden (Meldefehler bleiben still), dann normal beenden
        b.melde_absturz(e)
        print(f"ABSTURZ: {type(e).__name__}: {e}")
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
