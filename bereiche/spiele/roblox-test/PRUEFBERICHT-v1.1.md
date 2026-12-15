# Pruefbericht Sky Race v1.1 (pruefer, 2026-12-15)

Build: D:\Firma\roblox-builds\up-together-v1.1.rbxlx (enthaelt den Test-Haken, also der letzte Stand). Studio-Play, 1 Mensch (Skript-Spieler) + 3 Bots, 10 Runden (R1-R10, davon R1-R2 vor dem Mitloggen). Nichts gespeichert, Studio wieder im Edit-Modus, Build offen. Pruef-Skripte nur zur Laufzeit im Play (verschwunden).

## Urteil: bereit mit Hinweisen
Kern laeuft, keine Fehler aus Spielcode. Es gibt keinen Blocker. Zwei Dinge sind fuer Harun wichtig: Bots sind zu schwach (Rennen sind kein Kopf-an-Kopf), und zwei HUD-Kleinigkeiten.

## Testfaelle
| Test | Soll | Ist | Ergebnis |
|---|---|---|---|
| T1 Messung | 4 Werte je Turm und Runde | Jede Runde 4 Tuerme x h30/h60/h90/h120, `*` bei frueherem Ende | bestanden |
| T2 Linie 60-90 s | >= 3 von 5 Runden | Skript-Spieler (Zielen auf Turmmitte, Toleranz 0,3): R5 67,5 s, R6 72,7 s, R7 74,4 s (sauber); R2 57,1 s, R3 69,9 s (mit Tests); R4 96,6 s (22 Test-Boeen); R1 111,6 s (spaet gestartet) | bestanden (4 von 6 in 60-90 s) |
| T3 Bots 100-120 s oder nie | nie unter 80 s | Kein Bot erreichte die Linie in 10 Runden | bestanden, aber siehe Balance |
| T4 Erster bekommt +25 genau einmal | einmal je Checkpoint und Runde | Toast je Checkpoint hoechstens 1x je Runde, kein Duplikat (Mensch und Rakel erste) | bestanden |
| T5 Zweiter bekommt nichts | nichts | Nur ein "first"-Toast je Banner; Code vergibt nur an den ersten | bestanden (Code + Log) |
| T6 Banner "First: <Name>" | sichtbar | Screenshot: "First: Nabco06" an allen Tuermen in der Farbe | bestanden |
| T7 Swap aendert Vorschau, 2. Swap in 10 s abgelehnt | Vorschau anders, 0 Wirkung | `wuerfel:90,balken:0,..` -> `balken:0,wuerfel:90,..`; 0,5 s spaeter 2. Swap ohne Wirkung, SwapBis +9,6 s | bestanden |
| T8 Seed anderer Tuerme unveraendert | unveraendert | Vorschau Slot 3 vor/nach Swap gleich; Code nutzt nur T.ueber | bestanden |
| T9 Brace zu frueh | "Too early", keine Wirkung | rest 2,58 s: "Too early!", 1 s Sperre, kein Cooldown | bestanden |
| T10 Halbtreffer | Wirkung 0,5 (+/-15 %) | rest 0,48 / 0,10 / 0,57 s: g.brace = 0,5, "Braced! The gust hits with half force." Nicht als reale Auslenkung in Studs gemessen, nur als Faktor | bestanden (Faktor) |
| T11 Perfect + Reflektion | Sender trifft 0,5, "Reflected!" | rest 0,285 s: Boee Mensch = 0; Kip bekam Boee: reflektiert=true, Staerke 0,5, von=Mensch, Warnung ca. 3 s; Meldung "Perfect brace! Gust reflected at Kip (bot)". "Reflected!"-Text an einen menschlichen Sender nicht ausgespielt (Sender war Bot); Reflektion-nicht-erneut-reflektierbar nur per Code gelesen (x0,25) | bestanden, Teil per Code |
| T12 Cooldown 20 s | 20 s, danach wieder bereit | braceBereit = jetzt + 20,0 s; Knopf nur waehrend Warnung | bestanden |
| T13 Bots wehren 20-50 % ab | 20-50 % | 1. Stichprobe 3 Abwehr-Wuerfe auf 5 moegliche (60 %), reale Quote durch Cooldown: R4 5 von 22 (23 %), R8 1/3, R9 1/3, R5 0/2 | bestanden (ca. 23-33 %) |
| T14 Curveball-Banner 3 s | 3 s Warnung, naechster Block Wedge/Heavy | Warnung ca. 3,0 s, Vorschau `keil:0,..`; 2. Sendung = `schwer` (abwechselnd) | bestanden |
| T15 2. Curveball abgelehnt | solange offen, danach 6 s Immunitaet | Zweitsendung bei offenem Curveball: false; nach Anwendung bei 5,6 s false, bei 6,4 s true | bestanden |
| T16 Swap schiebt Curveball | einmal weg | Swap im Moment der Anwendung: `schwer` rueckt einen Platz nach hinten, wird dann trotzdem geworfen (Entwurf: nur verschieben) | bestanden (nur Verschiebung) |
| T17 Leiste -100 | -100 | 100 -> 0 (+ normale Gewinne danach 40 bei +0,6 s) | bestanden |
| T18 Konsole | keine neuen Fehler | Server (R3-R10) und Client (R10, inkl. Fremd-Eingaben `brace "evil"`, `Wurf NaN`, unbekannte Aktion): 0 Fehler, 0 Warnungen aus Spielcode. Nur Studio-HTTP-403 (Assets/Animationen, "User is moderated") | bestanden |
| T19 Knoepfe erreichbar | nicht unter Chat/Topbar | 1758x812: Knopfreihe SWAP/GUST/DROP/ANCHOR/CURVE unten mittig, Brace mittig ueber dem Rennbalken. Andere Aufloesungen nicht per Screenshot geprueft (Studio-Fenster fest) | bestanden fuer 1758x812 |
| T24 Sound-Hooks | Hooks + WAV da, keine Fehler ohne Upload | 7 neue WAV in `sounds/`, `ton(...)` fuer alle 7 gesetzt, Config.Sounds leer, keine Fehler | bestanden |
| T20-T23 | entfallen (C1-C4 nicht gebaut) | | n/a |

