---
name: projekt-start
description: Legt ein neues Spiel- oder App-Projekt in seinem Bereich an und definiert es als Experiment mit Hypothese, Test, Messgröße, Frist und Abbruchkriterium.
argument-hint: "<spiele|apps> <projektname>"
disable-model-invocation: true
---

Starte das Projekt: **$ARGUMENTS** (erstes Wort = Bereich, Rest = Name; Name klein, mit Bindestrichen).

1. Prüf in `data/projekte.json` und der `ROADMAP.md` des Bereichs, ob dort schon ein Projekt in Arbeit ist. Regel: pro Bereich nur eins, bis es Zahlen hat. Falls ja, frag Harun, welches pausiert.
2. Kopiere `bereiche/_vorlage-projekt/` nach `bereiche/<bereich>/<name>/`.
3. Der `game-designer` schreibt `KONZEPT.md` (Kern-Mechanik, Zielgruppe, Prototyp-Umfang für 1–2 Wochen, Plattform mit Begründung, Monetarisierung im Halal-Rahmen, Figuren aus `universum/BIBEL.md`).
4. Füll `PROJEKT.md` mit Harun aus. Höchstens 5 Fragen auf einmal. Pflicht: Zielgruppe, Hypothese, kleinster Test, Messgröße, Frist, Abbruchkriterium.
5. Trag das Projekt in `data/projekte.json` ein, die ersten Aufgaben in `data/aufgaben.json` (mit Agent), einen Eintrag in `data/aktivitaet.json`. Danach `npm run check-data`.
6. Entscheidung mit Datum in `firma/ENTSCHEIDUNGEN.md`, Log-Zeile in der `ROADMAP.md` des Bereichs.
