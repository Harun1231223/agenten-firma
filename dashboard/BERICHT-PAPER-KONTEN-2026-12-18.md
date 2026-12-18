# Bericht: Paper-Probelauf auf der Trading-Seite (18.12.2026)

Neu: `components/paper-konten.tsx` (Bereich "Paper-Probelauf" direkt unter der Stufenleiste), `PaperKontoChart` in `components/charts.tsx`, Einbindung in `app/trading/page.tsx`, Schema `lib/schemas.ts`.

- Pro Konto (S04, S05): Kurve gegen SPUS (Index 100), Ergebnis seit Start, letzter verarbeiteter Tag, Max-Drawdown, offene Positionen (Ergebnis %, Stop-Abstand %), letzte 8 Trades (aus `trades`, Feld `variante`), Status mit Symbol.
- Kennzeichnung: Badge "Spielgeld, kein T2" und Erklärtext, keine Beträge.
- Leerzustand: Meldung "Noch kein Handelstag verarbeitet" (Kasten + Konto-Hinweis statt leerer Diagramme). Bereich fehlt komplett, wenn `paperKonten` fehlt.
- Handy: einspaltig, ab `lg` zwei Spalten; Listen statt breiter Tabellen.
- Schema: neue optionale Felder `status` (laeuft | notstopp | gesperrt) und `statusGrund` je Konto. **Der Bot schreibt `status` noch nicht** (`paper_ausgabe.py` kennt das Feld nicht); bis dahin steht "Status nicht gemeldet". Bitte den trading-entwickler bitten, es zu ergänzen (Quellen: NOTSTOPP.json je Konto, STOP-Datei, Sperren).
- Ergebnis: `npm run check-data` gültig, `tsc --noEmit` ohne Fehler, `npm run build` fehlerfrei. Mit echten Kurvendaten noch nicht optisch getestet (heute leer).
