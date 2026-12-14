# T0-Recherche Trading: halal-gefilterter Daytrading-Bot, US-Börse, Wohnsitz Deutschland

Stand: 2026-12-14 (alle Abrufdaten 2026-12-14). Rechercheur. Keine Konten angelegt, niemand kontaktiert.
Kennzeichnung: **[belegt]** = Quelle gelesen. **[teilweise]** = Quelle nur über Suchergebnis-Zusammenfassung oder Anbieter-Eigenangabe. **[Vermutung]** = eigene Ableitung oder keine Quelle. **[Rechtsfrage für Harun]** = nicht bewertet.
Hinweis: Mehrere IBKR-Hilfeseiten lieferten beim Abruf HTTP 403. Dort stützen sich Angaben auf Suchausschnitte und sind als [teilweise] markiert.

## 0. Kernergebnis
1. Der realistischste Weg ist ein **Cash-Konto bei Interactive Brokers (IBKR, EU-Einheit)** mit API (TWS/IB Gateway), Paper-Konto und Mindesteinlage 0. Alpaca ist für DE-Privatkunden direkt nicht eindeutig belegt (siehe 2).
2. Die PDT-Regel (25.000 $) ist seit 4.6.2026 durch ein neues Intraday-Margin-Modell ersetzt, spielt bei einem Cash-Konto ohnehin keine Rolle. Die Grenze setzt bei kleinem Kapital die **Abwicklung T+1**: jeder Euro kann praktisch nur einmal pro Tag umschlagen.
3. **Ehrliche Einordnung:** Die Studienlage zeigt, dass die große Mehrheit der Privat-Daytrader nach Kosten verliert. Die Benchmark (Halal-ETF kaufen und halten) ist für Daytrading schwer zu schlagen. Das ist kein Beleg gegen den Versuch, aber gegen die Erwartung eines sicheren Gewinns.
4. Kosten des empfohlenen Wegs (Schätzung): Marktdaten 0 bis ca. 4,50 $/Monat (IBKR), Halal-Screening eigene Berechnung 0 $ oder Zoya API Personal ab 39 $/Monat (32 $/Monat bei Jahreszahlung). Backtest-Historie: Alpaca Basic kostenlos (nur IEX) oder Massive (ex Polygon) ab 199 $/Monat für Stocks Advanced.

## 1. Markt und Handelszeiten (MEZ/MESZ)
- Reguläre Handelszeit NYSE und Nasdaq: 9:30 bis 16:00 Uhr New York. Nasdaq: Pre-Market 4:00 bis 9:30, After-Hours 16:00 bis 20:00 New York. [belegt] https://www.nasdaq.com/docs/nasdaq-global-trading-hours-faqs , https://www.schwab.com/stocks/extended-hours-trading
- NYSE-Pre-Market-Beginn: Quellen widersprechen sich (4:00 vs. 6:30 vs. 7:00 New York), After-Hours läuft je nach NYSE-Plattform (z. B. NYSE Arca). Nicht abschließend geklärt. [teilweise] https://www.chase.com/personal/investments/learning-and-insights/article/stock-market-hours-holidays-extended-trading , https://fidelity.com/learning-center/smart-money/stock-market-hours
- Umrechnung (eigene Rechnung, Zeitzonen-Differenz New York minus 6 Stunden zu MEZ bei gleichem Sommer-/Winterzeit-Stand) [Vermutung, rechnerisch sicher]:
  - Regulär: 15:30 bis 22:00 MEZ/MESZ. Pre-Market 10:00 bis 15:30. After-Hours 22:00 bis 02:00.
  - **Lücken**: USA stellt am 2. Sonntag im März um, Europa am letzten Sonntag im März. USA stellt am 1. Sonntag im November um, Europa am letzten Sonntag im Oktober. In diesen Wochen beträgt die Differenz nur 5 Stunden: regulär 14:30 bis 21:00 MEZ/MESZ.
  - Konkret 2027: 14. bis 27. März 2027 und 31. Oktober bis 6. November 2027 (Rückumstellung USA erst 7.11.2027). Datumsregel aus den bekannten Umstellungsregeln abgeleitet, nicht aus Quelle abgerufen.
- Der Bot muss Zeiten in der Zeitzone America/New_York rechnen, nicht in MEZ. Feiertage der US-Börsen separat führen. [Vermutung / Empfehlung]
- Für Harun: Handelszeit endet 22:00 (oder 21:00) Uhr abends. Ein Bot läuft nur, wenn der PC dann an ist (offene Frage in der ROADMAP).

