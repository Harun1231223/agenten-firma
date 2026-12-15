# Maengel behoben (2026-12-15)

Gebaut vom `trading-entwickler`. Nur Paper/Backtest, keine Strategie-Logik, keine Commits, kein Live-Abruf. Grundlage: `risiko/PRUEFUNG-GERUEST-2026-12-15.md`, Entscheidung Harun zu M20 (Kapital beim Neustart = neuer Hoechststand).

## Testlauf
`D:\Programme\python312\python.exe bereiche\trading\bot\pytest_lauf.py`: **293 passed, 0 xfailed, 0 failed**. In `tests/test_risiko_pruefung.py` wurden NUR die 21 `@mangel(...)`-Zeilen entfernt (30 Testfaelle), Testlogik unveraendert (Zeilenenden CRLF erhalten). Neue Tests: `tests/test_maengel_behoben.py` (+ Fixtures `tests/fixtures/`).

## Tabelle
| Nr. | Stand | Wie | Test |
|---|---|---|---|
| M1 | behoben | Zweites Tor bei der Fuellung (`Bot._fuell_pruefer` ruft `pruefe_order` mit aktuellem Konto, Fuellzeit, Fuellkurs). Teilorders im selben Balken: erst die erste fuellt, die weiteren werden abgelehnt und im Journal protokolliert. Siehe Hinweis unten | `test_M1_*` |
| M2 | behoben | Positionsgroesse wird fuer Bestand plus neue Menge geprueft (mit hoeherem von Kurs und letztem Positionskurs) | `test_M2_*` |
| M3 | behoben | Fuellung wird mit dem echten Eroeffnungskurs neu geprueft. Zusaetzlich: Marktkurs der Engine, Referenzkurs darf hoechstens 5 % abweichen (technischer Schutzwert, nicht aus KRITERIEN), gerechnet wird mit dem hoeheren Kurs | `test_M3_*`, `test_M3_referenzkurs_*` |
| M4 | behoben | Liste vor ihrem Stand = unbekannt. Eintrag vor seinem Einreichungsdatum = unbekannt, ohne Einreichungsdatum = unbekannt. Neu `HalalHistorie`: Status je Stichtag aus einzelnen Einreichungen (juengste <= Tag, hoechstens 120 Tage alt) | `test_M4_*` (+4 neue) |
| M5 | behoben | Neues `branchen.py`: Weissliste ueber SIC-Spannen (engste gewinnt) und GICS-Namen, englische Schluesselwoerter. Nur "erlaubt" kommt zur Kennzahlenpruefung, "unklar" = nicht erlaubt. Tests: Commercial Banks (6021, 6022), Casinos (7990, 7993, 7948), Brauereien (2082-2085), Defense/Ruestung (3480-3489, 3760-3769, 3795, Text "Defense"), Tabak, Versicherung, Kreditgeber. Deutsche Woerter sind nie erlaubt | `test_M5_*`, `test_halal_*`, `test_branchen_*` |
| M6 | behoben | Halbierung als gespeicherter Zustand, endet erst bei neuem Hoechststand | `test_M6_*` |
| M7 | behoben | Swing-Vortag halbiert auch die Positionsgroesse (10 % statt 20 %) | `test_M7_*` |
| M8 | behoben | Verfall (Daytrading: nur am Entscheidungstag, Swing: bis naechster Handelstag), vollstaendige Neupruefung bei Fuellung (Tagesverlust, Wachter-/Nachrichtenpause, Halal, Melder, Zeit) | `test_M8_*` |
| M9 | behoben | `erforderliche_aktionen(z, jetzt)` liefert Zwangsschluss ab 15:50 ET (Halbtag 12:50). `Bot.balken` ruft ihn am Balkenende selbst auf | `test_M9_*` |
| M10 | behoben | Halbtage (Tag nach Thanksgiving, 24.12., 3.7. nach Regel) und Sonderschliessungen (Liste ab 2000, von Hand gepflegt) in `zeit.py`, Schluss je Tag | `test_M10_*` |
| M11 | behoben | Naive Zeit blockiert (und `zu_et` wirft). Engine-Uhr: Order mit Zeit vor dem letzten verarbeiteten Balkenende wird blockiert und protokolliert | `test_M11_*` |
| M12 | behoben | Fehlendes Tagesumsatz/Tagesvolumen = kein Kauf. Engine-Werte aus `markt.py` koennen nur verschaerfen | `test_M12_*` |
| M13 | behoben | ATR: Engine rechnet 14-Tage-ATR aus abgeschlossenen Tagen, nimmt den groesseren Wert von Strategie und Daten. Eigene Pruefung `atr_pruefung`. Der alte M13-Test prueft nur den Namen der Pruefung, die Wirkung belegen neue Tests | `test_M13_*` (alt + 3 neu) |
| M14 | behoben | Kaufgebuehr wird je Position gefuehrt und anteilig vom Ergebnis abgezogen | `test_M14_*` (+ Teilverkauf) |
| M15 | behoben, woertlich | Stop beruehrt: Fuellung zur Eroeffnung des naechsten Balkens, schlechterer Wert aus Stop und Eroeffnung. (Alte Simulator-Tests angepasst) | `test_M15_*` |
| M16 | behoben | Ohne STOP-, NOTSTOPP- und Hoechststand-Pfad keine Kaeufe. Hoechststand (und Halbierung) atomar in `daten/HOECHSTSTAND.json`, beim Start geladen, defekte Datei = keine Kaeufe | `test_M16_*` (alt + 3 neu) |
| M17 | behoben | `GeprueftOrder` traegt HMAC-Siegel ueber den Inhalt; `replace` mit anderen Werten wirft TypeError | `test_M17_*` (+1) |
| M18 | behoben | Symbol wird in Order, Position, Balken grossgeschrieben (keine Leerzeichen-Korrektur, " AAPL" bleibt blockiert) | `test_M18_*` |
| M19 | behoben | `Bot._tageswechsel`: T+1-Freigabe und neuer Tagesbeginn beim ersten Ereignis eines neuen ET-Tages | `test_M19_*` (2 neu) |
| M20 | behoben | `Bot.neustart_pruefen`: nur mit `NEUSTART-FREIGABE`, danach Hoechststand = Kapital beim Neustart, gespeichert, Not-Stopp loest nicht sofort wieder aus | `test_M20_*` |
| M21 | behoben | Verkauf, Stop, Not-Aus, Schluss werden gemeldet (nur Symbol, Richtung, Menge, Grund) | `test_M21_*` |
| M22 | behoben | Nicht gedeckte oder bei Fuellung abgelehnte Orders stehen im Journal (`blockierte_orders`) | `test_M22_*`, `test_M8_verfallene_*` |
| M23 | **offen** | Fehlendes ntfy-Topic sperrt Kaeufe noch nicht (Unit-Tests laufen ohne Topic). Gehoert zu T2, Schalter fuer den Paper-Betrieb folgt | - |
| M24 | behoben | Swing-Tagesverlust meldet an Harun (einmal je Tag) | `test_M24_*` |
| M26 | behoben | Statischer Test: Strategie-Dateien duerfen Schutzmodule nicht importieren, kein `open/exec/eval/setattr/os.`; kein Schutzmodul importiert die Strategie | `test_M26_*` |
| bekannt: EDGAR | Code fertig, nicht live | `edgar.py`: submissions (SIC, Einreichungsdatum) und companyfacts (Schulden, Anlagen, Umsatz, Zinseinnahmen je Einreichung). User-Agent nur aus `.env` (`SEC_USER_AGENT`, Platzhalter in `.env.example`), 5 Anfragen/s. Tests nur mit synthetischen Fixtures. **Marktkapitalisierung** steht nicht im Bericht: `mit_marktkap` muss aus Kurs x Aktienzahl ergaenzt werden, bis dahin Status unbekannt | `test_edgar_*` |
| bekannt: Survivorship | Schnittstelle fertig, keine Daten | `universum.py` (Format im Modul, `am(tag)`, `anteil_ohne_kursdaten`, Strafrechnung-Grenze 5 %). Quellen: (1) SEC EDGAR Formularindizes plus Form 25 (kostenlos, ohne Konto); (2) Alpaca `assets?status=inactive` (braucht Paper-Konto von Harun). Nicht heruntergeladen. Offen: Kurshistorie delisteter Firmen | `test_universum_*` |
| bekannt: IEX/SIP | als Datenmerkmal gefuehrt, Frage offen | `Balken.feed`, `DatenQuelle.feed`, `AlpacaQuelle(feed="iex"/"sip")`, `iex_abdeckung` (>= 90 %), `feed_pruefen` (eine Abfrage-Serie, nur von Hand). Alpaca-Doku: Basic "equities: IEX only" in Echtzeit, Historie "latest 15 minutes" beschraenkt. Ob die **Historie** mit `feed=sip` (aelter als 15 Min.) im Basic-Tarif geht, steht in der Doku nicht eindeutig, wird erst mit Schluesseln per `feed_pruefen` geklaert. Bis dahin: iex | `test_feed_*`, `test_iex_*` |

