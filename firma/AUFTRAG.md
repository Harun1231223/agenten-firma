# Gesamtauftrag von Harun (Stand 14.12.2026)

Die Ideen aus dem ersten Scouting (Etsy, digitale Vorlagen usw.) verfolgen wir nicht weiter, sie stehen in firma/IDEEN.md unter „Verworfen – Entscheidung von Harun“. Die Firma ist um vier Geschäftsbereiche aufgebaut. Die rechte Hand (Hauptsitzung) entwirft und führt das Team aus Subagenten. Alle Regeln aus CLAUDE.md gelten: Nichts geht ohne Harun nach außen, kein Geld ohne seine Freigabe, ehrlich bleiben, Erfolg nur mit echten Zahlen.

## 1. Trading: Daytrading-Bot mit Halal-Filter
- **Erweiterter Bot-Auftrag (Harun 2026-12-14):** wörtlich in `bereiche/trading/AUFTRAG-BOT.md` (Bot-Module, Zeitmaschine mit 10.000 Läufen, Paper zuerst, Melder per ntfy, Dashboard). Nur halal-konforme Anlagen. Daytrading und Swing werden verglichen, die Grundsatzfrage gilt vor Echtgeld.
- Der Bot geht erst live, wenn die rechte Hand nach vorher festgelegten Kriterien sagt, dass er gut genug ist. Auch dann schaltet Harun ihn live, niemals ein Agent.
- Der Halal-Filter ist Pflicht und nicht verhandelbar:
  - Branchenfilter: keine Firmen, deren Geschäft auf Zinsen beruht (konventionelle Banken, Versicherungen, Kreditgeber), Alkohol, Schweinefleisch, Glücksspiel, Erwachsenenunterhaltung, Tabak. Weitere Branchen (z. B. Waffen) werden Harun als Frage vorgelegt.
  - Finanzkennzahlen nach einem anerkannten Screening-Standard (z. B. AAOIFI): Verschuldung, zinstragende Anlagen und Einnahmen aus nicht erlaubten Quellen unter den Schwellen des Standards. Der Standard wird recherchiert und vorgeschlagen, Harun bestätigt ihn, bevor er gilt.
  - Keine Leerverkäufe, kein Margin oder Hebel, keine Optionen, CFDs, Futures oder anderen Derivate, keine Zinserträge.
  - Die Liste erlaubter Aktien wird automatisch aktualisiert, mindestens nach jeder Quartalszahlen-Saison. Fällt eine Aktie raus, wird sie nicht mehr gekauft. Bestehende Positionen werden nach einer Regel abgebaut, die Harun bestätigt.
  - Datenquelle: Screening-Anbieter mit API (z. B. Zoya, Musaffa) gegen eigene Berechnung aus Fundamentaldaten vergleichen. Kosten nur nach Freigabe.
  - Ob etwas erlaubt ist, entscheiden die Agenten nicht. Im Zweifel ist es eine Frage für Harun.
- Stufen, jede mit vorher schriftlich festgelegten Kriterien:
  - T0 Recherche: Markt und Handelszeiten, Broker mit API für Wohnsitz in Deutschland, Datenquellen, Gebühren, Regeln wie die US-Pattern-Day-Trader-Regel, Besteuerung in Deutschland (als Rechtsfrage für Harun, nicht raten).
  - T1 Backtest: realistische Gebühren und Slippage, Out-of-Sample- und Walk-Forward-Tests, keine Look-Ahead- oder Survivorship-Fehler, Halal-Filter schon im Backtest aktiv.
  - T2 Paper-Trading: mindestens 3 Monate und genug Trades für eine belastbare Aussage.
  - T3 Live mit einem kleinen Betrag, den Harun festlegt.
  - T4 Erhöhung erst nach mehreren Monaten stabiler Live-Ergebnisse und nur mit Haruns Zustimmung.
