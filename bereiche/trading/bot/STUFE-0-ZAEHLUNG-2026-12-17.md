# Stufe 0 (nur zählen): Ranglisten-Konzept, Variante A

Stand 2026-12-17, `trading-entwickler`. Nicht committet, keine Stufe freigegeben. **Keine Rendite, kein Gewinn/Verlust, keine Sharpe, kein Rückgang** berechnet, ausgegeben oder gespeichert. Mechanik nur auf Abschnitt A (2018-07-19 bis 2019-12-31), im Code erzwungen und getestet. Kein B-Lauf, kein Tresor (Kurse werden nie nach 2024-12-31 geladen).

## Ergebnis je Abbruchregel (Konzept Abschnitt 7, Stufe 0, unverändert)

| # | Regel (Abbruch, wenn …) | Messwert | Urteil |
|---|---|---|---|
| 1a | N-Median < 30 | Median 74 (155 Termine ab 2018-07-19) | **bestanden** |
| 1b | Minimum < 25 | Minimum **7** am Termin 2018-07-24, ein einziger Termin unter 25 und unter 30 | **nicht bestanden (Wortlaut)** |
| 2 | Kein k schafft die F1-Mindestzahl (59) | Trades 62 / 59 / 58 für k = 2,5 / 3,0 / 3,5 | **bestanden**, knapp: k = 2,5 und 3,0 (3,0 genau 59), k = 3,5 nicht |
| 3 | Mittlere Quote bei jedem k < 60 % | ohne Halbierung (Obergrenze) 69,8 / 63,8 / 55,1 %; dauerhaft halbes Risiko (Untergrenze) 36,2 / 30,4 / 25,4 % | **bestanden** als Obergrenze, **nicht bestanden** als Untergrenze. Die Zählung entscheidet es nicht, die echte Quote liegt dazwischen und hängt von der Dauer der Halbierung ab (nicht gezählt, siehe unten) |
| 4 | Q-Abdeckung < 70 % (dann entfällt Q) | 86,6 % gesamt, schlechtestes Halbjahr 82,4 % (2024-H1), schlechtester Termin 71,4 % | **bestanden**, Q bleibt |

Zu 1b: Der Termin 2018-07-24 ist der erste nach dem Beginn der Halal-Historie (2018-07-19, davor fehlt die Marktkapitalisierung). Danach 43 (2018-08-08), 60 (2018-08-22), ab da nie unter 62. Ich lese die Regel nach dem Wortlaut und werte sie als nicht bestanden. Ob ein Anlauf-Termin am Datenbeginn zählt, ist Sache von `trading-quant` und `risiko-manager`, nicht meine. Der Termin davor (2018-07-10) hat 0 und liegt vor dem ersten erlaubten Tag, er ist in keiner Zahl enthalten und steht nur in der JSON-Datei.

Zu 3: Ohne Q (falls Q entfiele, was nicht eintritt) wären es 62 / 57 / 54 Trades und 67,9 / 64,6 / 59,1 % Quote (Tabelle 5c).

## Status „unbekannt“ (Haruns offene Frage)

- **Wie oft:** Bei erlaubten damaligen Mitgliedern wechselt der Status 34 bis 40 Mal pro Jahr auf „unbekannt“ (2019 bis 2024), bei etwa 70 bis 80 erlaubten Aktien, also im Mittel etwa eine Episode je zwei Aktien und Jahr. Dagegen nur 6 bis 18 Mal pro Jahr auf „nicht erlaubt“ (Tabelle 7).
- **Wie lange:** Von 157 beendeten Episoden dauerten 21 bis 15 Handelstage, 16 zwischen 16 und 60, **120 mehr als 60 Handelstage**. Meist fehlt also in einem Bericht eine Kennzahl, bis der nächste Bericht kommt. Kurze Aussetzer sind selten.
- **In der Zählung (Abschnitt A, mit Q):** gehaltene Aktien wurden 1 (k = 2,5) bzw. 2 (k = 3,0 und 3,5) Mal „unbekannt“. Vorschlag (Verkauf am nächsten Termin, falls dann noch unbekannt): 0 / 1 / 1 Verkäufe. Sofortiger Verkauf: 1 / 3 / 3 Verkäufe. **Bei sofortigem Verkauf kommen also 1 bis 2 Verkäufe hinzu** (17 Monate, 5 Plätze). Die Trades steigen um 1 (63 / 60 / 59). Ohne Q: 0 bis 1 zusätzlich.
- Aktien, die „nicht erlaubt“ wurden, hat die Mechanik in Abschnitt A nie gehalten (0 Verkäufe). Die Regel „nächster Handelstag“ ist im Code und getestet, wurde aber in diesem Fenster nicht ausgelöst.

