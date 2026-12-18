# Bereich Trading: Halal-Trading-Bot (Paper zuerst)

**Erweiterter Auftrag von Harun (2026-12-14):** `AUFTRAG-BOT.md` (Bot-Module, Zeitmaschine, Melder, Dashboard).

**Status:** T0 (Recherche), nebenher
**Verantwortlich:** `trading-quant` (baut), `risiko-manager` (prüft und urteilt), `rechercheur` (T0). Live schaltet nur Harun.
**Messgrößen:** `KENNZAHLEN.md`. Werte stehen in `data/trading.json` und `data/kennzahlen.json`.

## Markt (Harun 2026-12-14)
**US-Börse** (NYSE/Nasdaq), Handelszeit 15:30–22:00 MEZ (bei Zeitumstellung zeitweise 14:30–21:00). T0 sucht Broker mit API für Wohnsitz DE und US-Aktien, Cash-Konto ohne Margin, prüft PDT-Regel, T+1-Abwicklung und Free-Riding, Währungskosten EUR/USD und einen Halal-ETF als Benchmark.

## Vorbedingung vor T3 (Halal-Grundsatzfrage)
**Geändert 2026-12-14 (Harun):** Zeitmaschine und Paper-Trading testen Daytrading und Swing-Trading. Die Antwort wird erst vor Echtgeld gebraucht.

Ob häufiges Daytrading (Kauf und Verkauf am selben Tag, teils vor der Lieferung der Aktie bei Abwicklung T+1) mit dem Verbot der Spekulation in `firma/STRATEGIE.md` vereinbar ist, wird unter Gelehrten unterschiedlich beantwortet. **Harun entscheidet das** (Frage in `firma/FREIGABEN.md`). Mögliche Antworten: Daytrading erlaubt / nur Swing-Trading mit Haltedauer ≥ 1 Tag / Bereich beenden.

## Stufen

| Stufe | Ziel | Kriterien zum Weitergehen | Frist | Abbruchkriterium |
|---|---|---|---|---|
| **T0 Recherche** | Fakten für die Entscheidung | Bericht `t0-recherche.md` mit: Markt und Handelszeiten (MEZ), ≥ 2 Broker mit API für Wohnsitz Deutschland inkl. Gebühren, Cash-Konto ohne Margin möglich?, Regeln (PDT, Abwicklung T+1, Free-Riding), Datenquellen mit Kosten, Vergleich Zoya/Musaffa/eigene Berechnung, Vorschlag Halal-Standard, Steuerfragen als Rechtsfragen. Harun hat Standard, Markt und Grundsatzfrage bestätigt. `risiko/KRITERIEN.md` von Harun bestätigt. | 2027-01-10 | Kein Broker erlaubt Cash-Konto ohne Margin mit API für Wohnsitz DE, oder Harun verneint die Grundsatzfrage |
| **T1 Backtest** | Strategie mit Vorteil nach Kosten finden | Kriterien aus `risiko/KRITERIEN.md` erfüllt, Pflicht: Out-of-Sample und Walk-Forward nach allen Kosten besser als Halal-ETF kaufen und halten. Gutachten des Risiko-Managers „erfüllt“. | 2027-03-14 | Nach den in KRITERIEN.md festgelegten maximal getesteten Strategie-Varianten schlägt keine die Benchmark Out-of-Sample. Dann Empfehlung: Beenden |
| **T2 Paper-Trading** | Bestätigung unter echten Bedingungen | ≥ 3 Monate, Mindestzahl Trades laut KRITERIEN.md, Abweichung zum Backtest in der festgelegten Spanne, weiter besser als Benchmark, alle Sicherheitsfunktionen getestet | ≥ 3 Monate nach Start T2 | Benchmark nach Kosten nicht geschlagen oder Drawdown-Grenze verletzt |
| **T3 Live klein** | Echte Ausführung mit kleinem Betrag (Harun legt fest) | Mehrere Monate stabil, Kriterien wie T2 mit echten Füllungen | festgelegt bei Start | Tagesverlust-/Drawdown-Grenze verletzt oder Benchmark verfehlt |
| **T4 Erhöhung** | Betrag schrittweise erhöhen | nur mit ausdrücklicher Zustimmung von Harun | – | wie T3 |

## Sicherheit (gilt ab T1 im Code)
Maximaler Einsatz pro Trade, Tagesverlust-Limit, maximale offene Positionen, Not-Aus-Schalter, `.env` nur lokal (`.gitignore`), Schlüssel ohne Auszahlungsrecht, jeder Trade mit Begründung im Log. Nur Long-Käufe von Aktien der aktuellen Halal-Liste, keine Derivate, kein Margin, keine Leerverkäufe, keine Zinserträge.

## Halal-Liste
- Standard: wird in T0 vorgeschlagen, gilt erst nach Haruns Bestätigung (`halal/STANDARD.md`).
- Aktualisierung automatisch, mindestens nach jeder Quartalszahlen-Saison. Ergebnis: `data/halal-liste.json`.
- Fällt eine Aktie raus: kein Neukauf mehr. Abbau bestehender Positionen nach der von Harun bestätigten Regel.
- Zweifelsfälle und weitere Branchen (z. B. Waffen) sind Fragen für Harun.

## Wo der Bot läuft
Offen (Frage an Harun): eigener PC zu den Handelszeiten oder Server (nur nach Kostenfreigabe).

