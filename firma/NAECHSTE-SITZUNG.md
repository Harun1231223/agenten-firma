# Übergabe an die nächste Sitzung

Stand: 2026-12-15 nachmittags (laufend gepflegt, falls das Nutzungslimit die Sitzung beendet). Die rechte Hand liest diese Datei zuerst, arbeitet sie ab und verschiebt sie danach nach `archiv/firma/`.

**Fokus (Harun, 15.12.): Spiele + Trading-Bot. YouTube pausiert.**

## Was am 15.12. passiert ist
- C: hat nach Pagefile-Verlegung auf D: 16,2 GB frei. Erledigt.
- **Trading:** Kriterien bestätigt (KRITERIEN.md Status gesetzt). `trading-entwickler` hat das Gerüst gebaut (`bereiche/trading/bot/`, 154 Tests). `risiko-manager` prüfte: „tauglich mit Auflagen“, 30 belegte Umgehungen als xfail-Tests (`risiko/PRUEFUNG-GERUEST-2026-12-15.md`, `bot/tests/test_risiko_pruefung.py`). M20 entschieden: Kapital beim Neustart = neuer Höchststand.
- **Spiele:** v0.6 „Tempo“ gebaut → Harun: **Spaß 3** („Tempo viel besser, aber noch nicht wirklich Spiel dran“). Harun will eine weit entwickelte Vision-Version. `game-designer` schrieb `roblox-test/KONZEPT-v1-VISION.md` („Sky Race“: 2–8 eigene Türme, Wind-Leiste/Gust, Bots Kip/Nubo/Rakel, XP/Level, Pakete A/B/C, Testfälle V1–V15, Namen Stackwind / Cloud Crane Clash / Wobble Peak).
- Zählung S1-Abbruch: v0.6 = Iteration 1, v0.7 letzter Versuch (durch Spaß 3 vorerst nicht mehr akut).

## Liefen zuletzt (prüfen, ob fertig)
1. **Spiele:** v1.0-a gespielt (Spaß 3, „Böe cool, viel mehr rausholen“). Harun: Designer bringt pro Version neue Konzepte, **pruefer testet jede Version vor Harun** (spieltester aus Kostengründen ausgelassen). `KONZEPT-v1.1.md` fertig (Brace, Curveball, Hold/Swap, Checkpoints, Cloud Line 30). **Läuft: game-entwickler baut v1.1** → `roblox-test/AENDERUNGEN-v1.1.md`, Build `D:\Firma\roblox-builds\up-together-v1.1.rbxlx`. Fehlt die Datei: Lauf abgebrochen, `git diff roblox-test/spiel` ansehen und mit „v1.1 fortsetzen“ neu starten. Danach: pruefer (Abnahme T1–T24 in Studio) → Harun spielt.
2. **Trading:** risiko-manager-Nachprüfung fertig (`risiko/NACHPRUEFUNG-GERUEST-2026-12-15.md`): T1-Basis mit Restauflagen, neue Umgehungen N1–N3, Auflagen R1–R4. **Läuft: trading-entwickler behebt N1–N3, R1–R4** → `bot/MAENGEL-BEHOBEN-2-2026-12-15.md`. Abnahme: alle Tests grün, in `test_risiko_pruefung_2.py` nur die 4 @mangel-Zeilen entfernt (Stand vorher: 318 passed, 4 xfailed). Keine neue Opus-Nachprüfung nötig, R1–R4 prüft der risiko-manager am T1-Tor. Danach T1 vorbereiten (trading-quant).
   Fragen 1–3 (Abschnitt 7) beantwortet: alles gesperrt lassen, strengerer Wert (ENTSCHEIDUNGEN 15.12.). Harun hat Commit freigegeben: nach Ende des trading-entwickler-Laufs alles committen.
   Empfehlung risiko-manager: `bereiche/trading/bot/` committen, damit Teständerungen per Diff prüfbar sind.

## Danach
- **Spiele:** `spieltester` misst V1–V15 in Studio → `pruefer` → Harun spielt (Spaß 1–5). Ggf. zweiter Entwickler-Lauf für Rest von Paket A, dann Paket B.
- **Trading:** `risiko-manager` (Opus) prüft die behobenen Mängel (xfail → pass, Checkliste S1–S8, S14, S15). Danach T1 vorbereiten: `trading-quant` Strategie + Zeitmaschine.
- **Freigaben neu eintragen:** (a) Spielname (Vorschläge s. o., Markenprüfung durch rechercheur nach Haruns Wahl), (b) Sound-Upload der 12 WAV aus `roblox-test/sounds/` durch Harun, (c) Alpaca-Paper-Konto + ntfy-Topic (≥ 32 Zeichen) + SEC-User-Agent in `bot/.env` (nur Harun).

## Sitzungsende-Pflege (noch offen, `buero`)
Freigabe 18 → erledigt (Spaß 2 v0.5, notiz; Spaß 3 v0.6 in notiz), Freigabe 20 → erledigt, neue Freigaben (a)–(c), `bereiche.json` (Spiele: Vision-Version in Arbeit; Trading: Gerüst gebaut, Mängel in Arbeit; YouTube: pausiert), `kontingent.json` (Woche 14.12. Fokus jetzt Spiele + Trading), `aktivitaet.json` (Läufe 15.12.: trading-entwickler ×3, risiko-manager ×2, game-designer ×3, game-entwickler ×3, ggf. weitere), `data/trading.json` Feld `kriterien`: S1, S2, S3, S6 nicht erfüllt; S4, S7, S15 erfüllt; S5, S8, S14 ungeprüft (Stand Nachprüfung, nach N1–N3-Fix S1–S3/S6 vom risiko-manager neu bewerten lassen), dann `npm run check-data`. `ENTSCHEIDUNGEN.md`/`ERKENNTNISSE.md` sind für 15.12. schon gepflegt.

## Nicht drängen / nicht vorschlagen
- Stimmen: warten auf Haruns zweite Meinung.
- Dashboard-„Erledigt“-Knopf: keine Änderung.
- Freigaben 2, 4, 6: ohne Eile.
