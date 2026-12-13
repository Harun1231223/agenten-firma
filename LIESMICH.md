# Agenten-Firma: Anleitung

Dein eigenes Team aus Claude-Agenten in einem Ordner. Die Hauptsitzung ist deine **rechte Hand**. Sie plant, verteilt Arbeit an sechs Fach-Agenten und hält dich auf dem Laufenden. Alles, was nach außen geht, bereitet sie vor, und du sendest es selbst.

```
agenten-firma/
├── CLAUDE.md               ← Verfassung: Rollen, Regeln, Ablauf (liest Claude immer zuerst)
├── .claude/
│   ├── agents/             ← das Team: rechercheur, entwickler, pruefer, kommunikation, marketing, content-produzent
│   └── skills/             ← deine Befehle: /arbeitstag, /briefing, /scouting, /idee, ...
├── firma/                  ← Gedächtnis der Firma: Strategie, Ideen, Zahlen, Freigaben
├── projekte/_vorlage/      ← Vorlage für jedes neue Projekt
└── postausgang/            ← sendefertige Mails und Nachrichten für dich
```

## 1. Einrichten (einmalig, ca. 45–60 Minuten)

**Schritt 1: Vorab klären (5 Minuten)**
Schau in deinen Vertrag fürs Praxissemester, ob du eine Nebentätigkeit melden musst. Ein Gewerbe brauchst du erst, wenn Geld fließt. Die rechte Hand erinnert dich dann daran.

**Schritt 2: Git und GitHub (10 Minuten)**
- Git installieren: https://git-scm.com/downloads
- Ein GitHub-Konto anlegen, falls du keins hast: https://github.com
- Auf GitHub ein neues **privates** Repository namens `agenten-firma` anlegen, ohne README.

**Schritt 3: Claude Code installieren (10 Minuten)**
- Installation nach der offiziellen Anleitung: https://code.claude.com/docs/en/overview
- Im Terminal `claude` eingeben und mit deinem **Pro-Konto** anmelden (nicht mit einem API-Schlüssel, sonst funktionieren die geplanten Aufgaben nicht).

**Schritt 4: Ordner einrichten (5 Minuten)**
- Die ZIP-Datei an einen festen Ort entpacken, z. B. in `Dokumente/agenten-firma`.
- Im Terminal in den Ordner wechseln und hochladen (`DEINNAME` ersetzen):
  ```
  cd agenten-firma
  git init
  git add .
  git commit -m "Start Agenten-Firma"
  git branch -M main
  git remote add origin https://github.com/DEINNAME/agenten-firma.git
  git push -u origin main
  ```
  Alternativ startest du `claude` im Ordner und schreibst: „Richte Git ein und lade den Ordner in mein privates GitHub-Repository agenten-firma hoch.“

**Schritt 5: Erste Sitzung, die rechte Hand lernt dich kennen (15 Minuten)**
- Im Ordner `claude` starten. Wenn gefragt wird, ob du dem Ordner vertraust: ja.
- Erste Nachricht:
  > Lies CLAUDE.md und firma/STRATEGIE.md. Stell mir die Fragen, die du brauchst, um den Rahmen in STRATEGIE.md an mich anzupassen (Zeit, Budget, Fähigkeiten, Interessen, was ich nicht machen will).
- Fragen beantworten. Danach `/scouting` eingeben und die erste Ideenbewertung abwarten.

**Schritt 6: Wochenbriefing automatisch (10 Minuten)**
- In Claude Code `/schedule` eingeben oder https://claude.ai/code/routines öffnen.
- Das Repository `agenten-firma` auswählen und Claude den GitHub-Zugriff erlauben, wenn danach gefragt wird.
- Zeitplan: wöchentlich, z. B. Sonntag 18 Uhr. Prompt aus Abschnitt 4 unten einfügen.
- Zum Testen einmal **Run now** drücken.

**Schritt 7: Handy einrichten (5 Minuten)**
- Claude-App auf dem iPhone mit demselben Konto anmelden und Benachrichtigungen erlauben. Dort siehst du die Läufe der geplanten Aufgabe. Details: https://code.claude.com/docs/en/mobile

**Schritt 8: Konten erst bei Bedarf**
YouTube-, TikTok-, Etsy- oder andere Konten legst du erst an, wenn ein Projekt sie wirklich braucht. Die rechte Hand trägt das dann in `firma/FREIGABEN.md` ein. Werkzeuge für Videos (z. B. ffmpeg, Remotion) installiert der Content-Produzent beim ersten Video-Projekt selbst, nach deiner Bestätigung im Terminal.

## 2. Deine Befehle

