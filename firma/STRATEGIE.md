# Strategie

## Ziel
Herausfinden, wie weit ein Team aus Claude-Agenten beim Geldverdienen kommt, und ausbauen, was funktioniert.
**Seit 2026-12-14 (Entscheidung von Harun):** vier Geschäftsbereiche (Trading, Spiele, Content mit YouTube und TikTok, Apps) mit einem gemeinsamen Universum (`universum/BIBEL.md`). Die Ideen aus dem ersten Scouting werden nicht weiter verfolgt.

## Rahmen (Stand 2026-12-13, mit Harun abgestimmt)
- **Zeit von Harun:** ca. 5–10 Stunden pro Woche (unter der Woche Vollzeit tagsüber). *Offen: genaue Zeitfenster und Ende des Praxissemesters, noch nicht bestätigt.*
- **Harun will wenig selbst machen:** Agenten erledigen die Arbeit, Harun prüft, gibt frei, lädt hoch und spricht bei Bedarf ein. Projekte, die Haruns Handarbeit brauchen, bekommen bei „Aufwand“ wenig Punkte.
- **Budget:** 0 € laufend zusätzlich zum Claude-Pro-Abo. **Einmalig höchstens 20 €**, und nur, wenn eine Strategie nachweislich stark ist (Scorecard ≥ 26). Jede Ausgabe nur nach Freigabe.
  *Antwort von Harun 2026-12-14:* Der Rahmen bleibt. Mehr Budget gibt es, wenn die Zahlen zeigen, dass sich ein Bereich lohnt. Jeder Antrag auf mehr Geld braucht also einen Beleg aus `data/`. Bis dahin alles mit kostenlosen Wegen.
- **Trading-Startkapital (Antwort 2026-12-14):** noch kein Betrag. Harun legt ihn vor T3 fest, abhängig davon, wie belastbar die Ergebnisse aus T1 und T2 sind.
- **Tools:** Claude Pro (Chat und Claude Code), GitHub (Repository `Harun1231223/agenten-firma`, privat), kostenlose Hosting-Stufen
- **Fähigkeiten von Harun:** Python, Streamlit, Power Apps, Power Automate, Webentwicklung mit Claude Code, Excel
- **Video:** **Erstmal ohne Haruns Stimme** (Antwort 2026-12-14), Gesicht nein. Formate funktionieren mit Bild, Text und Geräuschen. Stimme nur, wenn ein Format sie nachweislich braucht, dann nach Rückfrage.
- **PC (geprüft 2026-12-14):** Windows-Laptop, Intel i5-1335U (10 Kerne), 6 GB RAM, Intel Iris Xe, ca. 300 GB frei. Reicht für 2D-Spiele (Godot, Browser), Roblox Studio, Python-Backtests und kurze Renderings. Nicht geeignet für Unity/Unreal-3D oder lange 4K-Renderings. Werkzeuge entsprechend leicht wählen.
- **Desktop-PC (Angabe Harun 2026-12-14):** AMD Ryzen 3 1300X (4 Kerne), NVIDIA GTX 1060 3 GB, 8 GB RAM. Eigene Grafikkarte, deutlich besser als der Laptop: reicht für Roblox Studio, Godot 2D/3D-leicht und Videoschnitt. Engpass ist der RAM (Studio, Browser und Claude Code gleichzeitig: andere Programme schließen). Spiele-Entwicklung auf dem Desktop.
- **Konten (Antwort 2026-12-14):** Die meisten vorhanden. Was fehlt, legt Harun an, sobald ein Projekt es braucht (über Freigabe).
- **Kontakt:** **Nur schriftlich** und nur, wenn Kunden selbst schreiben (Nachrichten auf Plattformen, Mails, Kommentare). **Keine Telefonate, keine Calls, keine Treffen, keine Kaltakquise.**
- **Konten:** Kein Hindernis. Harun legt bei Bedarf neue an (YouTube, TikTok, Etsy, Gumroad, itch.io usw.), jeweils über `firma/FREIGABEN.md`.
- **Privatsphäre (Harun 2026-12-14, korrigiert):** Haruns Wohnadresse wird **nicht** veröffentlicht. Vor der ersten Veröffentlichung, die eine Anschrift braucht (Impressum, Händlerangaben in Stores, Steam), mietet Harun eine Geschäftsadresse bzw. einen Impressum-Service. Das kostet Geld und braucht dann eine Freigabe vom Typ „Geld“. Name und Mail dürfen öffentlich sein.
- **Nach außen:** Harun sendet und veröffentlicht selbst, die Agenten bereiten alles vor.
- **Rechtliches:** Gewerbe anmelden, sobald Geld fließt. Nebentätigkeit mit dem aktuellen Vertrag (Praxissemester) klären.

