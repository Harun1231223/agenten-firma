# Konzept v1.2 "Sky Race" (Arbeitstitel im Code weiter "Up Together")

Stand 2026-12-15, game-designer. Grundlage: KONZEPT-v1-VISION.md, KONZEPT-v1.1.md, AENDERUNGEN-v1.1.md, PRUEFBERICHT-v1.1.md, firma/STRATEGIE.md (Halal-Filter), firma/recherche/2026-12-15-namenspruefung.md, universum/BIBEL.md. Vorgänger-Konzepte bleiben unverändert. Texte im Spiel Englisch, dieses Dokument Deutsch.

**Haruns Urteil zu v1.1:** Konzept und Mechaniken passen. Auftrag v1.2: (1) sehr viel mehr Spaß, (2) Gründe, immer wieder mit Freunden zu spielen, (3) Gedanken, was man verkaufen kann. Alle Zahlen sind Startwerte (Vermutung), der spieltester kalibriert. Der Kern (Kran, Perfect, Gust, Brace, Curveball, Swap, Checkpoints) bleibt unangetastet. v1.2 baut darum herum: Reaktionen, Geschichten, Revanche, Freunde.

**Namenshinweis:** "Up Together" ist laut Namensprüfung ROT (bekanntes Spiel gleichen Namens). "Sky Race" ist nicht geprüft. Vor Veröffentlichung Namensfrage und Roblox-Titelsuche klären (Frage an Harun, steht schon in den offenen Punkten der Namensprüfung).

## 1. Diagnose: was macht eine Runde zur Geschichte?
Eine Runde, über die man lacht oder schreit, braucht fünf Zutaten. Wo steht v1.1?

| Zutat | Stand v1.1 | Lücke |
|---|---|---|
| Beinahe-Sieg | Overtime nicht gebaut; Bots erreichen die Linie nie (Prüfbericht), Rennen sind kein Kopf-an-Kopf | Bots zu schwach, kein Photo Finish |
| Gemeinsamer Schreck-Moment | Gust trifft immer nur einen | Kein Moment, in dem alle gleichzeitig zittern |
| Sichtbare Reaktionen | Keine Emotes, Toasts nur Info | Man kann Freund oder Bot nicht anspotten oder loben |
| Erinnerung nach der Runde | Ergebnis = Platzliste | Keine "Das war's, was passiert ist"-Zusammenfassung |
| Persönliche Rivalität | Gust-Ziel = Führender, keine Rache, keine Serie | Keine Geschichte zwischen zwei Spielern |

## 2. Viel mehr Spaß: Ideen bewertet
Spaß S und Aufwand A je 1 (niedrig) bis 5 (hoch), Schätzungen, nicht gemessen. Verhältnis V = S/A.

| Nr. | Idee | Wirkung | S | A | V | Wahl |
|---|---|---|---|---|---|---|
| F1 | **Bots stärker** (Abschnitt 4) | Kopf-an-Kopf-Rennen überhaupt erst möglich, Bots erreichen die Linie bei ca. 95-115 s in 30-40 % der Runden | 5 | 1 | 5,0 | **Muss** |
| F2 | **Rematch mit Serien-Zähler** | Knopf "Rematch" im Ergebnis, Mehrheit Ja startet in höchstens 3 s, optional **gleiche Blockfolge** (Seed bleibt), Anzeige "Series: You 2 - Kip 1". Gleicher Seed macht Revanche vergleichbar: "diesmal besser als beim letzten Mal". Gilt auch gegen Bots | 5 | 2 | 2,5 | **Muss** |
| F3 | **Quick Emotes** (6 feste Texte, kein Freitext) | Banner über dem Turm, auch Bots nutzen sie ("Oops!" bei Einsturz). Siehe unten | 4 | 1 | 4,0 | **Muss** |
| F4 | **Round Awards** (Highlight-Auszeichnungen im Ergebnis) | Jede Runde bekommt 3-4 lustige Titel aus Statistik, z. B. "Wind Magnet", "Closest Brace". Sofort teilbar im Screenshot | 4 | 2 | 2,0 | **Muss** |
| F5 | **Mega Gust** (Finale-Ereignis für alle) | Bei 100 s: 3 s Vorwarnung, dann trifft eine Böe (Stärke 0,7 x 145) **alle Türme gleichzeitig**, Brace und Perfect-Brace wirken wie gehabt (Perfect reflektiert auf den Turm links daneben statt auf einen Sender). Gemeinsames Schreien, Schadenfreude, Comeback-Chance. Ersetzt den bisherigen Beginn von Final Rush nicht, sondern markiert ihn | 5 | 2 | 2,5 | **Muss** |
| F6 | **Rival / Revenge** | Wer dich zuletzt mit Gust oder Curveball getroffen hat, wird dein "Rival" (HUD-Chip "Revenge: Name"). Erster Treffer auf das Rival in dieser Runde gibt +15 Leiste (einmal pro Runde). Gibt Geschichte zwischen zwei Spielern, keine Dauerfehde (nur bis Rundenende) | 4 | 2 | 2,0 | **Muss** |
| F7 | **Photo Finish / Overtime** | Aus v1.1 C3: Abstand Platz 1/2 unter 2 Studs: 15 s Overtime nur für beide. Beinahe-Sieg wird zur Szene | 4 | 2 | 2,0 | Kann |
| F8 | **Quake + Calm** (v1.1 C1) | Abwechslung, aber ändert die Geschichte pro Runde nur leicht | 3 | 2 | 1,5 | Kann |
| F9 | **Slow-Mo-Replay** der Gust-Treffer | Echte Zeitlupe nicht belegt, Aufwand hoch | 3 | 4 | 0,75 | später |
| F10 | **Sieger-Pose und Zuschauer-Jubel** | Pose gibt es (Baumeister), Zuschauer-Emotes schon über F3 | 2 | 2 | 1,0 | später |
| F11 | **Team Race 2v2** | Gemeinsame Leiste, Teamziel (Summe beider Türme), Freund und ich gegen zwei andere. Starker Freunde-Grund, aber großes Paket (Turm-Zuordnung, Team-Lobby, Ergebnis) | 5 | 5 | 1,0 | v1.3 |
| F12 | **Wolkenbläser** (K9), **Thunder**, **Sticky/Plank** | Mehr Abwechslung, nichts Neues an den Reaktionen | 3 | 3 | 1,0 | später |

