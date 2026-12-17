# Halal-ETFs für Deutschland und weltweite Halal-Daten (Stand 2026-12-17)

## Kernergebnis für Harun
- Es gibt kaufbare Halal-ETFs (UCITS) mit deutscher Börsenzulassung. Der größte und älteste ist der iShares MSCI World Islamic (Kosten 0,30 % im Jahr, seit 2007, ca. 1,4 Mrd. EUR). Der iShares MSCI USA Islamic (0,30 %, seit 2007) passt am besten zu unserem US-Bot.
- Ein Fonds auf den S&P 500 Shariah ist neu (Wahed, Start 13.1.2026, 0,49 %), aber nur in London gelistet, hat keine Historie und ist für uns kein Vergleichsmaßstab.
- Die Halal-Regeln dieser ETFs (MSCI) sind nicht dieselben wie bei SPUS oder bei uns (AAOIFI): Unser Bot und der ETF dürften teils andere Aktien erlaubt sehen. Der Vergleich ist trotzdem fair genug.
- Weltweite Aktien im Backtest ab 2016 ohne Blick in die Zukunft: Das geht sauber nur mit bezahlten Daten. Zoya und Musaffa bieten nach keiner gefundenen Quelle alte Einstufungen an, wir müssten selbst rechnen.
- Kostenlos lassen sich nur US-gelistete Auslandsfirmen (20-F/40-F) über SEC EDGAR prüfen. Bei IFRS-Firmen gibt es diese Daten erst ab dem Geschäftsjahr 2017, und viele Angaben (Zinsertrag, Zinsanlagen) sind schlecht auswertbar.
- Kostenlose Listen der S&P-500-Mitglieder von früher gibt es (GitHub), mit Fehlern. Für den S&P 1500 habe ich keine kostenlose Quelle gefunden.

## Empfehlung
1. **Messlatte:** Hauptvergleich iShares MSCI USA Islamic (IE00B296QM64) und zusätzlich MSCI World Islamic (IE00B27YCN58). Beide mit ihrer echten Rendite nach Kosten (Gesamtrendite, Index minus 0,30 %). SPUS bleibt als rechnerische Nebenlatte. Begründung: Beide sind belegt für deutsche Börsen gelistet, 19 Jahre Historie. Vorher klären (Rechtsfrage/Praxis für Harun): ob sein Broker den ETF wirklich anbietet (justETF warnt pauschal "may not be eligible in your country").
2. **Weltweit:** Erst einmal nicht ausbauen. Zuerst zeigen, dass der Bot im US-Universum den Vergleichsmaßstab schlägt. Falls später doch: EODHD "All-in-One" (ca. 100 EUR/Monat) liefert Kurse und Bilanzen mit `filing_date` für Nicht-US ab 2000, aber Qualität der Nicht-US-Bilanzdaten ungeprüft. Vor einem Kauf ein Gratis-Stichprobentest (siehe Teil B, Nr. 6). Zoya Advanced (115-139 $/Monat) nur als Zweitmeinung für die Gegenwart, nicht als Historie.

---

## Teil A: Halal-ETFs mit UCITS-Zulassung (Deutschland)

Quellen: justETF Seite "The best Sharia-compliant ETFs" (Tabelle Fonds Stand 16.12.2026, Renditen Stand 30.11.2026, EUR, inkl. Ausschüttungen) https://www.justetf.com/en-de/how-to/invest-islamic.html ; justETF-Profile je ISIN (ohne eigenes Datum, Daten Stand 30.10.2026); BlackRock-Produktseite https://www.blackrock.com/ch/individual/en/products/251394/ishares-msci-world-islamic-ucits-etf . Alle [belegt], außer wo markiert.

