# Konzept: "Gemeinsam hoch" (Arbeitstitel, Roblox-Test S1)

Stand 2026-12-14, game-designer. Belege nur aus `firma/recherche/2026-12-14-spiele-gewinn-vergleich.md`. Genre-Aussagen sind Vermutung.

## Verworfen
- **Funkenkette (Kettenreaktions-Rätsel):** Level-Handarbeit sprengt 1-2 Wochen, und es ist ein Einzelspieler-Puzzle ohne sozialen Anteil.
- **Kurz vor Schluss (Boden bricht weg):** Zu nah an bestehenden Roblox-Arena-Spielen (Nachahmungsgefahr beim Look), kein eigener Dreh und keine natürliche Rückkehr-Mechanik.

## Gewähltes Konzept
**Logline:** Bis zu 8 Spieler lassen gemeinsam bunte Blöcke auf eine Plattform fallen und bauen einen Turm, der bis zum Sturm stehen muss.

**Kern-Schleife (30 Sekunden):** Jeder Spieler fährt auf einem Kran-Balken hin und her und lässt per Klick/Tipp seinen Block fallen. Die Roblox-Physik entscheidet: hält, wackelt, kippt. Eine Höhenlinie zeigt das Teamziel. Alle 60 s kommt ein Windstoß, der den Turm schwanken lässt. Runde (ca. 2-3 Min) endet beim Einsturz oder wenn der Sturm überstanden ist. Dann sofort neue Runde, die Spieler bleiben im Server. Vermutung: Der Reiz ist gemeinsames "Oh nein"/Jubel, plus ein Fehler, den jeder sieht.

**Rückkehr-Mechanik (Tag 1), ohne Druck und ohne Kauf:**
1. **Tagesturm:** Jeden Tag gibt es eine neue feste Block-Reihenfolge und Windfolge. Der beste Turm des Vortags (Höhe und Namen der Erbauer) steht als Denkmal in der Lobby. Grund: "Schlag gestern."
2. **Gratis-Belohnung am 2. Besuchstag:** Wer an einem zweiten Kalendertag spielt, schaltet eine neue Blockfarbe frei. Kein Strafverlust bei Auslassen, keine Zeitdruck-Timer, keine Kaufoption.
3. Rückkehr-Erinnerung per Roblox-Favorit/Follow (kein Push-Spam).

**Mehrspieler-Anteil:** Gemeinsamer Turm (Team gegen Wind). Server startet Runde ab 2 Spielern, mit weniger Spielern füllen 2 Bot-Kräne (einfaches Skript) auf, damit Neue nie vor leerer Lobby stehen. Schnell-Emotes (Daumen, "Wow", "Oops"), Chat nur über Roblox-Standard (Filter greift automatisch).

**Platzhalter-Figur (Bibel leer):** Ein kleiner Baumeister aus Grundteilen (Kugelkopf, Helm in einer Farbe) steht am Turm, zittert und jubelt. Später Austausch gegen Bibel-Figur über den youtube-autor.

## Prototyp-Umfang (1-2 Wochen)
**Drin:** 1 Karte (Plattform plus Kran-Balken), 3 Blockformen, Kran-Steuerung für Maus und Touch, Server-Physik mit Block-Limit (ca. 40 Teile wegen Leistung), Windstoß, Höhenlinie, Rundenablauf, Tagesturm (Seed nach Datum), Denkmal des Vortags, 1 freischaltbare Farbe, Datenspeicher (Besuchstage), selbst erzeugte Geräusche, Analytics-Events.
**Nicht drin:** Musik, Shop/Gamepasses/Robux-Käufe, Mehrere Karten, Ränge/Ranglisten global, Haustiere/Skins, Voice-Chat, Eigene Bauwerke speichern, Story, Bibel-Figuren.

