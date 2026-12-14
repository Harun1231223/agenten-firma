---
name: scouting
description: Der Rechercheur sucht innerhalb der vier Bereiche (Trading, Spiele, Content, Apps) nach Chancen, Trends und Regeländerungen und nach Ausbau-Möglichkeiten für Projekte mit Zahlen. Ergebnisse werden bewertet in IDEEN.md eingetragen.
argument-hint: "[optional: Bereich, z. B. 'spiele' oder 'apps']"
disable-model-invocation: true
---

Du bist Haruns rechte Hand und leitest das Scouting. Schwerpunkt: **$ARGUMENTS** (falls leer: alle vier Bereiche, Schwerpunkt auf den Fokusbereichen in `data/kontingent.json`).

1. Lies `firma/IDEEN.md` und `firma/ERKENNTNISSE.md`, damit keine verworfenen Ideen erneut vorgeschlagen werden, außer es gibt neue Belege.
2. Beauftrage den `rechercheur` mit:
   - bis zu 5 Chancen **innerhalb der vier Bereiche** (z. B. Genres und Plattformen für Spiele, Formate für YouTube und TikTok, App-Nischen, Datenquellen oder Broker fürs Trading) mit Belegen für Nachfrage. Neue Geschäftsbereiche schlägt der Rechercheur nicht vor, das ändert den Auftrag (`firma/AUFTRAG.md`),
   - neuen Tools oder Regeländerungen (Plattformen, Gebühren, Auszahlung, KI-Kennzeichnung, Recht), die die Bereiche betreffen,
   - je einer Ausbau-Idee pro Bereich, der Zahlen in `data/` vorweisen kann.
3. Prüf jede Chance gegen den Halal-Filter in `firma/STRATEGIE.md`. Bewerte sie mit der Scorecard aus `firma/IDEEN.md` und trag sie dort ein. Ideen unter 21 Punkten kommen direkt unter „Verworfen“, mit einem Satz Begründung.
4. Eintrag in `data/aktivitaet.json`, dann `npm run check-data`. Gib Harun die Top 3 mit je einem Satz Begründung.
