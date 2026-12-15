# Übergabe an die nächste Sitzung

Geschrieben: 2026-12-15 vormittags, vor Haruns PC-Neustart. Die rechte Hand liest diese Datei zu Beginn, arbeitet sie in Etappen ab (nach jeder Etappe kurz berichten, auf Haruns OK warten) und verschiebt sie danach nach `archiv/firma/`.

## Was am 15.12. passiert ist
- **graphify** (Skill aus GitHub) geprüft und **nicht installiert**: baut für Markdown einen Graphen per LLM (kostet Kontingent), Ersparnis nicht belegt, unser Verbrauch liegt bei Agenten-Läufen, nicht bei Dateisuche.
- **Spieltest Freigabe 18:** Harun hat gespielt (Studio mit `D:\Firma\roblox-builds\up-together-v0.5.rbxlx`, gebaut per `rojo build`). **Urteil: Spaß 2.** Wortlaut steht in `data/freigaben.json` Nr. 18 („beantwortet“, noch übernehmen): „Potenzial, aber viel zu langsam. Ziel 20 mit so wenigen Blöcken zu wenig, weil man wegen des starken Winds sehr robust bauen muss. Alles viel schneller, mehr soll abgehen. Wenn der Wind so stark bleibt: mehr Blöcke, schnelleres Spiel, coole Soundeffekte passend zum Tempo.“ Harun hat noch mehr Feedback, kommt später.
  Eigene Beobachtung: Das Standard-Chatfenster liegt oben links über der Anzeige „Daily tower / Next block“. Avatar-Animationen laden in der lokalen Datei nicht (HTTP 403), nur kosmetisch.
- **Trading Freigabe 20:** Harun hat die Kriterien **bestätigt** (`bereiche/trading/risiko/KRITERIEN.md` ist damit verbindlich, Status in KRITERIEN.md von „Entwurf“ auf „bestätigt 2026-12-15“ ändern). Ohne Einzelantwort gelten die Vorschläge der rechten Hand: Frage 4 Not-Aus Swing = nur neue Käufe stoppen, Stops bleiben; Frage 5 nicht abschaltbare Broker-Zinsen = spenden. Echtes Kapital später: offen (erst vor T3 nötig). Beides bis T3 änderbar.
- **Namensprüfung** (rechercheur, `firma/recherche/2026-12-15-namenspruefung.md`): **„Up Together“ ROT** (gleichnamiges Poki-Spiel von Iron Fox Games, 153.867 Bewertungen). Vor Veröffentlichung neuer Name nötig (Vorschläge: Climb Crew, Topple Tower, Higher Together). **Moss rot bis gelb** (Spielemarke „Moss“, Polyarc). Kip, Nubo, Fiep, Stack City gelb; Stapelstadt, Rakel grün. Nur Websuche, Marken = Rechtsfrage für Harun.
- **Stimmen:** Harun holt sich eine zweite Meinung zu Runde 2. **Nicht drängen**, warten bis er sich meldet.
- **C:-Speicher:** 7 GB weg = sehr wahrscheinlich `C:\pagefile.sys` (6,5 GB, systemverwaltet, 7,9 GB RAM). Harun verlegt die Auslagerungsdatei auf D: (Anleitung im Chat gegeben) und startet neu. Nach dem Neustart kurz prüfen: `Get-PSDrive C` und `Get-CimInstance Win32_PageFileUsage`. Nichts installiert am 15.12.
- **Dashboard:** Harun will keine Änderung am „Erledigt“-Knopf. Nicht erneut vorschlagen.
- Leerer Altordner `C:\Users\Omran\agenten-firma` ist gelöscht.

## Zuerst (nach dem Neustart)
1. C:-Speicher prüfen (siehe oben), Ergebnis in einem Satz melden.
2. **Trading-Bot-Gerüst starten** (Haruns Wunsch, Kriterien bestätigt): `trading-entwickler` baut nach `bereiche/trading/AUFTRAG-BOT.md` und `bereiche/trading/risiko/KRITERIEN.md` das Gerüst, nur Paper: Datenpipeline (Alpaca Basic/IEX), Halal-Screening-Code nach `halal/STANDARD.md`, Journal (SQLite), Wächter mit harten Limits aus KRITERIEN Abschnitt 3, Not-Aus (Swing: nur neue Käufe stoppen), Melder (ntfy), Paper-Simulator mit Kostenmodell aus Abschnitt 2. Keine Strategie-Logik (das macht später der `trading-quant`). Schlüssel nur in `bereiche/trading/bot/.env` (gitignore prüfen!). Alles auf D: (Python `D:\Programme\python312`, venv/Pakete auf D:, vorher Größe nennen). Ergebnis in Dateien, ≤ 10 Zeilen zurück.
   Danach **risiko-manager** (Opus) prüft das Gerüst gegen KRITERIEN Abschnitt 3 und Sicherheits-Checkliste (Abschnitt 8). Budget: 2 Läufe, 1 Opus.
   Falls Daten-Zugang (Alpaca-Konto/Schlüssel) gebraucht wird: Konto legt nur Harun an → Freigabe eintragen, Gerüst mit Beispiel-/Offline-Daten testbar machen.

## Dann (mit Haruns OK, Etappen)
- **Spiele, Antwort auf Spaß 2:** `game-designer` überarbeitet das Konzept auf „schnell, mehr Action“: kürzere Pause zwischen Blöcken (jetzt 3 s), mehr Blöcke bzw. höheres Tempo, Wind-Stärke im Verhältnis zum Tempo, Soundeffekte passend zum Tempo (keine Musik, nur Geräusche, lizenzfrei/selbst erzeugt), Chatfenster-Überlappung lösen. Haruns restliches Feedback vorher abholen. Danach `game-entwickler` → `spieltester` → `pruefer`. Regel 6: Spaß 2 ist unter der Schwelle 3 für S2; Iteration ist ok, aber Abbruchkriterium in `bereiche/spiele/ROADMAP.md` prüfen und Harun ehrlich sagen, wie viele Iterationen sinnvoll sind.
- **Neue Freigabe eintragen:** neuer Spielname (statt „Up Together“) und ggf. Moss umbenennen. Entscheidung Harun.
- **YouTube:** Bibel-Überarbeitung (`youtube-autor`, Opus) erst nach Haruns OK, Namensprüfung einarbeiten. Stimmen erst nach seiner zweiten Meinung.
- Offen ohne Eile: Freigabe 2 (Halal Daytrading, vor T3), 4 und 6 (Steuern/Gewerbe).

## Sitzungsende-Pflege (noch offen vom 15.12.)
`buero`: Freigabe 18 übernehmen (Spaß 2, Status erledigt + notiz), Freigabe 20 → erledigt, neue Freigabe „Spielname“, `aktivitaet.json` (rechercheur-Eintrag ist schon drin), `bereiche.json` Spiele-Ampel/nächster Schritt, dann `npm run check-data`. Entscheidungen 15.12. in `firma/ENTSCHEIDUNGEN.md` (graphify nein, Kriterien bestätigt, Spaß 2 → Tempo-Iteration). Erkenntnis in `firma/ERKENNTNISSE.md`: Pagefile auf C: frisst bei 7,9 GB RAM bis 6,5 GB.