Auswahl v1.2 Muss: F1, F2, F3, F4, F5, F6. Kann: F7, F8.

### Details zu den gewählten Ideen
**F3 Quick Emotes.** Sechs vordefinierte Texte, Taste 1 bis 6 oder Knopf "Emote" (Rad mit 6 Feldern, groß genug für Touch): "GG!", "Wow!", "Oops!", "Nice one!", "Catch me!", "Whoosh!" (Fiep-Anspielung, Wind). Kein Freitext, damit **kein TextService-Filter und keine Moderationslast** nötig sind (Roblox-Regel: Spielertext muss serverseitig gefiltert werden, höchstens 1 Eingabe pro Minute; vordefinierte Texte umgehen das). Anzeige: Banner über dem eigenen Turm 2 s in Spielerfarbe, höchstens alle 3 s je Spieler, serverseitig begrenzt. Taunts sind freundlich gehalten ("Catch me!" statt Beleidigung). Bots nutzen sie ereignisgesteuert: Kip "Oops!" nach Einsturz, Rakel "Nice one!" bei Perfect-Brace gegen sie, Nubo "Whoosh!" beim Gust-Empfang. Jede Bot-Anzeige behält "(bot)".

**F4 Round Awards.** Nach dem Rennen im Ergebnis 4 Auszeichnungen, deterministisch aus Statistik, nie Zufall, jeweils mit Spielername (bei Gleichstand der erste im Slot):
- "Wind Magnet": meiste empfangene Gusts
- "Closest Brace": kleinster Abstand der Brace-Eingabe zum Perfect-Fenster-Zentrum (nur wenn mindestens 1 Brace)
- "Perfect King": meiste Perfects
- "Comeback": größter Platzgewinn seit Sekunde 60 (Platz bei 60 s minus Endplatz), nur wenn mindestens 2 Plätze
- Fehlt für einen Titel die Voraussetzung, wird er ausgelassen. Mindestens 1, höchstens 4 Titel. Ergebnis-Zeit 8 s wird auf 10 s verlängert.
Dazu eine **Live-Ticker-Zeile** (1 Zeile über dem Rennbalken, 2 s) für Highlights: "Rakel reflected Kip's gust!", "Max is first at checkpoint 2!", "Kip's tower is falling!".

**F5 Mega Gust.** Zeit und Warnung wie Gust (3 s Ring, Brace-Fenster wie gehabt). Stärke 0,7 x 145 (Startwert, im Test eher stark als schwach wählen, da es der Höhepunkt ist), trifft das obere Band, Fundament bleibt sicher. Wer perfekt bracet, wird nicht getroffen und bekommt Ticker "Perfect brace!". Reflektion entfällt (kein Sender); stattdessen +15 Leiste. Bots brauchen ihre bestehende Brace-Quote. Zeitpunkt 100 s (Config.Meter.MegaGustZeit). Wer vorher fertig ist, bekommt nichts (Rennen vorbei).

**F6 Rival / Revenge.** Speicherung nur im Rundenzustand (kein Datenspeicher). HUD: kleiner Chip unter der Leiste "Revenge: Kip (bot)" in dessen Farbe. Gust/Curveball-Zielchips bleiben wie gehabt (Standardziel Führender), das Rival-Chip ist nur eine weitere Wahl und gibt beim ersten Treffer +15 Leiste. Gegen Spam: höchstens 1 Rache-Bonus je Runde und Turm, nie auf Menschen, die in den letzten 6 s Immunität haben. Wirkt nicht auf Personen: nur Türme (Wind), nie Text.