- Ein unabhängiger Risiko-Agent legt die Kriterien jeder Stufe fest (z. B. Mindestzahl an Trades, maximaler Drawdown, Rendite nach Kosten). Pflichtkriterium: Der Bot muss nach allen Kosten besser abschneiden, als einen Halal-ETF zu halten. Sonst wird ehrlich das Beenden empfohlen. Der Agent, der die Strategie entwickelt, darf sie nicht selbst freigeben.
- Sicherheit: harte Limits im Code (maximaler Einsatz pro Trade, Tagesverlust-Limit, Not-Aus), API-Schlüssel nur in .env (in .gitignore), Schlüssel ohne Auszahlungsrecht, jeder Trade wird mit Begründung geloggt.
- Der Bot ist normaler Code (z. B. Python), der eigenständig läuft. Claude entscheidet nicht über einzelne Trades. Wo er läuft (Haruns PC zu den Handelszeiten oder ein Server), klärt die rechte Hand mit Harun. Serverkosten nur nach Freigabe.

## 2. Spiele
- Plattform je nach Situation: Roblox, Steam, Mobile oder Browser, entschieden nach Zielgruppe, Aufwand, Kosten, Monetarisierung, Auffindbarkeit und Haruns Zeitbudget, mit Recherche begründet. Aktuelle Gebühren und Auszahlungsregeln (z. B. Roblox DevEx) werden recherchiert, nicht angenommen.
- Immer klein anfangen: spielbarer Prototyp in 1–2 Wochen, testen, ausbauen. Ein fertiges kleines Spiel ist besser als ein halbes großes.
- Roblox: viele Spieler sind Kinder, also kindgerechte Inhalte, keine manipulative Monetarisierung, Roblox-Regeln einhalten. Werkzeuge wie Rojo prüfen.
- Steam/PC: kostenlose Engine (z. B. Godot) prüfen, Steam-Seite früh anlegen für Wunschlisten.

## 3. Content
- TikTok-Team: Werbung für die eigenen Spiele und Apps. Devlogs („Ich baue ein Spiel mit KI-Agenten“), Gameplay-Clips, Sketche mit den Spielfiguren, starke Hooks in den ersten 2 Sekunden. Beiträge werden im Paket vorproduziert, Harun plant oder lädt nur hoch. Gemessen werden Klicks, Wunschlisten, Spielerzahlen, Downloads.
- YouTube-Team: ein Kanal mit Animations-Stories, so gut wie möglich, witzig oder spannend, mit eigenen, wiedererkennbaren Figuren.
  - Writers' Room (Autor plus kritischer Skript-Doktor) und Animationsstudio (Umsetzung per Code, z. B. Remotion, Manim, Python, ffmpeg).
  - Zuerst eine Serienbibel: Welt, Figuren, Ton, Format, was jede Folge besonders macht.
  - 2–3 Pilotformate testen, das beste nach Zahlen behalten (Klickrate, Wiedergabedauer, Zuschauerbindung). Die Zahlen aus YouTube Studio liefert Harun.
  - Qualität vor Menge, jede Folge mit eigenem Beitrag (keine schablonenhaften Massenvideos). KI-Inhalte nach Plattformregeln kennzeichnen, nur lizenzierte oder eigene Musik und Assets.
  - Shorts als Trailer für die langen Videos.
- Alles in Absprache mit der rechten Hand.

## 4. Apps
- Apps für Play Store und App Store, gern werbefinanziert: nützliche kleine Apps oder Casual-Games mit echtem Mehrwert, keine Kopien oder Vorlagen-Apps.
- Werbung z. B. über AdMob mit DSGVO-konformer Einwilligung, Datenschutzerklärung, passende Altersfreigabe.
- Ansatz für iOS-Builds ohne Mac prüfen (z. B. Expo/React Native mit Cloud-Builds). Aktuelle Gebühren der Entwicklerkonten recherchieren, Konten nur nach Freigabe.