## Tabellen

### Tabelle 1: Auswahlmenge je Halbjahr (Termine ab 2018-07-19, Stand Schluss K-1)

Filter: Halal erlaubt, damaliges Mitglied, frischer Schluss von K-1, Kurs ≥ 5 $ (unbereinigt), 20-Tage-Umsatz ≥ 10 Mio. $, ≥ 253 Schlüsse. Im Mittel scheiden von rund 504 Mitgliedern 427 durch „Halal nicht erlaubt oder unbekannt“ aus, danach nur noch wenige durch Kurs, Umsatz oder Historie.

| Halbjahr | Termine | Median | Minimum | Datum des Minimums | < 25 | < 30 | Minimum K-2 |
|---|---|---|---|---|---|---|---|
| 2018-H2 | 11 | 75 | 7 | 2018-07-24 | 1 | 1 | 5 |
| 2019-H1 | 12 | 85,5 | 78 | 2019-05-22 | 0 | 0 | 78 |
| 2019-H2 | 12 | 80 | 78 | 2019-12-09 | 0 | 0 | 78 |
| 2020-H1 | 12 | 78 | 64 | 2020-06-22 | 0 | 0 | 64 |
| 2020-H2 | 12 | 71 | 65 | 2020-07-09 | 0 | 0 | 65 |
| 2021-H1 | 12 | 75,5 | 74 | 2021-01-28 | 0 | 0 | 74 |
| 2021-H2 | 12 | 75,5 | 73 | 2021-12-08 | 0 | 0 | 73 |
| 2022-H1 | 12 | 74,5 | 63 | 2022-05-23 | 0 | 0 | 63 |
| 2022-H2 | 12 | 63,5 | 62 | 2022-09-09 | 0 | 0 | 62 |
| 2023-H1 | 12 | 68,5 | 66 | 2023-05-08 | 0 | 0 | 67 |
| 2023-H2 | 12 | 70 | 68 | 2023-10-09 | 0 | 0 | 67 |
| 2024-H1 | 12 | 72 | 67 | 2024-06-10 | 0 | 0 | 67 |
| 2024-H2 | 12 | 69 | 67 | 2024-07-09 | 0 | 0 | 67 |
| **alle** | 155 | **74** | **7** | 2018-07-24 | **1** | **1** | 5 |

Termine: 156 (2018-07 bis 2024-12), davon 16 gegenüber dem 6. bzw. 16. Handelstag verschoben, 0 entfallen. Der Kalender der Handelstage stimmt mit den Datentagen überein (2.264 von 2.264).

### Tabelle 2: Q-Abdeckung innerhalb der Auswahlmenge (Anteil der Aktien-Termin-Paare)

| Halbjahr | Abdeckung | schlechtester Termin | falls 460 Tage ab Periodenende gezählt |
|---|---|---|---|
| 2018-H2 | 86,8 % | 71,4 % | 86,8 % |
| 2019-H1 | 84,5 % | 81,9 % | 84,1 % |
| 2019-H2 | 85,8 % | 84,1 % | 85,8 % |
| 2020-H1 | 85,6 % | 83,9 % | 85,6 % |
| 2020-H2 | 91,1 % | 87,7 % | 91,1 % |
| 2021-H1 | 89,8 % | 88,0 % | 89,8 % |
| 2021-H2 | 89,4 % | 89,0 % | 89,4 % |
| 2022-H1 | 86,9 % | 82,6 % | 86,9 % |
| 2022-H2 | 87,1 % | 84,4 % | 87,1 % |
| 2023-H1 | 84,7 % | 81,6 % | 84,7 % |
| 2023-H2 | 87,9 % | 85,7 % | 87,9 % |
| 2024-H1 | 82,4 % | 77,3 % | 82,4 % |
| 2024-H2 | 84,7 % | 83,8 % | 84,7 % |
| **alle** | **86,6 %** | 71,4 % | 86,6 % |