**F2 Rematch/Serie im Detail.** Ergebnisfenster: Knöpfe "Rematch (same blocks)" und "New blocks". Abstimmung 8 s, Mehrheit der Menschen entscheidet, bei Gleichstand "New blocks". Serien-Zähler pro Server-Sitzung: Siege je Spieler seit Spielbeginn im Server, Anzeige im Ergebnis und in der Lobby ("Series: Max 2 - You 1 - Kip (bot) 1"), beim Verlassen entfällt der Eintrag. Krone über dem Namen des Spielers mit den meisten Siegen (mindestens 2).

## 3. Immer wieder mit Freunden: Gründe zum Zurückkommen
Prinzip: Jede Funktion soll **zusammen** mehr Spaß machen als allein, ohne Zwang. Reihenfolge nach Aufwand.

| Nr. | Idee | Freunde-Grund | A | Stand | Roblox-Bestandteil |
|---|---|---|---|---|---|
| FR1 | **Rematch + Serie + gleicher Seed** (F2) | "Noch eine, ich schlag dich" | 2 | **Muss** | keiner nötig |
| FR2 | **Freund-Tag im Rennen** | Beim Beitritt eines Freundes (`Player:IsFriendsWith`) steht über dessen Turm ein kleines "Friend"-Herz-Symbol; Ticker "Your friend Max joined!". Löst "ich will gegen den gewinnen" aus | 1 | **Muss** (klein) | Bordmittel |
| FR3 | **Gemeinsame Bots-Rache** | Zwei Freunde im Server können als "Co-Rival" dasselbe Ziel markieren: Wenn beide denselben Gegner in 10 s treffen, Ticker "Double gust!" und beide +10 Leiste | 2 | später | Bordmittel |
| FR4 | **Einladen** | Knopf "Invite friends" (SocialService:PromptGameInvite) in Lobby und Ergebnis. **Keine Belohnung, kein Zähler** (Verdacht auf Spam-Anreize, siehe Frage 6) | 1 | Kann | SocialService |
| FR5 | **Party-Lobby** | Gruppen werden über `Player.PartyId` erkannt, bleiben im selben Server und werden bei privatem Spiel gemeinsam per `TeleportAsync` mit `ReservedServerId` auf einen reservierten Server teleportiert (Best-Practice-Dienst Stand 2026-12; `GetPlayersByPartyId`, `GetPartyAsync`). Nicht alte `TeleportPartyAsync` und keine Gruppierung über Freundeslisten | 4 | Kann, nur vorbereitet (`Config.Party.Aktiv = false`), erst testen im veröffentlichten Spiel | Party API, TeleportService |
| FR6 | **Private Runden mit Freunden** | Roblox-eigene private Server (Preis/Gratis legt Harun fest) ODER eigene reservierte Server per Party-Knopf. Beide ohne Wartezeit, mit Freunden unter sich | 4 | Frage an Harun | Creator Hub / TeleportService |
| FR7 | **Freundes-Rekorde und Rivalen** | Persönliche Bestwerte (Höhe, schnellste Linie, Perfect-Serie) im OrderedDataStore (Schlüssel UserId). Anzeige "Your friends' best": über `GetFriendsWhoPlayedAsync` plus `BatchGetAsync` eigene Freundes-Bestenliste. **Satz im Ergebnis:** "You beat Max's record (27 studs)!" bzw. "Max beat you: 31 vs 27". Nur Namen von Roblox, gefilterter Text nicht nötig. Globales Board: ebenfalls OrderedDataStore, im Creator Hub zu registrieren, **braucht veröffentlichtes Spiel** (nicht in Studio testbar) | 4 | Kann, hinter `Config.Boards.Aktiv = false`, mit pcall, Fehler nie spielstörend | OrderedDataStore, DataStoreService |
| FR8 | **Wochenziel gemeinsam** | Beispiel "Crew goal: land 200 perfects together this week", Fortschritt der Freunde im selben Server zählt. Kein Verlust, keine Streak-Strafe, kein Ablaufdruck (ohne Anzeige "verpasst") | 4 | v1.3 | DataStore |
| FR9 | **Team 2v2** (F11) | Freund und ich zusammen gegen zwei andere | 5 | v1.3 | Bordmittel |
| FR10 | **Turm- und Teamnamen** | Frei wählbarer Text wäre neue Moderationslast. **Stattdessen vorgegebene Namen** aus einer Liste ("Sky Squad", "Wind Riders" usw.). Falls später freie Namen: serverseitig mit TextService filtern, höchstens 1 Eingabe pro Minute | 2 | Liste in v1.3, kein Freitext | TextService (nur wenn Freitext) |

Wichtig für die Freunde-Wirkung (aus Roblox-Sicht): Bei Roblox kommen Freunde meist über "Join" in den **gleichen öffentlichen Server**. Deshalb sind Rematch, Serie und Freund-Tag wirksamer als eine eigene Lobby. Party/Privat ist die zweite Stufe.

## 4. Bots stärker (aus dem Prüfbericht)
**Lage (gemessen):** Bots erreichen in 10 Runden nie die Linie 30, Spitze im Mittel Nubo 17,6, Kip 16,9, Rakel 21,1; der Skript-Mensch schafft sie in ca. 72 s. Prüfer-Vorschlag wird **übernommen**, mit einer Anpassung:

