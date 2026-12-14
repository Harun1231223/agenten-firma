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

## Monetarisierung später (nur Skizze, erst nach Test und Haruns Antwort auf Freigabe 12)
Möglich: Premium Payouts (nur wenn halal laut Harun) und kosmetische Blockfarben/Baumeister-Hüte zum Festpreis, immer sichtbar mit Vorschau. Nie: Zufallskisten, Glücksräder, Zeitdruck-Angebote, "Kauf oder Turm fällt", Pay-to-win bei Physik, Angebote speziell an Kinder-Emotionen. Auszahlung erst ab 30.000 Robux (114 $, Recherche). Erwartung nahe 0 am Anfang (Recherche: Reichweite fehlt neuen Spielen).

## Risiken
- **Entdeckbarkeit:** Neue Spiele ohne Reichweite sehen kaum Besucher; 100 echte Besucher in 2 Wochen sind nicht sicher. Ohne Mitspieler wirkt der Mehrspieler-Teil leer (Bot-Kräne als Abfederung).
- **Physik im Netzwerk:** Server-Physik kann bei Latenz ruckeln und bei 8 Spielern schwer werden; Block-Limit, früh testen. Fällt das Gefühl nach 3 Tagen nicht, vereinfachen (Blöcke nur auf Schienen, weniger Physik).
- **Retention nicht zu steuern:** 15 % D1 für ein neues Spiel ohne Vergleichswert aus der Recherche; Ergebnis ist ein Datenpunkt, kein Urteil.
- **Zielgruppe:** TikTok-Clips erreichen 13+, viele Roblox-Spieler sind jünger (35 % unter 13 bei geprüften Konten). Kinderregeln der Roblox-Richtlinien und Altersangaben vom `app-entwickler` prüfen lassen.
- **Neuland:** Luau/Rojo für den Entwickler; Build ohne Studio-Sichtprüfung ist riskant, Harun muss Studio für Tests öffnen.
- **Kopie-Abstand:** Es gibt Roblox-Bau- und Obby-Spiele; Name, Look und Baumeister sind eigen, vor Veröffentlichung Roblox-Suche nach ähnlichen Namen.