## Log
- 2026-12-18: Harun: Paper-Probelauf soll sich verhalten wie live. Handy-Meldungen per ntfy gebaut (`bot/MELDUNGEN-PAPER-2026-12-18.md`): Käufe/Verkäufe, Tageszusammenfassung, Warnungen, nur Prozent, keine Beträge. Testmeldung gesendet. Windows-Aufgabe „PaperProbelauf“ täglich 23:00 angelegt, erster Lauf 18.12. 23:00. Dashboard-Bereich Paper-Probelauf S04/S05 (dashboard-entwickler). 590 Tests grün. Prüfung der Meldungen durch den risiko-manager ab 21.12. (zusammen mit Abschnitt 5 des Probelauf-Berichts)
- 2026-12-17 abends: Harun: nicht pausieren, eine Version soll mit Spielgeld laufen. Paper-Probelauf S05 und S04 gebaut (`bot/PAPER-PROBELAUF-2026-12-17.md`), erster Handelstag 18.12., eigener Simulator, keine Broker-Orders. **Zählt nicht als T2**, T1 bleibt nicht erreicht.
- 2026-12-17: S&P-500-Universum gebaut (im Mittel 74 statt 41 erlaubte Aktien), Zeitmaschine um 1.11 (Näherung), 1.14 und Rasterpunkt-Tabelle ergänzt. Konzept Rangliste S06/S07 und Stufe 0 (nur Zählung). risiko-manager (`risiko/PRUEFUNG-RANGLISTE-2026-12-17.md`): **nicht zugelassen**, T1 für Long-only-Swing unter den jetzigen Limits realistisch nicht erreichbar (Schätzung unter 1 %). Kein Versuch verbraucht (Swing 5/20), Tresor zu. Freigabe 27 an Harun.
- 2026-12-16 abends: B-Läufe 16:00–18:15, 8/8 fertig, Prüfsummen gleich. risiko-manager (`risiko/BEWERTUNG-B-2026-12-16.md`): **T1 von keiner Variante erreicht**, alle verfehlen 1.1 (SPUS +17,5 %/Jahr, beste S05 −10,1 Punkte). 1.11 und 1.14 fehlen in der Zeitmaschine, Rasterpunkt-Tabelle wird nicht gespeichert. Empfehlung risiko-manager: Beenden. **Harun: weitermachen**, aus den Erkenntnissen neue Varianten entwickeln. Verbraucht: Swing 5/20, Daytrading 3/20, Frist 2027-03-14. Nächster Schritt 17.12.: Plan mit Harun festlegen
- 2026-12-16: SEC-Kontakt gesetzt (Freigabe 24 erledigt). trading-entwickler: echte Halal-Historie aus EDGAR (190/191 Symbole, 11.017 Einreichungen), Split-Fix `marktkap.py`. risiko-manager (`risiko/PRUEFUNG-ZEITMASCHINE-2026-12-16.md`): Zeitmaschine sauber (Zeitvergleich 10/10), Walk-Forward **nicht freigegeben** wegen Z1–Z8 (u. a. fehlende Schulden als 0 → ABBV u. a. fälschlich erlaubt). trading-entwickler: Z1–Z6 behoben, 450 Tests grün. Halal streng 2020–2024: 21,8 % erlaubt, 70 % unbekannt (gesperrt), 38–44 Aktien je Halbjahr. Offen: Z7 (Download 153/193), Z8 (H1 Harun, Mindest-Trades quant), Nachprüfung risiko-manager
- 2026-12-14: risiko-manager: KRITERIEN.md als Entwurf (Verlustgrenzen, Walk-Forward 2020–2024, Endtest 2025–2026, Monte-Carlo, Paper-Kapital 5.000 $). Wartet auf Haruns Bestätigung (Freigabe 20)
- 2026-12-14: Harun: Benchmark ist SPUS, rein rechnerisch (Freigabe 17). Nächster Schritt: Kriterien T0–T4 durch den risiko-manager
- 2026-12-14: Harun: Bot-Auftrag erweitert (AUFTRAG-BOT.md). Nur halal-konforme Anlagen, Daytrading und Swing werden verglichen, Meldungen per ntfy, ab 21.12. Fokusbereich. Nächster Schritt: Kriterien (risiko-manager), dann Bot-Gerüst
- 2026-12-14: Harun: Markt US-Börse, Waffen/Rüstung ausgeschlossen, Daytrading-Grundsatzfrage klärt er noch (T0 läuft weiter, T1 wartet darauf)
- 2026-12-14: Bereich angelegt
- 2026-12-14: Harun: AAOIFI vorläufig, Startkapital erst vor T3 nach Ergebnissen, Markt-Entscheidung nach Erklärung und T0-Vergleich
- 2026-12-14: T0-Bericht (`t0-recherche.md`, Belegstärke teilweise): Interactive Brokers (Irland) mit Cash-Konto und Python-API empfohlen, Mindestgebühr 1 $/Order (bei 2.000 $ und 1 Round-Trip/Tag ca. 25 % Kosten pro Jahr, eigene Rechnung). PDT seit 04.06.2026 ersetzt, im Cash-Konto bremst T+1. Halal-Screening: eigene AAOIFI-Berechnung + Zoya (39 $/Monat) als Zweitmeinung. Studienlage spricht gegen Privat-Daytrader. Offen: Benchmark-Frage (Freigabe 17), Halal-Grundsatzfrage (Nr. 2), Rechtsfragen Steuern. Konten/Abos erst vor T1.