| Wert | v1.1 | v1.2 Start | Begründung |
|---|---|---|---|
| Rakel fenster/pause | 1,2 / 1,8 | **0,8 / 1,5** | Prüfer-Vorschlag. Rakel ist die beste Kranführerin (Bibel), soll die Linie am ehesten erreichen |
| Nubo fenster/pause | 0,9 / 2,4 | **0,7 / 2,0** | Prüfer-Vorschlag. Sauber, langsam, bleibt Dritter |
| Kip fenster/pause | 2,4 / 1,5 | **1,7 / 1,4** | Prüfer-Vorschlag. Bleibt "sloppy", weniger Fehlwürfe |
| `BotSkala` Min/Max | 0,7 / 1,4 | **0,6 / 1,4** | Prüfer: mit Min 0,6 holen Bots gute Spieler stärker ein. Wer viele Perfects hat, bekommt einen besseren Gegner (Aufholhilfe der Bots) |
| `Ziel` | 30 | **30 (nicht ändern)** | Prüfer: Ziel 34 würde Checkpoints (10/20) ungleichmäßig machen. Erst Bots anfassen |

Hinweis des Prüfers übernommen: der Test-Mensch ist ein Skript (Toleranz 0,3, Wurf alle 1,3 s), ein echter Mensch trifft schlechter. Ziel ist daher **nicht** "Bot schlägt Skript", sondern: bester Bot erreicht die Linie in 30-40 % der Runden bei 95-115 s (Prüfer-Ziel), und ein normaler Mensch (ca. 90-110 s) hat ein echtes Rennen. Harun entscheidet nach eigenem Spiel: wenn er die Bots in den ersten 3 Runden immer deutlich schlägt, `BotSkala.Min` weiter auf 0,5 senken. Mit F5 (Mega Gust) und F6 (Rival) greifen Bots zusätzlich häufiger ein, das macht sie gefühlt stärker, ohne mehr Tempo.

## 5. HUD-Mängel beheben (4 Punkte aus dem Prüfbericht)
| Nr. | Mangel | Lösung |
|---|---|---|
| H1 | Ziel-Chip "Leader" unleserlich (weißer Fleck) | Chip mit festem, undurchsichtigem dunklen Hintergrund (BackgroundTransparency 0.1), TextColor weiß, UIStroke 1,5 px schwarz; gleiche Schrift und Höhe wie die anderen Chips |
| H2 | Warnring "2 GUST" überdeckt Banner-Text | Banner-Text 70 px tiefer (unter Ring) oder Ring nach rechts neben das Banner; Text und Ring dürfen sich nicht überlappen (Prüfung per Screenshot) |
| H3 | "WIND vvv" unter dem Brace-Knopf von der DROP-Reihe verdeckt | Hinweis nur anzeigen, wenn Brace-Knopf **nicht** sichtbar ist, und mindestens 12 px Abstand zur DROP-Reihe; sonst entfällt er |
| H4 | Rennbalken-Labels "Kip" und "Rakel" überlappen auf gleicher Höhe | Wenn zwei Labels näher als 18 px liegen, das zweite versetzt über den Balken anzeigen (abwechselnd oben/unten), nur Lesbarkeit, keine Spiellogik |

Zusätzlich aus dem Prüfbericht (nicht neu entscheiden): Brace/Wurf-Kontaktzeit nur am Server messen (verhindert Skript-Brace mit Perfect-Zeit), Test-Haken `Rennen.test` vor Veröffentlichung entfernen und STARTEN.md/AENDERUNGEN auf "Haken nur über im Play erzeugtes Script nutzen" korrigieren. Beides **Kann**.

## 6. Was man verkaufen kann (ENTWURF, nichts davon wird ohne Haruns Freigabe gebaut oder verkauft)

### 6.1 Rahmen (nicht verhandelbar)
- **Nur Festpreis-Käufe.** Kein Zufall: keine Eggs, Crates, Spins, Lootboxen, kein Glücksrad, kein "Mystery"-Gegenstand, auch nicht mit "Chancen angezeigt". Direkter Kauf des gezeigten Gegenstands.
- **Kein Pay-to-Win:** Käufe ändern nie Windleiste, Block-Reihenfolge, Kran-Tempo, Hitbox, Physik, Aufholhilfe, Gust/Brace-Stärke, XP-Gewinn oder Freischaltungs-Tempo. Skins sind rein optisch; Blöcke behalten Form, Größe und Dichte.
- **Kein künstlicher Zeitdruck:** keine zeitlich begrenzten Angebote, keine "Nur noch X Stunden", keine Countdown-Rabatte, kein "Limited Edition"-Druck. Jeder Gegenstand bleibt dauerhaft erhältlich.
- **Zielgruppe auch Jugendliche, daher** keine Käufe-Popups mitten im Rennen, kein Kauf-Hinweis im Ergebnisfenster (dort nur Shop-Knopf in der Lobby), keine "Freunde haben es schon"-Anzeigen.
- **Gratis-Weg bleibt attraktiv:** Level-Freischaltungen aus v1.0 (Blockfarben, Kran-Skins, Landeeffekte) bleiben, der Shop **ergänzt** sie mit anderem Design, nicht stärkeren Effekten.
- **Roblox-Plattformregeln für Zahlungen:** die genauen Pflichten (Altersfreigabe, Fragebogen, Regeln zu bezahlten Items, Anteil von Roblox an Umsätzen und Auszahlungsregeln) sind hier **nicht belegt**. Sie müssen vor jeder Veröffentlichung vom `rechercheur` recherchiert und in `firma/recherche/` abgelegt werden. Alle Preisangaben unten sind **Preis-Ideen**, keine Gebühren-Rechnung.

