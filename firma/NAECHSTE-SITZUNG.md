# Übergabe an die nächste Sitzung

Stand: 2026-12-15 nachmittags (laufend gepflegt, falls das Nutzungslimit die Sitzung beendet). Die rechte Hand liest diese Datei zuerst, arbeitet sie ab und verschiebt sie danach nach `archiv/firma/`.

**Fokus (Harun, 15.12.): Spiele + Trading-Bot. YouTube pausiert.**

## Was am 15.12. passiert ist
- C: hat nach Pagefile-Verlegung auf D: 16,2 GB frei. Erledigt.
- **Trading:** Kriterien bestätigt (KRITERIEN.md Status gesetzt). `trading-entwickler` hat das Gerüst gebaut (`bereiche/trading/bot/`, 154 Tests). `risiko-manager` prüfte: „tauglich mit Auflagen“, 30 belegte Umgehungen als xfail-Tests (`risiko/PRUEFUNG-GERUEST-2026-12-15.md`, `bot/tests/test_risiko_pruefung.py`). M20 entschieden: Kapital beim Neustart = neuer Höchststand.
- **Spiele:** v0.6 „Tempo“ gebaut → Harun: **Spaß 3** („Tempo viel besser, aber noch nicht wirklich Spiel dran“). Harun will eine weit entwickelte Vision-Version. `game-designer` schrieb `roblox-test/KONZEPT-v1-VISION.md` („Sky Race“: 2–8 eigene Türme, Wind-Leiste/Gust, Bots Kip/Nubo/Rakel, XP/Level, Pakete A/B/C, Testfälle V1–V15, Namen Stackwind / Cloud Crane Clash / Wobble Peak).
- Zählung S1-Abbruch: v0.6 = Iteration 1, v0.7 letzter Versuch (durch Spaß 3 vorerst nicht mehr akut).

## Liefen zuletzt (prüfen, ob fertig)
1. **Spiele:** v1.1 gebaut (`roblox-test/AENDERUNGEN-v1.1.md`, Build `D:\Firma\roblox-builds\up-together-v1.1.rbxlx`; Spielcode noch NICHT committet). pruefer: **bereit mit Hinweisen** (`PRUEFBERICHT-v1.1.md`: alle Testfälle bestanden, Bots zu schwach – Vorschlag Rakel 0.8/1.5, Nubo 0.7/2.0, Kip 1.7/1.4, BotSkala.Min 0.6 –, 4 kleine HUD-Mängel, Test-Haken Rennen.test vor Veröffentlichung entfernen). Harun hat v1.1 gespielt: „Konzept passt“, will v1.2 mit sehr viel mehr Spaß, Fokus Freunde, Verkaufs-Entwurf (halal, nur Festpreis). `KONZEPT-v1.2.md` fertig (8 Fragen an Harun in 6.4, blockieren den Bau nicht). v1.2 gebaut (`AENDERUNGEN-v1.2.md`, nur kompiliert, nie gespielt). **Läuft: pruefer** → `PRUEFBERICHT-v1.2.md` inkl. Spaß-Gutachten. Harun spielt NUR große Versionssprünge; dazwischen Schleife designer → entwickler → pruefer (Spaß-Gutachten). Nächste Version v1.3 = Umbenennung Crane Clash + pruefer-Vorschläge. **Harun 15.12.: nach dem pruefer-Bericht v1.2 PAUSE bei den Spielen, nicht weiterentwickeln, bis Harun es sagt.** Tipp: neuen Build per Start-Process in eigenem Studio-Fenster öffnen, dann hängt close_place nicht am Speichern-Dialog. Spielcode v1.1 noch committen. Harun: erst später verkaufen, private Server gratis. Namensprüfung fertig: Sky Race ROT (Roblox-Spiel gleichen Namens), Crane Clash GRÜN mit Vorbehalt; Harun hat geprüft: **Name = Crane Clash** (ab v1.3 im Spiel einbauen) → `firma/recherche/2026-12-15-namenspruefung-2.md`.
2. **Trading: Gerüst fertig und committet (a84e0c5)**, 347 Tests grün, N1–N3 und R1–R4 behoben (`bot/MAENGEL-BEHOBEN-2-2026-12-15.md`). Halal-Zweifelsfälle bleiben gesperrt (Harun). Nächste Schritte zu T1: (a) ERLEDIGT (lädt mit Kalender.laden, 341 Tage, Stichprobe ok; offen: Haruns Antwort, ob Fed-Sonderaktionen ohne Zinsentscheidung auch Pause-Tage sind): `rechercheur` sammelte historische Termine FOMC/CPI/Arbeitsmarkt mit Quelle je Jahr (federalreserve.gov, bls.gov) im Format aus dem Bericht → `D:\Firma\trading-daten\terminkalender.json` + `firma/recherche/2026-12-15-terminkalender.md`; (b) ERLEDIGT: `trading-quant` schrieb Strategie (`STRATEGIE-T1.md`, Varianten-Register S01–S05, D01–D03, 379 Tests grün). (c) **läuft:** `trading-entwickler` baut Zeitmaschine + lädt SIP-Daten nach D:\Firma\trading-daten (≤ 20 GB, wiederaufnehmbar) → `bot/ZEITMASCHINE-BERICHT.md`; KEIN Abschnitt-B- oder Tresor-Lauf vor risiko-manager-Prüfung. SPY als Datenquelle von Harun erlaubt; Fed-Sondertage sind im Kalender gesperrt (346 Tage); offen außerdem Split-Bereinigung in `marktkap.py`, M23, N5, N7–N9.