## Messpunkte (Roblox Creator-Dashboard, Namen beim Bau prüfen)
- **Besucher:** Analytics "Visits"/"Unique Visitors"; Haruns und Testerkonten abziehen (Konto-IDs vorab notieren). Ziel: >= 100 echte.
- **Rückkehr Tag 1:** Retention-Bericht D1 (Roblox zeigt sie verzögert). Ziel: >= 15 %. Warnung: bei ca. 100 Besuchern sind das nur etwa 15 Personen, also hohe Streuung. Rohzahl der Rückkehrer mit eintragen, nicht nur Prozent.
- **Spielzeit:** durchschnittliche Sitzungsdauer, plus eigenes Event "Runde beendet" (Runden pro Besucher).
- **Abbruchpunkt:** Custom Events/Funnel (Beitritt, erster Block, erste Runde fertig, zweite Runde); Absprung vor dem ersten Block zeigt ein Verständnisproblem.
- **Herkunft:** Traffic-Quellen, um TikTok-Zulauf von Roblox-Empfehlung zu trennen. Retention getrennt nach Quelle schauen, weil kalter TikTok-Traffic die Werte drücken kann (Recherche, unbelegt).
- Gleichzeitig: läuft Studio auf Haruns PC (Ryzen 3 1300X, GTX 1060, 8 GB) flüssig, Grafik schlicht halten.

## 3 TikTok-Clip-Ideen (Zielgruppe 13+; Unter-13 erreicht TikTok laut Recherche nicht direkt)
1. **"Letzter Block":** Turm steht auf der Kippe, Windstoß, Zeitlupe, alle fallen um. 3 Sekunden, kein Erklärtext nötig.
2. **"8 Fremde, 1 Turm":** Schnitt mit Team-Jubel, wenn die Höhenlinie geknackt wird.
3. **Devlog "Mein Turm fiel auf den Entwickler":** Physik-Fehler beim Bau als Blooper, mit Platzhalter-Baumeister und Link-Hinweis (Roblox-Link nur nach Freigabe).
Kein erfundenes Lob, keine Spielerzahlen im Clip.

## Kaufoptionen (Antwort auf Haruns Frage)
Stand 2026-12-14. Belege nur aus `firma/recherche/2026-12-14-spiele-gewinn-vergleich.md`; Roblox-Umsatzanteile und Gebühren sind dort NICHT belegt und stehen hier nicht als Zahl (vor Einschalten nachrecherchieren lassen).

**Antwort für Harun:** Bei diesem Spiel lassen sich Kaufoptionen gut und spät einbauen, weil der Reiz (gemeinsamer Turm, Physik) nichts mit Kaufen zu tun hat und Kosmetik (Farben, Hüte, Kran-Skins) die Physik nie berührt. Ich baue den Prototyp so, dass ein Kauf später nur eine weitere Art ist, ein Kosmetik-Teil freizuschalten, ohne Umbau. Eingeschaltet wird erst, wenn Zahlen zeigen, dass Leute wiederkommen, und du Freigabe 12 beantwortet hast. Erwartung am Anfang nahe 0 (Recherche: neuen Spielen fehlt Reichweite).

| Option (Roblox) | Beispiel im Spiel | Halal laut Filter | Aufwand | Geld bringt es |
|---|---|---|---|---|
| Developer Product (Einmal-Kauf, mehrfach kaufbar) | Einzelne Blockfarbe oder Kran-Skin zum Festpreis, mit Vorschau | Frage an Harun (Freigabe 12: Festpreis-Items an Kinder). Ohne Zufall nach Filter unkritisch | Klein, wenn Katalog steht | Vermutung. Recherche nennt Festpreis-Items als möglich, keine Zahl |
| Gamepass (Einmal-Kauf, dauerhaft) | "Baumeister-Paket": Set aus Hut plus Spuren-Effekt, rein optisch | Frage an Harun (wie oben). Pay-to-win ausgeschlossen | Klein bis mittel | Vermutung, keine Zahl |
| Premium Payouts (Roblox zahlt nach Spielzeit von Premium-Mitgliedern) | Kein Verkaufsobjekt, kommt nur durch Spielzeit | Frage an Harun (Freigabe 12), ausdrücklich offen | Fast keiner | Vermutung. Auszahlung erst ab 30.000 Robux = 114 $ (belegt) |
| Private Server (zahlender Gruppenraum) | Freunde-Turm ohne Fremde | Frage an Harun; Preis fest, kein Zufall | Mittel (eigene Server-Logik) | Vermutung, in Recherche nicht belegt; später prüfen, im Prototyp nicht |
| Lootbox, Glücksrad, Zufalls-Skin | nichts | NEIN (Halal-Filter, Roblox erlaubt sie nur mit Offenlegung, für Harun tabu) | nie | nie |