## Hinweise und Abweichungen
- **M1:** Die Pruefung bei der Einreichung zaehlt offene Orders bewusst nicht mit. `test_M1_...positionsgroesse` ruft viermal `assert bot.order(...)` auf und verlangt trotzdem eine Position unter 25 %: nur das Fuellungs-Tor erfuellt das. Die Grenzen gelten damit fuer die tatsaechlich gefuellte Position (Konto, Positionsgroesse, Anzahl, Summenrisiko). Folge: Mehrfachorders werden angenommen und erst bei der Fuellung abgelehnt (im Journal sichtbar).
- `tests/conftest.py` angepasst (nicht die Pruefdatei): `mk_zustand` setzt die drei Pflichtpfade, `mk_order` setzt Liquiditaetswerte (sonst blockiert M12 jeden Standardkauf).
- Alte eigene Tests angepasst: Halal-Branchen jetzt englisch/SIC, Stop-Fuellung im naechsten Balken.
- Neue Konstante `REFERENZKURS_MAX_ABWEICHUNG = 5 %` ist ein technischer Schutz, nicht aus KRITERIEN: Wert pruefen.

## Was offen bleibt
- **Marktdaten-Pflicht:** Ohne Historie im Tracker (< 15 Tage fuer ATR, < 20 Tage fuer Volumen) gelten die Aufrufer-Werte. Die Zeitmaschine muss vor dem Handelsbeginn eine Aufwaermzeit einlesen. Ein Schalter, der ohne Engine-Daten jeden Kauf sperrt, fehlt noch (Unit-Tests laufen ohne).
- M23, Zeitplaner/Dauerlauf, Wachter-Anbindung, Broker-Paper, echter Terminkalender, Limit-Orders im Simulator (aus der Pruefung, vor T2).
- Branchen-Zweifelsfaelle (unklar = gesperrt) als Frage an Harun: Hotels/Casino-Hotels (SIC 70xx), Restaurants (58xx), Supermaerkte (54xx), Fleischverarbeitung (2010-2019), Medien/Film/Kabel (27xx, 48xx, 78xx), Flugzeugbau/Schiffbau/Wehrelektronik (372x, 373x, 3812), Broker (62xx), Immobilien/REITs (65xx, 67xx). Die SIC-Zuordnung ist [Annahme] des Entwicklers.
- Sonderschliessungen vor 2000 und kuenftige muessen von Hand nachgetragen werden.
- `data/trading.json` unveraendert (Aufgabe `buero`).
