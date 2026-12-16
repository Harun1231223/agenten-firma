# Wochenbericht 14.–16.12.2026: die ersten drei Tage der Firma

Stand: Mittwoch, 16.12.2026, abends. Geschrieben von der rechten Hand. Alle Zahlen stammen aus `data/` und den Berichten der Agenten. Was eine Schätzung ist, steht dabei.

## Auf einen Blick

- **Die Firma läuft.** In drei Tagen sind alle vier Bereiche angelegt, das Team steht (17 Agenten), und das Dashboard zeigt alles an.
- **Trading ist am weitesten.** Der Bot ist gebaut und getestet (450 automatische Tests grün), aber noch nur zum Üben, ohne echtes Geld. Ihm fehlt noch der erste große Test mit echten Kursen von 2020–2024. Den gibt der risiko-manager frühestens nächste Woche frei.
- **Spiele:** Aus „Gemeinsam hoch“ wurde **Crane Clash**. In zwei Tagen entstanden 9 Versionen, und dein Spaß-Urteil stieg von 2 auf 3. Gerade ist Pause, bis du das Startsignal gibst.
- **YouTube** ist pausiert, weil die Geschichten mit eigenen Figuren zu viel Kontingent fressen. Als günstige Alternative wird gerade ein **Schlaf- und Konzentrationskanal mit echten Orten** recherchiert.
- **Geld:** 0 € eingenommen, 0 € ausgegeben. Das ist so gewollt, denn bisher wird nur gebaut und getestet.

## Was wir diese Woche geschafft haben

### Firma
- Die Grundregeln stehen: Nichts geht ohne dich nach außen, kein Geld ohne deine Freigabe, nur halal, Zahlen statt Bauchgefühl.
- **Das Team:** 17 Agenten, aufgeteilt in Teams, die als Kette arbeiten: einer plant, einer baut, ein anderer prüft. Niemand prüft seine eigene Arbeit.
- **Das Dashboard** zeigt Bereiche, Freigaben, Trading, Spiele, Logbuch, Recherchen und Berichte wie diesen.
- **26 Freigaben** sind angefallen, also Dinge, die du entscheiden oder tun musstest. **20 davon sind erledigt**, 6 sind offen (siehe unten).
- Das Logbuch hat 99 Einträge, die meisten aus Spiele (38), Trading (23) und Firma (22).
- Auf deinem PC: Die Firma liegt auf D:, auf C: kommt nur Kleinkram. Die Auslagerungsdatei ist nach D: umgezogen, dadurch wurden auf C: rund 6 GB frei. Die rund 3 GB, die gestern auf C: dazukamen, stammen von Updates (Office, VS Code, Claude) und Browser-Cache, nicht von der Firma.

### Trading (Hauptfokus)
Einfach erklärt: Wir bauen einen Computer-Händler (Bot), der nach festen Regeln US-Aktien kauft und verkauft, nur halal-konforme. Bevor er echtes Geld anfasst, muss er drei Prüfungen bestehen: erst die **Zeitmaschine** (ein Test mit alten Kursen), dann **Paper-Trading** (mindestens 3 Monate mit Spielgeld in Echtzeit), erst danach wenig echtes Geld. Live schaltest nur du.

Geschafft:
- **T0 Recherche (erledigt):** Broker, Gebühren, Datenquellen, Halal-Standards. Entschieden hast du: US-Börse, AAOIFI als Halal-Maßstab, keine Waffen oder Rüstung, Vergleichsmaßstab **SPUS** (ein Halal-ETF). Der Bot muss nach allen Kosten besser sein als einfach SPUS zu kaufen, sonst lohnt er sich nicht.
- **Kriterien:** Der risiko-manager hat für jede Stufe vorher festgelegt, was „bestanden“ heißt, und du hast sie bestätigt. Damit kann niemand später die Latte verschieben.
- **Das Bot-Gerüst** steht, nur zum Üben. Harte Grenzen sind fest eingebaut: Verlust pro Trade, Tagesverlust, nur Kaufen (keine Leerverkäufe), kein Kredit, Not-Aus. Der risiko-manager hat es zweimal geprüft, und alle Mängel sind behoben.
- **Die Strategie:** 8 Varianten (5 Swing, also Halten über Tage, und 3 Daytrading, also kaufen und verkaufen am selben Tag), sauber registriert, damit wir nicht so lange herumprobieren, bis zufällig etwas gut aussieht.
- **Die Zeitmaschine:** Sie spielt die Jahre 2020–2024 Minute für Minute nach, einschließlich 10.000 Zufallsdurchläufen (Monte-Carlo), die zeigen, wie viel davon Glück war.
- **Die Kursdaten sind komplett:** 193 Aktien, Minutendaten ab 2016, 2,7 GB auf D:.
- **Halal-Historie (heute):** Dank deines SEC-Eintrags weiß der Bot jetzt für jeden Tag seit 2018, ob eine Aktie damals halal war, nach Branche, Schulden und Zinsertrag laut Berichten an die US-Börsenaufsicht. So kann er im Test keine Aktie kaufen, die damals nicht erlaubt war.
- **Prüfung durch den risiko-manager (heute):** Die Zeitmaschine schummelt nicht, sie sieht nirgends in die Zukunft (an 10 Stichtagen selbst nachgerechnet). In der Halal-Historie hat er aber einen echten Fehler gefunden: Fehlende Schuldenangaben zählten als „null Schulden“. AbbVie stand dadurch als erlaubt drin, mit 17 Mio. statt 82 Mrd. $ Schulden. Der Fehler und fünf weitere Mängel sind behoben.
- **Deine Entscheidung heute:** Wir bleiben streng. Fehlt eine Angabe, ist die Aktie gesperrt. Dadurch sind pro Halbjahr 38–44 Aktien erlaubt. Große Namen wie Microsoft, Meta und AMD fehlen, weil ihre Berichte die Angaben nicht maschinenlesbar enthalten.