## 2. Broker mit API für Wohnsitz Deutschland

### Interactive Brokers (IBKR), EU-Einheit Irland
- Provision US-Aktien: **Fixed 0,005 $/Aktie, mindestens 1,00 $/Order, maximal 1 % des Handelswerts. Tiered 0,0005 bis 0,0035 $/Aktie**, gedeckelt bei 0,5 % des Handelswerts, plus Börsen- und Aufsichtsgebühren. Direkt geleitete API-Orders (directed API) können nicht die Tiered-Struktur nutzen, SmartRouted ja. [teilweise, Suchausschnitt der IBKR-Seiten, Ireland-Seite lieferte 403] https://investors.interactivebrokers.com/en/pricing/commissions-stocks.php
- Mindesteinlage 0 $ für IBKR Pro und Lite (Seite nennt zusätzlich einen 10.000-$-Vorab-Betrag, dessen Geltung unklar ist). [teilweise] https://cdcdyn.interactivebrokers.com/en/index.php?f=4969
- IBKR Lite (provisionsfrei) ist laut Seite auf Kunden aus USA und Singapur begrenzt, kein DE-Beleg. [teilweise]
- Währungsumtausch EUR/USD: manuell über IDEALPRO 0,20 Basispunkte (0,002 %) des Betrags, Minimum 2 $ (eine IBKR-PDF nennt 2,50 $, ungeklärt). Automatische Umrechnung: IBKR schlägt typischerweise 0,03 % auf den Kurs auf. IDEALPRO-Mindestorder 25.000 $, kleinere Beträge laufen über Odd-Lot. [teilweise] https://www.interactivebrokers.com/en/pricing/commissions-spot-currencies.php?re=europe
- Marktdaten (Nicht-Profi): NYSE (Netz A), AMEX (B), Nasdaq (C) je 1,50 $/Monat, alle drei 4,50 $/Monat; kostenlose Echtzeit-Streams von Cboe One und IEX (nicht konsolidiert). Gebühren entfallen, wenn Provisionsschwelle erreicht wird. Gilt als US-Preisliste, Ireland-Seite nicht geprüft. [teilweise] https://ibkb.interactivebrokers.com/fr/node/2840 , https://www.interactivebrokers.com/support/faq/content/1136177958
- API: TWS API und IB Gateway (Java-Programm, muss laufen), Python-Bibliothek `ib_async`, Paper-Trading-Konten mit "minimalen Unterschieden" zu Live. Paper-Konten laut Drittblog standardmäßig mit verzögerten Daten. [teilweise, Drittquelle] https://github.com/ib-api-reloaded/ib_async
- Cash-Konto: Käufe nur mit **abgerechnetem** Guthaben, kein Kredit. Margin-Konto kann unabgerechnetes Guthaben nutzen. [belegt] https://www.interactivebrokers.com/support/faq/content/34498610
- Nicht belegt: ob IBKR Ireland an **Privatkunden mit Wohnsitz DE** API-Zugang ohne Zusatzbedingungen gibt (es gibt Hinweise auf Monatsmindestprovisionen nur für FIX/Extranet-Verbindungen, nicht für TWS API). [teilweise] Als Annahme: ja, noch nicht durch Kontoeröffnung bestätigt.

### Alpaca
- Alpaca Trading API: Konto "für 195+ Länder", Deutschland im Artikel nicht genannt. Provisionsfrei für US-Aktien über API (Cash-Konto), Mindesteinlage ab 1 $. Artikel vom 24.1.2021, aktualisiert 11.3.2026. [belegt] https://alpaca.markets/learn/live-trading-account-non-us
- Frühere Forum-Beiträge: Konten außerhalb der USA nur per Einladung. Ein Nutzer berichtet, Deutschland sei in der Anmeldung freigeschaltet (anekdotisch, undatiert). Alpaca Europe (Spanien, EEA-Pass auf 29 Länder inkl. Deutschland, Juli 2026) arbeitet über Partner-Apps/Broker API, nicht direkt mit Privatkunden. [teilweise] https://forum.alpaca.markets/t/live-trading-as-a-non-us-citizen/115 , https://alpaca.markets/blog/alpaca-completes-eea-passporting-to-29-countries-expanding-access-to-regulated-investment-services-across-europe/
- **Ergebnis:** Für Alpaca bleibt offen, ob Harun direkt ein Live-Konto bekommt. Das lässt sich nur durch den Anmeldeprozess klären (Konto = Freigabe nötig). Paper-Konto und API sind laut Alpaca-Docs auch für Nicht-US kostenlos nutzbar [Vermutung, nicht geprüft, nur durch Artikel nahegelegt].
- Alpaca-Marktdaten Trading API: Basic kostenlos (nur IEX-Börse, historisch seit 2016, aber die letzten 15 Minuten gesperrt, 30 Websocket-Symbole, 200 Aufrufe/Min.), **Algo Trader Plus 99 $/Monat** (alle US-Börsen, 10.000 Aufrufe/Min.). [belegt] https://docs.alpaca.markets/docs/about-market-data-api

