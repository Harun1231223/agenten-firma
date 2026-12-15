# Anleitung: Daten-Zugang für den Trading-Bot (Freigabe 21)

Nur Harun. Dauer ca. 15 Minuten. Kosten: 0 €. Es wird **kein echtes Geld** eingezahlt und kein Handel mit echtem Geld freigeschaltet.

**Wichtigste Regel:** Schlüssel und Topic-Namen **nie in den Chat kopieren**, nur selbst in die Datei `.env` schreiben. Die Datei steht in `.gitignore` und kommt nie ins Git.

## 1. Alpaca-Paper-Konto (Kursdaten + Spielgeld-Depot)

1. Im Browser `https://alpaca.markets` öffnen, „Sign Up“ und mit E-Mail und Passwort registrieren, E-Mail bestätigen.
2. Wähle nur das **Paper-Konto** (Spielgeld). Fragt Alpaca nach Ausweis, Wohnsitz-Nachweis, Bankverbindung oder Einzahlung: **abbrechen** und mir Bescheid geben. Das ist für Paper nicht nötig, und echtes Geld gibt es erst ab T3 nach eigener Freigabe.
3. Im Dashboard oben links sicherstellen, dass das **Paper**-Konto ausgewählt ist (nicht „Live“).
4. Auf der Startseite rechts bei „API Keys“ auf „Generate New Keys“ (bzw. „Regenerate“) klicken. Es erscheinen **Key ID** und **Secret Key**. Der Secret Key wird nur einmal angezeigt, also gleich in Schritt 3 eintragen.
5. Die Marktdaten laufen über den kostenlosen Basic-Tarif (IEX). Kein Daten-Abo abschließen.

## 2. ntfy für Handy-Meldungen (optional, später nötig für T2)

1. App **ntfy** auf dem Handy installieren (Play Store bzw. App Store).
2. Einen langen, zufälligen Topic-Namen erzeugen, mindestens 32 Zeichen. Wer den Namen kennt, kann die Meldungen lesen. In PowerShell auf dem PC:
   `-join ((48..57)+(97..122) | Get-Random -Count 36 | ForEach-Object {[char]$_})`
3. In der App „+“, den Namen als Topic abonnieren (Server: ntfy.sh).

## 3. Werte in `.env` eintragen

1. Im Explorer `D:\Firma\agenten-firma\bereiche\trading\bot\` öffnen.
2. `.env.example` kopieren und die Kopie in **`.env`** umbenennen. Windows fragt wegen der Endung nach, mit „Ja“ bestätigen.
3. `.env` mit dem Editor (Notepad) öffnen und eintragen:
   - `ALPACA_KEY_ID=` Key ID aus Schritt 1.4
   - `ALPACA_SECRET_KEY=` Secret Key aus Schritt 1.4
   - `NTFY_TOPIC=` Topic-Name aus Schritt 2 (darf leer bleiben)
   - `SEC_USER_AGENT=` **erst einmal leer lassen.** Die SEC verlangt für den Abruf der Geschäftsberichte einen Namen und eine E-Mail-Adresse, die bei jedem Abruf mitgesendet werden. Welche Adresse du dafür nimmst (z. B. eine eigene für die Firma), entscheidest du. Wir fragen dich, wenn es so weit ist.
4. Speichern, Editor schließen.

## 4. Fertig melden

Schreib mir nur „Alpaca eingetragen“, **ohne Schlüssel**. Danach prüft der `trading-entwickler` die Verbindung mit `feed_pruefen` (nur lesend, Paper) und klärt, welche Kursdaten-Historie der kostenlose Tarif wirklich liefert.

Ein Schlüssel ist versehentlich in den Chat, in eine Mail oder in Git gelangt? Dann im Alpaca-Dashboard „Regenerate“ klicken. Damit ist der alte Schlüssel sofort ungültig.