**Wo wir stehen:** Stufe T1 (Backtest), Frist 14.03.2027. Technisch ist alles fertig, es gibt aber **noch kein einziges Ergebnis**. Ob die Strategie etwas taugt, wissen wir erst nach dem ersten großen Test. Ehrlich gesagt: Die meisten Strategien von Privatleuten schlagen einen einfachen ETF nach Kosten nicht. Genau das prüfen wir, bevor Geld fließt.

### Spiele (Hauptfokus, gerade pausiert)
- **Plattform:** Erst kam die Empfehlung Browser, nach deinem Maßstab „bester Weg zu Gewinn“ dann **Roblox**. Kostet 0 €, läuft auf deinem Desktop-PC.
- **Spiel:** Spieler stapeln per Kran Blöcke und kämpfen gegen Wind und Böen. Daraus ist ein Wettrennen mit Freunden geworden: **Crane Clash**. Den Namen hast du selbst in der Roblox-Suche und in der Markendatenbank TMview geprüft.
- **Tempo:** v0.1 bis v1.2 in zwei Tagen. Der pruefer spielt jede Version vor dir durch, du spielst nur die großen Sprünge.
- **Dein Spaß-Urteil:** v0.5 = 2 („viel zu langsam“), v0.6 = 3, v1.0 = 3 („Böe ist cool“), v1.1 = „Konzept passt“. Damit ist die Abbruchzone verlassen.
- **v1.2** ist technisch sauber, die Balance ist aber nicht bestanden: Die Computer-Gegner gewinnen 5 von 7 Runden, und der „Mega Gust“ löst nie aus. pruefer-Note: 3 von 5, mit 5 Verbesserungsvorschlägen.
- **Auf dein Startsignal hin** kommt v1.3 mit Balance, neuem Namen im Spiel und den Vorschlägen.
- Geld verdienen erst später, nach einem Test mit Freunden: nur Festpreis-Kosmetik, nichts mit Zufall, private Server gratis.

**Wo wir stehen:** Stufe S1 (Prototyp), Frist 04.01.2027. Danach kommt S2: erste echte Spieler (Ziel: mindestens 100 Besucher, mindestens 15 % kommen am nächsten Tag wieder).

### YouTube (pausiert)
- Recherche zu Humor und Formaten, dann die Serienbibel „Stapelstadt“ mit Figuren. Der skript-doktor urteilte: „überarbeiten“.
- Entschieden hast du: Zielgruppe ab ca. 13 Jahren, alles auf Englisch, keine Musik. Eine Teststimme für die Figur Kip steht.
- Seit dem 15.12. pausiert: Geschichten mit Autor und Skript-Doktor laufen auf Opus und sind teuer.
- **Neu (heute):** Deine Idee eines Kanals mit langen Videos voller entspannender Geräusche von **echten Orten** (Regengasse in Kyoto, Hafen am Morgen, alte Bibliothek, Nachtzug …) zum Schlafen, Lernen und Konzentrieren. Die Recherche ist fertig (`firma/recherche/2026-12-16-ambient-schlaf-youtube.md`):
  - **Nachfrage ist da**, aber der Kern (Regen, Kamin) ist von Riesenkanälen besetzt. Kanäle mit Orts-Konzept gibt es auch, meist mit echtem Ton vor Ort.
  - **Größtes Risiko:** YouTube bezahlt keine „vorlagenhaften, sich wiederholenden“ Videos. Schlafvideos werden in der Regel nicht direkt genannt. Dein Konzept mit jedem Ort als eigenem Video passt besser als ein Regen-Loop, sicher ist das aber nicht, nur ein Test zeigt es.
  - **Einnahmen:** In der Kategorie Musik bekommt ein Kanal im Mittel etwa 2,28 $ pro 1.000 Aufrufe (Sekundärquelle). Für Schlafvideos speziell gibt es keine belegte Zahl.
  - **Technik:** Höchstens 12 Stunden pro Video, 24-h-Videos gehen also nicht.
  - **Werbung:** Glücksspiel und Alkohol sind standardmäßig gesperrt, weitere Kategorien lassen sich abschalten.
  - **Bewertung:** 25 von 35 Punkten, also Kandidat, aber kein Startkandidat. Vorschlag ist ein kleiner Test mit 3 Probe-Videos.