Fehlendes Q (Aktien-Termin-Paare): „Q nicht berechenbar“ (letzter 10-K ohne Bruttogewinn und ohne Umsatz/Umsatzkosten-Paar) 1.521, „kein 10-K“ 24, „10-K zu alt“ 0, ohne Rohdaten 0.

### Tabelle 3: Bezahlbarkeit (mittlerer Termin, in Klammern der schlechteste Termin)

Kurs = damaliger, unbereinigter Schluss von K-1. Grenze nach Konzept Abschnitt 4 (Position 13 % × 0,98 des Kapitals; halbiertes Risiko = halbe Position).

| Kapital | Grenze voll | Anteil voll | Grenze halbes Risiko | Anteil halbes Risiko | bei Höchstposition 20 % | bei 20 %, halbes Risiko |
|---|---|---|---|---|---|---|
| 2.000 $ | 255 $ | 78,2 % (66,2 %) | 127 $ | 43,6 % (24,7 %) | 88,9 % | 68,7 % |
| 5.000 $ | 637 $ | 95,3 % (86,5 %) | 318 $ | 84,4 % (69,9 %) | 96,8 % | 92,1 % |
| 10.000 $ | 1.274 $ | 97,4 % (93,2 %) | 637 $ | 95,3 % (86,5 %) | 98,4 % | 96,8 % |
| 25.000 $ | 3.185 $ | 99,6 % (97,1 %) | 1.592 $ | 97,8 % (93,2 %) | 100,0 % | 99,0 % |

Je Halbjahr (voll / halbes Risiko):

| Halbjahr | 2.000 $ | 5.000 $ | 10.000 $ | 25.000 $ |
|---|---|---|---|---|
| 2018-H2 | 92 % / 68 % | 97 % / 94 % | 98 % / 97 % | 100 % / 98 % |
| 2019-H1 | 91 % / 65 % | 96 % / 95 % | 98 % / 96 % | 100 % / 98 % |
| 2019-H2 | 87 % / 60 % | 96 % / 94 % | 98 % / 96 % | 100 % / 99 % |
| 2020-H1 | 83 % / 59 % | 96 % / 90 % | 97 % / 96 % | 100 % / 99 % |
| 2020-H2 | 78 % / 44 % | 95 % / 82 % | 96 % / 95 % | 100 % / 98 % |
| 2021-H1 | 76 % / 33 % | 94 % / 81 % | 95 % / 94 % | 99 % / 95 % |
| 2021-H2 | 70 % / 27 % | 89 % / 74 % | 94 % / 89 % | 99 % / 94 % |
| 2022-H1 | 70 % / 33 % | 94 % / 80 % | 95 % / 94 % | 100 % / 95 % |
| 2022-H2 | 74 % / 38 % | 98 % / 82 % | 98 % / 98 % | 100 % / 98 % |
| 2023-H1 | 77 % / 41 % | 99 % / 84 % | 99 % / 99 % | 100 % / 99 % |
| 2023-H2 | 73 % / 36 % | 98 % / 81 % | 99 % / 98 % | 100 % / 99 % |
| 2024-H1 | 72 % / 33 % | 93 % / 79 % | 99 % / 93 % | 99 % / 99 % |
| 2024-H2 | 74 % / 33 % | 94 % / 81 % | 99 % / 94 % | 99 % / 99 % |

Bei 2.000 $ ist im ungünstigen Halbjahr nur gut ein Viertel der Auswahlmenge bei halbem Risiko kaufbar (2021-H2), bei 5.000 $ etwa drei Viertel.

### Tabelle 4: Mechanik Variante A, Abschnitt A, Kapitalansatz 5.000 $, Tagesbasis (Näherung, siehe unten)

Trades = Einstiege (jeder endet, spätestens als „Ende“). Ausstiege nach Grund. „Wechsel“ = Einstiege an späteren Terminen ÷ Zahl der späteren Termine (35 Termine, 1. Kauftermin 2018-07-24 mit 5 Einstiegen, 34 spätere).

