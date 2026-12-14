---
name: trading-status
description: Stand des Trading-Bots durch den unabhängigen Risiko-Manager - Stufe T0 bis T4, Checkliste der Kriterien, Vergleich mit dem Halal-ETF, Drawdown, Halal-Liste, Sicherheitsfunktionen. Gibt nie eine Stufe frei, das entscheidet Harun.
disable-model-invocation: true
---

1. Lass den `risiko-manager` (nicht den `trading-quant`) den Stand prüfen. Er liest `bereiche/trading/ROADMAP.md`, `bereiche/trading/risiko/KRITERIEN.md`, `bereiche/trading/halal/STANDARD.md`, `data/trading.json`, `data/halal-liste.json` und, falls vorhanden, die Backtest- und Paper-Ergebnisse im Bot-Ordner. Er liest keine `.env` und gibt keine Schlüssel oder Kontodaten aus.
2. Er liefert:
   - aktuelle Stufe und Urteil in einem Satz (erfüllt / nicht erfüllt / noch nicht prüfbar)
   - Checkliste der Kriterien der aktuellen und der nächsten Stufe mit Status
   - Rendite nach allen Kosten gegen den Halal-ETF, maximaler Drawdown, Zahl der Trades (oder „fehlt“)
   - Halal-Liste: Standard bestätigt ja/nein, Datum der letzten Aktualisierung, nächste fällige Aktualisierung (nach der Quartalszahlen-Saison)
   - Sicherheit: harte Limits, Tagesverlust-Limit, Not-Aus, Trade-Log mit Begründung vorhanden und getestet?
   - offene Fragen an Harun (Halal, Recht, Kapital)
3. Ist das Pflichtkriterium (besser als den Halal-ETF zu halten, nach allen Kosten) nach Ablauf der Stufe verfehlt oder ein Abbruchkriterium erreicht, empfiehl ehrlich das Beenden.
4. **Live schaltet nur Harun.** Ist eine Stufe nach den Kriterien erreicht, trag eine Freigabe vom Typ „Entscheidung“ in `data/freigaben.json` und `firma/FREIGABEN.md` ein. Kein Agent startet echten Handel.
5. `data/trading.json` (Kriterien-Status) und `data/aktivitaet.json` aktualisieren, dann `npm run check-data`. Harun das Ergebnis in höchstens 5 Punkten geben.
