# Aktien-Rangliste und ML: Belege (Stand 2026-12-17)

## Kernergebnis für Harun (8 Zeilen)
1. Dass man mit einer Rangliste großer US-Aktien dauerhaft 2 %-Punkte über dem ETF landet, ist NICHT belegt. Die Belege sind eher dagegen. [teilweise]
2. Veröffentlichte Effekte (Momentum, Qualität, Wert) sind nach der Veröffentlichung im Schnitt um mehr als die Hälfte geschrumpft (McLean/Pontiff: -58 %). [belegt]
3. Bei großen Aktien und nach Kosten bleibt von Machine Learning kaum etwas: Für 2001 bis 2020 gibt es bei großen Firmen keinen belastbaren Mehrertrag. [belegt, Cakici et al.]
4. Die großen ML-Studien hatten rund 60 Jahre und tausende Aktien. Wir haben 10 Jahre und 40 bis 150 Aktien: viel zu wenig für alles außer sehr einfachen Modellen. [teilweise, Zahlen der Studien bitte vor Zitat prüfen]
5. 8 bis 10 Aktien sind stark konzentriert; die Streuungs-Literatur nennt eher 20 bis 50 Aktien. Der Rückgang wird dadurch eher größer als beim ETF. [teilweise]
6. Maximal 15 % Rückgang bei 100 % Aktien ist ohne Trendfilter/Bargeld unrealistisch; Trendfilter senken den Rückgang, kosten aber Rendite und Zeit in Bar. [teilweise]
7. Das Halal-Universum (kaum Banken, wenig Schulden) ist keine neutrale Stichprobe; die Literatur dazu ist dünn und gemischt. [teilweise]
8. Ehrliche Empfehlung: nur als kleines, streng getestetes Experiment (einfaches Modell, Out-of-Sample), mit der Erwartung, dass der ETF gewinnt. Das ist Einschätzung, kein Beleg.

## 1. Merkmale (Long-Seite, große Aktien, nach Kosten, Rückgang nach Veröffentlichung)
Ehrliche Lücke: Zahlen speziell für Long-Seite + große Aktien + nach Kosten habe ich in der Zeit nicht aus Primärquellen herausgezogen. Was belegt ist:

- **Allgemeiner Zerfall:** 97 Merkmale, Rendite im Stichprobenzeitraum danach 26 % niedriger (außerhalb der Stichprobe) und 58 % niedriger nach Veröffentlichung; Rückgang größer bei Merkmalen mit hoher Anfangsrendite. [belegt] McLean/Pontiff, Journal of Finance 2016. https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32 und Zusammenfassung https://rpc.cfainstitute.org/research/cfa-digest/2016/06/does-academic-research-destroy-stock-return-predictability-digest-summary
- **Replikation:** Von 452 Anomalien scheitern 65 % schon bei t < 1,96, 82 % bei t < 2,78, selbst wenn Mikro-Aktien per NYSE-Grenzen und Value-Weighting entschärft werden; Handelsreibungs-Anomalien zu 96 %. Auch replizierende Effekte sind deutlich kleiner als ursprünglich berichtet. [belegt] Hou/Xue/Zhang, RFS 2020. https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:5:p:2019-2133.
- **Kosten:** Frazzini/Israel/Moskowitz (AQR, echte Handelsdaten eines Großinvestors, 21 Märkte, 19 Jahre) sagen, Größe/Wert/Momentum überleben Kosten, Kosten viel niedriger als frühere Annahmen. Novy-Marx/Velikov dagegen: Kosten reduzieren Profitabilität deutlich. Ein Fed-Papier (FEDS 2020-039) nennt nach Kosten und Data-Mining-Korrektur Netto-Renditen von ca. 30 bis 70 Basispunkten pro Monat für Größe, Wert, Momentum im Zeitraum 1998-2013, danach deutlich weniger. [teilweise; AQR-Autoren sind nicht unabhängig; Zahlen aus Sekundärzusammenfassung] https://alphaarchitect.com/the-best-research-paper-ever-written-on-trading-costs/ , https://www.federalreserve.gov/econres/feds/files/2020039pap.pdf
- **Momentum:** Grundstudie Jegadeesh/Titman 1993 (1965-1989): Long-Short ca. 1,5 % pro Monat bei 3- bis 12-Monats-Fenstern; Long-only-Zahl nicht gefunden. [teilweise] https://econpapers.repec.org/RePEc:bla:jfinan:v:48:y:1993:i:1:p:65-91
- **Momentum-Abstürze:** Momentum bricht in "Panik"-Phasen (nach Marktrückgängen, hohe Schwankung) ein; Daniel/Moskowitz JFE 2016. Schwankungs-Steuerung (Barroso/Santa-Clara, JFE 2015) reduziert Abstürze und verdoppelt laut Zusammenfassung fast die Sharpe-Ratio (Long-Short-Portfolio, nicht Long-only!). [teilweise] https://www.nber.org/system/files/working_papers/w20439/w20439.pdf
- **Qualität/Profitabilität:** Novy-Marx 2013 (Bruttogewinn/Aktiva) hat laut Abstract ähnliche Vorhersagekraft wie klassische Wertkennzahlen und ist negativ mit Preis-Signalen korreliert, also gut kombinierbar. QMJ (Asness/Frazzini/Pedersen, Review of Accounting Studies 2019): Long-Short, USA und 24 Länder. [teilweise; Long-only-Größe nicht ermittelt] https://papers.ssrn.com/abstract=2312432 , https://mysimon.rochester.edu/novy-marx/research/QDoVI.pdf
- **Niedrige Schwankung:** Novy-Marx 2014: Wirkung erklärbar durch Profitabilität, Größe, Bewertung. Blitz/van Vliet 2007 ist Grundstudie, Zahlen nicht abgerufen. [Lücke]
- **Wert:** Keine eigenen Belege gefunden. Allgemein gilt in Replikationen als schwach geworden [Vermutung].
- **Kombination:** Momentum + Qualität + Wert wird in der Literatur als diversifizierend gesehen (Novy-Marx: Profitabilität und Wert negativ korreliert); eigene Netto-Zahl liegt nicht vor. [teilweise]