### Trading 212 (nur als Hinweis)
Öffentliche API nur für Invest- und Stocks-ISA-Konten, Live nur Market-Orders (Limit-Orders Beta), Orders nur in Kontowährung, 50 Anfragen/Min., nicht idempotent (Doppelorder-Risiko). Für einen Bot mit Sicherheitsanforderungen unattraktiv. DE-Status nicht geprüft. [teilweise] https://docs.trading212.com/api/section/general-information/api-limitations

**Empfehlung für die Entscheidung (Vermutung/Bewertung):** IBKR Cash-Konto als Hauptweg. Alpaca nur als kostenloser Paper- und Daten-Test, bis die DE-Berechtigung für Live geklärt ist.

## 3. Cash-Konto ohne Margin
- Geht: Käufe von Aktien nur mit abgerechnetem Guthaben, nur Long-Positionen. [belegt, IBKR FAQ oben]
- Geht nicht: Leerverkauf, Hebel, Nutzung unabgerechneter Verkaufserlöse für neue Käufe (siehe 4). Das passt zur Regel "nur Long, kein Margin, keine Leerverkäufe" der ROADMAP.
- Konto-Wechsel von Margin zu Cash löst 30 Tage Wartezeit vor erneutem Margin aus (irrelevant bei reinem Cash). [teilweise] https://www.interactivebrokers.com/support/faq/content/40340296
- T0-Abbruchkriterium ("Kein Broker erlaubt Cash-Konto ohne Margin mit API für Wohnsitz DE") ist damit **nicht erfüllt**, unter dem Vorbehalt der noch nicht erfolgten Kontoeröffnung bei IBKR.

## 4. PDT, T+1, Free Riding und Folgen für die Trade-Frequenz
- **PDT:** FINRA-Regelwerk 4210 geändert: Die SEC hat die Änderung (SR-FINRA-2025-017) am 14. bzw. 15. April 2026 genehmigt, **in Kraft seit 4. Juni 2026**, Übergangsfrist für Broker bis 20. Oktober 2027. Entfällt: Definition "Pattern Day Trader" und 25.000-$-Grenze, ersetzt durch Intraday-Margin-Modell. Die Mitteilung behandelt Margin-Konten und äußert sich nicht zu Cash-Konten. Mindestkapital laut E*TRADE-Tabelle nun 2.000 $ wie jedes Margin-Konto. [belegt] https://www.finra.org/rules-guidance/notices/26-10 , https://www.wilmerhale.com/en/sitecore/content/whlaunch/home/research/news-publications/20260423-sec-approves-amendments-to-finra-rule-4210-replacing-day-trading-margin-requirements-with-a-modernized-intraday-margin-standard , https://us.etrade.com/knowledge/library/margin/pattern-day-trading-rule-change
  Folge: Für unser Cash-Konto ohne Margin ist PDT irrelevant. Für eine spätere Margin-Option wäre das neue Modell zu prüfen (Details der Intraday-Formel nicht gefunden). Ob IBKR Ireland (EU-Einheit) überhaupt FINRA-Regeln anwendet, ist nicht belegt.
