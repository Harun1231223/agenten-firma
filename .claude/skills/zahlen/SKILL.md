---
name: zahlen
description: Fragt Harun kurz nach den echten Zahlen der Woche und trägt sie in KENNZAHLEN.md ein.
argument-hint: "[optional: Zahlen direkt, z. B. 'Stunden 6, Anfragen 2, Umsatz 0']"
disable-model-invocation: true
---

Trag die Zahlen dieser Woche in `firma/KENNZAHLEN.md` ein.

Eingabe von Harun: $ARGUMENTS

Falls Werte fehlen, frag in **einer** Nachricht nach allen fehlenden Spalten der Wochentabelle und nach den Messgrößen der aktiven Projekte (aus deren `PROJEKT.md`). Rechne nichts hoch und schätze nichts: Was Harun nicht weiß, bleibt leer und wird als „fehlt“ markiert.

Gib danach in 2 Sätzen zurück, was sich gegenüber der Vorwoche verändert hat.