## Balance (5+ Runden, [Messung])
Sauberer Spieler (Skript, kein Gust-Einsatz): 67,5 / 72,7 / 74,4 s zur Linie 30, Mittel 71,5 s (T2-Ziel 60-90 s: ok).

Bots, hoechste Hoehe (Spitze) je Runde, R5-R9 (R8 und R9 ohne Mensch, volle 120 s; Endhoehe nach 120 s in Klammern):
| Bot | R5 | R6 | R7 | R8 | R9 | Mittel Spitze |
|---|---|---|---|---|---|---|
| Nubo | 11,9 | 15,4 | 17,8 | 23,5 (13,1) | 19,6 (13,8) | 17,6 |
| Kip | 13,4 | 18,1 | 14,2 | 19,9 (19,9) | 19,1 (15,8) | 16,9 |
| Rakel | 15,8 | 26,6 | 22,6 | 20,7 (17,0) | 19,8 (10,9) | 21,1 |
Fruehere Messrunden: Rakel Spitze bis 28,5. Kein Bot kam in 10 Runden an 30. Bei Runden ohne Mensch gewinnt der hoechste Turm nach Final Rush (Kip in R8/R9, "wins the race").
Bots sind also nicht nur "selten schneller", sie sind weit weg: Mensch ca. 72 s, beste Bots schaffen in 120 s im Schnitt ca. 70 % der Linie. Das Rennen entscheidet sich nicht knapp; der Mensch gewinnt fast sicher.

Vorschlag (Werte nicht getestet, danach 5 Runden neu messen): Ziel soll sein, dass der beste Bot in etwa 30-40 % der Runden die Linie erreicht und dann bei ca. 95-115 s.
- Rakel: fenster 1,2 -> 0,8, pause 1,8 -> 1,5.
- Nubo: fenster 0,9 -> 0,7, pause 2,4 -> 2,0.
- Kip: fenster 2,4 -> 1,7, pause 1,5 -> 1,4 (bleibt "sloppy", aber weniger Fehlwuerfe).
- Zusaetzlich pruefen: `Config.BotSkala` (Min 0,7/Max 1,4) macht Bots praezise, wenn der Spieler viele Perfects hat. Mit Min 0,6 holen sie gute Spieler staerker ein.
- Alternative/Ergaenzung: Ziel 30 -> 34, wenn der Mensch weiter 70-75 s braucht (dann ca. 85 s), aber das macht die Checkpoints (10/20 aus Ziel/3) ungleichmaessig. Erst Bots anfassen.
Hinweis: Mein Spieler ist ein Skript (Treffer-Toleranz 0,3, Wurf alle 1,3 s). Ein echter Mensch trifft schlechter und waere langsamer als 72 s; die Bots muessen deshalb nicht so stark werden wie hier gerechnet. Harun soll mit seinem eigenen Gefuehl entscheiden.