- **T+1:** Regelabwicklung US-Aktien seit 28.5.2024 einen Börsentag nach Handelstag. [belegt] https://www.sec.gov/newsroom/press-releases/2024-62
- **Free Riding / Good Faith:** IBKR: Free-Riding-Verstoß = Verkauf eines Wertpapiers, bevor der Kauf mit abgerechneten Mitteln bezahlt ist; Folge: 90 Tage "Cash Up Front" (Käufe nur mit bereits eingezahltem Geld). Laut IBKR-FAQ gilt die US-Free-Riding-Regel für Konten bei IBUK (über US-Broker IBL), **Konten bei IBIE (Irland) unterliegen ihr nicht**. Ob das für DE-Kunden bei IBIE so gilt, ist Ableitung aus einem FAQ zur UK-Migration. [teilweise] https://www.interactivebrokers.com/support/faq/content/699745149 , https://www.interactivebrokers.com/support/faq/content/126537352 ; Fidelity (US): drei Good-Faith-Verstöße in 12 Monaten führen zu Einschränkungen [belegt] https://www.fidelity.com/trading/faqs-trading-restrictions
- **Folge für Trade-Frequenz bei kleinem Kapital [Vermutung, logisch abgeleitet]:** Erlöse aus einem Verkauf sind erst am nächsten Börsentag abgerechnet. Ein Kauf und Verkauf am selben Tag mit abgerechnetem Geld ist erlaubt. Praktisch kann jeder Euro des abgerechneten Kapitals nur einmal pro Tag "umgeschlagen" werden. Bei z. B. 2.000 $ Kapital und 4 Positionen à 500 $ sind das höchstens 4 Round-Trips pro Tag, alle mit frischem, abgerechnetem Geld. Der Bot muss das Guthaben nach "abgerechnet" und "unabgerechnet" getrennt führen, sonst riskiert er Verstöße.
- **Kostenwirkung (eigene Rechnung, Vermutung):** Mindestprovision 1 $ pro Order bei IBKR Fixed = 2 $ pro Round-Trip. Ein Round-Trip pro Handelstag (ca. 250 Tage) = ca. 500 $ pro Jahr, bei 2.000 $ Kapital 25 % des Kapitals. Je kleiner das Kapital, desto höher der Fixkostenanteil. Börsen- und Aufsichtsgebühren (z. B. SEC-Gebühr, FINRA-TAF auf Verkäufe) kommen hinzu und wurden hier nicht beziffert.

## 5. Marktdaten für Backtest und Live
| Quelle | Kosten | Intraday-Historie | Hinweis |
|---|---|---|---|
| Alpaca Basic | 0 $ | Minutenbalken seit 2016 (letzte 15 Min. gesperrt), nur IEX-Börse | IEX-Volumen ist nur ein Teil des Marktes; Backtests auf IEX-Daten weichen von der Realität ab [Vermutung] |
| Alpaca Algo Trader Plus | 99 $/Monat | seit 2016, alle US-Börsen, Echtzeit | [belegt] https://docs.alpaca.markets/docs/about-market-data-api |
| Massive (ex Polygon) Stocks Advanced | 199 $/Monat (Jahreszahlung 20 % billiger), nur Privatnutzung | 20+ Jahre, Echtzeit, Websocket | [belegt] https://massive.com/pricing ; niedrigere Tarife (Starter 29 $, Developer 79 $) nur aus Drittquellen, nicht verifiziert |
| IBKR | 0 bis 4,50 $/Monat für Echtzeit | historische Daten über API mit Drosselung (nicht geprüft) | für Live, nicht für große Backtests geeignet [Vermutung] |
Empfehlung: Backtest mit Alpaca Basic (0 $) beginnen, erst bei Bedarf Algo Trader Plus (99 $/Monat) oder Massive Advanced (199 $/Monat) nach Kostenfreigabe.

## 6. Halal-Screening
**Standard-Kennzahlen AAOIFI Nr. 21 (nach Sekundärquellen, Standardtext nicht eingesehen):**
- Geschäftsfeld erlaubt (Branchenfilter).
- Zinstragende Schulden kleiner 30 % der Marktkapitalisierung.
- Zinstragende Einlagen und Wertpapiere kleiner 30 % der Marktkapitalisierung.
- Unerlaubte Einnahmen (v. a. Zinsen) kleiner 5 % des Umsatzes.
- Offen/widersprüchlich: Mittelungszeitraum der Marktkapitalisierung (Musaffa nutzt laut Sekundärquelle den 36-Monats-Durchschnitt, andere Quelle spricht von Stichtagswert), Forderungstest (Forderungen/Marktkapitalisierung kleiner 30 %) ist je nach Quelle enthalten oder entfallen. [teilweise] https://www.halalterminal.com/learn/what-aaoifi-checks , https://halalscreener.app/en/answers/what-financial-ratios-make-a-stock-halal , https://musaffa.com/shariah-compliance
- Standardtext von AAOIFI selbst: **Rechtsfrage/Frage für Harun und nächster Schritt:** Primärquelle beschaffen, bevor Schwellen fest in den Code gehen.

