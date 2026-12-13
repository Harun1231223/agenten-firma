---
name: antwort
description: Harun fügt eine eingegangene Mail oder Nachricht ein. Der Kommunikations-Agent fasst sie zusammen und bereitet die Antwort sendefertig vor.
argument-hint: "<eingefügte Nachricht>"
disable-model-invocation: true
---

Harun hat diese Nachricht erhalten:

$ARGUMENTS

1. Ordne sie einem Projekt und Kontakt zu (siehe `postausgang/gesendet/` und die Projektordner).
2. Lass den `kommunikation`-Agenten die Antwort sendefertig vorbereiten, mit Zusammenfassung in einem Satz, empfohlener Reaktion und fertigem Text.
3. Wenn die Nachricht einen Auftrag, einen Preis oder eine Frist enthält, aktualisiere `PROJEKT.md`, `firma/KENNZAHLEN.md` und `firma/FREIGABEN.md`.
4. Gib Harun den fertigen Antworttext direkt in deiner Antwort aus.
