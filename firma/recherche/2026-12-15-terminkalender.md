# Terminkalender US-Wirtschaftsdaten 2016-2026 (Backtest-Pausefenster)

Stand: 2026-12-15 (Abruf). Ergebnisdatei: `D:\Firma\trading-daten\terminkalender.json`, von 2016-01-01 bis 2026-11-30.
Alle Termine nur aus abgerufenen Primärquellen, nichts aus dem Gedächtnis.

## Quellen
- FOMC 2021-2026: https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
- FOMC 2016: https://www.federalreserve.gov/monetarypolicy/fomchistorical2016.htm (analog 2017, 2018, 2019, 2020: `fomchistoricalJJJJ.htm`)
- FOMC 2020-03-03 und 2020-03-15 gegengeprüft: https://www.federalreserve.gov/newsevents/pressreleases/monetary20200303a.htm und `monetary20200315a.htm`
- CPI und Arbeitsmarkt, je Jahr 2016-2026: `https://www.bls.gov/schedule/JJJJ/home.htm` (JJJJ = Jahr). Index: https://www.bls.gov/bls/archived_sched.htm
- Die Seiten bls.gov/schedule/news_release/cpi.htm und empsit.htm zeigen nur Nov 2026 bis 2027, taugen für die Vergangenheit nicht.

## Anzahl Termine (bis 2026-11-30)
| Jahr | FOMC | CPI | Arbeitsmarkt |
|---|---|---|---|
| 2016 | 8 | 12 | 12 |
| 2017 | 8 | 12 | 12 |
| 2018 | 8 | 12 | 12 |
| 2019 | 8 | 12 | 12 |
| 2020 | 9 (8 geplante minus 1 abgesagte plus 2 außerplanmäßige) | 12 | 12 |
| 2021 | 8 | 12 | 12 |
| 2022 | 8 | 12 | 12 |
| 2023 | 8 | 12 | 12 |
| 2024 | 8 | 12 | 12 |
| 2025 | 8 | 11 | 11 |
| 2026 (bis 30.11.) | 7 | 11 | 11 |

Zusätzlich 2026-12-09 FOMC, 2026-12-10 CPI, 2026-12-04 Arbeitsmarkt laut Quellen, liegen aber hinter "bis".

## Entscheidungen bei der Auswertung
- FOMC-Tag = zweiter Sitzungstag (Tag der Zinsentscheidung).
- 2020: 2020-03-03 (Senkung um 0,5 Punkte, Veröffentlichung 10:00 Uhr, Presseseite) und 2020-03-15 (Sonntag, Senkung auf 0 bis 0,25 %, Veröffentlichung 17:00 Uhr). Die Fed-Historienseite nennt die Konferenzschalten als "March 2" und "March 15"; eingetragen ist der Veröffentlichungstag der Entscheidung (3.3.). Die geplante Sitzung 17./18.3.2020 ist laut Fed-Seite abgesagt und deshalb nicht eingetragen.
- Nicht eingetragen (keine Zinsentscheidung, nur Hinweis): 2019-10-04 außerplanmäßige Konferenzschalte; Abstimmungen ohne Sitzung 2020-03-19, 03-23, 03-31, 08-27; 2025-08-22 "notation vote". Falls der Bot auch diese Tage pausieren soll: Rückfrage.
- Letzte Termine (Dez 2026) fehlen bewusst wegen "bis".

## Besonderheiten (laut BLS-Seiten)
- 2025: Für Oktober 2025 ist weder CPI noch Arbeitsmarkt gelistet (Seite erklärt den Grund nicht, wohl Shutdown, das ist Vermutung). September-CPI am 2025-10-24, September-Arbeitsmarkt erst 2025-11-20, November-Arbeitsmarkt 2025-12-16, November-CPI 2025-12-18.
- 2026: Januar-Arbeitsmarkt erst 2026-02-11 und Januar-CPI 2026-02-13 (später als üblich); Grund auf der Seite nicht genannt.
- 2020-07-02 und 2025-07-03 sind Donnerstage (Grund auf der Seite nicht genannt). FOMC und CPI am selben Tag kommen vor (z. B. 2016-03-16, 2017-03-15, 2017-06-14, 2017-12-13, 2019-12-11, 2020-06-10, 2024-06-12).
- Summen 2016 bis 11.2026: FOMC 88, CPI 130, Arbeitsmarkt 130.
- Shutdown 2018/2019: Die BLS-Seiten 2018 und 2019 zeigen keine Verschiebung; die Seiten nennen keine Änderungen. Ob es tatsächlich keine gab, ist aus den Seiten nicht belegt (Quelle ist der Plan, nicht ein Veröffentlichungsprotokoll).

## Lücken und Unsicherheit
- BLS-Jahresseiten sind Terminpläne, kein Protokoll der tatsächlichen Veröffentlichung. Bei 2025 und 2026 sind Änderungen sichtbar eingepflegt; bei 2016-2024 zeigt keine Seite Änderungsvermerke. Ob es dort unangekündigte Abweichungen gab, ist nicht geprüft.
- Die FOMC-Historienseiten 2016-2018 nennen laut Abruf keine außerplanmäßigen Sitzungen; das ist kein Beweis, dass es keine gab (2019 und 2020 führt die Fed sie dagegen auf).
- Die Seiten wurden über ein Abruf-Werkzeug mit automatischer Zusammenfassung gelesen. Stichproben der Wochentage waren plausibel (Arbeitsmarkt fast immer Freitag), eine zeichengenaue Prüfung gegen den Originaltext steht aus. Empfehlung: Stichprobe (z. B. 10 Termine) von Hand gegenprüfen.
- Rechtsfrage entfällt; keine Steuer/Recht-Punkte.

## Nachtrag 2026-12-15 (Entscheidung Harun)
Die 6 Fed-Sonderaktionen ohne Zinsentscheidung (2019-10-04, 2020-03-19, 2020-03-23, 2020-03-31, 2020-08-27, 2025-08-22) sind als `FOMC` in `terminkalender.json` eingetragen: An diesen Tagen gilt dieselbe Pause wie an FOMC-Tagen (die strengere Variante). Eingetragen von der rechten Hand.
