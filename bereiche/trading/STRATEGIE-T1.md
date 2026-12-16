# Strategie T1 (Zeitmaschine): Logik, Parameter, Varianten-Plan

Stand 2026-12-15, geschrieben vom `trading-quant`. **Keine Backtest-Ergebnisse.** Es wurden keine echten Kurse benutzt, alle Tests laufen auf synthetischen Daten. Ob eine Variante SPUS schlägt, zeigt erst die Zeitmaschine. Prüfen und urteilen tut der `risiko-manager`, nicht ich.

Code: `bot/tradingbot/strategie*.py`, Tests `bot/tests/test_strategie_t1.py` (32 Tests). Register: `varianten-register.json`.

## 0. Ehrliche Vorab-Einschätzung

- **Swing** hat die realistischere Chance. Bei 5.000 $ kosten 100 Rundreisen pro Jahr laut KRITERIEN Abschnitt 2 etwa 6 % des Kapitals. Das ist eine hohe Hürde, aber keine unmögliche.
- **Daytrading**: Bei 5.000 $ kostet ein Trade pro Tag rund 23 % pro Jahr (KRITERIEN). Meine Kostenhürde (Abschnitt 3.4) lässt deshalb nur sehr schwankungsstarke Aktien durch. In ruhigen Aktien verdient ein Daytrade bei diesem Kapital seine Kosten nicht. Ich rechne mit einem Durchfallen (Vermutung, keine Zahl). D03 prüft, ob das an der Hürde liegt oder am Setup.
- Der Pflicht-Vergleich (SPUS + 2 Prozentpunkte pro Jahr, Drawdown ≤ SPUS) ist streng für eine Long-only-Strategie, die oft in Bargeld sitzt. 2020–2024 war überwiegend ein starker Aufwärtsmarkt.

## 1. Datenlage (neu, gemessen von der rechten Hand am 2026-12-15)

| Punkt | Stand | Folge für die Strategie |
|---|---|---|
| Alpaca Basic, `feed=sip`, historisch | volle Historie ab 2016, Gesamtmarkt-Volumen, ca. 391 Minutenbalken pro Tag (nur Daten älter als 15 Minuten) | **Backtest auf SIP**, Minuten- und Tagesbalken. Abschnitt A (2016–2019) ist damit nutzbar |
| Alpaca Basic, `feed=iex`, historisch | erst ab ca. 2020-07 (Tagesbalken ab 2020-07-27) | für den Backtest nicht brauchbar |
| Echtzeit im Paper-Betrieb | nur IEX (SIP erst nach 15 Minuten) | siehe „Backtest SIP gegen Paper IEX“ |

**Volumen- und Liquiditätsschwellen auf SIP-Basis:** Kurs ≥ 5 $ und 20-Tage-Durchschnittsumsatz ≥ 10 Mio. $ (KRITERIEN Abschnitt 2) gelten mit SIP-Tagesvolumen. Auf IEX-Volumen (nur ein Bruchteil des Marktes) würden fast alle Aktien herausfallen.

**Backtest SIP gegen Paper IEX:**
- Tageswerte (ATR, 20-Tage-Umsatz, 200-Tage-Linie, RSI, Ausbrüche) beruhen auf **abgeschlossenen Vortagen**. Diese sind auch im Paper-Betrieb älter als 15 Minuten und deshalb per SIP abrufbar. **Swing** kann also in Backtest und Paper auf denselben SIP-Tagesdaten entscheiden. Nur der Ausführungskurs kommt im Paper von IEX.
- **Daytrading** braucht die Minuten des laufenden Tages. Im Paper sind das IEX-Minuten. Hoch und Tief der Eröffnungsspanne können auf IEX anders aussehen als auf SIP (weniger Handel, Lücken). Folge: Signale aus Paper und Schatten-Backtest (KRITERIEN 2.4: ≥ 95 % Übereinstimmung) können beim Daytrading auseinanderlaufen. Den Schatten-Backtest deshalb einmal mit IEX-Minuten und einmal mit SIP-Minuten rechnen und die Abweichung berichten.
- Die Strategie nutzt in v1 **keine Volumensignale** (auch kein relatives Volumen), nur Volumen als Liquiditätsfilter aus Vortagen. So hängt kein Signal vom Feed ab.

## 2. Aufbau (Bot-Agenten → Module)