### TikTok und Apps (ruhen)
- **TikTok** startet, sobald Crane Clash zeigbar ist (Devlog und Spielszenen).
- **Apps** ruhen bis Februar 2027.

## Geld und Kontingent

| | Diese Woche |
|---|---|
| Einnahmen | 0 € |
| Ausgaben | 0 € (Budget: 0 € laufend, höchstens 20 € einmalig mit Freigabe) |
| Agenten-Läufe | rund 55 (gezählt aus dem Logbuch) |
| Davon teure Opus-Läufe im Trading | 5 (geplant waren höchstens 2, die Überschreitung hast du heute genehmigt) |

Das Kontingent war diese Woche das Nadelöhr. Spiele und Trading gleichzeitig mit voller Kraft plus YouTube war zu viel, deshalb ist YouTube pausiert. Ab Montag gilt ein neues Wochenbudget.

## Was gut lief, was nicht (ehrlich)

**Gut:**
- Die unabhängige Prüfung wirkt. Der risiko-manager hat heute einen Fehler gefunden, der den Bot im Test Aktien hätte kaufen lassen, die gar nicht halal waren. Ohne ihn hätten wir ein geschöntes Ergebnis bekommen.
- Spiele: sehr schnelles Hin und Her von Version zu Version. Seit der pruefer vorher testet, spielst du weniger kaputte Versionen.
- Alles ist nachvollziehbar: jede Entscheidung mit Datum, jeder Stand im Git.

**Nicht so gut:**
- Das Opus-Budget im Trading ist deutlich überschritten.
- Crane Clash: Die Balance hat in v1.2 nicht gestimmt, ein Schritt zurück nach dem guten v1.1.
- YouTube hat außer der Bibel und einer Testfigur noch nichts Vorzeigbares, weil wir es pausieren mussten.
- Strenger Halal-Filter und lückenhafte Daten: Der Bot hat weniger Aktien zur Auswahl als gedacht. Ob das für brauchbare Ergebnisse reicht, zeigt erst der Test.

## Was du tun musst (offene Freigaben)

Nichts Dringendes. Offen und ohne Eile:

| Nr. | Was | Bis |
|---|---|---|
| 25 | Crane Clash: Altersfreigabe, Preisniveau, Collector-Pass, Einladen-Belohnung | 31.01. |
| 22 | Selbst erzeugte Spielsounds bei Roblox hochladen | 31.01. |
| 23 | Marke „Crane Clash“ anmelden (kostet Geld): ja oder nein | 31.03. |
| 2 | Halal-Grundsatzfrage: Ist Daytrading für dich erlaubt? (erst vor Echtgeld nötig) | 30.06. |
| 4, 6 | Steuern auf Trading-Gewinne, Gewerbe (erst, wenn Geld fließt) | Feb./März |

Dazu: **Startsignal für Crane Clash v1.3**, wann immer du willst.

## Nächste Woche (21.–27.12.)

1. **Trading:** Zuerst legt der trading-quant fest, wie viele Trades im kleineren Halal-Universum mindestens nötig sind. Dann prüft der risiko-manager die Korrekturen nach und gibt im besten Fall die ersten großen Tests frei. Wir bekommen also die **ersten echten Zahlen**: Schlägt eine Variante SPUS nach Kosten oder nicht?
2. **Spiele:** v1.3 von Crane Clash, sobald du es willst. Danach ein Test mit Freunden.
3. **Schlafkanal:** Wenn du willst, ein kleiner Test mit 3 Probe-Videos à 2 Stunden: Prüfung auf Urheberrechts-Treffer, Titel mit und ohne Ortsnamen. Als Nebenbereich mit wenig Kontingent, mit Kriterien und Abbruchgrenze. Vorher zu klären: ob ein Ortsname im Titel ohne Aufnahme vor Ort erlaubt ist (Rechtsfrage).

## Kleines Wörterbuch

- **Backtest / Zeitmaschine:** Die Strategie wird an alten Kursen ausprobiert, als ob wir damals gehandelt hätten.
- **Walk-Forward:** Ein Backtest in Etappen. Die Einstellungen werden immer nur an der Vergangenheit gewählt und dann am nächsten, unbekannten Halbjahr getestet. So kann man sich nichts schönrechnen.
- **Paper-Trading:** Handeln mit Spielgeld zu echten Kursen in Echtzeit.
- **SPUS:** ein Halal-ETF auf große US-Aktien. Unser Maßstab: Der Bot muss besser sein als SPUS einfach zu kaufen und zu halten.
- **Opus / Sonnet / Haiku:** Claude-Modelle. Opus ist das stärkste und teuerste, wir setzen es nur an Prüf-Toren ein.
- **Freigabe:** alles, was du entscheiden oder selbst tun musst. Im Dashboard unter „Freigaben“.
