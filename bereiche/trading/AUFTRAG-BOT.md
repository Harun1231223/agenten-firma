# Auftrag Trading-Bot von Harun (2026-12-14)

Wörtlich gesichert, damit er nicht nur im Chat steht. Gilt zusammen mit `firma/AUFTRAG.md` (Abschnitt Trading) und dem Halal-Filter in `firma/STRATEGIE.md`. Wo sich beides widerspricht, entscheidet Harun (siehe „Konflikte“).

## Originaltext

> Ich will das du mir ein Tradingbot erstellst. Dieser soll mit mehreren Subagents laufen. Dabei hat jeder Agent eine sinnvolle eigene Aufgabe, du teilst die arbeit für die Agenten ein sodass sie am meisten Sinn ergeben. Du kannst hierbei mit Krypto, Aktien, Rohstoffe, Indizes und auch Forex traden. Der Tradebot soll automatisiert laufen und mich nur vor Tradeabschlüssen informieren, diese aufgabe soll ein Agent machen die als meine rechte hand dient. Es sollen internationale Nachrichten analysiert werden, marktphasen erkannt und Chancen bewertet werden. Es sollte aber auch ein Risikomanagment geben also einhalten von Verlustgrenzen. Es sollten auch Agents den besten Einstieg und Ausstieg finden. Sie sollen am besten so viele Aktien wie möglich durchschauen. Ich will auch sowas wie eine Zeitmaschine, er soll die Trades 10000 durchlaufen lassen damit man sehen kann wie gut die Chancen sind, auch mit historischen Daten. Zunächst sollten es Paper-Trades sein also zunächst ohne Echtgeld. Alle Trades und Ergebnisse sollen gespeichert werden. Erstelle auch ein Dashboard in dem man Kapital, Gewinne, Verluste,Trades und Statistiken zeigen, dazu eine Desktopverknüpfung. Bei wichtigen Wirtschaftsnachrichten Risiken reduzieren oder Handel pausieren. Stop-Loss anhand der Volatiltät anpassen. Du sollst dich selbst überwachen Datenfehler, Verbindungsabbrüche und ungewöhnliche Verluste erkennen. Der Tradebot soll versuchen Profit zu erreichen und gleichzeitig möglichst wenig Verluste machen.

## Entscheidungen von Harun (2026-12-14)
- **Paper-Geld zuerst** ist das Wichtigste.
- **Nur, was zum Halal-Filter passt:** Forex, Krypto, Rohstoff-ETCs, Futures und CFDs fallen raus. Die Konflikt-Tabelle unten bleibt zur Erklärung stehen.
- **Haltedauer:** Zeitmaschine und Paper testen Daytrading und Swing-Trading. Grundsatzfrage Nr. 2 erst vor Echtgeld.
- **Melder:** Handy-Push über ntfy.
- **Kontingent:** ab 21.12. Fokusbereich (mit Spiele).

## Grundsatz: zwei Arten von „Agenten“

1. **Bot-Agenten (laufen im Bot):** eigenständige Python-Module, die zusammen den Bot bilden. Sie laufen ohne Claude.
   Grund: Ein Claude-Agent, der den ganzen Handelstag mitläuft, würde das Pro-Kontingent in kurzer Zeit verbrauchen, und die Regel „Claude entscheidet nie über einzelne Trades“ (CLAUDE.md, Regel 10) gilt weiter.
2. **Entwickler-Team (Claude-Subagenten):** baut, testet und prüft die Bot-Agenten. Siehe `firma/briefings/2026-12-14-vorschlag-teams.md`.

## Die Bot-Agenten (Vorschlag)

| Bot-Agent | Aufgabe | Wunsch aus dem Auftrag |
|---|---|---|
| **Nachrichten** | Wirtschaftskalender (Fed/FOMC, US-Inflation CPI, Arbeitsmarkt) und Nachrichten aus kostenlosen Quellen (z. B. GDELT, SEC-Meldungen, Zentralbank-Feeds; Quellen prüft der rechercheur). Liefert ein Risiko-Signal: normal / vorsichtig / Pause. | internationale Nachrichten, bei wichtigen Wirtschaftsnachrichten Risiko senken oder pausieren |
| **Marktphase** | erkennt Trend, Seitwärts, hohe Schwankung, Crash-Modus aus Index-Daten. Strategie und Positionsgröße passen sich an. | Marktphasen erkennen |
| **Scanner** | durchsucht die ganze Halal-Liste (alle erlaubten US-Aktien) nach Einstiegs-Situationen. | so viele Aktien wie möglich |
| **Chancen-Bewerter** | bewertet jede Situation mit Zahlen aus der Zeitmaschine (Trefferquote, erwarteter Gewinn nach Kosten) und reiht sie. | Chancen bewerten |
| **Einstieg/Ausstieg** | Einstiegszeitpunkt, Stop-Loss nach Volatilität (ATR), Gewinnziel, nachziehender Stop. | besten Einstieg und Ausstieg, Stop-Loss nach Volatilität |
| **Risiko (Vetorecht)** | harte Limits: Risiko pro Trade, Tagesverlust-Limit, maximaler Drawdown, maximale offene Positionen, Halal-Prüfung vor jeder Order, Not-Aus. Kann jede Order blockieren. | Risikomanagement, Verlustgrenzen |
| **Ausführung** | zuerst ein eigener Paper-Simulator (mit Gebühren und Slippage), später das Paper-Konto des Brokers (IBKR), Live nur durch Harun. | Paper-Trades zuerst |
| **Wächter** | erkennt Datenfehler (Lücken, veraltete Kurse, Ausreißer), Verbindungsabbrüche und ungewöhnliche Verluste. Pausiert den Bot und meldet. | sich selbst überwachen |
| **Melder (deine rechte Hand im Bot)** | meldet dir vor jedem Trade-Abschluss: was, warum, Risiko. Weg offen (Frage an Harun). | nur vor Tradeabschlüssen informieren |
| **Journal** | speichert jeden Trade mit Begründung und alle Ergebnisse (SQLite-Datenbank) und schreibt die Kennzahlen nach `data/trading.json`. | alle Trades und Ergebnisse speichern |
| **Zeitmaschine** | Backtest auf historischen Daten mit Walk-Forward und danach **10.000 Simulationsläufe** (Monte-Carlo: Trades neu gemischt, Startzeitpunkte, Kosten und Slippage variiert). Ergebnis: Spanne des Endkapitals, Wahrscheinlichkeit für Verlust, Wahrscheinlichkeit, den Halal-ETF zu schlagen, schlimmster Drawdown in 95 % der Fälle. | Zeitmaschine, 10.000 Durchläufe, historische Daten |
| **Dashboard** | Trading-Seite im bestehenden Dashboard erweitern: Kapital, Gewinne, Verluste, Trades, Statistiken, Ergebnisse der Zeitmaschine. Eigene Desktop-Verknüpfung „Trading-Dashboard“. | Dashboard und Desktopverknüpfung |