| ETF | ISIN | Index | TER | Auflage | Größe (Mio. EUR) | Ausschüttung | Börsen (DE) |
|---|---|---|---|---|---|---|---|
| iShares MSCI World Islamic | IE00B27YCN58 | MSCI World Islamic | 0,30 % | 7.12.2007 | 1.448 (andere Quelle 1.562, anderes Datum) | ausschüttend, halbjährlich | Xetra, gettex, Stuttgart (IUSD) |
| iShares MSCI USA Islamic | IE00B296QM64 | MSCI USA Islamic | 0,30 % | 7.12.2007 | 585 | ausschüttend, halbjährlich | gettex, Stuttgart (IUSF); Xetra nicht gelistet laut justETF |
| iShares MSCI EM Islamic | IE00B27YCP72 | MSCI Emerging Markets Islamic | 0,35 % | 7.12.2007 | 708 | ausschüttend | gettex, Stuttgart (IUSE) |
| HSBC MSCI World Islamic Screened | IE000X9FTI22 | MSCI World Islamic Universal Screened Select | 0,30 % | 30.11.2022 | 151 (justETF-Profil) | thesaurierend | Euronext Paris, London, SIX; keine DE-Börse genannt |
| Saturna Al-Kawthar Global Focused Equity | IE00BMYMHS24 | laut justETF nicht benannt (aktiv gemanagt, Vermutung) | 0,75 % | nicht ermittelt | 18 | thesaurierend | nicht geprüft |
| Wahed S&P 500 Shariah | IE000QF8TEK7 | S&P 500 Shariah (plus eigene Zusatzprüfung, "aktiv") | 0,49 % | 13.1.2026 | ca. 111 | thesaurierend | nur London (USD, SPWI) |

Replikation: iShares World Islamic voll physisch, USA Islamic physisch per Optimierung [belegt, justETF]. Fondswährung/Handelswährung EUR an deutschen Börsen.

**Renditen in EUR, Kalenderjahr (justETF, Stand 30.11.2026)**
| ETF | 2022 | 2023 | 2024 | 2025 | 2026 bis 30.11. |
|---|---|---|---|---|---|
| MSCI World Islamic | -6,30 % | 18,66 % | 11,95 % | 5,69 % | 21,03 % |
| MSCI USA Islamic | -6,18 % | 20,58 % | 15,82 % | 2,89 % | 24,20 % |
| MSCI EM Islamic | -17,91 % | 9,77 % | -2,06 % | 32,08 % | 35,36 % |
| Saturna | -17,11 % | 18,55 % | 19,73 % | 4,55 % | 8,41 % |
| HSBC World Islamic (nur Profil) | - | 21,59 % | 12,66 % | 7,01 % | nicht erfasst |
Wahed S&P 500 Shariah: nur seit Auflage +11,60 % (Datum der Zahl unbekannt, justETF), keine Kalenderjahre.

**World Islamic in USD, 2016 bis 2025 (BlackRock-Seite, Fonds / Index):** 2016 7,4/7,7 ; 2017 19,1/19,5 ; 2018 -9,4/-9,1 ; 2019 22,0/22,5 ; 2020 8,0/8,3 ; 2021 21,5/22,0 ; 2022 -11,8/-11,7 ; 2023 22,9/22,8 ; 2024 5,3/5,4 ; 2025 19,5/19,7 [belegt]. Das deckt den Backtestzeitraum 2016 ff. ab (USD, nicht EUR). Eine Reihe für USA Islamic 2016-2021 habe ich nicht abgerufen; BlackRock-Produktseite 251395-Nummer nicht geprüft.

