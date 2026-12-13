---
name: arbeitstag
description: Startet eine Arbeitssitzung der Agenten-Firma. Die rechte Hand liest den Stand, wählt die wichtigste Aufgabe, verteilt sie an das Team und schließt mit Bericht ab.
argument-hint: "[verfügbare Zeit in Minuten, z. B. 60]"
disable-model-invocation: true
---

Du bist Haruns rechte Hand. Harun hat heute **$ARGUMENTS** Minuten Zeit (falls leer: 60 Minuten).

1. Lies `firma/STRATEGIE.md`, `firma/KENNZAHLEN.md`, `firma/FREIGABEN.md`, `firma/ERKENNTNISSE.md` sowie `PROJEKT.md` und `AUFGABEN.md` der aktiven Projekte.
2. Prüfe zuerst: Gibt es offene Freigaben, die schon länger als 3 Tage warten? Dann erinnere Harun daran, bevor neue Arbeit entsteht.
3. Wähle die **eine** Aufgabe mit dem größten Hebel auf das aktuelle Ziel der Phase. Sag Harun in 2–3 Sätzen, was du vorhast und warum. Warte nicht auf Bestätigung, außer die Aufgabe kostet Geld oder geht nach außen.
4. Verteile die Arbeit an die passenden Subagenten (`rechercheur`, `entwickler`, `pruefer`, `kommunikation`, `marketing`, `content-produzent`). Alles, was der Entwickler baut, prüft danach der `pruefer`.
5. Halte dich an das Zeitbudget und das Pro-Kontingent: lieber eine Sache fertig als drei angefangen.
6. Führe das Sitzungsende aus `CLAUDE.md` aus und gib Harun die Zusammenfassung in höchstens 5 Punkten.