**4a: mit Q, „unbekannt“ = Verkauf am nächsten Termin (Vorschlag, Hauptrechnung)**

| k | Risiko | Trades | Stop | Rang | Halal nicht erlaubt | Halal unbekannt | Ende | Kein Kurs | Wechsel je Termin | Quote Mittel (alle Tage) | Quote ab erstem Kauf |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2,5 | 1 % | 62 | 44 | 12 | 0 | 0 | 5 | 1 | 1,68 | 69,8 % | 70,4 % |
| 3,0 | 1 % | 59 | 38 | 14 | 0 | 1 | 5 | 1 | 1,59 | 63,8 % | 64,3 % |
| 3,5 | 1 % | 58 | 36 | 15 | 0 | 1 | 5 | 1 | 1,56 | 55,1 % | 55,6 % |
| 2,5 | 0,5 % dauerhaft | 62 | 44 | 12 | 0 | 0 | 5 | 1 | 1,68 | 36,2 % | 36,5 % |
| 3,0 | 0,5 % dauerhaft | 59 | 38 | 14 | 0 | 1 | 5 | 1 | 1,59 | 30,4 % | 30,6 % |
| 3,5 | 0,5 % dauerhaft | 57 | 35 | 15 | 0 | 1 | 5 | 1 | 1,53 | 25,4 % | 25,6 % |

**4b: mit Q, „unbekannt“ = Verkauf am nächsten Handelstag**

| k | Risiko | Trades | Stop | Rang | Halal nicht erlaubt | Halal unbekannt | Ende | Kein Kurs | Wechsel je Termin | Quote Mittel (alle Tage) | Quote ab erstem Kauf |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2,5 | 1 % | 63 | 44 | 12 | 0 | 1 | 5 | 1 | 1,71 | 69,4 % | 70,0 % |
| 3,0 | 1 % | 60 | 37 | 14 | 0 | 3 | 5 | 1 | 1,62 | 63,6 % | 64,1 % |
| 3,5 | 1 % | 59 | 35 | 15 | 0 | 3 | 5 | 1 | 1,59 | 54,4 % | 54,9 % |
| 2,5 | 0,5 % dauerhaft | 63 | 44 | 12 | 0 | 1 | 5 | 1 | 1,71 | 36,0 % | 36,3 % |
| 3,0 | 0,5 % dauerhaft | 60 | 37 | 14 | 0 | 3 | 5 | 1 | 1,62 | 30,2 % | 30,4 % |
| 3,5 | 0,5 % dauerhaft | 58 | 34 | 15 | 0 | 3 | 5 | 1 | 1,56 | 25,2 % | 25,4 % |

**4c: ohne Q (Rest gleich gewichtet), „unbekannt“ am Termin** (gilt nur, wenn Q entfiele)

| k | Risiko | Trades | Stop | Rang | Halal nicht erlaubt | Halal unbekannt | Ende | Kein Kurs | Wechsel je Termin | Quote Mittel (alle Tage) | Quote ab erstem Kauf |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2,5 | 1 % | 62 | 45 | 12 | 0 | 0 | 4 | 1 | 1,68 | 67,9 % | 68,5 % |
| 3,0 | 1 % | 57 | 38 | 13 | 0 | 0 | 5 | 1 | 1,53 | 64,6 % | 65,1 % |
| 3,5 | 1 % | 54 | 33 | 15 | 0 | 0 | 5 | 1 | 1,44 | 59,1 % | 59,6 % |
| 2,5 | 0,5 % dauerhaft | 62 | 45 | 12 | 0 | 0 | 4 | 1 | 1,68 | 38,6 % | 38,9 % |
| 3,0 | 0,5 % dauerhaft | 57 | 38 | 13 | 0 | 0 | 5 | 1 | 1,53 | 31,5 % | 31,8 % |
| 3,5 | 0,5 % dauerhaft | 54 | 33 | 15 | 0 | 0 | 5 | 1 | 1,44 | 26,7 % | 26,9 % |

(Die Variante „ohne Q, sofort“ steht in `stufe0-tabellen.md`: 62 / 59 / 54 Trades.)

