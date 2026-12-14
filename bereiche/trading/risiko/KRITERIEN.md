# Kriterien für die Stufen T0–T4

**Status: noch nicht festgelegt.** Der `risiko-manager` schreibt diese Datei nach der T0-Recherche, bevor Strategie-Code entsteht. Sie gilt erst, wenn Harun sie in `firma/FREIGABEN.md` bestätigt hat. Danach werden Kriterien nur mit neuer Freigabe geändert, nie nachträglich, um ein Ergebnis zu retten.

**Pflichtkriterium (von Harun vorgegeben):** Rendite nach allen Kosten besser als einen Halal-ETF zu halten. Sonst Empfehlung: Beenden.

**Live schaltet nur Harun.** Auch wenn alle Kriterien erfüllt sind, empfiehlt die rechte Hand nur und trägt eine Freigabe ein. Kein Agent startet echten Handel, legt Broker-Konten an oder erhöht Beträge (T4 nur mit Haruns ausdrücklicher Zustimmung).

## Was diese Datei enthalten muss (Gliederung für den risiko-manager)
1. **Benchmark (Harun 2026-12-14, Freigabe 17): SPUS** (SP Funds S&P 500 Sharia Industry Exclusions ETF, Kostenquote 0,45 % laut T0), rein rechnerisch aus dem Kursverlauf mit Dividenden, auch wenn Harun ihn in der EU nicht kaufen kann. Der Bot kauft SPUS nicht, er dient nur als Messlatte. Hier ergänzen: welcher Halal-ETF (Name, ISIN, Kosten), Vergleich als Kaufen-und-Halten über denselben Zeitraum, nach allen Kosten und Steuern-Annahme als Rechtsfrage markiert.
2. **Kostenmodell:** Gebühren je Order, Spread, Slippage-Annahme, Währungskosten, Datenkosten.
3. **T1 Backtest:** Datenzeitraum, Aufteilung In-Sample / Out-of-Sample, Walk-Forward-Fenster, Mindestzahl Trades, maximaler Drawdown, Mindest-Rendite über Benchmark, maximale Zahl getesteter Strategie-Varianten (gegen Überanpassung), Prüfung auf Look-Ahead- und Survivorship-Fehler, Halal-Filter mit historischer Liste aktiv.
4. **T2 Paper:** Dauer ≥ 3 Monate, Mindestzahl Trades, erlaubte Abweichung zum Backtest, Drawdown-Grenze, alle Sicherheitsfunktionen einmal ausgelöst und getestet.
5. **T3 Live klein:** Betrag (legt Harun fest), Dauer, Tagesverlust-Limit, Drawdown-Grenze, Abbruchregel.
6. **T4 Erhöhung:** Mindestdauer stabiler Live-Ergebnisse, Schrittgröße, nur mit Haruns Zustimmung.
7. **Harte Limits im Code (für alle Stufen):** maximaler Einsatz pro Trade, Tagesverlust-Limit, maximale offene Positionen, Not-Aus, nur Long-Käufe von Aktien der aktuellen Halal-Liste, keine Derivate, kein Margin, keine Leerverkäufe, keine Zinserträge, API-Schlüssel ohne Auszahlungsrecht, jeder Trade mit Begründung im Log.