## Zusätzlich
- Eigenes Universum: Figuren und Welt der YouTube-Serie tauchen auch in Spielen, Apps und TikTok auf. Jedes Projekt macht Werbung für die anderen. Zentrale Datei: universum/BIBEL.md.
- Devlog als eigener Content: Der Aufbau der Firma selbst kann ein Format sein, das wird geprüft.
- Kontingent-Planung: Das Pro-Abo reicht nicht für vier Bereiche mit voller Kraft. Arbeit wird wöchentlich verteilt (ein Fokusbereich plus kleine Aufgaben in den anderen). Start: Trading zuerst nur T0 und T1 nebenher, YouTube-Pilot und Spielprototyp als Hauptfokus, TikTok startet, sobald es ein Spiel zum Zeigen gibt, Apps später.
- Privatsphäre und Recht als Fragen für Harun: welche seiner Daten öffentlich werden (Impressum, Händlerstatus in App Stores und auf Steam), Optionen wie eine Geschäftsadresse, Gewerbeanmeldung und Steuern, sobald Geld fließt.

## Wie sich alles steigert
Jeder Bereich hat eine bereiche/<name>/ROADMAP.md mit Stufen (z. B. Prototyp, erste echte Nutzer, erste Einnahmen, Ausbau), jeweils mit Kriterien, Frist und Abbruchkriterium. Im Wochenbriefing wird jeder Bereich bewertet: weiter, mehr Ressourcen oder beenden. Was funktioniert, bekommt mehr Kontingent, was nicht funktioniert, wird beendet. Ausbau-Ideen nur mit Zahlen als Begründung.

## Dashboard
Eine eigene Benutzeroberfläche, mit der Harun die ganze Firma verfolgen kann: modernes Design (Dark Mode, klare Karten, gute Diagramme), anschaulich, auch am iPhone gut nutzbar.
- Daten: Die Agenten pflegen strukturierte Daten in data/ (JSON). Für Zahlen und Status sind diese Dateien die einzige Quelle, .md-Dateien bleiben für Texte, Begründungen und Briefings. Das Aktualisieren von data/ ist fester Teil des Sitzungsendes.
- Seiten: Übersicht (Ampel pro Bereich, Stufe mit Fortschrittsbalken, Kennzahlen dieser Woche gegen letzte Woche, Kontingent-Planung, Empfehlung der rechten Hand), Freigaben-Inbox (nach Dringlichkeit, fertige Texte mit Kopieren-Knopf, erledigt oder abgelehnt markieren), Trading (Stufe T0–T4, Checkliste der Live-Kriterien, Kapitalkurve gegen Halal-ETF, Drawdown, Trade-Log, Halal-Liste mit Grund und Aktualisierungsdatum, keine Schlüssel oder Kontodaten), Spiele und Apps, Content (Pipeline als Kanban für YouTube und TikTok getrennt, Diagramme zu Aufrufen, Zuschauerbindung, Followern), Universum, Aktivität (Zeitleiste der Agenten), Briefings.
- Technik: lokal mit einem Befehl startbar (Befehl /dashboard). Später optional eine Handy-Version als PWA auf Vercel mit Login, nur lesend, ohne Geheimnisse, Veröffentlichung nur nach Haruns Freigabe.

## Team
Die rechte Hand ist die Hauptsitzung und verteilt die Arbeit, weil Subagenten keine weiteren Subagenten starten können. Ausgangsvorschlag: trading-quant, risiko-manager, game-designer, game-entwickler, app-entwickler, tiktok-team, youtube-autor, skript-doktor, animationsstudio, dashboard-entwickler, rechercheur, pruefer, kommunikation. Wer etwas baut, prüft es nie selbst. Sonnet für ausführende Aufgaben, das stärkere Modell nur, wo Qualität entscheidend ist.
- **Teams pro Bereich (Harun 2026-12-14):** Zu jedem Thema arbeiten mehrere Subagenten als Kette zusammen (Planen → Bauen → unabhängig Prüfen), damit die Qualität steigt. Neu dazu: `trading-entwickler`, `spieltester`, `ton-studio` (Sonnet) und `buero` (Haiku). Die rechte Hand teilt die Arbeit mit einem Lauf-Budget pro Team und Woche so auf, dass das Pro-Limit nicht sofort erreicht wird. Details: `CLAUDE.md` (Team, Kontingent-Planung) und `firma/briefings/2026-12-14-vorschlag-teams.md`.

