# Freigaben: Was Harun tun muss

Hier landet alles, was nach außen geht, Geld kostet oder eine Entscheidung von Harun braucht. Anzeigen und abarbeiten mit `/freigaben` oder im Dashboard. **Status-Quelle ist `data/freigaben.json`**, diese Tabelle wird daraus abgeglichen. Fertige Texte zum Kopieren stehen dort im Feld `text` und im Dashboard.

**Typen:** Senden · Veröffentlichen · Geld · Konto anlegen · Entscheidung · Rechtsfrage

## Offen

| Nr. | Datum | Typ | Bereich | Was zu tun ist | Datei | Dringend bis |
|---|---|---|---|---|---|---|
| 26 | 2026-12-16 | Entscheidung | trading | Halal H1 (Abschnitt 4): Darf ein fehlender Zinsertrag aus dem letzten Quartalsbericht weiterverwendet werden? Streng bleiben oder Weiterverwenden (Rückprüfung: 2× zu locker) | `bereiche/trading/risiko/PRUEFUNG-ZEITMASCHINE-2026-12-16.md` | 2026-12-22 |
| 25 | 2026-12-15 | Entscheidung | spiele | Crane Clash: offene Fragen aus Konzept v1.2, Abschnitt 6.4 (Altersfreigabe, Preisniveau, Collector-Game-Pass, Einladen-Belohnung) | `bereiche/spiele/roblox-test/KONZEPT-v1.2.md` | 2027-01-31 |
| 23 | 2026-12-15 | Rechtsfrage | spiele | Markenanmeldung „Crane Clash“ (DPMA/EUIPO, kostet Geld): ja/nein und wann | `firma/recherche/2026-12-15-namenspruefung-2.md` | 2027-03-31 |
| 22 | 2026-12-15 | Veröffentlichen | spiele | Sound-Upload der selbst erzeugten WAV-Dateien bei Roblox durch Harun, danach IDs in Config.Sounds | `bereiche/spiele/roblox-test/sounds/LIZENZ.md` | 2027-01-31 |
| 14 | 2026-12-14 | Entscheidung | spiele | Roblox Studio für automatische Spieltests vorbereiten: Studio aktualisieren, im Assistant „… > Manage MCP Servers > Enable Studio as MCP server“ einschalten, Claude Code neu starten und „Roblox_Studio“ bestätigen | `.mcp.json` | 2026-12-18 |
| 16 | 2026-12-14 | Entscheidung | youtube | Serienbibel: Text im Bild? Signaturtöne? Kip ins Roblox-Spiel? (Sprache: Englisch, entschieden) | `universum/GUTACHTEN-BIBEL-v1.md` | 2026-12-18 |
| 15 | 2026-12-14 | Entscheidung | youtube | Zielgruppe YouTube: Kinder oder Jugendliche/Allgemein? (Empfehlung: ab ca. 13, kindgerechter Ton) | `firma/recherche/2026-12-14-youtube-humor-formate.md` | 2026-12-23 |
| 2 | 2026-12-14 | Entscheidung | trading | Halal-Grundsatzfrage: Ist Daytrading für dich erlaubt? (erst vor Echtgeld nötig, Zeitmaschine testet beides) | `bereiche/trading/ROADMAP.md` | 2027-06-30 |
| 6 | 2026-12-14 | Rechtsfrage | firma | Gewerbe, Nebentätigkeit und Steuern, sobald Geld fließt | – | 2027-02-28 |
| 4 | 2026-12-14 | Rechtsfrage | trading | Besteuerung von Trading-Gewinnen in Deutschland | – | 2027-03-14 |
| 12 | 2026-12-14 | Entscheidung | spiele | Halal-Fragen zu Roblox-Einnahmen (Premium Payouts, Festpreis-Items an Kinder), nur falls Roblox | `firma/recherche/2026-12-14-spiele-gewinn-vergleich.md` | 2027-03-31 |
| 11 | 2026-12-14 | Entscheidung | spiele | Halal-Frage: Portal-Werbung ohne Kategorie-Steuerung? (erst vor S3) | `firma/recherche/2026-12-14-spiele-plattformen.md` | 2027-04-30 |

## Erledigt

| Nr. | Datum | Ergebnis |
|---|---|---|
| 24 | 2026-12-15 | SEC-Kontakt in `bot/.env` eingetragen (geprüft, gültig) |
| 21 | 2026-12-15 | Alpaca-Paper-Konto angelegt, Schlüssel und ntfy-Topic in `.env` (SEC-Kontakt offen, siehe Nr. 24) |
| 20 | 2026-12-15 | Trading-Kriterien T0–T4 und Verlustgrenzen bestätigt |
| 18 | 2026-12-15 | „Up Together“ v0.5: Spaß 2. Danach v0.6 Spaß 3, v1.0-a Spaß 3. Künftig nur große Versionssprünge |
| 17 | 2026-12-14 | Benchmark: SPUS als Messlatte, rein rechnerisch |
| 19 | 2026-12-14 | Bestätigen: 4 neue Agenten angelegt |
| 13 | 2026-12-14 | Konzept bestätigt, Kaufoptionen sollen später einbaubar sein |
| 10 | 2026-12-14 | Roblox-Test, Idee wählt der game-designer neu |
| 3 | 2026-12-14 | Waffen und Rüstung ausschließen |
| 5 | 2026-12-14 | Keine Wohnadresse öffentlich, Geschäftsadresse vor erster Veröffentlichung |
| 7 | 2026-12-14 | Ohne Musik |
| 8 | 2026-12-14 | Icon für Desktop-Verknüpfung erstellt |
| 9 | 2026-12-14 | US-Börse |
| 1 | 2026-12-14 | Beantwortet: Kapital erst vor T3 nach Ergebnissen · Markt nach Erklärung (neu: Nr. 9) · AAOIFI vorläufig · Budget bleibt, mehr nur mit Zahlen · Windows-Laptop (i5, 6 GB RAM) · Konten meist da · Humor per Recherche und Test · erstmal ohne Stimme |

## Die 8 Startfragen (Freigabe Nr. 1)

1. **Startkapital Trading:** Wie viel Geld wärst du bereit, ab T3 (frühestens in ca. 6 Monaten) live einzusetzen, ohne dass es weh tut?
2. **Markt und Handelszeiten:** US-Markt (15:30–22:00 MEZ) oder Xetra (9:00–17:30)? Wann könnte der Bot auf deinem PC laufen, oder lieber später ein Server?
3. **Halal-Standard:** Bist du einverstanden, dass wir AAOIFI als Ausgangspunkt nehmen und nach der Recherche bestätigen? Und siehe Freigabe Nr. 2 (Daytrading-Grundsatzfrage).
4. **Budget:** Wie viel einmalig und monatlich darf die Firma ausgeben (z. B. Steam-Gebühr ca. 100 $, Google Play einmalig, Apple jährlich, Datenanbieter, Server)? Bis dahin gilt 0 € laufend, max. 20 € einmalig.
5. **PC:** Betriebssystem, Prozessor, Arbeitsspeicher, Grafikkarte (für Godot, Rendern von Videos)?
6. **Vorhandene Konten:** Hast du schon YouTube, TikTok, Roblox, Steam (Partner), itch.io, Google Play Console, Apple Developer, Broker?
7. **Genres und Humor:** Welche Spiele spielst du gern? Welcher Humor gefällt dir (z. B. trocken, absurd, Slapstick), welche Serien oder Cartoons findest du gut gemacht?
8. **Stimme:** Du hast „Stimme ja“ gesagt. Willst du Figuren selbst sprechen, nur erzählen, oder lieber Text und Geräusche ohne Stimme?