## HUD (Screenshot 1758x812)
- Knoepfe SWAP/GUST/DROP/ANCHOR/CURVE gut lesbar, Tasten im Label (X/Q/R/C), BRACE (F) erscheint nur bei Warnung, mittig. Kein Chat-Ueberlapp (Chat-Symbol links oben).
- Leistenhinweis "WIND READY! Q gust R anchor C curveball" verstaendlich.
- Findings: (a) Ziel-Chip "Leader" ist auf dem Bild verschmiert/kaum lesbar (weisser Fleck), die anderen Chips (Nubo/Kip/Rakel) sind klar. (b) Bei Boee: der Warnring "2 GUST" ueberdeckt die zweite Zeile des Banners ("Kip (bot) sends a gust! Hold on. Brace (F) in the last moment."), Text halb verdeckt. (c) "WIND vvv" unter dem Brace-Knopf wird von der DROP-Reihe teilweise abgeschnitten. (d) Auf dem Rennbalken ueberlappen die Labels "Kip" und "Rakel", wenn beide auf gleicher Hoehe sind. (e) In der Edit-/Capture-Ansicht ist die Kamera oft sehr nah an den eigenen Bloecken (Blick wirkt unruhig); ist spielerisch zu beurteilen.
- Nicht geprueft: 1366x768, 1920x1080, Handy quer (kein Fensterwechsel moeglich); Touch.

## Inhalt/Recht
- Alle Spielertexte Englisch gelesen (Meldungen "Too early!", "Perfect brace!", "Curveball from...", "FINAL RUSH!" usw.). Kein deutscher Text im Client gefunden (Grep).
- Keine fremden Marken (Kip/Nubo/Rakel aus eigener Bibel), keine Toolbox-/Marketplace-/Insert-Assets im Code, keine Kaeufe, kein MarketplaceService. Sounds eigene WAV, Lizenz in `sounds/LIZENZ.md`.
- Keine Zufallsbelohnung, keine Dark Patterns (keine Kaeufe, keine Streaks-Strafen, Curveball-Reihenfolge fest). Kindgerecht: Wind-/Bloecke-Spiel, Bots als "(bot)" gekennzeichnet.
- Roblox-Hinweis: Studio-Konsole zeigt HTTP 403 "User is moderated" und Animations-403 (Standard-Avatar-Animationen), betrifft nur Studio-Zugang, nicht den Spielcode.

## Fehlerliste nach Schwere
1. (mittel) Bot-Balance: Bots erreichen 30 nie (Mittel der Spitze 17-21), Mensch ca. 72 s. Siehe Vorschlag. Kernspass "knappes Rennen" so nicht erreicht.
2. (niedrig) HUD: Ziel-Chip "Leader" unleserlich; Warnring ueberdeckt Banner-Text bei Gust; "WIND vvv" teils von DROP verdeckt; Rennbalken-Labels Kip/Rakel ueberlappen.
3. (niedrig) Client-Zeit fuer Brace/Wurf wird bis 0,3/0,35 s rueckdatiert (Lag-Ausgleich). Fuer Spass-Prototyp ok; vor einem echten Release gegen Skript-Brace (immer Perfect-Zeit) absichern, z. B. Kontaktzeit nur am Server messen.
4. (niedrig/Test) Test-Haken `Rennen.test` steht im Spielcode, wirkungslos ohne `require`. Vor Veroeffentlichung entfernen.
5. (Hinweis) `require(...Rennen)` aus der Studio-Konsole liefert eine zweite Modul-Instanz (z=nil), der Haken aus AENDERUNGEN-v1.1.md funktioniert so nicht. Er lief nur ueber ein im Play erzeugtes Script im selben Kontext (so habe ich getestet). In STARTEN.md/AENDERUNGEN korrigieren.
6. (Hinweis) Nicht geprueft: Touch, Mehrspieler, echte Spieler-Auslenkung (T10 nur Faktor), Wedge-/Heavy-Optik beim Stapeln.
