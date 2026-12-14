# Prüfbericht Prototyp v0.4 "Up Together" (Nachtest Wind und Englisch)

Stand 2026-12-14, Prüfer. Studio Play, 1 simulierter Spieler plus 2 Bot-Kräne, 5 Runden (R1 bis R5, je ca. 130 s) bei normalen Windzeiten (60 s / 120 s). Nichts gespeichert, kein Code geändert, Playtest beendet.

## Urteil: Mängelliste (nicht "bereit")
Englisch und Regression sind in Ordnung. Das Wind-Modell ist deutlich besser als v0.3 (Sturm ist überstehbar, es gibt Zwischenzustände), aber Stoß 1 ist unzuverlässig: bei niedrigem Turm wirkungslos, bei hohem Turm der häufigste Einsturzgrund. Harun kann 10 Minuten spielen, die Wind-Dramaturgie ist aber noch nicht stimmig.

## Ankunft v0.4 (script_grep)
WindStaerke = { 125, 150 } (Config Z. 51), Titel "Up Together", Config.Wind/TempoMax in Runde.lua gelesen, englische Texte im HUD. Fehlerfrei geladen.

## Test-Hilfen
- Simulierter Spieler: Client-Schleife feuert Remote Wurf beim Kran-Nulldurchgang, Intervall 3 s (R1, R2), 7 s (R3), 5 s (R4, R5). Dazu 2 Bot-Kräne.
- Server-Logger alle 0,25 s: Blöcke, Höhe, Abgefallen, max. waagerechte Blockgeschwindigkeit (nur Blöcke mit |vy| unter 8), Schwerpunkt, Spitze. Client-Logger für Meldungen und alle sichtbaren Texte.
- ZeitFaktor nicht benutzt (volle Zeiten). Abgefallen zählt über die ganze Runde (auch Fehlwürfe vor dem Wind).

## Ergebnisse
**Stoß 1**
- R1 (32 Blöcke, Höhe 9,9, Abgefallen schon 4): Abgefallen 4 auf 8 in ca. 2,5 s, Einsturz im Stoß 1.
- R2 (32 Blöcke, Höhe 17,8): Höhe auf 12,9/14,9, Abgefallen 2 auf 7 in 2,5 s, dann 8: Einsturz im Stoß 1, Tempo bis 17,4 (Deckel 10 wird durch Stöße/Kippen überschritten).
- R3 (16 Blöcke, Höhe 7,8): Tempo max 0,5, Abgefallen 1 unverändert: wirkungslos, kein sichtbares Wackeln.
- R4 (22 Blöcke, Höhe 20,8): Höhe 20,8 auf 6,9 in ca. 1,5 s, Abgefallen 0 auf 6, später 8 (Einsturz ca. 30 s danach durch weitere Abfaller, nicht im Sturm). Tempo 18.
- R5 (22 Blöcke, Höhe 11,1, Abgefallen schon 7): Höhe 9,4, Abgefallen unverändert 7, Tempo 8, leichtes Wackeln. Das ist die gewünschte Wirkung.
- Fazit: Ziel (oberste 1 bis 3 Blöcke rutschen, Turm unten stabil) nur in R5 erfüllt. Niedrig = nichts, hoch (über ca. 17) = oberer Teil weg, Verluste fallen in 1 bis 2 s statt über mehrere Böen.

**Sturm**
- Erreicht in R3 und R5, beide überstanden: R3 27 Blöcke Höhe 9,9, Abgefallen 2, Tempo max 8,7, leichtes Wackeln, 0 Verluste. R5 19 Blöcke, Höhe 9,0, Abgefallen unverändert 7, Tempo 9,3.
- Sieg "sturm" in 2 von 5 Runden (2 von 2, die den Sturm erreichten). R1, R2, R4 endeten vorher durch Einsturz. Ziel "mindestens 1 von 4" formal erfüllt, aber nur wegen der Streuung bei Stoß 1; der Sturm wirkt bei Höhe ca. 10 eher mild. Nicht getestet: hoher Turm (über 17) im Sturm.
- Ziel 20 nur kurz in R4 erreicht (vor Stoß 1).

**Einsturz-Meldung:** "The tower fell. The wind took the top blocks first. Build wide at the bottom and stack neatly! New round soon." nennt den Grund. Mangel klein: in R4 fiel der Turm durch Abfaller nach dem Stoß, Text passt nur halb. Erfolgsmeldung "Storm survived! We just missed the goal." erschien korrekt (R3, R5).

**Englisch:** HUD-Dump und Screenshot: "Next gust in 30 s", "Height 11 / Goal 20    Blocks 15/40    Fallen 0/8", "Daily tower 2026-12-14 / Next block: Cube", "Drop block", "Thumbs up! / Wow! / Oops!", "Day 2". Alles englisch, nichts abgeschnitten, gut lesbar. Im Client-Skript keine deutschen Spielertexte gefunden. Textqualität: natürlich, für 9 bis 13 Jahre verständlich. Kleinigkeiten: "Fallen 0/8" knapp (besser "Blocks lost 0/8"), ISO-Datum im "Daily tower" für Kinder ungewohnt. Nicht per Screenshot gesehen: Ende-Banner, Countdown-Text, Zuschauermeldungen, Denkmal (Screenshot zeigte nur die Oberfläche, keine 3D-Szene).

**Regression: bestanden.** Rundenwechsel R1 bis R5 sauber, Pause ca. 12 s plus Countdown 8 s (ca. 20 s), Kran und Blöcke funktionieren, Bots allein erreichen das Ziel nicht. Keine Fehler/Warnungen vom Spielcode. Konsole: nur AnalyticsService-Meldungen und 3x "ContentId rbxassetid://203785492 ... Asset type does not match" (bekannt, vermutlich Studio-eigen).

## Mängelliste
1. (mittel) Stoß 1 streut zu stark: wirkungslos bei Höhe unter ca. 8, Einsturz-Treiber bei Höhe über ca. 17. Vorschlag: TempoMax[1] auf 7 und Kraft für sehr hohe Türme dämpfen (Bezugshöhe begrenzen), für niedrige Türme WindStaerke[1] auf ca. 135.
2. (mittel) Abgefallen zählt kumulativ inklusive Fehlwürfen (R5: 7 von 8 schon vor dem Wind). Vorschlag: Fehlwürfe nicht zählen oder Zähler vor dem Wind begrenzen.
3. (klein) Einsturz-Text nicht immer zutreffend; neutraler formulieren.
4. (klein) HUD "Fallen" und ISO-Datum klarer machen.

## Nicht geprüft
Mehrspieler, echte Eingaben, Windpfeil/Animation im 3D-Bild, Denkmal, DataStore, FPS, Ende-Banner per Screenshot, Spaß (Harun).
