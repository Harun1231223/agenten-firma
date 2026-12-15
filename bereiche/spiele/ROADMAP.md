# Bereich Spiele

**Status:** S0 Plattformwahl und Konzept
**Verantwortlich:** `rechercheur` (Plattformen, Gebühren), `game-designer` (Konzept), `game-entwickler` (Bau), `pruefer` (Test)
**Messgrößen:** `KENNZAHLEN.md`, Werte in `data/kennzahlen.json`

Wichtig aus dem ersten Scouting (2026-12-13): Bei Roblox ist die Auszahlungsschwelle (DevEx) hoch, und die übliche Monetarisierung über Zufalls-Items fällt durch den Halal-Filter. Auf itch.io bekommen Spiele im Median nur wenige Aufrufe. Deshalb hat jede Stufe ein hartes Abbruchkriterium.

## Stufen

| Stufe | Ziel | Kriterien zum Weitergehen | Frist | Abbruchkriterium |
|---|---|---|---|---|
| **S0 Plattform und Konzept** | Begründete Wahl Roblox/Steam/Mobile/Browser, ein Konzept | Recherche mit aktuellen Gebühren und Auszahlungsregeln, `KONZEPT.md` mit Prototyp-Umfang für 1–2 Wochen, Harun hat Plattform und Konzept bestätigt | 2026-12-21 | – |
| **S1 Prototyp** | spielbare Kern-Schleife | Startet nach `STARTEN.md`, Kern-Mechanik spielbar, Prüfer-Urteil „bereit“, Harun hat 10 Minuten gespielt und bewertet (Spaß 1–5) | 2027-01-04 | Harun bewertet den Spaß mit ≤ 2 nach zwei Iterationen: Konzept verwerfen, neues aus S0 |
| **S2 Erste echte Nutzer** | Fremde spielen es | Veröffentlicht nach Freigabe (z. B. Browser/itch.io, Roblox privat → öffentlich, Steam-Seite für Wunschlisten), ≥ 100 Spieler oder ≥ 100 Wunschlisten, Median-Spielzeit gemessen | 2027-02-28 | < 30 Spieler bzw. Wunschlisten trotz TikTok-Begleitung bis Frist |
| **S3 Erste Einnahmen** | erster Euro | Halal-konforme Monetarisierung (Kaufpreis, kosmetische Käufe ohne Zufall, Werbung mit Einwilligung) aktiv, erste Einnahme belegt | 2027-05-31 | 0 € bis Frist bei ≥ 500 Spielern: Monetarisierung oder Spiel überdenken |
| **S4 Ausbau** | wiederholbar | Einnahmen pro Monat steigen 2 Monate in Folge, Ausbau nur mit Zahlen begründet | laufend | 3 Monate ohne Wachstum |

## Plattform-Prinzipien
- Roblox: kindgerecht, keine Lootboxen, keine manipulative Monetarisierung, Rojo für Code als Dateien prüfen.
- Steam/PC: kostenlose Engine (Godot), Steam-Seite früh für Wunschlisten (Gebühr nur nach Freigabe).
- Browser/Mobile: geringste Hürde für einen ersten Test.