Weitere Zähler (mit Q, 1 %, Vorschlag): 35 von 35 Terminen mit Kaufversuch, 0 Termine ohne Kandidat, nach jedem Kauftermin alle 5 Plätze belegt, 1 Mal nicht bezahlbar (bei 3,5 / halbes Risiko 3), 0 bis 1 Käufe aus Rang 6 bis 10, 5 bis 6 Mal Kauf nach Stop gesperrt (Rang 6 bis 10), Q fehlt bei 395 von 2.737 Ranglistenplätzen (14,4 %, neutraler Wert 0,5).

### Tabelle 5: Vergleich mit den Mindestzahlen (mit Q, „unbekannt“ am Termin)

| k | Risiko | Trades | F1 ≥ 59 | linear auf 36 Monate (× 36 ÷ 17,45) | 5 + 71 × Wechsel | ≥ 120 (beide Wege) | je 6 Monate (5 + 11 × Wechsel) | 1.4: ≥ 15 je Fenster |
|---|---|---|---|---|---|---|---|---|
| 2,5 | 1 % | 62 | ja | 128 | 124 | ja | 23,4 | ja |
| 3,0 | 1 % | 59 | ja | 122 | 118 | nein (118) | 22,5 | ja |
| 3,5 | 1 % | 58 | nein | 120 | 116 | nein | 22,1 | ja |
| 2,5 | 0,5 % | 62 | ja | 128 | 124 | ja | 23,4 | ja |
| 3,0 | 0,5 % | 59 | ja | 122 | 118 | nein (118) | 22,5 | ja |
| 3,5 | 0,5 % | 57 | nein | 118 | 114 | nein | 21,8 | ja |

Die Hochrechnung auf 36 Monate und auf 6 Monate ist eine Rechnung aus der Rate in Abschnitt A, kein Test.

### Tabelle 6: Übergänge des Halal-Status bei erlaubten Mitgliedern (reine Datenzählung)

| Jahr | erlaubte Aktien-Handelstage | erlaubt → unbekannt | erlaubt → nicht erlaubt | unbekannt → wieder erlaubt |
|---|---|---|---|---|
| 2018 (ab 07-19) | 7.836 | 3 | 3 | 0 |
| 2019 | 20.950 | 38 | 12 | 13 |
| 2020 | 18.663 | 34 | 18 | 28 |
| 2021 | 19.868 | 36 | 6 | 28 |
| 2022 | 17.485 | 40 | 7 | 30 |
| 2023 | 18.198 | 37 | 8 | 30 |
| 2024 | 18.374 | 34 | 8 | 28 |

Dauer der beendeten Unbekannt-Episoden (Handelstage): bis 15: 21, 16 bis 60: 16, über 60: 120.

## Was gebaut wurde und wie es gerechnet ist