| Befehl | Wofür |
|---|---|
| `/arbeitstag 60` | Normale Arbeitssitzung: Die rechte Hand wählt die wichtigste Aufgabe für 60 Minuten und verteilt sie an das Team |
| `/briefing` | Wochenbriefing mit Stand, Zahlen, deinen To-dos, Chancen und Empfehlung |
| `/scouting` | Neue Chancen und Trends recherchieren und bewerten |
| `/idee <Idee>` | Eine eigene Idee ehrlich bewerten lassen |
| `/projekt-start <name>` | Ein Projekt als Experiment mit Frist und Abbruchkriterium anlegen |
| `/freigaben` | Alles anzeigen, was du senden, freigeben oder entscheiden musst, mit fertigen Texten |
| `/antwort <Mail>` | Eine eingegangene Mail einfügen und die Antwort sendefertig bekommen |
| `/zahlen` | Die echten Zahlen der Woche eintragen |

## 3. Wochenrhythmus (Vorschlag)

- **Sonntagabend (automatisch):** Scouting und Wochenbriefing laufen in der Cloud, du liest das Ergebnis in der Claude-App.
- **Sonntag oder Montag, 10 Minuten:** `/zahlen` und `/freigaben`, also Mails senden und Entscheidungen treffen.
- **2–3 Abende pro Woche, je 30–90 Minuten:** `/arbeitstag 60`
- **Zwischendurch:** Antworten von Kontakten mit `/antwort` bearbeiten.

## 4. Automatisches Wochenbriefing einrichten

Claude Code kann Aufgaben nach Zeitplan in der Cloud ausführen, auch wenn dein Rechner aus ist. Das geht mit dem Pro-Abo, zählt aber zu deinem Nutzungskontingent.

1. Das GitHub-Repository aus Abschnitt 1, Schritt 2 muss existieren, und Claude braucht Zugriff darauf.
2. In Claude Code `/schedule` eingeben oder auf https://claude.ai/code/routines gehen.
3. Repository auswählen, Zeitplan wöchentlich (z. B. Sonntag 18 Uhr), und diesen Prompt einfügen:

```
Du bist Haruns rechte Hand in der Agenten-Firma. Lies CLAUDE.md.
Führe zuerst die Anweisungen aus .claude/skills/scouting/SKILL.md aus,
danach die aus .claude/skills/briefing/SKILL.md.
Committe alle geänderten Dateien mit der Nachricht "Wochenbriefing <Datum>" und pushe sie.
Schreib in deine letzte Nachricht die Abschnitte "In 30 Sekunden",
"Du musst tun" und "Meine Empfehlung" aus dem Briefing, damit Harun sie in der App lesen kann.
Sende nichts nach außen und gib kein Geld aus.
```

4. Die Läufe siehst du in der Claude-App. Benachrichtigungen am Handy kannst du laut Doku über die Claude-App aktivieren: https://code.claude.com/docs/en/mobile
5. Wichtig: Die Cloud-Läufe pushen standardmäßig auf einen Branch mit `claude/` am Anfang. Hol dir die Änderungen vor deinem nächsten `/arbeitstag` mit `git fetch` und einem Merge, oder lass das die rechte Hand erledigen.

## 5. Pro-Kontingent schonen

- `rechercheur`, `pruefer`, `kommunikation` und `marketing` laufen auf Sonnet, das schont das Kontingent. `entwickler` und `content-produzent` nutzen das Modell der Hauptsitzung (`model: inherit`), weil Code und Medien dort mehr Qualität brauchen. Ändern kannst du das in `.claude/agents/*.md` in der Zeile `model:`.
- Lieber eine fokussierte Sitzung als viele kleine Nachfragen.
- Mit `/usage` in Claude Code siehst du, wie viel du verbraucht hast.
- Wenn du regelmäßig ans Limit stößt **und** die Firma Geld verdient, ist das das Signal für ein Upgrade (siehe Upgrade-Regel in STRATEGIE.md).

## 6. Ausbaustufen, wenn es läuft

1. **Mail-Entwürfe direkt im Postfach:** Mit einem Mail-Connector (MCP) kann der Kommunikations-Agent Entwürfe direkt in deinem Postfach anlegen, und du klickst nur noch auf „Senden“. Lass das Senden selbst trotzdem bei dir.
2. **Weitere geplante Aufgaben:** z. B. täglich um 7 Uhr neue Anfragen auf Plattformen sammeln oder wöchentlich prüfen, ob die Kunden-Websites erreichbar sind.
3. **Neue Rollen**, sobald ein Projekt sie braucht: z. B. `support` für Kundenfragen, `buchhaltung` für Rechnungsentwürfe, `seo` für Websites. Neue Datei in `.claude/agents/` anlegen, und die rechte Hand in CLAUDE.md über die neue Rolle informieren.
4. **24/7-Dienste für Kunden** (z. B. ein KI-Telefonassistent) laufen nicht über dein Abo, sondern über die Claude-API mit Abrechnung nach Verbrauch. Erst angehen, wenn ein Kunde dafür bezahlt.

## Die drei Regeln, die das Projekt retten

1. **Nichts geht ohne dich nach außen.**
2. **Erfolg nur mit echten Zahlen.** Trag sie jede Woche ein, sonst rät die rechte Hand.
3. **Jedes Projekt hat ein Abbruchkriterium.** Beenden ist kein Scheitern, sondern spart Zeit für das nächste Experiment.