| Bot-Agent (AUFTRAG-BOT) | Modul | Aufgabe |
|---|---|---|
| Schnittstelle | `strategie.py` | `Signal` (mit `kurs`, `risiko_faktor` 0..1 nur senkend, `setup`, `rang`), `PositionsSicht`, `Kontext`, `Strategie`-Protokoll |
| Indikatoren | `strategie_indikatoren.py` | Tageswerte nur aus abgeschlossenen Balken, SMA, ATR (gleiche Definition wie `markt.py`), RSI (Wilder, feste Vorlauflänge 100), Schwankung |
| Marktphase | `strategie_marktphase.py` | Phase des Referenz-Index und Regeln je Phase |
| Nachrichten | `strategie_nachrichten.py` | normal / vorsichtig / pause aus Terminkalender und Kursschock |
| Chancen-Bewerter | `strategie_bewertung.py` | Kostenhürde, Chancen-Tabelle, Rangfolge |
| Scanner + Einstieg/Ausstieg | `strategie_swing.py`, `strategie_daytrading.py` | getrennte Logik je Haltedauer |
| Varianten | `strategie_varianten.py` | registrierte Varianten, Einstell-Raster, Auswahlregel, Fingerabdruck |

Die Strategie importiert keine Schutzmodule (Test M26 läuft mit). Halal-Prüfung, Limits, Not-Aus und Pause-Fenster bleiben im Risiko-Modul. Die Strategie kann nur zusätzlich bremsen.

## 3. Logik und Parameter (je Regel ein Satz Begründung)

### 3.1 Marktphase (Referenz: SPY-Tagesdaten, nur als Datenquelle)

SPY wird nie gekauft. Er dient als breiter Markt, weil SPUS für 2016–2019 nicht existiert.

| Phase | Regel | Begründung |
|---|---|---|
| Crash | Schwankung (20 Tage, p. a.) ≥ 40 % **oder** Schluss ≥ 10 % unter dem Hoch der letzten 10 Tage | Niveau von Krisen (2008, 2020) bzw. Ausverkauf in zwei Wochen |
| Hohe Schwankung | Schwankung ≥ 25 % | deutlich über dem langjährigen Mittel (ca. 15–16 %) |
| Aufwärts | Schluss > 200-Tage-Linie und 50 > 200 | verbreitete, nicht eingestellte Trendgrenze. Die zweite Bedingung verringert Fehlwechsel |
| Abwärts | Schluss < 200 und 50 < 200 | Spiegelbild |
| Seitwärts | sonst | Signale widersprechen sich |
| Unbekannt | < 200 Tage Daten oder kein frischer Schluss | ohne Wissen keine neuen Käufe |

| Phase | Swing: erlaubt, Risiko-Faktor | Daytrading: Risiko-Faktor |
|---|---|---|
| Aufwärts | Rücksetzer + Ausbruch, 1,0 | 1,0 |
| Seitwärts | nur Rücksetzer, 0,5 | 1,0 |
| Hohe Schwankung | nur Rücksetzer, 0,5 | 0,5 |
| Abwärts | keine Käufe | 0,5 |
| Crash, unbekannt | keine Käufe | keine Käufe |

Begründung: Long-only im Abwärtsmarkt hat über Nacht einen schlechten Erwartungswert. Ausbrüche brauchen Trend. Daytrading hält nicht über Nacht und hängt weniger am Trend.

### 3.2 Nachrichten (T1: Kalender + Kursschock, kein Nachrichten-Feed)

| Lage | Swing | Daytrading |
|---|---|---|
| Termin (FOMC/CPI/Arbeitsmarkt) | **Pause**, wenn der Ausführungstag (nächster Handelstag) ein Termintag ist. Das Risiko-Modul würde den Kauf zur Eröffnung dort ohnehin sperren. Den Vortag halbiert das Risiko-Modul selbst | FOMC-Tag: **vorsichtig**, Faktor 0,5 den ganzen Tag. CPI/Arbeitsmarkt: die Sperre bis 10:00 macht das Risiko-Modul |
| Kursschock als Ersatz für unangekündigte Nachrichten | SPY schließt ≥ 3 % im Minus: am Folgetag Pause | SPY ≥ 2 % unter Vortagesschluss oder −1 % in 30 Minuten: Pause, solange das gilt |