**Hinweise**
- Die BlackRock-Seite meldet: "Am 15. Dezember 2026 wird eine Börsenlinie dieses Fonds delistet" (welche, steht nicht auf der Seite, Aktionärsbrief nicht eingesehen). Auf der Seite stehen LSE (2 Linien), Xetra, SIX. Ob Xetra betroffen ist, **offen**; vor einem Kauf beim Broker prüfen. Heute ist der 17.12., die Delistung wäre also schon durch, justETF listet Xetra noch.
- KID (Basisinformationsblatt): auf keiner der geprüften Seiten ausgewiesen. Für UCITS-ETFs gilt die KID-Pflicht normalerweise erfüllt, aber hier **nicht belegt**. [Vermutung]
- Screening-Standard: MSCI Islamic Index Series, nicht AAOIFI. Eine Suchtreffer-Zusammenfassung nennt Schulden/Gesamtvermögen 33,33 %, Zinsertrag als verbotene Einnahme in der Geschäftsfeldprüfung (5 %) und Diskussion über Pufferwerte (70 %); aktuelle Werte **nicht bestätigt**, das PDF https://www.msci.com/indexes/documents/methodology/2_MSCI_Islamic_Index_Series_Methodology_20241030.pdf war per Abruf nicht lesbar (Binärdaten). [teilweise] Wichtig: MSCI misst Schulden am Gesamtvermögen, AAOIFI (Standard in `STANDARD.md`) an der Marktkapitalisierung. Ergebnis: Die Aktienlisten unterscheiden sich.
- Steuer (Teilfreistellung, Vorabpauschale, Ausschüttungsbehandlung): **Rechtsfrage für Harun**.
- Frühere Liquidation: DWS legte 2008 einen S&P-500-Shariah-Fonds auf und löste ihn später auf (ETF Stream, Datum nicht genannt) https://www.etfexpress.com/2026/01/19/wahed-launches-shariah-ucits-etfs/ [teilweise]. Fonds können also verschwinden.
- Wahed-Pressemitteilung vom 19.1.2026; die Ankündigung nennt auch einen Dow-Jones-Islamic-World-Fonds, den ich nicht geprüft habe.
- Nicht gefunden: ein UCITS-ETF auf S&P 500 Shariah mit deutscher Börsennotierung außer Wahed (London). Suche war einmalig, keine Gewähr.

---

## Teil B: Weltweite Halal-Aktien, Datenquellen

Anforderung: Tageskurse und historische Fundamentaldaten mit Veröffentlichungsdatum ab 2016, damit kein Blick in die Zukunft entsteht. Kein Anbieter wurde von mir mit echten Abrufen getestet, alles sind Angaben der Anbieter oder Suchergebnisse.

