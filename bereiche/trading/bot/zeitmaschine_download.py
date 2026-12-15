"""Startet/setzt fort: Download der Kurshistorie (nur Paper/Backtest-Daten, nur lesend).

Aufruf:  D:\\Programme\\python312\\python.exe zeitmaschine_download.py [--threads 3] [--nur-tage] [--stand]
Log:     D:\\Firma\\trading-daten\\kurse\\download.log (keine Schluessel)
Stopp:   leere Datei D:\\Firma\\trading-daten\\kurse\\STOP-DOWNLOAD anlegen; spaeter loeschen und neu starten.
"""
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

from tradingbot.zm_download import Herunterlader, stand  # noqa: E402
from tradingbot.zm_speicher import BASIS_STANDARD  # noqa: E402


def main(argv):
    if "--stand" in argv:
        print(json.dumps(stand(), indent=1))
        return 0
    threads = int(argv[argv.index("--threads") + 1]) if "--threads" in argv else 3
    BASIS_STANDARD.mkdir(parents=True, exist_ok=True)
    logdatei = open(BASIS_STANDARD / "download.log", "a", encoding="utf-8", buffering=1)

    def log(text):
        logdatei.write(text + "\n")

    Herunterlader(env_pfad=os.path.join(HIER, ".env"), log=log).lauf(threads=threads, minuten="--nur-tage" not in argv)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
