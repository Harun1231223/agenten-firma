---
name: antwort
description: Harun fügt eine eingegangene Nachricht ein (Mail, Kommentar, Spieler-Feedback, Store-Support). Der Kommunikations-Agent fasst sie zusammen und bereitet die Antwort sendefertig vor.
argument-hint: "<eingefügte Nachricht>"
disable-model-invocation: true
---

Harun hat diese Nachricht erhalten:

$ARGUMENTS

1. Ordne sie einem Bereich (trading, spiele, youtube, tiktok, apps, firma) und, falls passend, einem Projekt aus `data/projekte.json` zu. Frühere Nachrichten stehen in `postausgang/gesendet/`.
2. Lass den `kommunikation`-Agenten die Antwort sendefertig vorbereiten: Zusammenfassung in einem Satz, empfohlene Reaktion, fertiger Text. Nur schriftlich, keine Telefonate oder Calls.
3. Enthält die Nachricht eine Frist, einen Preis, eine Entscheidung oder Feedback mit Zahlen, aktualisiere die passende Datei in `data/` (z. B. `freigaben.json`, `projekte.json` → `tests`) und die `ROADMAP.md` des Bereichs. Danach `npm run check-data`.
4. Trag die Antwort als Freigabe vom Typ „Senden“ in `data/freigaben.json` und `firma/FREIGABEN.md` ein und gib Harun den fertigen Text direkt in deiner Antwort aus.