### Quellenübersicht
| Quelle | Kosten | Abdeckung | Historie | Zeitpunktgerecht (Veröffentlichungsdatum)? | Lizenz Privat-Bot | Status |
|---|---|---|---|---|---|---|
| EODHD Fundamentals Data Feed (https://eodhd.com/pricing, https://eodhd.com/financial-apis/stock-etfs-fundamental-data-feeds) | 59,99 EUR/Monat (49,99 jährlich); All-in-One (Kurse+Fundamentals) 99,99 EUR/Monat | "global stocks", US, UK, EU, Asien (CODE.EXCHANGE) | US ab 1985, Nicht-US meist ab 2000 | Jedes Quartal/Jahr hat `date` und `filing_date`; Umgang mit nachträglichen Korrekturen **nicht dokumentiert** | Personal-Plan existiert, Bedingungen für automatisierte Bots nicht gelesen | [teilweise] |
| EODHD Kurse "All World" | ca. 17,99 bis 19,99 USD/EUR im Monat (Drittseiten, widersprüchlich) | 60+ bis 70+ Börsen | je nach Markt bis 30+ Jahre | Kurse ohne Problem, aber Delisting-Abdeckung (Survivorship) unklar | personal use | [teilweise] |
| FMP Financial Modeling Prep (https://site.financialmodelingprep.com/api/pricing-md, per Suchausschnitt; Direktabruf 403) | Starter 29, Premium 69, Ultimate 139 $/Monat (Drittseiten teils andere Werte) | Starter US; Ultimate "Global" | Premium 30+ Jahre | Filing-/Accepted-Date: im Suchergebnis **nicht bestätigt**; FMP warnt selbst, dass heutige Abfragen spätere Meldungen enthalten können | nicht geprüft | [teilweise] |
| Massive (ex Polygon) | siehe t0-recherche | nur US | | filing_date dokumentiert (Knowledge Base) | Privat | nur US |
| LSEG Point-in-Time, S&P Compustat, Bloomberg | nicht öffentlich, Unternehmenspreise | global | LSEG PIT: ab 1997 für Nicht-US; Compustat PIT ab 1987, Änderungsdaten nur Nordamerika | ja, das ist ihr Zweck | Firmenverträge | [teilweise], für uns unbezahlbar [Vermutung] |
| SEC EDGAR companyfacts (https://www.sec.gov/search-filings/edgar-application-programming-interfaces, Seite Stand 8.4.2025) | 0 EUR, kein Schlüssel | nur Firmen mit SEC-Meldung | je nach Firma | Meldedatum je Fakt im Datensatz (Felder `filed`, `form` aus Allgemeinwissen, auf SEC-Seite nicht beschrieben) | frei, SEC-Nutzungsregeln | [belegt] Abruf, [Vermutung] Felder |

Offen: Sharadar, Tiingo, Intrinio: Suche lieferte nichts Brauchbares, nicht bewertet. Yahoo/yfinance: nicht bewertet (keine Lizenz für Bots, Vermutung).

### Zoya und Musaffa: historische Halal-Einstufungen?
- **Zoya** (https://zoya.finance/api, kein Datum, Footer "2023"): Basic 39 $ (32 $ jährlich) nur US; Advanced 139 $ (115 $ jährlich) mit Umsatz-/Finanzkennzahlen und 20+ Märkten; Commercial ab 399 $. **Historische Einstufungen werden nirgends erwähnt.** Die Hilfeseite https://help.zoya.finance/en/articles/4189811-how-often-are-the-shariah-compliance-reports-updated sagt: Daten täglich, Berichte US mindestens quartalsweise, Nicht-US nur halb- oder jährlich. Eine Anfrage an Zoya (nur mit Freigabe) wäre nötig. Ergebnis: **keine belegte Historie** [belegt als Lücke]. Lizenz "Personal Use", Bot-Nutzung nicht geklärt.
- **Musaffa** (https://api.musaffa.com, Doku Stand 9.6.2023): Endpunkt liefert Status (Halal/Not Halal/Doubtful/Not Covered) und Rang 0-5, kein Hinweis auf historische Abfrage. Preis auf Anfrage. "Shariah Compliance History" auf der Preisseite ist ein Tageskontingent für Analystenanfragen, keine Datenreihe. [teilweise]
- Folge: Ein Backtest 2016 ff. braucht **eigene Berechnung** aus zeitpunktgerechten Bilanzdaten. Dafür muss zusätzlich die Marktkapitalisierung (ggf. 36-Monats-Schnitt, siehe t0-recherche Abschnitt 6) aus Kursen gerechnet werden.

### SEC EDGAR für Auslandsfirmen mit US-Notierung
- XBRL-APIs enthalten laut SEC 20-F, 40-F, 6-K. Foreign Private Issuers mit IFRS müssen XBRL erst für Geschäftsjahre ab 15.12.2017 liefern (SEC-Regel 33-10320, https://www.sec.gov/rule-release/33-10320). Der Namensraum ist `ifrs-full`. [belegt]
- Folge: IFRS-Firmen (z. B. europäische ADRs) haben vor 2018 **keine** strukturierten Daten. Für einen Test ab 2016 sind sie bis ca. 2018 nicht abgedeckt. Firmen mit US-GAAP im 20-F sind früher dabei [Vermutung, nicht geprüft].
- Umfang: 526 Meldende mit Geschäftsjahr 2020 in der SEC-Analyse zu Inline-XBRL (nicht nur IFRS, Aussage zur Gesamtzahl unklar) https://www.sec.gov/structureddata/ifrs_trends_2019 [teilweise]. Das ist ein Bruchteil der Weltbörsen; Japan/Europa-Titel ohne US-Notierung fehlen ganz.
- Datenqualität: 42 % Benutzerdefinierte-Tags (Angaben mit Notizen), 21 % in den Hauptberichten (2022). Zinsertrag, Zinsanlagen, verzinsliche Schulden stehen oft in eigenen Tags oder Notizen. Sie lassen sich daher **nicht zuverlässig automatisch** lesen. [belegt für Tag-Raten, Folgerung ist Vermutung]
- Fazit: kostenlos nutzbar als Zusatzprüfung für einige Hundert US-notierte Auslandsfirmen, aber nicht als Grundlage für ein weltweites Universum.

### Historische Indexzugehörigkeit (kostenlos / günstig)
| Quelle | Inhalt | Datum | Qualität |
|---|---|---|---|
| https://github.com/fja05680/sp500 (MIT) | S&P 500 ab 1996; 1996-2019 aus Datei zum Buch "Trading Evolved", danach selbst aus Wikipedia ergänzt | Zahlen Stand 5.5.2021, Pflege "alle paar Monate" | Autor rät, erst ab 2001 zu starten; Fehler, Ticker-Wechsel, keine Kurse [belegt, Autoraussagen] |
| https://github.com/hanshof/sp500_constituents (MIT) | S&P 500 ab 2.1.1996 bis heute, Datei je Datum | Stand unbekannt | Herkunft des Verlaufs undokumentiert [teilweise] |
| Wikipedia "Selected changes" | Änderungsliste | laufend | unvollständig laut fja05680 |
| FirstRate Data https://firstratedata.com/fundamental-data/sp500-index-components/ | S&P 500 ab Januar 2000, CSV/API | ca. 60 $ pro Monat für Updates; Einmalpreis nicht genannt | S&P 1500 nicht erwähnt; Lizenz nicht gelesen |
| Norgate Data https://norgatedata.com/stockmarketpackages.php | historische Indexmitglieder in höherem Tarif, S&P 1500-Indizes laut Drittquelle erwähnt | Diamond ca. 787,50 USD/12 Monate (Spaltenzuordnung unsicher) | keine Listen zum Herunterladen, nur über Software; Zugang endet mit Abo [teilweise] |
| Siblis Research (https://siblisresearch.com/data/historical-component-changes/) | Änderungen S&P 500 | nicht geöffnet | nicht bewertet |
| **S&P 1500 kostenlos** | **keine Quelle gefunden** | | offen |

### Wie weit reicht das für den Backtest "weltweit, ab 2016"?
1. Kursdaten weltweit: ja, für wenig Geld (EODHD), aber Survivorship-Frage (gelöschte Firmen) offen.
2. Zeitpunktgerechte Bilanzen Nicht-US: nur EODHD (`filing_date`), Qualität offen; Alternative nur Profi-Anbieter.
3. Halal-Status historisch: nur Eigenrechnung. Für Nicht-US kommt hinzu: Zinsertrag und zinstragende Einlagen stehen oft nicht als Standardfeld bereit [Vermutung]. Das Risiko von Fehleinstufungen ist hoch, deshalb eher weglassen als raten.
4. Währungen, Handelszeiten (Europa/Asien) und Broker-Zugang sind ein eigenes Kapitel (nicht Teil dieses Auftrags). Zum Beispiel ist der 15:30-bis-22:00-Uhr-Daytrading-Rahmen nur US.

### Kleinster Test vor einem Kauf (Vorschlag)
5. Offen als Rechtsfrage/Freigabe: Gratis-Tarife nutzen (EODHD Free: 1 Jahr Historie, begrenzt; SEC EDGAR komplett frei).
6. Mit EDGAR 10 bis 20 Auslandsfirmen aus 20-F (z. B. 5 US-GAAP, 5 IFRS) abrufen und prüfen, ob Schulden, Zinsertrag, Zinsanlagen sauber gefunden werden. Ergebnis zeigt, ob eigene Halal-Rechnung für Auslandsfirmen überhaupt machbar ist, ohne etwas zu bezahlen.

## Lücken
- Primärtext MSCI-Methodik nicht lesbar; MSCI-Schwellen nicht bestätigt.
- FMP-Direktseite 403; EODHD-Lizenzbedingungen und Restatement-Verhalten nicht gelesen.
- Auflagedatum des Saturna-ETF, KID-Status aller Fonds, Xetra-Delistung ab 15.12.2026 offen.
- Zoya-Entwicklerdoku (developer.zoya.finance/docs) nicht geprüft; Historie bleibt "nicht belegt".

## Quellenqualität für das Gedächtnis
Gut: justETF-Profile und Übersichtsseite (Tabelle mit Datum 16.12./30.11.2026), BlackRock-Produktseite, zoya.finance/api, sec.gov API-Seite, GitHub-READMEs, eodhd.com Doku. Schlecht: FMP-Seiten (403), MSCI-PDF (nicht lesbar per WebFetch), Preisaggregatoren (widersprüchlich).