**Vergleich:**
| | Zoya | Musaffa | Eigene Berechnung |
|---|---|---|---|
| API | Ja, Selbstbedienung | Ja, Verkauf über Demo/Vertrieb, Doku zuletzt 9.6.2023 | Entfällt |
| Kosten | Personal Basic 39 $/Monat (32 $ bei Jahreszahlung): Shariah-Ratings US-Aktien, AAOIFI-basiertes Regelwerk. Personal Advanced 139 $/Monat (115 $ jährlich): zusätzlich Umsatz- und Finanzkennzahlen, 20+ Märkte. Commercial ab 399 $/Monat | Preis auf Anfrage, nicht öffentlich | Datenkosten: Fundamentaldaten (z. B. Massive Financials & Ratios 29 $/Monat, nur Privatnutzung) |
| Daten | Ratings, bei Advanced Kennzahlen | Status (Halal, Not Halal, Doubtful, Not Covered) und Rang 0 bis 5 | alle Kennzahlen selbst, volle Kontrolle |
| AAOIFI | "AAOIFI-based rulebook" laut Zoya-Seite | Eigenangabe unklar, nur Sekundärquelle | exakt wie festgelegt |
| Waffen/Rüstung | Zoya-Methodik-Seite nicht abrufbar (404), nicht geprüft | nicht geprüft | selbst als Branchenausschluss (GICS/SIC plus Handliste) |
Quellen: https://zoya.finance/api (Zoya Preise, Eigenangabe), https://musaffa.com/for-business/ , https://apis.io/providers/musaffa/ , https://massive.com/pricing. [belegt für Zoya-Preise, teilweise für Musaffa]
**Vorschlag (Vermutung/Bewertung):** Zoya API Personal Basic (39 $/Monat) als Zweitmeinung zur eigenen Berechnung. Die strengere Einstufung gilt bei Abweichung (so steht es schon im STANDARD.md). Daytrading-Universum klein halten (z. B. 30 bis 100 liquide US-Aktien), dann bleibt das Screening überschaubar. Zoya-Lizenz "Personal Use": ob automatisierter Bot-Einsatz erlaubt ist, steht nicht auf der Seite, vor Kauf klären (Frage an Zoya, nur mit Freigabe).
Coverage-Angaben von HalalScreener (Konkurrent) wurden wegen Eigeninteresse nicht verwendet.

## 7. Steuer (nur Rechtsfragen für Harun, keine Bewertung)
- Rechtsfrage für Harun: Wie werden Gewinne und Verluste aus Aktien-Daytrading beim ausländischen Broker (IBKR Irland) in Deutschland versteuert (Abgeltungsteuer, Anlage KAP, Gewerbe vs. Privatvermögen bei hoher Handelsfrequenz)?
- Rechtsfrage für Harun: Verlustverrechnung: gesonderter Verlusttopf für Aktien? Gilt die 20.000-€-Grenze für Termingeschäfte? (Derivate sind laut ROADMAP ausgeschlossen.)
- Rechtsfrage für Harun: Quellensteuer auf US-Dividenden (W-8BEN) und Anrechnung. Im Daytrading ohne Übernacht-Positionen kaum relevant, aber zu klären.
- Hinweis (Fakt): IBKR zieht laut Drittquelle keine deutsche Abgeltungsteuer ein und stellt keine Steuerbescheinigung für die Anlage KAP aus, sondern nur einen Informationsbericht. [teilweise] https://www.interactivebrokers.com/support/faq/content/german-tax-report-faq-1152810164 , https://www.interactivebrokers.co.uk/de/trading/tax-reporting.php
- Rechtsfrage für Harun: Gewerbeanmeldung, sobald Gewinne fließen.