Ein Schock wird nur aus abgeschlossenen Balken erkannt, also erst nach der Bewegung (kein Look-Ahead). Status „pause“ soll die Zeitmaschine als `KontoZustand.nachrichten_pause = True` setzen.

### 3.3 Swing (Tagesbalken, Entscheidung nach Schluss von Tag D, Ausführung zur Eröffnung D+1)

Vorfilter für jede Aktie: frischer Schluss von D (sonst keine Entscheidung auf alten Kursen), ≥ 200 Tage Historie, Kurs ≥ 5 $, Umsatz ≥ 10 Mio. $ (SIP), Schluss über der eigenen 200-Tage-Linie.

| Setup | Einstieg | Stop / Ausstieg | Begründung |
|---|---|---|---|
| **Rücksetzer** | RSI(2) < 10 (Raster 5/10/15) | Anfangs-Stop Schluss − 3 × ATR(14) (Raster 2,5/3/3,5). Ziel: Schluss > 5-Tage-Linie. Zeitstopp nach 10 Handelstagen | Kurze Rücksetzer in Aufwärtstrends drehen oft innerhalb weniger Tage (bekannter Kurzfrist-Effekt). Der weite Stop verhindert, dass normales Rauschen den Trade beendet. Was nach zwei Wochen nicht dreht, ist gescheitert |
| **Ausbruch** | Schluss über dem höchsten Schluss der 50 Tage davor (Raster 20/50/100), 50 > 200 | Anfangs-Stop wie oben. Nachziehen: Schluss < höchster Schluss seit Einstieg − 3 × ATR | Trendfolge: Neue Hochs in Aufwärtstrends laufen eher weiter. Der Nachzieh-Stop lässt Gewinner laufen |

- Rangfolge: Rücksetzer nach Tiefe (5-Tage-Linie − Schluss) ÷ ATR, Ausbrüche nach Halbjahres-Momentum ÷ (ATR ÷ Kurs). Es werden nur so viele Signale ausgegeben, wie Plätze frei sind.
- Ausstiege laufen als Verkaufs-Signal auf Schlusskurs-Basis (Ausführung D+1). Den Anfangs-Stop hält der Simulator als Stop-Order.
- Mindesthaltedauer: Am Einstiegstag gibt die Strategie kein Verkaufs-Signal.

### 3.4 Daytrading: Ausbruch aus der Eröffnungsspanne (ORB), nur Long

| Regel | Wert | Begründung |
|---|---|---|
| Spanne | erste 15 Minuten ab 9:30 ET (Raster 5/15/30) | lang genug gegen Minutenrauschen, früh genug für den Tag |
| Spanne positiv | Schluss der Spanne > ihre Eröffnung | Käufer haben den Tag eröffnet |
| Einstieg | abgeschlossener Minutenbalken schließt über dem Hoch der Spanne, bis 11:30 ET | später ist zu wenig Tag übrig, um die Kosten zu verdienen |
| Stop | Tief der Spanne | Struktur-Stop. Das Risiko-Modul rechnet mit mindestens 1 × Tages-ATR |
| Ausstieg | Stop oder Zwangsschluss 15:50 ET (Engine) | einfach: kein Ziel, Gewinner laufen bis zum Tagesende |
| Tageswerte | ATR, Umsatz, Vortagesschluss nur aus Tagen **vor** heute | KRITERIEN Abschnitt 4 |
| Datenlücken | fehlen > 20 % der Minuten in der Spanne, wird die Aktie heute ausgelassen. Ein letzter Balken, der älter als 2 Minuten ist, bringt kein Signal | Lücken nicht als Kurs behandeln |
| Rangfolge | (Schluss der Spanne − Vortagesschluss) ÷ ATR | Ersatz für „Aktie im Fokus“ ohne Volumensignal |
| Je Aktie | höchstens 1 Signal pro Tag | keine Wiederholungs-Einstiege |

### 3.5 Chancen-Bewerter

