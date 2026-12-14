# Strategie

## Ziel
Herausfinden, wie weit ein Team aus Claude-Agenten beim Geldverdienen kommt, und ausbauen, was funktioniert.
**Seit 2026-12-14 (Entscheidung von Harun):** vier Geschäftsbereiche (Trading, Spiele, Content mit YouTube und TikTok, Apps) mit einem gemeinsamen Universum (`universum/BIBEL.md`). Die Ideen aus dem ersten Scouting werden nicht weiter verfolgt.

## Rahmen (Stand 2026-12-13, mit Harun abgestimmt)
- **Zeit von Harun:** ca. 5–10 Stunden pro Woche (unter der Woche Vollzeit tagsüber). *Offen: genaue Zeitfenster und Ende des Praxissemesters, noch nicht bestätigt.*
- **Harun will wenig selbst machen:** Agenten erledigen die Arbeit, Harun prüft, gibt frei, lädt hoch und spricht bei Bedarf ein. Projekte, die Haruns Handarbeit brauchen, bekommen bei „Aufwand“ wenig Punkte.
- **Budget:** 0 € laufend zusätzlich zum Claude-Pro-Abo. **Einmalig höchstens 20 €**, und nur, wenn eine Strategie nachweislich stark ist (Scorecard ≥ 26). Jede Ausgabe nur nach Freigabe.
  *Offen seit 2026-12-14:* Die vier Bereiche brauchen eventuell mehr (Trading-Startkapital, Datenanbieter, Steam-Gebühr, Entwicklerkonten Google/Apple, ggf. Server). Bis Harun ein neues Budget festlegt, gilt der alte Rahmen, und alles wird mit kostenlosen Wegen vorbereitet.
- **Tools:** Claude Pro (Chat und Claude Code), GitHub (Repository `Harun1231223/agenten-firma`, privat), kostenlose Hosting-Stufen
- **Fähigkeiten von Harun:** Python, Streamlit, Power Apps, Power Automate, Webentwicklung mit Claude Code, Excel
- **Video:** Haruns **Stimme ja, Gesicht nein**. Faceless-Formate mit Voiceover, Text, Animation.
- **Kontakt:** **Nur schriftlich** und nur, wenn Kunden selbst schreiben (Nachrichten auf Plattformen, Mails, Kommentare). **Keine Telefonate, keine Calls, keine Treffen, keine Kaltakquise.**
- **Konten:** Kein Hindernis. Harun legt bei Bedarf neue an (YouTube, TikTok, Etsy, Gumroad, itch.io usw.), jeweils über `firma/FREIGABEN.md`.
- **Nach außen:** Harun sendet und veröffentlicht selbst, die Agenten bereiten alles vor.
- **Rechtliches:** Gewerbe anmelden, sobald Geld fließt. Nebentätigkeit mit dem aktuellen Vertrag (Praxissemester) klären.

## Halal-Filter (nicht verhandelbar, gilt wie die Goldenen Regeln)
Harun will nur Einnahmen, die halal sind. Ideen, die hier durchfallen, werden verworfen, egal wie viele Punkte sie haben:
- **Kein Glücksspiel und keine Zufallsmechanik gegen Geld:** keine Lootboxen, Gacha oder Glücksräder für Echtgeld oder Robux, keine Wett- oder Casino-Affiliates.
- **Keine Zinsen und keine Spekulation:** keine Kredit- oder Zinsprodukte, keine Werbung für Trading, Krypto-Zocken oder Forex. Der eigene Trading-Bot ist privat und wird nicht als Content beworben. Ob Daytrading selbst mit „keine Spekulation“ vereinbar ist, entscheidet Harun vor T1 (Freigabe Nr. 2).
- **Trading zusätzlich:** keine Leerverkäufe, kein Margin oder Hebel, keine Optionen, CFDs, Futures oder anderen Derivate, keine Zinserträge, nur Aktien der bestätigten Halal-Liste (`bereiche/trading/halal/STANDARD.md`).
- **Keine verbotenen Inhalte oder Produkte:** nichts mit Alkohol, Schwein, Drogen, Sexualisierung oder Dating, keine anzüglichen Inhalte, keine Beleidigungen.
- **Ehrlicher Handel:** keine Täuschung, kein Clickbait, das lügt, keine Fake-Reichweite. Das deckt sich mit den Goldenen Regeln.
- **Musik:** Standard sind Videos ohne Musik (Stimme, Geräusche, Stille). *Offen für Harun: Ist leise Hintergrundmusik für dich okay?* (Freigabe Nr. 7)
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
- Nächster Schritt: Harun beantwortet die 8 Startfragen (Freigabe Nr. 1), danach Plattform-Recherche Spiele, Serienbibel und T0-Recherche