## 2. Machine Learning
- **Gu/Kelly/Xiu, RFS 2020:** beste Modelle Bäume und neuronale Netze durch nichtlineare Wechselwirkungen; dominante Signale: Momentum-Varianten, Liquidität, Schwankung. Frühe Fassung: Sharpe > 2,0 für ML-Portfolios. [belegt für Abstract] https://www.nber.org/papers/w25398 (WebFetch gesperrt, Abstract über Suchzusammenfassung). Stichprobengröße (laut meinem Wissen 1957-2016, ca. 30.000 Aktien, ca. 900 Merkmale) NICHT in dieser Recherche bestätigt: vor Zitat prüfen.
- **Avramov/Cheng/Metzker, Management Science 2023:** Ohne Mikro-Aktien, ohne Problemfirmen, ohne Hochschwankungsphasen schrumpft der ML-Gewinn deutlich; mit realistischen Kosten wegen hoher Umschlagsrate noch weiter. Tiefe Netze bleiben in Long-Positionen und jüngeren Jahren profitabel. Klassische Methoden schrumpfen um ähnlichen Anteil. [belegt, Abstract] https://papers.ssrn.com/abstract=3450322
- **Cakici/Fieberg/Metko/Zaremba (SSRN 4552395):** 1972-2020, 153 Merkmale, ca. 5.289 Firmen pro Monat. Große Firmen (ca. 90 % des Marktes), Jahresprognosen 2001-2020: annualisierte Alphas zwischen -3,66 % und -0,36 %, nicht signifikant; "kein Beleg für verlässliche wirtschaftliche Gewinne". Monatsprognosen etwa doppelt so hoch, aber mit höheren Kosten. Preprint, nicht begutachtet. [belegt als Preprint] https://quantpedia.com/decreasing-returns-of-machine-learning-strategies/
- **Li/Yan/Rossi/Zheng (Real-Time ML):** schwache Belege für Vorhersagbarkeit bei großen Aktien, wenn man nur zu damaliger Zeit bekannte Signale nimmt. Nur Schnipsel gelesen. [teilweise] https://cfet.frankfurt-school.de/wp-content/uploads/2024/09/Real_Time_ML.pdf
- **Daten im Vergleich:** Studien nutzen Jahrzehnte und tausende Aktien. Unsere 10 Jahre (davon 2020 und 2022 als einzige echte Krisen) und 40 bis 150 Aktien sind kein Trainingsmaterial für Bäume/Netze. [Vermutung, begründet]
- **Welche einfachen Modelle halten bei wenig Daten:** Eine Studie dazu mit Zahlen habe ich nicht belegt gefunden. Es gibt Hinweise ("keep it simple", City St George's, Dezember 2026, Seite gesperrt, Inhalt nicht gelesen). Ridge/Elastic Net mit wenigen Merkmalen und fester Regel (Gleichgewichtung der Rang-Werte) ist die konservative Wahl. [Vermutung]

## 3. Konzentration und Rückgang-Senker
- **Streuung:** Campbell/Lettau/Malkiel/Xu 2001: gleichzeitig ca. 50 zufällige US-Aktien nötig, um das aktienspezifische Risiko zu eliminieren (Sekundärzitat); Statman 1987: mindestens 30, ohne Hebel 40. Alpha-Architect nennt ca. 20 Aktien als Schwelle für den Großteil. Keine Zahl zu Rückgang bei 10 vs. 30 gefunden. [teilweise] https://www.nber.org/papers/w8686.pdf , https://alphaarchitect.com/how-many-stocks-should-be-in-your-portfolio-a-practical-guide-to-portfolio-construction/
- **Trendfilter (Faber, 10-Monats-Durchschnitt):** In der Sekundärliteratur: niedrigerer Maximalrückgang, niedrigere Schwankung, ähnliche bis höhere Rendite. Faber-eigene Zahlen nicht abgerufen. Ein Drittanbieter-Test eines Fünf-Anlagen-Mix 2008-2022 zeigt ca. 13 % Maximalrückgang (anderer Mix, kein Aktien-Test). [teilweise] SSRN 962461
- **Schwankungs-Steuerung:** Moreira/Muir: In der Stichprobe Alpha 4,9 % für den Markt, Sharpe +25 %; aber Cederburg et al. (JFE 2020): ehrliche Echtzeit-Versionen sind im Schnitt NICHT besser als einfaches Halten. [belegt] https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:1:p:95-117 ; für Momentum-Faktor selbst wirkt es besser (Barroso/Santa-Clara).
- **Was es kostet:** Trendfilter bedeutet Zeiten in Bar; Rendite-Kosten nicht belegt quantifiziert. Eigene Rechnung: 15 % Maximalrückgang bei mehrheitlich voll investierter Aktienquote ist ohne Bargeldphasen sehr unwahrscheinlich (Marktrückgänge 2020/2022 lagen bei Aktienindizes laut allgemeinem Wissen deutlich darüber). [Vermutung; Zahlen für SPUS bitte aus Daten ziehen]

## 4. Scharia-konforme Universen
- Li/Ee/Boo/Rashid 2016, Review of Financial Economics: Malaysia starke Persistenz, global gepoolte Scharia-Portfolios keine Momentum-Gewinne (Umkehr bei kleinen Aktien). https://ideas.repec.org/a/wly/revfec/v31y2016i1p56-63.html [teilweise]
- Idiosynkratisches Momentum US 1986-2020: positive, hochsignifikante Alphas auch für Scharia-konforme Aktien (nur Konferenzprogramm, nicht begutachtet gelesen). https://ir.iba.edu.pk/sbsic/2024/program/42 [teilweise]
- Dewandaru/Masih/Bacha: aktive islamische Portfolios mit Momentum, Wert, Qualität; Autoren sagen, es gibt wenig vergleichbare Studien. [teilweise]
- Kapitel "The Last Alibi" (Emerald 2016) und Dissertation Batool: nur 4 Scharia-Märkte mit Momentum-Beleg (Pakistan, Bangladesch, Türkei, Katar). [schwach, Dissertation]
- Keine Studie zu US-großen, AAOIFI-gefilterten Aktien mit Long-only-Rangliste nach Kosten gefunden. Lücke.

## 5. Typische Fehler
- **Mehrfachtests/Überanpassung:** Deflated Sharpe Ratio (Bailey/López de Prado) und Backtest-Overfitting-Wahrscheinlichkeit; das beste Ergebnis aus vielen Versuchen ist verzerrt. https://papers.ssrn.com/abstract=2460551 [belegt]
- **Replikationskrise:** siehe Hou/Xue/Zhang. 
- **Look-Ahead bei Fundamentaldaten (Vermutung, Standardwissen, hier nicht neu belegt):** SEC EDGAR mit Filing-Datum ("filed"), nicht Periodenende, benutzen; Korrekturen ("restated") nicht rückwirkend; Halal-Status zum jeweiligen Datum, nicht heute (sonst Look-Ahead und Survivorship).
- **Survivorship:** Die heutigen S&P-500-Mitglieder oder heutige halal-Liste zurück zu projizieren ist verzerrt. Für 2016 nötig: damalige Mitgliedschaft und damalige Delistings. [Vermutung/Standard]
- **Kosten:** Real-Time-ML-Studien zeigen Verfall bei Signalen, die nur nachträglich entdeckt wurden.

## Eigene Rechnung zu Kosten (Annahme, keine Quelle)
Bei 5.000 $ und 10 Positionen ca. 500 $ je Position. 1 $ je Order = 0,2 % je Kauf oder Verkauf. Bei monatlich rund 3 Wechseln (6 Orders) ca. 72 $ pro Jahr = ca. 1,4 % des Kapitals pro Jahr, allein Mindestgebühr, plus Spread und Kursabweichung. Das frisst einen großen Teil von 2 %-Punkten Vorsprung. Broker-Gebühr bitte vom trading-entwickler gegen die Realität prüfen.

## Was der trading-quant daraus übernehmen sollte (max. 10)
1. Erwartung klar setzen: Der ETF-Vorsprung ist Hypothese. Abbruchkriterium vorab festlegen (z. B. kein Out-of-Sample-Vorsprung nach Kosten), bevor Parameter angefasst werden.
2. Nur 2 bis 3 Merkmale, wie in der Literatur am besten belegt und gegenseitig diversifizierend: Momentum 12-1, Profitabilität (Bruttogewinn/Aktiva), Schwankung. Gleichgewichtete Rang-Summe als Basis-Modell, kein ML.
3. ML nur als Vergleich: Ridge/Elastic Net auf dieselben Merkmale, rollierend trainiert; Baum-Modelle/Netze nicht, zu wenig Daten (Vermutung, begründet). Nur behalten, wenn es die Rang-Summe Out-of-Sample nach Kosten schlägt.
4. Schwelle nach Deflated Sharpe/Anzahl getesteter Varianten festhalten, jede Variante im Register zählen (passt zu bisherigem Varianten-Register).
5. Fundamentaldaten strikt nach Filing-Datum, Halal-Status und Indexmitgliedschaft zeitpunktgenau; sonst Survivorship und Look-Ahead.
6. 8 bis 10 Aktien: Rückgang gegen eine 20-Aktien-Version testen und offen berichten; Konzentrations-Kosten zahlen den Vorsprung eventuell auf.
7. Rückgang-Ziel 15 %: nur erreichbar mit Bargeld-Anteil, also Trendfilter (z. B. 10-Monats-Durchschnitt auf Index) oder Schwankungs-Steuerung testen, aber mit Echtzeit-Regel; Vorsicht vor Moreira/Muir-Ergebnissen (Cederburg: nicht robust).
8. Momentum-Absturzschutz (Schwankungs-Steuerung des Momentum-Anteils) einplanen; Daniel/Moskowitz zeigt Abstürze nach Marktrückgängen.
9. Monatlichen Umschlag begrenzen (Haltebonus für bestehende Positionen), da Mindestgebühr 1 $ je Order rund 1,4 % pro Jahr kosten kann.
10. Vergleich immer gegen SPUS nach Gebühren, Steuern ausgenommen (Rechtsfrage für Harun), und Teilzeiträume (2016-2019, 2020, 2022) getrennt zeigen.

## Quellen-Gütehinweis
WebFetch blockiert: nber.org, alphaarchitect.com, citystgeorges.ac.uk. Suchzusammenfassungen sind Sekundärquellen; Zahlen vor Verwendung im Original prüfen (Gu/Kelly/Xiu Stichprobe, Cakici et al. noch Preprint).