- **Kostenhürde** (alle Varianten außer D03): Rundreise-Kosten (2 Gebühren nach IBKR Fixed, 2 × Slippage, 0,01 % Abgaben) dürfen höchstens **25 %** der erwarteten Bewegung betragen. Erwartete Bewegung: Rücksetzer = Abstand zur 5-Tage-Linie, Ausbruch = 3 × ATR, ORB = 0,5 × Tages-ATR [Annahme]. Die Positionsgröße wird wie im Risiko-Modul geschätzt (Kapital × Risiko ÷ max(Stop-Abstand, ATR), gedeckelt) und mit dem Risiko-Faktor verkleinert. Begründung: Bei 5.000 $ dominieren Mindestgebühren, kleine Bewegungen verdienen ihre Kosten nicht.
- **Chancen-Tabelle** (nur S03): mittleres Ergebnis in R (Vielfache des geplanten Risikos, nach Kosten) je Setup und Marktphase, **nur aus Trades des Einstellfensters**, geschrumpft mit n ÷ (n + 30). Bei ≥ 30 Trades und Erwartung ≤ 0 wird das Setup in dieser Phase nicht gehandelt.
- Die Kostenwerte sind eine Kopie von `konstanten.py`. Ein Test hält beide gleich.

## 4. Varianten-Register-Plan (Höchstzahl 20 je Haltedauer)

Register: `bereiche/trading/varianten-register.json`. Ein Test prüft, dass jede Code-Variante mit gleichem **Fingerabdruck** (SHA-256 über Regeln, Raster, Zielmaß und Auswahlregel) eingetragen ist. Wer etwas ändert, erzeugt eine neue Variante.

| ID | Haltedauer | Regeln | Einstell-Raster |
|---|---|---|---|
| S01 | Swing | Rücksetzer, Marktphase | RSI-Schwelle {5, 10, 15} × Stop {2,5, 3, 3,5} ATR |
| S02 | Swing | Ausbruch, Marktphase | Fenster {20, 50, 100} × Stop {2,5, 3, 3,5} |
| S03 | Swing | beide Setups + Chancen-Tabelle | Stop {2,5, 3, 3,5} |
| S04 | Swing | S01 ohne Marktphase (Gegenprobe) | wie S01 |
| S05 | Swing | S02 ohne Marktphase (Gegenprobe) | wie S02 |
| D01 | Daytrading | ORB, Marktphase, Kostenhürde | Spanne {5, 15, 30} Min. |
| D02 | Daytrading | D01 ohne Marktphase | wie D01 |
| D03 | Daytrading | D01 ohne Kostenhürde | wie D01 |

Damit sind 5 von 20 (Swing) und 3 von 20 (Daytrading) verplant. Der Rest ist Reserve für Änderungen, die nach Ansicht von Abschnitt B entstehen. Jede davon zählt.

**Einstell-Methode (vor dem Walk-Forward festgelegt, für alle gleich):**
1. Im 36-Monats-Einstellfenster jeden Rasterpunkt mit allen Kosten und Limits rechnen.
2. Zielmaß: Sharpe-Quote der täglichen Renditen nach Kosten. Ein Punkt ist ungültig bei Drawdown > 15 % oder zu wenigen Trades (Daytrading < 300, Swing < 120, anteilig aus 500/200 in 60 Monaten). Bei Lücken im Halal-Universum gilt die Mindestzahl anteilig (Abschnitt 8, Z8).
3. Auswahl (Maximin): Es gewinnt der Punkt, dessen schwächster Wert in seiner Nachbarschaft (er selbst und die direkten Nachbarn im Raster) am besten ist. Das ergibt ein Plateau statt einer Nadelspitze. Bei Gleichstand gilt: näher an der Rastermitte, dann höheres Mittel (`waehle_einstellung`).
4. S03: Mit dem gewählten Punkt die Trades des Einstellfensters sammeln, daraus `ChancenTabelle.aus_trades` bauen und diese im Testfenster eingefroren nutzen.

Abschnitt A (2016–2019) darf ich frei anschauen. Jede Ansicht trage ich unter `abschnitt_a_ansichten` ein (Transparenz, zählt nicht als Variante).

## 5. Auftrag an den `trading-entwickler` (Zeitmaschine)

