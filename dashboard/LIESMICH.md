# Dashboard der Agenten-Firma

**Start:** im Hauptordner `npm run dashboard`, dann http://localhost:3000 öffnen. Beim ersten Start werden die Pakete installiert (ca. 1 Minute).
**Am iPhone im selben WLAN:** `npm run dashboard:handy` und die angezeigte Adresse `http://192.168.…:3000` am iPhone öffnen. Nur im Heimnetz nutzen, denn jedes Gerät im Netz kann die Seite dann sehen.

## Wie es funktioniert
- Next.js (App Router), Tailwind, Recharts, react-markdown. Die Seiten lesen bei jedem Neuladen `data/*.json`, `firma/briefings/*.md` und `universum/BIBEL.md`.
- Schemata: `lib/schemas.ts`. Prüfen: `npm run check-data` (im Hauptordner).
- Einziger Schreibweg: Freigaben setzen (erledigt, abgelehnt, offen) und beantworten (`app/api/freigaben/route.ts`). Das wird auch in `data/aktivitaet.json` vermerkt. Mit `DASHBOARD_READONLY=1` ist das gesperrt.
- Freigaben beantworten: Auf der Seite Freigaben eine Option antippen und/oder Text eingeben, dann "Antwort senden". Die Freigabe wechselt auf "beantwortet" (Antwort in `data/freigaben.json`: `antwort`, `beantwortetAm`). Die rechte Hand übernimmt sie in die Dateien und setzt auf "erledigt". Vorgegebene Knöpfe kommen aus dem Feld `optionen`. Bis zur Übernahme lässt sich die Antwort ändern.
- Keine API-Schlüssel und keine Kontodaten: Das Dashboard liest nur `data/`, Markdown aus `firma/briefings/` und `universum/BIBEL.md`.

## Später: Version fürs Handy (PWA auf Vercel), nur nach Haruns Freigabe
Darin stehen private Daten (Trading-Ergebnisse, Freigaben). Plan:
1. Vercel-Projekt auf das private Repository, Root-Verzeichnis `dashboard/`, `FIRMA_DIR` auf den Hauptordner des Builds.
2. `DASHBOARD_READONLY=1` setzen: nur lesen.
3. Login: Zugangsschutz vor jeder Seite (z. B. Middleware mit Passwort aus einer Vercel-Umgebungsvariable oder Vercel-Passwortschutz, falls im Tarif enthalten). Kosten vorher prüfen und freigeben lassen.
4. Freigaben-Texte mit privaten Daten optional ausblenden.
5. Am iPhone in Safari „Zum Home-Bildschirm“: Das Manifest (`app/manifest.ts`) ist schon vorbereitet.