## Danach
- **Spiele:** `spieltester` misst V1–V15 in Studio → `pruefer` → Harun spielt (Spaß 1–5). Ggf. zweiter Entwickler-Lauf für Rest von Paket A, dann Paket B.
- **Trading:** `risiko-manager` (Opus) prüft die behobenen Mängel (xfail → pass, Checkliste S1–S8, S14, S15). Danach T1 vorbereiten: `trading-quant` Strategie + Zeitmaschine.
- **Freigaben neu eintragen:** (a) Spielname (Vorschläge s. o., Markenprüfung durch rechercheur nach Haruns Wahl), (b) Sound-Upload der 12 WAV aus `roblox-test/sounds/` durch Harun, (c) ERLEDIGT: Alpaca + ntfy in .env (Freigabe 21); SEC-User-Agent offen (Harun entscheidet Adresse). Verbindung geprüft: SIP-Historie ab 2016 im Basic-Tarif abrufbar, IEX erst ab 2020-07.

## Sitzungsende-Pflege (noch offen, `buero`)
Freigabe 18 → erledigt (Spaß 2 v0.5, notiz; Spaß 3 v0.6 in notiz), Freigabe 20 → erledigt, neue Freigaben (a)–(c), `bereiche.json` (Spiele: Vision-Version in Arbeit; Trading: Gerüst gebaut, Mängel in Arbeit; YouTube: pausiert), `kontingent.json` (Woche 14.12. Fokus jetzt Spiele + Trading), `aktivitaet.json` (Läufe 15.12.: trading-entwickler ×3, risiko-manager ×2, game-designer ×3, game-entwickler ×3, ggf. weitere), `data/trading.json` Feld `kriterien`: S1, S2, S3, S6 nicht erfüllt; S4, S7, S15 erfüllt; S5, S8, S14 ungeprüft (Stand Nachprüfung, nach N1–N3-Fix S1–S3/S6 vom risiko-manager neu bewerten lassen), dann `npm run check-data`. `ENTSCHEIDUNGEN.md`/`ERKENNTNISSE.md` sind für 15.12. schon gepflegt.

## Nicht drängen / nicht vorschlagen
- Stimmen: warten auf Haruns zweite Meinung.
- Dashboard-„Erledigt“-Knopf: keine Änderung.
- Freigaben 2, 4, 6: ohne Eile.