1. **Daten:** `AlpacaQuelle(feed="sip")` für die Historie, `adjustment=raw`. Für die Indikatoren **split-bereinigte** Tagesbalken, nur mit Splits, die bis `jetzt` bekannt waren (Rückwärts-Bereinigung zum Stichtag). Sonst erzeugen Splits falsche Crashs in 200-Tage-Linie, ATR und Momentum. Filter auf Kursniveau (≥ 5 $) und Gebühren pro Aktie mit unbereinigten Kursen. Die Referenz `SPY` muss als Tagesdaten (Daytrading zusätzlich Minuten) in `historie` stehen, mit Instrument „ETF“ im Universum, damit sie nie gekauft wird.
2. **Historie-Vertrag:** Swing: `historie[symbol]` = Tagesbalken (Beginn 00:00 ET wie Alpaca) bis zum letzten abgeschlossenen Tag, mindestens 210 Tage. Daytrading: Tagesbalken der Vortage (mindestens 25, Referenz mindestens 205) **plus** Minutenbalken des laufenden Tages. Listen aufsteigend sortiert. Aus Geschwindigkeitsgründen wachsende Listen statt Kopien übergeben.
3. **Aufruf:** Swing einmal nach Schluss (`jetzt` ≥ 16:00 ET bzw. 13:00 an Halbtagen). Daytrading jede Minute von 9:30 bis 11:30 ET. Pro Walk-Forward-Lauf eine **neue** Strategie-Instanz (die Daytrading-Strategie speichert Tageswerte zwischen).
4. **Kontext bauen:** `positionen` als `PositionsSicht` (mit Einstiegszeit und `setup` aus dem Kauf-Signal, also aus dem Fill-Log), `handelbar` = Halal-erlaubt zum Zeitpunkt (`HalalHistorie`) ∩ Universum am Tag, `freie_plaetze`, `kapital`, `risiko_pro_trade` (wirksam, nach Halbierung), `max_positionsanteil`. Die Kostenannahmen aus `konstanten.py` übergeben (Slippage Swing 5 bp, Daytrading 10 bp, Stresstest doppelt).
5. **Signal → Order:** `menge = floor(min(Kapital × r_eff × signal.risiko_faktor ÷ max(kurs − stop, 1 × ATR), max_pos × Kapital ÷ kurs, abgerechnet ÷ kurs, 0,5 % × Volumen20))`. Als ATR gilt der größere Wert aus Signal und Engine. `begruendung` und `werte` gehen unverändert ins Journal. Verkaufs-Signale: Menge = ganzer Bestand.
6. **Nachrichten:** `strategie.lage(jetzt, historie).nachrichten.status == "pause"` → `KontoZustand.nachrichten_pause = True`. Den Terminkalender (`risiko.Kalender.laden("D:/Firma/trading-daten/terminkalender.json")`) als `termine` übergeben.
7. **Swing-Ausführung (Engine-Lücke, bitte prüfen):**
   - Ein Tagesbalken setzt die Engine-Uhr auf D+1 00:00 ET. Eine Order mit dieser Zeit wird im Tagesbalken D+1 nicht gefüllt (`order.zeit >= b.zeit`), also erst D+2.
   - Ein Tagesbalken beginnt um 00:00 ET. Die zweite Prüfung bei der Füllung scheitert dann an „reguläre Handelszeit“.
   - Vorschlag: Ausführung und Stops für Swing auf **Minutenbalken** des Ausführungstags simulieren (oder einen 9:30-Eröffnungsbalken bilden), Entscheidung auf Tagesbalken. Sonst ist der Swing-Backtest nicht korrekt.
8. **Stop am Einstiegstag (Swing):** Wird der Anfangs-Stop am Kauftag ausgelöst, entsteht ein Kauf und Verkauf am selben Tag. Das widerspricht der Definition „Swing ≥ 1 Handelstag“. Bitte mit dem `risiko-manager` klären, ob das als Risiko-Ausstieg zulässig ist, und im Bericht zählen.
9. **Register-Pflicht:** Die Zeitmaschine wertet Abschnitt B nur für Varianten aus, deren Fingerabdruck im Register steht und deren Anzahl mit `ausgewertet_b` unter 20 liegt. Das Ergebnis trägt sie in `ergebnis_b` ein. Tresor: nur bei `tresor_versuche` = 0, danach 1.
10. **Optional später:** Ein Stop-Nachziehen im Simulator (`stop_anheben`, nur nach oben) würde den Nachzieh-Stop als echte Stop-Order statt als Schlusskurs-Signal ermöglichen. Das wäre eine neue Variante.

## 6. Was Harun bereitstellen muss oder entscheiden soll