**Ehrlich (Vermutung, keine Zahl):** 10.000 Simulationsläufe zeigen die Bandbreite einer Strategie, sie machen sie nicht besser. Wenn der Backtest überangepasst ist, sind auch die 10.000 Läufe zu optimistisch. Belastbar ist erst das Ergebnis außerhalb der Optimierungsdaten (Out-of-Sample, Walk-Forward). Nachrichten-Auswertung hilft nach meinem Stand vor allem beim Risiko-Senken, als Gewinnquelle für Privat-Bots ist sie nicht belegt.

## Konflikte mit dem Halal-Filter (Harun entscheidet)

| Wunsch | Problem nach dem geltenden Filter | Vorschlag |
|---|---|---|
| **Forex** | Privatkunden-Forex läuft praktisch immer über Hebel, Margin oder CFDs mit Übernacht-Zinsen (Swap). Alles davon ist im Filter verboten. Bei reinem Währungstausch verlangen viele Gelehrte sofortige Übergabe, Broker wickeln später ab. | weglassen |
| **Krypto** | Spot-Krypto ohne Hebel ist technisch möglich, ob Kryptowährungen erlaubt sind, ist unter Gelehrten umstritten. | nur nach deiner Entscheidung, sonst weglassen |
| **Rohstoffe** | über Futures oder CFDs verboten. Rohstoff-ETCs sind rechtlich meist Schuldverschreibungen, bei Gold gelten zusätzlich Regeln zum sofortigen Tausch. | über Rohstoff-Firmen (z. B. Minen), die die Halal-Liste bestehen |
| **Indizes** | über Futures oder CFDs verboten. Halal-Index-ETFs (z. B. SPUS, HLAL; in der EU ein Islamic-UCITS-ETF, sucht der rechercheur) sind mit dem Filter vereinbar. | über Halal-Index-ETFs |
| **Daytrading** | Grundsatzfrage Nr. 2 ist offen. Dazu die Kosten aus T0: bei 1 $ Mindestgebühr pro Order und 2.000 $ Kapital frisst ein Trade pro Tag ca. 25 % des Kapitals pro Jahr (eigene Rechnung, Vermutung). | Zeitmaschine testet Daytrading **und** Swing-Trading (Haltedauer ab 1 Tag). Vor Live entscheidest du |

## Etappen (jede endet mit Bericht und Haruns OK)

1. **Entscheidungen** (diese Etappe): Anlageklassen, Haltedauer, Meldeweg, Kontingent. Danach Auftrag, Roadmap und Agenten anpassen.
2. **Kriterien:** risiko-manager schreibt `risiko/KRITERIEN.md` inkl. Startwerten der Verlustgrenzen. Harun bestätigt.
3. **Gerüst:** trading-entwickler baut Datenpipeline (kostenlose Daten), Halal-Screening aus SEC-Fundamentaldaten, Journal, Wächter, Melder, Paper-Simulator, mit Tests. Prüfung durch risiko-manager.
4. **Zeitmaschine und Strategie v1:** trading-entwickler baut Backtest, Walk-Forward und Monte-Carlo, trading-quant die Strategie (Marktphase, Einstieg/Ausstieg, ATR-Stop, Nachrichten-Pause). Gutachten risiko-manager.
5. **Dashboard und Desktop-Verknüpfung:** dashboard-entwickler, Prüfung durch pruefer.
6. **Paper-Betrieb:** Probelauf der Technik darf früh laufen, zählt aber nicht als T2. T2 (≥ 3 Monate) beginnt erst, wenn T1 laut Gutachten erfüllt ist.

Budget bleibt 0 €: kostenlose Daten (Alpaca Basic, SEC EDGAR), eigener Paper-Simulator. Kostenpflichtige Daten nur mit Freigabe und Beleg.
