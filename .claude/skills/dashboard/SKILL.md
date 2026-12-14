---
name: dashboard
description: Startet das Dashboard der Agenten-Firma lokal (oder mit "handy" im WLAN fürs iPhone) und prüft vorher die Daten in data/.
argument-hint: "[handy]"
disable-model-invocation: true
---

1. Führe `npm run check-data` im Hauptordner aus. Bei Fehlern: Harun kurz sagen, welche Datei betroffen ist, und anbieten, sie zu reparieren.
2. Starte das Dashboard im Hintergrund:
   - ohne Argument: `npm run dashboard` → http://localhost:3000
   - mit `handy`: `npm run dashboard:handy` → zeigt die Adresse im WLAN. Hinweis an Harun: nur im Heimnetz nutzen.
3. Gib Harun die Adresse und sag ihm, dass er es mit „Dashboard beenden“ wieder stoppen kann. Beende dann nur den Prozess, den du gestartet hast.
4. Die Handy-Version auf Vercel mit Login ist ein späterer Schritt und geht nur nach Haruns Freigabe nach außen.
