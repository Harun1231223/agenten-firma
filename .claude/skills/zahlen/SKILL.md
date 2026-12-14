---
name: zahlen
description: Fragt Harun kurz nach den echten Zahlen der Woche (Stunden, Umsatz, Kosten, Spieler, Aufrufe, Follower, Downloads, Pro-Limit) und trägt sie in data/ ein.
argument-hint: "[optional: Zahlen direkt, z. B. 'Stunden 6, YouTube-Aufrufe 120']"
disable-model-invocation: true
---

Trag die Zahlen dieser Woche ein. Quelle ist nur Harun (YouTube Studio, TikTok, Stores, Roblox, Steam, Broker).

Eingabe von Harun: $ARGUMENTS

1. Lies `data/kennzahlen.json` (Metriken), `data/content.json` und `data/projekte.json`. Woche = Montag dieser Woche.
2. Fehlen Werte, frag in **einer** Nachricht nach allen fehlenden Metriken der aktiven Bereiche und, ob er diese Woche ans Pro-Limit gestoßen ist. Rechne nichts hoch und schätze nichts: Was Harun nicht weiß, bleibt `null`.
3. Eintragen: Wochenwerte in `data/kennzahlen.json`, Video-Statistiken und Verlauf in `data/content.json`, Projektzahlen in `data/projekte.json`, Pro-Limit in `data/kontingent.json` (`proLimitErreicht`). Trading-Zahlen kommen aus dem Bot, nicht von hier. Danach `npm run check-data`.
4. Gib in 2 Sätzen zurück, was sich gegenüber der Vorwoche verändert hat.
