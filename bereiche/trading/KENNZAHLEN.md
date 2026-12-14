# Kennzahlen Trading

Werte stehen nur in `data/trading.json` (Backtest, Paper, Live, Kriterien) und werden im Dashboard angezeigt. Hier steht, was gemessen wird.

| Messgröße | Definition | Quelle | Ziel/Grenze |
|---|---|---|---|
| Rendite nach Kosten | Gesamtrendite inkl. Gebühren, Slippage, Datenkosten | Backtest/Paper/Live-Log | > Benchmark |
| Benchmark | Halal-ETF kaufen und halten, gleiche Periode, nach Kosten | Kursdaten ETF | – |
| Max. Drawdown | größter Rückgang vom Höchststand | Kapitalkurve | laut `risiko/KRITERIEN.md` |
| Anzahl Trades | abgeschlossene Trades in der Periode | Trade-Log | Mindestzahl laut KRITERIEN |
| Trefferquote, Profit-Faktor | Gewinner/alle, Bruttogewinn/Bruttoverlust | Trade-Log | laut KRITERIEN |
| Abweichung Paper zu Backtest | Differenz der Kennzahlen im gleichen Zeitraum | Vergleich | laut KRITERIEN |
| Halal-Liste | Anzahl erlaubt / ausgeschlossen / Zweifelsfall, Datum der Aktualisierung | `data/halal-liste.json` | aktuell nach jeder Quartalssaison |