## Halal-Filter (nicht verhandelbar, gilt wie die Goldenen Regeln)
Harun will nur Einnahmen, die halal sind. Ideen, die hier durchfallen, werden verworfen, egal wie viele Punkte sie haben:
- **Kein Glücksspiel und keine Zufallsmechanik gegen Geld:** keine Lootboxen, Gacha oder Glücksräder für Echtgeld oder Robux, keine Wett- oder Casino-Affiliates.
- **Keine Zinsen und keine Spekulation:** keine Kredit- oder Zinsprodukte, keine Werbung für Trading, Krypto-Zocken oder Forex. Der eigene Trading-Bot ist privat und wird nicht als Content beworben. Ob Daytrading selbst mit „keine Spekulation“ vereinbar ist, entscheidet Harun vor T1 (Freigabe Nr. 2).
- **Trading zusätzlich:** keine Leerverkäufe, kein Margin oder Hebel, keine Optionen, CFDs, Futures oder anderen Derivate, keine Zinserträge, nur Aktien der bestätigten Halal-Liste (`bereiche/trading/halal/STANDARD.md`).
- **Keine verbotenen Inhalte oder Produkte:** nichts mit Alkohol, Schwein, Drogen, Sexualisierung oder Dating, keine anzüglichen Inhalte, keine Beleidigungen.
- **Ehrlicher Handel:** keine Täuschung, kein Clickbait, das lügt, keine Fake-Reichweite. Das deckt sich mit den Goldenen Regeln.
- **Musik:** Videos **ohne Musik** (Entscheidung Harun 2026-12-14). Wirkung über Bild, Timing, Geräusche und Stille.
- **Spiele und Apps:** keine Lootboxen, Gacha oder Zufallsbelohnungen gegen Geld oder Robux, keine manipulative Monetarisierung bei Kindern, Werbung nur ohne verbotene Kategorien (Glücksspiel, Alkohol, Dating, Zinsprodukte).
- **Im Zweifel:** Die Idee als Frage an Harun in `firma/FREIGABEN.md` eintragen, nicht selbst entscheiden.

## Bereiche und Startreihenfolge

| Bereich | Start | Begründung |
|---|---|---|
| Spiele | Hauptfokus ab sofort | Prototyp in 1–2 Wochen liefert schnell etwas Zeigbares, das auch TikTok füttert |
| YouTube | Hauptfokus ab sofort | Serienbibel ist die Grundlage des Universums für alle Bereiche, Piloten brauchen Vorlauf |
| Trading | nebenher (T0, dann T1) | Recherche und Backtests brauchen wenig Haruns Zeit, Live frühestens nach T2 (≥ 3 Monate Paper) |
| TikTok | sobald der Spielprototyp zeigbar ist (ca. KW 1/2027) | ohne Spiel keine Werbung, Devlog kann früher starten |
| Apps | ab Februar 2027, vorher nur Recherche (A0) | teuerster Einstieg (Konten), profitiert von Figuren und Spielerfahrung |

Das entspricht Haruns Vorschlag. Einzige Ergänzung: Das Devlog-Format kann vor dem Spiel starten, weil es den Aufbau der Firma zeigt.

## Kontingent-Plan (wöchentlich)
- Pro Woche **zwei Fokusbereiche mit je ca. 35 %**, **ein Nebenbereich mit ca. 20 %**, **10 % Firma** (Rechtsfragen, Dashboard, Briefing). Ruhende Bereiche: 0 %.
- Rotation nach Zahlen: Wer im Wochenbriefing „mehr Ressourcen“ bekommt, wird Fokusbereich. Wer sein Abbruchkriterium erreicht, fällt raus.
- Der aktuelle Wochenplan steht in `data/kontingent.json` und ist im Dashboard sichtbar.
- Stößt Harun ans Pro-Limit, trägt er das in `/zahlen` ein. Upgrade-Regel unten.

## Prioritäten bei der Auswahl
1. Wenig Abhängigkeit von persönlichem Kontakt: Kunden kommen von selbst oder kaufen online.
2. Breit suchen: Content und Video, digitale Produkte, Spiele, Apps, Dienstleistungen, alles ist erlaubt.
3. Agenten machen den Großteil, Harun prüft, gibt frei und lädt hoch.

## Phasen

| Phase | Ziel | Weiter, wenn … |
|---|---|---|
| 1. Aufbau (ab 2026-12-14) | Vier Bereiche mit Roadmap, Spielprototyp, YouTube-Piloten, Trading T0/T1 | Ein Bereich hat erste echte Nutzer (S2, Y2 oder K1) |
| 2. Erstes Geld | Erster zahlender Kunde oder erste 100 € | Geld ist auf dem Konto |
| 3. Wiederholbar | Ablauf als Vorlage, der sich wiederholen lässt, Ziel 500 € pro Monat | 2 Monate in Folge ≥ 500 € |
| 4. Ausbauen | Zweites Standbein, mehr Automatisierung, eventuell Max-Abo oder API | Zusätzliche Kosten sind durch Einnahmen gedeckt |

**Upgrade-Regel:** Auf ein größeres Abo wechseln erst, wenn (a) das Pro-Limit nachweislich der Engpass ist und (b) die Einnahmen der letzten zwei Monate die Mehrkosten decken.

## Aktueller Fokus
- Phase: 1. Aufbau (Neuausrichtung 2026-12-14)
- Fokusbereiche dieser Woche: Spiele (S0) und YouTube (Y0), nebenher Trading (T0)
- Nächster Schritt: Startfragen beantwortet (2026-12-14). Jetzt Plattform-Recherche Spiele, Humor- und Format-Recherche, Serienbibel und T0-Recherche. Offen: Markt-Entscheidung Trading (nach T0-Vergleich).