### 6.2 Verkaufsideen
| Nr. | Was | Preis-Idee (Robux) | Warum Spieler es wollen | Risiko (Halal / Regel) |
|---|---|---|---|---|
| V1 | **Block-Skins** (Materialmuster, Farbverläufe, z. B. "Candy", "Glass", "Neon"), als Set je Thema | 49-99 je Set | Der eigene Turm ist das Wichtigste auf dem Bildschirm, alle sehen ihn; gleicher Reiz wie Level-Skins | Gering. Nicht als Gegenstand mit Zufall; Optik darf Lesbarkeit nicht verschlechtern (Perfect-Erkennung) |
| V2 | **Kran-Skins** (Form/Farbe/Haken-Look) | 99-149 | Der Kran schwingt dauernd im Bild; sichtbar für andere | Gering. Hitbox und Kran-Tempo identisch |
| V3 | **Trails und Landeeffekte** (Funken, Sterne, Wolken) | 79-129 | Sichtbar bei jedem Perfect; "Show-off"-Gefühl | Gering; Effekte aus Bordmitteln, keine Blendung (keine Flackereffekte, Epilepsie-Vorsicht) |
| V4 | **Siegesposen** und **Podest-Themen** | 99-149 | Wird nach jedem Sieg allen gezeigt; Taunts bleiben freundlich | Gering; keine Gesten, die verletzen könnten |
| V5 | **Emote-Sets** (zusätzliche feste Texte, Icons, z. B. Wind-Set: "Hold on!", "Brace!", "Boom!") | 49-99 je Set | Reaktion ist ein Kern-Spaß (F3); mehr Ausdruck | Nur vordefinierte Texte, kein Freitext. Texte vom `pruefer` und Kinderschutz prüfen; keine verletzenden Taunts |
| V6 | **Turm-Themen** (Kulisse, Himmel, Banner-Look für den **eigenen Turm** und Podium) | 149-249 | Größte sichtbare Veränderung; Thema Candy, Night, Neon | Gering; nur Optik, kein Einfluss auf Sicht der anderen Spieler (Lesbarkeit!) |
| V7 | **Game Pass "Collector Set"** (alle aktuellen Kosmetik-Sets dauerhaft, Neuerscheinungen einzeln kaufbar) | 399-499 | Kosten-Nutzen für Sammler, einmaliger Kauf, nicht abonnement-artig | **Ehrlichkeit:** nicht "alle zukünftigen Items" versprechen, wenn nicht gehalten. Eigene Bewertung durch Harun, ob ein Sammel-Pass als zu aggressiv wirkt |
| V8 | **Private Server** (Roblox-Funktion) | Preis von Harun festzulegen oder kostenlos | Freunde-Runden ohne Fremde, Rematch-Serien, Turniere unter Freunden | **Offen:** Monatsabo bei Minderjährigen? Roblox-Regel zu Abos prüfen (rechercheur). Kostenlos lassen ist die sichere Variante |
| V9 | **Premium Payouts** (Roblox zahlt anteilig nach Spielzeit von Premium-Mitgliedern) | kein Preis | Kein Kauf im Spiel, belohnt gutes Spiel; passt zu "keine manipulative Monetarisierung" | **Offen:** Voraussetzungen, Auszahlungsregeln und Steuerfragen sind nicht belegt (rechercheur). Gewerbe-Anmeldung, sobald Geld fließt (Goldene Regel 7), **Rechtsfrage für Harun** |
| V10 | **Namensschild-Rahmen** | 29-49 | Kleinster Einstieg, Sammler-Gefühl | Gering |

### 6.3 Was ausdrücklich NICHT verkauft wird
- Mehr Windleiste, Start-Ladung, Leiste-Beschleuniger, Anchor oder Curveball außerhalb des normalen Systems.
- Doppel-XP, Level-Sprünge, Boosts (Zeitersparnis ist Pay-to-Win-nah und erzeugt Druck bei Jugendlichen).
- Zufällige Freischaltungen jeder Art, Tauschbörsen mit Wert.
- Zeitlich begrenzte Items, Season-Pässe mit Verlustangst, tägliche Login-Belohnungen mit Streak-Strafe.
- Sichtbarkeitsvorteile (z. B. Gegner-Turm ausblenden, eigener Turm größer).

