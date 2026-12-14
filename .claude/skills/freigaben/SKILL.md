---
name: freigaben
description: Zeigt Harun alles, was er freigeben, senden, veröffentlichen oder entscheiden muss, sortiert nach Dringlichkeit und mit fertigen Texten, und trägt erledigte Punkte aus.
disable-model-invocation: true
---

0. Freigaben mit Status `beantwortet` (Harun hat im Dashboard geantwortet) zuerst übernehmen: Antwort in die betroffenen Dateien und in `firma/ENTSCHEIDUNGEN.md`, dann Status `erledigt`. Unklare Antworten nachfragen.
1. Lies `data/freigaben.json` (Quelle für den Status) und die verlinkten Dateien (`postausgang/`, Bereichsordner).
2. Zeig Harun die offenen Punkte, sortiert nach Priorität und „Dringend bis“. Pro Punkt: was zu tun ist, für welchen Bereich, und den **fertigen Text zum Kopieren** direkt in der Antwort (Empfänger, Betreff, Text), falls vorhanden.
3. Frag Harun, welche Punkte er erledigt, geändert oder abgelehnt hat. Setz den `status` in `data/freigaben.json` und übertrag die Änderung in `firma/FREIGABEN.md` (Tabellen „Offen“ und „Erledigt“ mit Datum). Gesendete Entwürfe verschiebst du nach `postausgang/gesendet/`. Entscheidungen mit Datum zusätzlich in `firma/ENTSCHEIDUNGEN.md`.
4. Danach `npm run check-data`.
5. Fügt Harun Antworten von Kontakten ein, übergib sie an den `kommunikation`-Agenten (wie bei `/antwort`).

Hinweis: Harun kann Freigaben auch im Dashboard (Seite „Freigaben“) als erledigt oder abgelehnt markieren. Dann gleichst du `firma/FREIGABEN.md` beim nächsten Aufruf an `data/freigaben.json` an.
