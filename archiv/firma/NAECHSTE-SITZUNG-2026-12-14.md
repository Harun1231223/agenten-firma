# Übergabe an die nächste Sitzung

Geschrieben: 2026-12-14 abends. Die rechte Hand liest diese Datei zu Beginn, arbeitet sie in Etappen ab (nach jeder Etappe kurz berichten, auf Haruns OK warten) und verschiebt sie danach nach `archiv/firma/`.

## Stand
- **Spiele:** „Up Together“ (vorher „Gemeinsam hoch“) v0.5 ist vom pruefer „bereit mit Hinweisen“ (`bereiche/spiele/roblox-test/PRUEFBERICHT-v0.5.md`). Alle Texte englisch. Offene Balance: Windstoß 1 streut noch mit der Turmhöhe (Regler im Bericht).
- **YouTube:** Serienbibel v1 „Stapelstadt“ steht, Gutachten „überarbeiten“. Sprache nach außen: Englisch. Stimmtest in `bereiche/youtube/stimmtest/`: Kip = Kokoro af_heart, Tempo 1.20 (gesetzt). Runde 2 für Nubo, Rakel, Fiep, Moss ist fertig (je 2× Kokoro ohne Effekte, 2× Parler-TTS): `varianten/vergleich2-alle.mp3`, Tabelle in `HOERTEST.md` (Runde 2). Hinweis: Kokoro und Parler bekamen leicht unterschiedliche Textfassungen. Fiep-Windhauch erst nach Haruns Wahl. Haruns eigene Aufnahmen fehlen noch (Sprachrekorder, landen in `Dokumente\Audioaufzeichnungen`, Reihenfolge 0 normal, 1 Kip … 5 Moss).
- **Trading:** T0-Bericht fertig (`bereiche/trading/t0-recherche.md`). Wartet auf Freigabe 2 (Halal-Grundsatzfrage) und 17 (Benchmark).
- **Werkzeuge auf D:** ffmpeg (`D:\Programme\ffmpeg`), Python 3.12 + Kokoro (`D:\Programme\python312`, `D:\Programme\kokoro`), Parler-TTS (`D:\Programme\parler`, 1,4 GB; Modell in `D:\hf-cache`, 3,3 GB).
- Alter Ordner `C:\Users\Omran\agenten-firma` ist geleert. Nur der leere Ordner blieb, weil ein Programm ihn offen hielt: löschen, falls noch da.

## Zuerst
1. Rojo-Server im Hintergrund starten: `rojo serve` in `bereiche/spiele/roblox-test/spiel`. Prüfen, ob `mcp__Roblox_Studio__*` verbunden ist.
2. Haruns Hörurteil zu Runde 2 abholen und pro Figur Stimme festlegen.

## Dann (Haruns Aufgaben, mit ihm durchgehen)
- **Freigabe 18:** Harun spielt „Up Together“ 10 Minuten (Studio > Baseplate > Plugins > Rojo > Connect > Play), Spaß 1–5. Danach Wind-Feinschliff nach seinem Gefühl (game-entwickler, dann pruefer).
- **Hörtest Runde 2** (`vergleich2-alle.mp3`) und ggf. eigene Aufnahmen; danach pro Figur Stimme festlegen.
- **Freigabe 16** (Bibel: Text im Bild, Signaturtöne, Kip ins Roblox-Spiel), **17** (Benchmark), **2** (Halal Daytrading).

## Danach (nur mit Haruns OK)
- YouTube: Bibel überarbeiten (youtube-autor) nach Gutachten + englische Dialoge + Stimmentscheidung; Namen Fiep/Moss auf Marken prüfen (rechercheur); dann skript-doktor.
- Spiele: Wenn Spaß ≥ 3, S2 vorbereiten (Store-Text englisch durch game-designer, TikTok-Clips durch tiktok-team). Veröffentlichen nur Harun.
- Trading (neu 14.12. spät, ersetzt die alte Zeile): Bot-Auftrag in `bereiche/trading/AUFTRAG-BOT.md`, Teams sind eingerichtet (Nr. 19 erledigt, neue Agenten: trading-entwickler, spieltester, ton-studio, buero; ab der neuen Sitzung nutzbar). Lauf-Budget der Woche in `data/kontingent.json` beachten. Nr. 17 erledigt (Benchmark SPUS). KRITERIEN.md liegt als Entwurf vor (Freigabe 20, 5 Fragen). Nach Haruns Bestätigung: trading-entwickler baut das Bot-Gerüst, danach Prüfung durch den risiko-manager. Nr. 2 wird erst vor Echtgeld gebraucht.