### 6.4 Fragen für Harun (keine davon ist beantwortet, nichts wird ohne Antwort gebaut)
1. Soll v1.2 überhaupt schon etwas verkaufbar machen, oder erst nach 2-3 Wochen Test mit Freunden (Empfehlung: erst später, Spaß zuerst)?
2. **Altersfreigabe/Fragebogen:** Roblox verlangt für jedes Erlebnis einen Fragebogen (Inhalt, soziale Funktionen, Käufe). Welche Alterseinstufung ist beabsichtigt? Die Emotes mit festen Texten und der Einladen-Knopf sind soziale Funktionen, das ist beim Ausfüllen anzugeben. Der `rechercheur` soll den aktuellen Fragebogen belegen (nicht annehmen).
3. **Kosmetik-Kauf durch Minderjährige:** Gilt Roblox-seitige Elternkontrolle automatisch? Sollen Preise bewusst niedrig bleiben (Empfehlung ja, unter 250 R$ je Einzelartikel)?
4. **Game Pass "Collector Set":** erwünscht oder zu sammlerlastig?
5. **Private Server:** gratis lassen (empfohlen) oder Preis? Abo-Charakter prüfen.
6. **Einladen-Belohnung:** Ist eine kosmetische Belohnung beim Einladen erlaubt? Roblox-Regeln gegen Anreize für Einladungen sind nicht belegt. Entwurf ist deshalb **keine Belohnung** in v1.2. Falls gewünscht: nur für **beide** Seiten, nur wenn der Eingeladene wirklich 1 Runde gespielt hat, 1 kosmetischer Rahmen einmalig, keine Zähler, kein Ranking.
7. **Gewerbe/Steuer:** Auszahlung von Roblox-Umsätzen ist Einnahme in Deutschland. Anmeldung vor erster Auszahlung als **Rechtsfrage** klären (Goldene Regel 7).
8. Marken: "Sky Race" prüfen; "Up Together" ist ROT.

## 7. Bau-Plan für EINEN Entwickler-Lauf
Alle Texte im Spiel Englisch. Nur Bordmittel, keine Toolbox-Assets, keine Uploads. Reihenfolge ist Priorität nach Spaß-Wirkung. **Abbruchlinie:** Muss M1-M4 sind Pflicht, M5-M6 nur, wenn Zeit bleibt; Kann nur danach. Ein Punkt gilt erst mit bestandener Prüfung als fertig, halbe Punkte werden nicht ausgeliefert.

### Muss
| Nr. | Inhalt | Aufwand | Akzeptanz (pruefer in Studio, 1 Mensch + 3 Bots, außer wo anders genannt) |
|---|---|---|---|
| M1 | **Bots stärker** (Abschnitt 4 komplett) plus **HUD H1-H4** (Abschnitt 5) | klein | T30: 5 Messrunden mit dem v1.1-Skript-Spieler: mindestens 1 von 5 Runden erreicht ein Bot die Linie (sonst Rakel fenster auf 0,7 senken und nochmals 5 Runden, im Bericht angeben); kein Bot erreicht sie vor 85 s. T31: Spitze des besten Bots im Mittel mindestens 24 Studs (v1.1: 21,1). T32: Screenshot 1758x812 zeigt "Leader"-Chip lesbar, Gust-Warnring überdeckt keinen Banner-Text, "WIND" nicht abgeschnitten, bei zwei Labels auf gleicher Höhe beide lesbar (je mindestens ein sichtbares Beispiel) |
| M2 | **F2 Rematch + Serie + Krone** | mittel | T33: Ergebnis zeigt "Rematch" und "New blocks", 8-s-Abstimmung. T34: Mehrheit Ja startet nach höchstens 3 s die nächste Runde. T35: "Rematch" nutzt denselben Seed: Vorschaufolge der ersten 6 Blöcke ist identisch zur Vorrunde. T36: "New blocks" ändert die Folge in mindestens 4 von 6 Blöcken. T37: Serie nach 3 Runden zeigt Siege je Spieler, Summe = 3 (bei Bots auch gezählt). T38: Krone nur bei mindestens 2 Siegen und nur beim Meister |
| M3 | **F3 Quick Emotes** (6 feste Texte, Rad, Taste 1-6, Bot-Reaktionen) | klein | T39: jede der 6 Eingaben zeigt Banner genau 2 s ±0,3 s. T40: zweites Emote innerhalb 3 s wird serverseitig verworfen, kein Banner (10 Spamversuche in 5 s ergeben höchstens 2 Banner). T41: Eingabe einer Fremd-Zeichenkette (z. B. "evil") über RemoteEvent wird abgelehnt, kein Fehler in der Konsole. T42: mindestens 3 verschiedene Bot-Emotes in 5 Runden sichtbar, jeweils mit "(bot)". T43: Emote-Knopf bei 1758x812 nicht unter Chat/Topbar; Touch-Rad mit mindestens 44 px Felddurchmesser |
| M4 | **F5 Mega Gust** bei 100 s | klein bis mittel | T44: Warnung 3 s ±0,3 s bei Rundenzeit 100 s ±1 s, auf allen Türmen gleichzeitig. T45: Wirkung ohne Brace ca. 0,7 x Gust-Stärke (Log der Auslenkung im oberen Band, ±15 %). T46: Perfect-Brace: Turm nicht bewegt (Auslenkung unter 0,3 Studs), Leiste +15. T47: Fundament bleibt in 5 Runden bei allen Türmen erhalten (kein Total-Einsturz unter 14 Studs Tiefe). T48: in 5 Runden ändert die Mega Gust bei mindestens 1 Runde die Platzreihenfolge der Ränge 1/2 (nicht Pflicht, Kennzahl "Comeback"). |
| M5 | **F4 Round Awards + Live-Ticker** | mittel | T49: Ergebnis zeigt mindestens 1 und höchstens 4 Titel mit Spielername. T50: bei absichtlich nie benutztem Brace erscheint "Closest Brace" nicht. T51: Gleiche Statistik, zweimal berechnet, ergibt dieselben Titel (deterministisch). T52: Ticker zeigt bei Perfect-Brace "<Name> reflected <Name>'s gust!" in 100 % der Fälle, höchstens 1 Ticker je Sekunde |
| M6 | **F6 Rival / Revenge** | mittel | T53: nach einem Gust von Kip auf den Menschen erscheint Chip "Revenge: Kip (bot)" binnen 1 s. T54: erster Gust auf Kip danach gibt +15 Leiste, ein zweiter nicht (Rundenlimit). T55: Rache-Chip verschwindet beim Rundenende. T56: kein Datenspeicher-Zugriff (Konsole: 0 DataStore-Aufrufe aus F6) |