## Befehle
/arbeitstag (mit Kontingent-Planung), /briefing (ein Abschnitt pro Bereich), /bereich <name>, /trading-status, /dashboard, dazu die bestehenden Befehle.

## Erledigte Startschritte (Stand 14.12.2026, alle erledigt)
- Harun höchstens 8 Fragen in EINER Nachricht stellen: Startkapital fürs Trading, Markt und Handelszeiten, Halal-Standard, Budget für Gebühren und Server, PC (Betriebssystem, Leistung), vorhandene Konten, bevorzugte Genres und Humor, ob er seine Stimme für Videos nutzt.
- Konkreter Plan für die ersten 2 Wochen.
- Alles, was Harun tun muss, in firma/FREIGABEN.md eintragen.

## Feste Arbeitsregeln von Harun (gelten in jeder Sitzung, auf jedem Gerät)
Diese Regeln standen vorher nur im Gedächtnis von Claude auf dem Laptop. Hier sind sie dauerhaft gesichert.

1. **Etappen statt Großauftrag (2026-12-14):** Große Aufträge in Etappen abarbeiten. Nach jeder Etappe kurz berichten (was gefehlt hat, was behoben ist, was offen ist) und auf Haruns OK warten, nicht ungefragt mit der nächsten Etappe weitermachen. Den Gesamtauftrag immer aus dieser Datei lesen, nicht aus dem Gedächtnis. Grund: Eine Sitzung ist an einem zu großen Auftrag hängen geblieben, und der Auftrag war danach weg, weil er nur im Chat stand.
2. **Gewinn vor Kosten (2026-12-14):** Plattformen, Wege und Ideen nach dem besten belegten Weg zu Gewinn bewerten, nicht nach dem billigsten. Kosten sind nur ein Faktor. Kostet der beste Weg Geld, wird eine Geld-Freigabe mit Zahlen vorgeschlagen, statt ihn auszuschließen. Das Budget aus `firma/STRATEGIE.md` gilt weiter. Aufträge an den `rechercheur` immer so formulieren: „bester Weg zu Gewinn, mit Belegen“. Grund: Die erste Plattform-Recherche hat Browser-Spiele nur empfohlen, weil sie 0 € kosten, ohne Beleg, dass man damit Geld verdient.
3. **Ehrlich sagen, was belegt ist:** Empfehlungen immer mit dem Hinweis, ob sie auf Zahlen oder nur auf Vermutungen beruhen. Harun fragt nach, wenn das fehlt.
4. **Ein Gerät, Stand über GitHub:** Gearbeitet wird auf dem Desktop-PC. Der Stand liegt im privaten Repository `Harun1231223/agenten-firma`. Vor einem Gerätewechsel `git push`, danach auf dem anderen Gerät `git pull`.
5. **Alles auf D:, auf C: nur Kleines (2026-12-14):** Auf dem Desktop-PC ist C: sehr knapp. Die Firma liegt in `D:\Firma\agenten-firma`, der npm-Cache in `D:\npm-cache`. Neue Werkzeuge, Downloads, Builds, Videos und Caches kommen auf D:. Auf C: nur Dinge unter 500 MB, und nur, wenn es nicht anders geht. Vor jeder größeren Installation Größe und Ziel nennen. Grund: C: lief voll, dadurch ist das Dashboard ausgefallen.

