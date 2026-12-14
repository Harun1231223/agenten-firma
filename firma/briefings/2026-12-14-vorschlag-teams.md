# Vorschlag: Teams pro Bereich mit Kontingent-Schutz (2026-12-14)

**Status: von Harun bestätigt (2026-12-14), umgesetzt.** Agenten in `.claude/agents/`, Teams in `CLAUDE.md`. Offen: Anzeige des Lauf-Budgets im Dashboard (Feld `laeufe` existiert schon in den Daten).

## Wunsch von Harun
Zu jedem Thema mehrere Subagenten, die zusammenarbeiten, damit die Qualität steigt. Die rechte Hand verteilt die Arbeit so, dass das Limit nicht sofort erreicht ist.

## Ehrliche Vorbemerkung
Mehr Agenten pro Aufgabe heißt nicht automatisch bessere Qualität, aber sicher mehr Verbrauch. Die Qualität kommt aus der **Kette Planen → Bauen → unabhängig Prüfen**, nicht aus der Zahl der Köpfe. Neue Agenten deshalb nur dort, wo eine echte Lücke ist.

## Die Teams

| Team | Mitglieder (Modell) | Neu | Kette |
|---|---|---|---|
| **Trading** | rechercheur (Sonnet), trading-quant (Opus), **trading-entwickler** (Sonnet), risiko-manager (Opus), dashboard-entwickler (Sonnet) | trading-entwickler | rechercheur Quellen → quant Strategie → entwickler Bot-Technik und Zeitmaschine → risiko-manager Tor |
| **Spiele** | game-designer (Sonnet), game-entwickler (Sonnet), **spieltester** (Sonnet), pruefer (Sonnet) | spieltester | Designer → Entwickler → Spieltester (Balance, Spaß-Checkliste, Studio) → pruefer vor Freigabe |
| **YouTube** | youtube-autor (Opus), skript-doktor (Opus), animationsstudio (Sonnet), **ton-studio** (Sonnet) | ton-studio | Autor → Skript-Doktor → Ton-Studio (Stimmen, Geräusche, ohne Musik) + Animationsstudio → pruefer |
| **TikTok** | tiktok-team, pruefer | – (ruht) | wird erweitert, wenn aktiv |
| **Apps** | game-designer, app-entwickler, pruefer | – (ruht) | wird erweitert, wenn aktiv |
| **Firma** | rechte Hand, **buero** (Haiku), rechercheur, kommunikation, dashboard-entwickler, pruefer | buero | buero pflegt `data/`, Logbuch, `check-data` beim Sitzungsende |

**Warum diese vier neuen:**
- **trading-entwickler:** Heute baut der teure Opus-Quant alles. Die Technik (Daten, Journal, Wächter, Melder, Zeitmaschine) braucht kein Opus. Zusätzlich gut: Wer die Strategie schreibt, baut nicht die Testmaschine, an der sie gemessen wird.
- **spieltester:** Der pruefer prüft heute alles. Ein eigener Tester für Spielgefühl und Balance (Windstoß-Thema bei „Up Together“) ist näher an Haruns Spaß-Note.
- **ton-studio:** Stimmen (Kokoro, Parler) und Geräusche sind eine eigene Fachrichtung und laufen schon als großes Thema.
- **buero:** Das Sitzungsende (JSON-Dateien, Logbuch, Prüfskript) macht heute die rechte Hand auf dem teuersten Modell. Haiku ist dafür genug.

## Regeln für die rechte Hand (Kontingent)

1. **Lauf-Budget pro Woche** in `data/kontingent.json`: Fokusbereich ca. 6–8 Agenten-Läufe, davon höchstens 2 Opus. Nebenbereich 2–3 Läufe, höchstens 1 Opus. Firma 2 Läufe (buero). Ruhende Teams 0. *Vermutung:* Die Zahlen sind ein Startwert, das echte Pro-Limit kennen wir nicht. Sie werden über „Pro-Limit erreicht“ in `/zahlen` nachjustiert.
2. **Besetzung nach Aufgabe:** Pro Aufgabe nur die Glieder der Kette, die sie braucht, nie das ganze Team.
3. **Opus nur an Toren:** Die teure Prüfung (risiko-manager, skript-doktor) kommt, wenn ein Stück fertig ist, nicht bei jedem Zwischenschritt. Dazwischen prüfen automatische Tests oder Sonnet.
4. **Übergabe über Dateien:** Jeder Agent schreibt sein Ergebnis in eine Datei und gibt höchstens ca. 10 Zeilen zurück. Der Auftrag nennt die Dateien, die er lesen soll, damit er nicht suchen muss.
5. **Nacheinander statt parallel**, außer bei unabhängiger Recherche.
6. **Bremse:** Bei Limit-Warnung startet die rechte Hand keine neuen Läufe mehr, sondern schreibt `firma/NAECHSTE-SITZUNG.md`.

## Wenn Harun OK gibt
- 4 neue Agenten-Dateien in `.claude/agents/`, Team-Tabelle in `CLAUDE.md` und `firma/AUFTRAG.md`
- Feld für das Lauf-Budget in `data/kontingent.json` und `dashboard/lib/schemas.ts` (dashboard-entwickler)
- `/arbeitstag` und `/briefing` planen danach Läufe pro Team