### Kann (nur wenn M1-M6 bestanden)
| Nr. | Inhalt | Akzeptanz |
|---|---|---|
| C1 | **FR2 Freund-Tag + "Invite friends"-Knopf** (SocialService, ohne Belohnung) | T57: Beitritt eines Freundes zeigt Symbol und Ticker (Test mit 2 Studio-Clients nur falls möglich, sonst Code-Prüfung). T58: Invite-Knopf öffnet Aufforderung, bei Fehler keine Konsolenfehler |
| C2 | **F7 Overtime** | T59: Abstand Platz 1/2 unter 2 Studs: 15 s Overtime nur für beide Türme, danach Platz gesetzt |
| C3 | **F8 Quake + Calm** (Überspringen, wenn C2 nicht fertig) | wie T20 aus v1.1 |
| C4 | **FR7 Bestwerte + Freundes-Board** hinter `Config.Boards.Aktiv = false` (Standard aus), alle Datenspeicher-Aufrufe in `pcall`, Schlüssel UserId, OrderedDataStore | T60: bei Aktiv = false 0 DataStore-Aufrufe in der Konsole. T61: bei Aktiv = true in Studio: kein Fehler, Fehler wird mit `warn` ohne Spielstopp behandelt (Studio-API-Zugriff kann eingeschränkt sein: dann nur Code-Prüfung, im Bericht angeben) |
| C5 | **Party-Vorbereitung** `Config.Party.Aktiv = false`: Struktur mit `Player.PartyId`, `SocialService:GetPlayersByPartyId`, Teleport mit `ReservedServerId`, **ohne Aufruf bei Aktiv = false** | T62: bei Aktiv = false 0 Aufrufe von SocialService/TeleportService aus dieser Struktur |
| C6 | **Server-Kontaktzeit Brace/Wurf** (Prüfbericht Punkt 3): Client-Zeit-Rückdatierung auf 0,15 s senken oder nur Serverzeit messen | T63: Skript-Brace mit Client-Zeit "perfekt" bei Serverzeit außerhalb Fenster wirkt nicht perfekt |
| C7 | **Monetarisierungs-Gerüst, AUSGESCHALTET:** `Config.Shop.Aktiv = false`, leere Produktliste, Modul `Kosmetik.lua` (Datenmodell: Id, Kategorie, Name, Quelle "level" oder "shop", ohne Preise), **kein MarketplaceService-Aufruf, keine Gamepass-Ids, keine Preise im Code** | T64: bei Aktiv = false 0 Aufrufe von MarketplaceService, kein Shop-Knopf sichtbar, keine neue Datei mit Preisen. T65: `grep` nach "Robux", "ProductId", "GamePassId" findet nur Kommentare oder die leere Liste |

Nicht in v1.2: eigentliche Käufe, Preise, Shop-Oberfläche, Game Pass, private Server-Einrichtung, Premium Payouts, Wochenziele, Team 2v2, Slow-Mo-Replay, Thunder, Sticky/Plank, Daily Race, neue Karten, Musik, neue Bibel-Figuren.

### Für den game-entwickler
- Bestehende Einträge in `Config.Meter` ergänzen: `MegaGustZeit` 100, `MegaGustFaktor` 0.7, `MegaGustLeiste` 15, `RivalLeiste` 15, `EmoteCooldown` 3, `EmoteDauer` 2, `ErgebnisZeit` 10, `RematchAbstimmung` 8.
- Persistente Daten nur über die vorhandenen `Profil.lua`/`Fortschritt.lua` und hinter Schaltern; Studio-Standardverhalten ohne Datenzugriff muss weiter ohne Fehler laufen.
- Eingabe bleibt UserInputService (Umbau auf Input Action System bleibt eigenes Paket, nicht in v1.2).

