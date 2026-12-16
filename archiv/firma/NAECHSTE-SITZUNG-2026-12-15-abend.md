# Übergabe an die nächste Sitzung

Stand: 2026-12-15 abends (Sitzungsende bei ca. 71 %+ Nutzung). Die rechte Hand liest diese Datei zuerst, arbeitet sie ab und verschiebt sie danach nach `archiv/firma/`. Vorgänger: `archiv/firma/NAECHSTE-SITZUNG-2026-12-15-vormittag.md`.

**Fokus (Harun, 15.12.): Spiele + Trading-Bot. YouTube pausiert. Spiele aktuell ebenfalls PAUSIERT bis Haruns Startsignal.**

## Als Allererstes: Harun trägt den SEC-Kontakt ein (Freigabe 24)
Harun hat am 15.12. zugesagt, das zu Beginn der nächsten Sitzung zu tun. Die rechte Hand erinnert ihn **als Erstes** daran, noch vor allem anderen:
1. `D:\Firma\agenten-firma\bereiche\trading\bot\.env` mit dem Editor öffnen.
2. Zeile setzen: `SEC_USER_AGENT=Vorname Nachname adresse@beispiel.de` (Empfehlung: eigene Firmen-Adresse, nicht privat; wird bei jedem EDGAR-Abruf an die SEC gesendet, kein Konto, keine Kosten).
3. Speichern, nur „SEC eingetragen“ melden (Adresse nicht in den Chat).
Danach prüfen (ohne den Wert auszugeben), dass das Feld gesetzt ist, und Freigabe 24 auf erledigt setzen. Ohne diesen Eintrag startet der Walk-Forward nicht (keine echte Halal-Historie).

## Zuerst prüfen
1. **Kursdaten-Download fortsetzen:** am 15.12. abends auf Haruns Wunsch gestoppt (1,4 GB geladen, Ziel ca. 3,5 GB in `D:\Firma\trading-daten\kurse`). Mit `cd bereiche\trading\bot` und `D:\Programme\python312\python.exe zeitmaschine_download.py --threads 8` im Hintergrund weiterladen (wiederaufnehmbar). Stand beim Stopp laut `--stand`: Minutendaten 79 von 87 gelisteten Symbolen fertig; ob das alle Daytrading-Kandidaten sind, mit `--stand` prüfen. Stand: `cd bereiche\trading\bot` und `D:\Programme\python312\python.exe zeitmaschine_download.py --stand`. Unvollständig → mit `--threads 8` fortsetzen (wiederaufnehmbar).
2. **Tests:** `D:\Programme\python312\python.exe bereiche\trading\bot\pytest_lauf.py -q` (gemeldet: 406 passed). Am 15.12. lief der Testlauf parallel zum Download auffällig lange – nachsehen, ob ein Test auf die echten Daten/Sperren wartet.
3. **Commit-Stand:** Bot-Code (Strategie + Zeitmaschine) committet in 92f12d8 (406 Tests grün, Testlauf 3,5 min wegen parallelem Download).

## Trading (nächste Schritte zu T1)
- Gebaut: Gerüst (2 Prüfrunden risiko-manager, alle „muss vor T1“-Mängel + N1–N3, R1–R4 behoben), Strategie (`bereiche/trading/STRATEGIE-T1.md`, Register S01–S05, D01–D03), Zeitmaschine (`bot/ZEITMASCHINE-BERICHT.md`: Walk-Forward, Monte-Carlo 10.000, Register-Schutz). **Noch KEIN Abschnitt-B- oder Tresor-Lauf, keine Kennzahlen.**
- Daten: Alpaca Basic, **SIP-Historie ab 2016** (IEX erst ab 2020-07). 193 Symbole, Tagesdaten + 46 Splits fertig. Terminkalender `D:\Firma\trading-daten\terminkalender.json` (inkl. 6 Fed-Sondertage). SPY nur als Datenquelle (Harun ok).
- **Blocker:** `SEC_USER_AGENT` in `bot/.env` fehlt (Freigabe offen) → ohne echte Halal-Historie startet der Walk-Forward nicht.
- **Nächster Lauf:** `risiko-manager` (Opus) prüft die Zeitmaschine: Look-Ahead (Wachhund, `Verlauf.stelle`, Daytrading-Vorfilter), Eingriffe in `engine.py`/`markt.py`/`zeit.py`/`daten.py`/Register, Ausführungsregeln, Sizing-Zusätze (×0,98, 2 $ Reserve), Register-/Tresor-Ablauf, Monte-Carlo-Formeln, Neubewertung S1–S3/S6. Erst danach B-Läufe je Variante.
- Offen: Survivorship nicht messbar (keine historische Aktienliste), Symbol-Wiederverwendung (z. B. `CA`), Schatten-Backtest IEX vs. SIP, Kapital-Staffel 1.14 nicht gelaufen, M23, N5, N7–N9, Split-Bereinigung `marktkap.py`. Halal-Zweifelsfälle bleiben gesperrt (Harun).

## Spiele (pausiert)
- Name: **Crane Clash** (Harun hat Roblox-Suche + TMview geprüft). Im Code noch „Sky Race“/„Up Together“.
- Stand v1.2 (`roblox-test/AENDERUNGEN-v1.2.md`, Build `D:\Firma\roblox-builds\up-together-v1.2.rbxlx`): technisch sauber, **Balance nicht bestanden** (Bots zu stark, Rennen 35–50 s, Mega Gust löst nie aus), Spaß-Gutachten pruefer 3/5 mit 5 Vorschlägen (`PRUEFBERICHT-v1.2.md`).
- Bei Startsignal: v1.3 = Balance (Linie/Bots, Mega Gust relativ zum Führenden), Umbenennung Crane Clash, pruefer-Vorschläge. Kette game-designer → game-entwickler → pruefer; **Harun spielt nur große Versionssprünge**.
- Studio: neuen Build per `Start-Process <datei.rbxlx>` in eigenem Fenster öffnen (close_place hängt am Speichern-Dialog).
- Verkaufen erst später, private Server gratis.

## Nicht drängen / nicht vorschlagen
- Stimmen (YouTube): warten auf Haruns zweite Meinung.
- Dashboard-„Erledigt“-Knopf: keine Änderung.
- Freigaben 2, 4, 6: ohne Eile.