## 8. Ehrliche Einordnung: schlagen Privat-Daytrader die Benchmark?
- Taiwan, 1992 bis 2006, Barber, Lee, Liu, Odean ("Do Day Traders Rationally Learn About Their Ability?", später "Learning, Fast or Slow", Review of Asset Pricing Studies 2020): Gesamtleistung der Day-Trader **negativ**; ca. **15 % verdienen in einem typischen Jahr überdurchschnittlich** (Arbeitspapier), nur rund 1.000 von ca. 360.000 Trader pro Jahr gelten als dauerhaft überlegen; 74 % des Day-Trading-Volumens stammen von Tradern mit Verlusthistorie. [teilweise, Abstract/Arbeitspapier-Ausschnitte] https://faculty.haas.berkeley.edu/odean/papers/day%20traders/day%20trading%20and%20learning%20110217.pdf , https://ideas.repec.org/a/oup/rasset/v10y2020i1p61-93..html
- Brasilien (Mini-Index-Futures), Chague, De-Losso, Giovannetti, "Day Trading for a Living?": von 19.646 Anfängern 2013 bis 2015 hielten nur 7,9 % mehr als 300 Handelstage durch; nur **1,1 %** verdienten mehr als den brasilianischen Mindestlohn, kein Lerneffekt. Kernaussage der Autoren: "praktisch unmöglich, vom Daytrading zu leben". Die 97-%-Verlierer-Zahl aus Blogs konnte **nicht** bestätigt werden und wird nicht verwendet. [teilweise, 7,9 %/1,1 % aus Zusammenfassung] https://econpapers.repec.org/paper/spawpaper/2019wpecon47.htm , https://www.bloomberg.com/news/articles/2020-08-15/day-traders-in-brazil-study-would-ve-done-better-with-9-to-5-job
- Grenzen: Brasilien betrifft Futures (andere Kosten, Hebel), Taiwan eine andere Epoche und Marktstruktur. Keine direkte Studie für US-Aktien-Daytrading mit Algorithmen von DE-Privatanlegern gefunden. Trading-Bot-Erfolgsgeschichten aus Videos/Kursen wurden bewusst nicht als Beleg verwendet.
- **Benchmark:** SPUS (S&P 500 Sharia Industry Exclusions) Gesamtkostenquote 0,45 %, HLAL (FTSE USA Shariah) 0,50 %. [teilweise, Vergleichsseite] https://www.etfcentral.com/compare-etfs/SPUS-vs-HLAL , https://blog.zoya.finance/spus-vs-hlal
  **Wichtiger Haken:** US-gelistete ETFs sind für EWR-Privatkunden oft wegen fehlender PRIIPs-Basisinformationsblätter (KID) nicht kaufbar. Laut IBKR sind PRIIPs ohne KID für EWR-/UK-Privatkunden gesperrt. Ob SPUS/HLAL für Harun bei IBKR handelbar sind, ist nicht geprüft. Für die Roadmap-Benchmark genügt rechnerischer Vergleich (Index-Rendite abzüglich Kostenquote), aber ein realer Halal-ETF für Harun könnte ein UCITS-Fonds sein, den ich nicht gefunden habe. [teilweise] https://www.interactivebrokers.com/support/faq/content/1117389637 , https://www.justetf.com/nl/news/etf/us-domiciled-etfs.html
- **Fazit zu 8:** Belegt ist, dass die Mehrheit der Privat-Daytrader verliert und die wenigen Gewinner selten sind. Ein Algorithmus kann anders abschneiden als Menschen, das ist aber unbelegt. Die Hürde "nach allen Kosten besser als Halal-ETF" ist hoch und T1 sollte als echter Test mit offenem Ausgang geplant werden. Bei kleinem Kapital drücken Fixkosten (siehe 4) zusätzlich.

## 9. Offene Punkte
Für Harun:
1. Rechtsfragen aus 7.
2. Halal-Grundsatzfrage Daytrading (steht bereits in den Freigaben).
3. Freigabe, falls IBKR-Konto (Paper) angelegt werden soll, und für spätere Datenabos (Zoya 39 $/Monat, Alpaca 99 $/Monat, Massive 199 $/Monat). Alle Preise Eigenangaben der Anbieter, Stand 2026-12-14.
4. Wunsch-Benchmark: ist ein rechnerischer US-ETF-Vergleich (SPUS/HLAL) akzeptabel, wenn die ETFs für ihn nicht kaufbar sind?
Für nächste Recherche: AAOIFI-Standardtext (Primärquelle), IBKR-Irland-Seiten (Gebühren, Marktdaten, Free Riding für DE-Kunden) per Browser statt WebFetch, Alpaca-Anmeldeprozess für Deutschland, UCITS-Halal-ETF, Zoya-Lizenzbedingungen für Bot-Nutzung.

## Quellenqualität (für das Gedächtnis des Rechercheurs)
Gut: finra.org, sec.gov, docs.alpaca.markets, zoya.finance/api (eigene Preisseite), massive.com/pricing. Schlecht oder zu 403/404: interactivebrokers.com/ibkb (WebFetch blockiert, nur Suchausschnitte), zoya.finance/methodology (404). Mit Eigeninteresse: halalscreener.app, halalterminal.com (Konkurrenz-Marketing), Blogs mit "97 % verlieren".