## 8. TikTok-Moment
**"Mega Gust + Perfect Brace":** Bei 100 s ertönt die Warnung auf allen Türmen, die Türme der Bots kippen sichtbar nacheinander, nur der eigene Turm steht wegen Perfect-Brace (Ticker: "Perfect brace!"). Danach der Round-Award-Bildschirm mit "Wind Magnet: Kip (bot)". Etwa 10-15 s, sofort lesbar ohne Ton.

## 9. Bezug zum Universum
Kip, Nubo und Rakel als Bots (Orange, Blau, Violett aus der Bibel), Fiep als Wind-Symbol und im Emote "Whoosh!". Keine neuen Figuren. Neue Namen für Kosmetik-Themen (z. B. "Candy", "Night") sind generisch; Figurennamen für Skins nur über youtube-autor bzw. rechte Hand.

## 10. Risiken
- **Bots weiterhin zu stark oder zu schwach:** Werte beruhen auf Skript-Spieler. Nachjustieren per Messreihe, Harun urteilt nach Gefühl.
- **Mega Gust zu stark:** Fundament sicher, Stärke 0,7; bei Frust im Test auf 0,5 senken.
- **Emote-Spam:** serverseitiges Limit (3 s), keine Freitexte. Texte freundlich; Bot-Emotes bleiben "(bot)".
- **Revenge-Spirale:** Limit 1 Bonus je Runde, nur Rundenzustand. Wenn Kinder-Test Frust zeigt, F6 abschwächen.
- **Umfang:** Ein Lauf kann nicht alles tragen; Abbruchlinie M4. M5/M6 und Kann entsprechend später.
- **Persistenz/Boards/Party nur im veröffentlichten Spiel prüfbar:** in v1.2 nur vorbereitet und ausgeschaltet.
- **Monetarisierung nicht belegt:** Gebühren, Auszahlung, Fragebogen, Kinder-Käufe sind nicht recherchiert. Bis dahin kein Preis im Code, keine Erwartung an Einnahmen.
- **S1-Abbruchkriterium:** Spaß blieb bei v1.1 laut Harun "passt", Auftrag lautet mehr. Misst `spieltester` mit der Checkliste: Wiederspiel-Wunsch (Frage "noch eine Runde?"), Anzahl freiwilliger Rematches je Testsession, Lachen/Schreien-Momente pro Runde (Selbstauskunft), Abbruchpunkt.

## 11. Testplan (Kurz)
Wer: Harun und 1-2 Freunde (nach Freigabe), `spieltester` mit Skript für Balance. Gemessen: Rematch-Quote (Anteil Runden mit Rematch), Runden pro Sitzung, Abstand Platz 1/2 (Ziel höchstens 6 Studs in 6 von 10 Runden), Anteil Runden mit Beinahe-Sieg, Emote-Nutzung, Moment "Mega Gust" (Lachen/Schreien-Selbstauskunft). Mehrspieler weiter ungetestet: mindestens eine Sitzung mit 2 Menschen.

## 12. Ideen-Vorrat (fortgeschrieben)
Aus v1.1 bleibt alles bestehen (Wolkenbläser, Daily Race, Thunder, Sticky, Plank, Mini-Boss, Spiegel-Duell, Wolken-Karten, Replay-Clip, Block-Börse, Tutorial 20 s, Zuschauer-Emotes). Neu in v1.2:
- **Team 2v2** (F11) mit gemeinsamer Leiste, Gust nie gegen Teampartner, "Gift meter" (Teampartner schenkt 50 Leiste, 1x pro Runde)
- **Gemeinsame Wochenziele** (FR8) mit Freunden, ohne Streak-Strafe
- **Freundes-Boards mit Rekord-Duell** (FR7), später "Rematch of the day": gleicher Seed wie der Rekord des Freundes
- **Gemeinsame Bots-Rache / Double Gust** (FR3)
- **Turm- und Teamnamen aus fester Liste** (FR10); Freitext nur mit TextService-Filter und 1 Eingabe/Minute
- **Slow-Mo-Replay** als Clip, wenn eine belegbare Methode existiert (F9)
- **Skin-Vorschau im Lobby-Spiegel** (Kosmetik probieren vor Kauf, kein Zwang)
- **Spectator-Wetten** sind ausdrücklich **verworfen** (Glücksspiel-Optik, Halal)
- **Kosmetik-Themen als Bibel-Bezug** (z. B. "Brett"-Rahmen, Fiep-Wolke) über youtube-autor
- **Community-Tag-Leaderboard**, nur wenn Moderationslast geklärt
- **Wolken-Karten** mit eigenem Wind, Mega Gust je Karte anders
- **Tagesrennen mit gleicher Folge** als Rematch-Variante ("Daily Rematch")