**Immer, wenn eingeschaltet:** Festpreis sichtbar, Vorschau vor dem Kauf, nur Kosmetik. Nie: Zufall, Zeitdruck-Angebote, "Kauf oder Turm fällt", Pay-to-win bei Physik oder Kran, Ausnutzen von Kinder-Emotionen (Knappheits-Druck, "Freunde haben es schon"). Roblox-Kinderregeln und Altersangaben vom `app-entwickler` prüfen lassen.

**Anweisung an den `game-entwickler` (Prototyp-Vorbereitung, KEIN aktiver Kauf-Code):**
1. Kosmetik als datengetriebener Katalog (eine Lua-Tabelle/Modul): je Eintrag `id`, `name`, `art` (blockfarbe, hut, kran_skin, spur), `quelle`. Erlaubte Quellen im Prototyp: `"gratis"` und `"besuchstag"` (z. B. Farbe am 2. Besuchstag). `"kauf"` ist als Wert reserviert, wird aber noch nirgends ausgewertet.
2. Inventar pro Spieler im DataStore: Liste freigeschalteter `id`s plus Ausrüstung. Besuchstage-Zähler dort ablegen.
3. Eine zentrale Funktion `freischalten(spieler, id, quelle)`; Besuchstag-Belohnung läuft schon darüber. Später ruft ein Kauf dieselbe Funktion auf, nur mit `quelle = "kauf"`.
4. Anzeige und Ausrüsten lesen nur den Katalog und das Inventar, nie die Quelle (so sieht gekaufte Kosmetik gleich aus wie gratis, und Physik bleibt unberührt).
5. Nicht bauen: Shop-Oberfläche, MarketplaceService, Gamepass-/Product-IDs, Robux-Preise, Premium-Abfragen.

**Einschalt-Bedingungen (alle nötig):** (a) S2-Zahlen liegen vor und sind nicht am Abbruchkriterium (Besucher und Rückkehr aus den Messpunkten oben), (b) Harun hat Freigabe 12 beantwortet, (c) Roblox-Anteile, Gebühren und Regeln zu Gamepass/Developer Product/Private Server sind frisch recherchiert, (d) `pruefer` hat Preise und Texte geprüft, Harun gibt frei. Auszahlung bleibt erst ab 30.000 Robux (114 $) möglich.

## Risiken
- **Entdeckbarkeit:** Neue Spiele ohne Reichweite sehen kaum Besucher; 100 echte Besucher in 2 Wochen sind nicht sicher. Ohne Mitspieler wirkt der Mehrspieler-Teil leer (Bot-Kräne als Abfederung).
- **Physik im Netzwerk:** Server-Physik kann bei Latenz ruckeln und bei 8 Spielern schwer werden; Block-Limit, früh testen. Fällt das Gefühl nach 3 Tagen nicht, vereinfachen (Blöcke nur auf Schienen, weniger Physik).
- **Retention nicht zu steuern:** 15 % D1 für ein neues Spiel ohne Vergleichswert aus der Recherche; Ergebnis ist ein Datenpunkt, kein Urteil.
- **Zielgruppe:** TikTok-Clips erreichen 13+, viele Roblox-Spieler sind jünger (35 % unter 13 bei geprüften Konten). Kinderregeln der Roblox-Richtlinien und Altersangaben vom `app-entwickler` prüfen lassen.
- **Neuland:** Luau/Rojo für den Entwickler; Build ohne Studio-Sichtprüfung ist riskant, Harun muss Studio für Tests öffnen.
- **Kopie-Abstand:** Es gibt Roblox-Bau- und Obby-Spiele; Name, Look und Baumeister sind eigen, vor Veröffentlichung Roblox-Suche nach ähnlichen Namen.