- Nichts Neues für die Daten: Der kostenlose SIP-Feed (nur Daten älter als 15 Minuten) reicht für den Backtest. Kein Datenabo nötig.
- **Frage:** Ist SPY als **reine Datenquelle** für die Marktphase in Ordnung (wird nie gekauft)? Alternative: eine Marktbreite aus der Halal-Liste selbst (aufwendiger).
- Später (keine T1-Pflicht): Termine der Quartalszahlen. Swing-Positionen über Quartalszahlen tragen Kurslücken-Risiko. Ein Filter bräuchte vorher bekannte Termine, das wäre eine neue Variante.
- Halal-Abbauregel bleibt offen (`halal/STANDARD.md`). Die Strategie verkauft nicht automatisch, wenn eine Aktie aus der Liste fällt.

## 7. Für den `risiko-manager` zu prüfen

- Look-Ahead: Zeitreise-Tests für Swing (Daten mit Zukunft gegen bis jetzt, auch Tagesbalken vor 16:00) und Daytrading (minutenweise) liegen bei. Bitte selbst mit echten Daten an 5 Stichtagen wiederholen.
- Tageswerte im Daytrading nur vom Vortag (Test vorhanden). RSI und alle Indikatoren haben feste Rückblicke.
- Kopien der KRITERIEN-Werte in der Strategie (Kosten, 5 $, 10 Mio. $) sind per Test an `konstanten.py` gebunden.
- `risiko_faktor` kann nur senken (Prüfung in `Signal`). Die Strategie umgeht kein Limit, die Order wird weiter vom Risiko-Modul geprüft (Test `test_signal_passt_durch_risiko_pruefung`).
- Varianten-Zählung und Fingerabdruck-Test. Die Einstell-Methode steht vor jedem B-Lauf fest.

## 8. Festlegungen vor B, 2026-12-16

Festgelegt ohne Blick auf Ergebnisse (Abschnitt B ist ungesehen). Grundlage: Prüfung `risiko/PRUEFUNG-ZEITMASCHINE-2026-12-16.md` (Z8, K8), Haruns Entscheidung H1 (streng, `halal-historie.json`). Begründung im Detail: `FESTLEGUNGEN-VOR-B-2026-12-16.md`. Im Register unter `festlegungen_vor_b`. Fingerabdrücke unverändert.

**Z8, Einstell-Mindestzahl anteilig (Option A):**
- `anteil` = Handelstage im Einstellfenster mit mindestens einer handelbaren Aktie (Halal erlaubt **und** im Universum) ÷ alle Handelstage des Einstellfensters. Die Zeitmaschine rechnet ihn beim Lauf aus denselben Dateien, deren Prüfsummen im B-Eintrag stehen (Z6).
- Mindestzahl = aufgerundet(Basis × `anteil`), Basis Daytrading 300, Swing 120 (unverändert). Gleich für alle Varianten einer Haltedauer und für alle 10 Fenster.
- `anteil` < 0,25 (weniger als 9 von 36 Monaten): keine gültige Einstellung, das Fenster ist Bargeld (Z4).
- Erwartet mit der Halal-Datei vom 2026-12-16: F1 365/754 → Daytrading 146, Swing 59; F2 490/754 → 195 / 78; F3 618/756 → 246 / 99; F4 742/755 → 295 / 118; F5–F10 → 300 / 120.
- Unverändert: Kriterium 1.4 für die Testfenster (≥ 500/200 gesamt, ≥ 40/15 je Fenster), Drawdown-Grenze 15 %, Zielmaß, Auswahl.
- Code: `strategie_varianten.min_trades_einstellen(haltedauer, anteil)`. Einbau in `zm_walkforward` macht der `trading-entwickler`.

**K8:** Keine Zusatzpunkte Stop 2,4/3,6. 1.11 wird mit der Raster-Näherung geprüft (Begründung in der Festlegungs-Datei).

**Terminkalender in der Strategie:** Die Strategie fragt nur, was zum Entscheidungszeitpunkt bekannt war. Daytrading: `arten(tag, Uhrzeit des Aufrufs)`, Swing (Entscheidung nach Schluss von D): `arten_vortag(D)`. Vorher fragte Daytrading zum Tagesbeginn (zu wenig Wissen, kein Look-Ahead) und Swing den Folgetag zu dessen Beginn (sah unangekündigte Fed-Aktionen ohne Uhrzeit schon am Vorabend, ein Look-Ahead, den das Risiko-Modul am Ausführungstag verdeckte).