- `tradingbot/stufe0.py`: Terminlogik, Q-Extraktion, Auswahlmenge, Merkmale (M, V, Prozentrang), Bezahlbarkeit, Zähl-Mechanik. Nutzt `strategie_indikatoren.atr`, `zeit`, `risiko.Kalender`, `halal.HalalHistorie`, `zm_halal.laden`. Neue Dateien, keine vorhandene geändert.
- `stufe0_zaehlung.py` (Lauf, ein Prozess, rund 2 Minuten), `stufe0_tabellen.py` (Tabellen), `tests/test_stufe0.py` (30 Tests).
- Ausgaben unter `D:\Firma\trading-daten\sp500\stufe0\`: `stufe0-ergebnis.json` (alle Zahlen, je Termin), `stufe0-tabellen.md`, `q-tabelle.json` (Q je 10-K, Kennzahl, kein Ergebnis), `pruefsummen-vorher.txt` / `-nachher.txt`, `pytest-voll.txt`.
- **Start:** `D:\Programme\python312\python.exe bereiche\trading\bot\stufe0_zaehlung.py`, danach `stufe0_tabellen.py`.

**Terminlogik:** K = erster Handelstag ab dem 6. bzw. 16. Handelstag des Monats (Basistag und die 4 folgenden = 5 Kandidaten), an dem weder K noch der Handelstag nach K ein FOMC-, CPI- oder Arbeitsmarkttermin ist, soweit am Ende von K-1 bekannt (`Kalender._bekannt`, unangekündigte Termine zählen erst ab Bekanntgabe). Rangliste Schluss K-2 (Verkäufe K-1 zur Eröffnung), Rangliste Schluss K-1 (Käufe K zur Eröffnung). Ich lese „binnen 5 Handelstagen“ als 5 Kandidaten (Basistag plus 4); mit 6 Kandidaten entfielen ebenfalls keine (heute 0 entfallen).

**Q:** Bruttogewinn ÷ Bilanzsumme aus dem letzten Formular genau „10-K“ (keine 10-K/A, die sind spätere Korrekturen). Es zählen nur Fakten derselben Einreichung (`accn`) mit Jahresdauer 350 bis 380 Tage und demselben Periodenende wie die Bilanzsumme. Ersatz Umsatz − Umsatzkosten nur, wenn beide in derselben Einreichung stehen. Gültig ab dem Handelstag nach der Einreichung, höchstens 460 Tage alt, **gemessen ab Einreichungsdatum** (Alternative ab Periodenende steht in Tabelle 2, kein Unterschied über 0,4 Punkte). Fällt der letzte 10-K aus, gibt es kein Zurückgreifen auf einen älteren.

**Merkmale:** M = C[D−21] ÷ C[D−252] − 1, V = Standardabweichung der log-Renditen über 126 Tage, Punktzahl (Rang M + Rang Q + Rang −V) ÷ 3. Prozentränge nur innerhalb der Auswahlmenge (Q nur unter den Aktien mit Q, fehlendes Q = 0,5), Gleichstand mittlerer Rang, bei Punktgleichheit höherer Umsatz. Kurse zum Stichtag nur mit Splits, deren Ex-Datum bis dahin erreicht war (Test).

## Näherungen und Grenzen (bitte so lesen)

1. **Tagesbasis, kein neues Füllmodell:** Kauf und Verkauf zur Eröffnung, Stop gilt als ausgelöst, wenn Tagestief ≤ Stop (auch am Einstiegstag). Keine Gebühren, keine Slippage, kein Teilfüllung. Nur für die Zählung. Der Stop wird an jedem Termin (Schluss K-1) auf max(alter Stop, Schluss − k × ATR) angehoben, so hat es das Konzept vorgesehen; das erhöht die Stop-Zahl.
2. **Fester Kapitalansatz 5.000 $:** Kein Kontostand, kein Mitwachsen. Positionsgröße = min(Risiko ÷ (k × ATR), 20 % ÷ Kurs, Barbestand ÷ Kurs), Barbestand = 5.000 − Summe der Einstandskosten. Die Quote ist Einstandswert ÷ 5.000 und enthält keine Kursgewinne.
3. **Halbierung nach 7,5 % Rückgang nicht gerechnet** (bräuchte einen Kontostand). Statt dessen Ober- und Untergrenze (1 % bzw. dauerhaft 0,5 %). Die Zahl der Tage in Halbierung aus Konzept 8.6 fehlt deshalb.
4. **Nicht abgebildet:** Grenze 0,5 % des Tagesvolumens (bei ≥ 10 Mio. $ Umsatz und Positionen unter 1.000 $ ohne Wirkung), getrennte Summenrisiko-Prüfung (5 × 1 % = 5 % erreicht die Grenze nie), Haltedauer-Regeln des Risiko-Moduls.
5. **Rang-Ausstieg** umfasst auch Aktien, die aus anderen Gründen die Auswahlmenge verlassen (Index-Austritt, Umsatz, Kurs unter 5 $). Zusätzlich gibt es den Grund „Kein Kurs“ (5 Handelstage ohne Balken, Regel der Zeitmaschine), 1 Fall in jeder Rechnung. Er gehört nicht zu den fünf verlangten Gründen und steht deshalb extra.
6. **Daten:** Mitgliederliste aus Wikipedia (Fehlergrenze ±1 Handelstag, siehe SP500-Bericht), 720 von 727 Symbolen haben Kurse bis 2024. 17 umbenannte Symbole fehlen vor dem Wechsel (0,4 % der Mitglieder-Tage im Zeitraum), das verkleinert die Auswahlmenge leicht. Q und Halal beruhen auf demselben EDGAR-Bestand, Halal-Regeln unverändert.
7. **Zufall und Stichprobe:** Eine Zählung auf 17 Monaten mit 59 bis 63 Trades. Dass k = 3,0 genau die 59 erreicht, ist keine Reserve. Kleine Änderungen (zum Beispiel 6 statt 5 Kandidaten für Termine) könnten es kippen. Ich habe das nicht ausprobiert, weil es Nachjustieren wäre.
8. **Zähler „halal_unbekannt_vor_termin_erledigt“** zählt jede Rückkehr zu „erlaubt“ gehaltener Aktien, auch nach einem Verkauf aus anderem Grund nicht (die Episode wird dann beendet und nicht mitgezählt).

## Abweichungen vom Konzept

- Beginn der Termine: Ich zähle Termine ab dem ersten erlaubten Tag (Halal-Daten ab 2018-07-19). Der Termin 2018-07-10 (N = 0) ist ausgewiesen, aber nicht eingerechnet. Mit ihm wäre das Minimum 0, die Regel 1b ebenfalls nicht bestanden.
- „Kein Kurs“ als zusätzlicher Ausstiegsgrund (Punkt 5).
- Beim Mittelwert der Quote nehme ich als Hauptwert alle Tage des Fensters (Fenster startet mit Bargeld, Konzept Abschnitt 5), „ab erstem Kauf“ steht daneben. Der Unterschied ist unter 1 Punkt.
- Q-Rang nur unter den Aktien mit Q (Auslegung von „Prozentrang innerhalb der Auswahlmenge“).

## Sicherung

- Prüfsummen vorher/nachher **gleich** (Dateien in `stufe0\`): `varianten-register.json`, `strategie_varianten.py`, `konstanten.py`, `halal.py`, `halal-historie.json` (alt und SP500), beide `kurse.sqlite` (nur lesend geöffnet), `mitglieder.json`, `terminkalender.json`, `halal-bau-sp500.json`.
- Tresor: `lade_kurse` weigert sich, Daten nach 2024-12-31 zu laden (Test). Mechanik weigert sich außerhalb von Abschnitt A (Test).
- Kein Schlüssel gelesen oder ausgegeben, kein Netz, keine SEC- oder Alpaca-Abrufe, nichts gelöscht oder committet.
- Tests: `tests/test_stufe0.py`, 30 Tests (Termine mit Verschiebung, Entfallen und unangekündigten Terminen, Q aus derselben Einreichung ohne spätere Korrekturen und ohne 10-K/A, Gültigkeit ab Folgetag und 460 Tage, Zeitreise-Test, Prozentrang, Splits nur bis Stichtag, Auswahlmenge, Haltepuffer, Abbauregel „nicht erlaubt“ gegen „unbekannt“ mit beiden Regeln, Kauf nach Stop nur mit Rang 1 bis 5, höchstens 5 Plätze, kein Feld mit Rendite im Ergebnis, Schutz gegen andere Zeiträume).
- Volle Suite: `pytest_lauf.py -q` -> **542 passed in 268,79 s** (512 vorher + 30 neu), Ausgabe in `stufe0\pytest-voll.txt`.

## Was der risiko-manager prüfen soll

1. Regel 1b: zählt der Anlauf-Termin 2018-07-24 (N = 7) nach dem Wortlaut? Und die Abgrenzung 1a/1b für künftige Fenster ab 2020.
2. Die Auslegung der Quote (Obergrenze und Untergrenze) und ob Stufe 0 damit „durch“ ist.
3. Q-Extraktion: Stichprobe von 10 Aktien gegen die Originalberichte (Bruttogewinn und Bilanzsumme der gewählten Einreichung), besonders Aktien mit Ersatzformel und die 24 „kein 10-K“-Fälle.
4. Terminlogik: Auslegung „5 Kandidaten“ und die Rolle der unangekündigten Termine.
5. Dass die Zählung keine Rendite enthält (Ergebnisdatei und Tests).
6. Haruns offene Frage zu „unbekannt“ mit den Zahlen oben.