## Log
- 2026-12-14: Bereich angelegt
- 2026-12-14: Plattform-Recherche fertig (`firma/recherche/2026-12-14-spiele-plattformen.md`): Vorschlag 2D-Browser-Spiel, erste Nutzer über itch.io, dann CrazyGames Basic Launch; Steam (100 $) und Roblox zurückgestellt. 3 Ideen in `IDEEN-S0.md`, Empfehlung A Stapelturm. Wartet auf Haruns Wahl (Freigabe Nr. 10), dann `KONZEPT.md`.
- 2026-12-14: Harun: Maßstab ist der beste Weg zu Gewinn, nicht der billigste. Nachrecherche (`firma/recherche/2026-12-14-spiele-gewinn-vergleich.md`): Rangfolge Roblox, Steam, Mobile, Browser. Vorschlag Roblox-Test für 0 € mit TikTok, Freigabe Nr. 10 neu gestellt.
- 2026-12-14: Harun wählt Roblox-Test (Freigabe Nr. 10). Desktop-PC (Ryzen 3 1300X, GTX 1060, 8 GB) reicht für Studio. Nächster Schritt: Roblox-Konzept.
- 2026-12-14: Konzept „Gemeinsam hoch“ in `roblox-test/KONZEPT.md` (Turm gemeinsam stapeln, Wind, Tagesturm). Wartet auf Haruns Bestätigung (Freigabe Nr. 13), dann Prototyp. S0 damit fast erfüllt.
- 2026-12-14: S0 erfüllt (Plattform Roblox, Konzept bestätigt, Nr. 13). S1 aktiv: Prototyp auf dem Desktop-PC. Harun fragt nach Kaufoptionen: Abschnitt im Konzept folgt.
- 2026-12-14: Kaufoptionen im Konzept beantwortet (gut und spät einbaubar, nur Festpreis-Kosmetik, Katalog im Code vorbereitet). Prototyp v0.1 gebaut (`roblox-test/spiel/`, `STARTEN.md`), `rojo build` läuft, noch nie in Studio gelaufen. Neu: Der pruefer testet jede Version über den Roblox-Studio-MCP-Server, bevor Harun sie bekommt (Freigabe 14: Studio vorbereiten).
- 2026-12-14: Harun: Studio-MCP aktiviert (Nr. 14), Roblox-Einnahmen Premium Payouts und Festpreis-Kosmetik okay (Nr. 12), Portal-Werbung okay (Nr. 11). Nächster Schritt: Claude Code aus D: neu starten, dann Test durch den pruefer.
- 2026-12-14: Rojo-Plugin nachinstalliert, Studio-MCP verbunden. Fünf Prüfrunden durch den pruefer (v0.1–v0.5, `roblox-test/PRUEFBERICHT-v0.*.md`): Einsturzregel, Bots, Pause behoben; Wind-Modell neu (Kraft nach Abstand zur Spitze, Böen). Harun: alles auf Englisch, Spiel heißt jetzt „Up Together“. v0.5: „bereit mit Hinweisen“ (Sturm 3 von 5 überstanden, kein Einsturz durch Stoß 1, aber Stoß 1 kostet bei hohen Türmen bis 4 Blöcke, bei Höhe 10 wirkungslos). Nächster Schritt: Harun spielt 10 Minuten und bewertet den Spaß (Freigabe 18).
- 2026-12-15: Harun hat v0.5 gespielt: Spaß 2 („Potenzial, aber viel zu langsam“). Konzept-Update v0.6 „Tempo“ (`roblox-test/KONZEPT-v0.6.md`): Wurfpause 1,2 s, 70 Blöcke, Ziel 26, 11 selbst erzeugte Soundeffekte (Upload durch Harun nötig), HUD gegen Chat-Überlappung. Zählung S1-Abbruch (Harun): v0.6 = Iteration 1, **v0.7 letzter Versuch**; Spaß ≤ 2 nach v0.7 → Konzept verwerfen.
- 2026-12-15: Harun hat v0.6 gespielt (ungeprüft, ohne Ton): **Spaß 3** (Schwelle erreicht, Abbruchzone verlassen). „Tempo passt viel besser, aber noch nicht wirklich Spiel dran.“ Auftrag Harun: große Vision-Version, so weit wie das Spiel am Ende aussehen könnte: schnell, Wiederspiel-Reiz, Wettkampf mit Freunden. Kette: game-designer (Vision-Konzept) → game-entwickler → spieltester → pruefer.
- 2026-12-15: Sky Race v1.0-a (Paket A, Cloud Line vorläufig 22) gespielt: **Spaß 3** („macht schon mehr Bock, Böe ist cool, da kann man noch viel mehr rausholen“). Harun: game-designer soll laufend neue Konzepte einbringen, pruefer testet die nächsten Versionen vor Harun.
- 2026-12-15: v1.1 (pruefer: bereit mit Hinweisen) von Harun gespielt: „Konzept und alles passt“. Auftrag v1.2: sehr viel mehr Spaßfaktor, Wiederspiel-Reiz mit Freunden, erster Monetarisierungs-Entwurf (nur Entwurf, nichts verkaufen ohne Freigabe).
- 2026-12-15: Spielname **Crane Clash** festgelegt (Sky Race ROT, Crane Clash laut rechercheur grün mit Vorbehalt, Harun hat Roblox-Suche und TMview selbst geprüft). Umbenennung im Spiel ab v1.3. Verkaufen erst nach Test mit Freunden, private Server gratis.
- 2026-12-15: pruefer v1.2: technisch sauber (8 Runden, 0 Fehler; Rematch, Emotes, Awards, Rival, Mega Gust funktionieren), **Balance nicht bestanden**: Bots erreichen die Linie nach 34–70 s und gewinnen 5 von 7 Runden, Rennen dauern 35–50 s, deshalb löst die Mega Gust (100 s) nie aus. Spaß-Gutachten 3/5 (Skript-Spieler), 5 Vorschläge für v1.3 im Bericht. **Pause auf Haruns Wunsch.** Nächster Schritt bei Neustart: v1.3 = Balance (Linie/Bots, Mega Gust relativ zum Führenden), Umbenennung Crane Clash, Vorschläge des pruefer.
