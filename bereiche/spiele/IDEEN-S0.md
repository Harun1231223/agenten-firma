# Spielideen für den ersten Prototyp (S0, Stand 2026-12-14)

Rahmen: 2D-Browser (HTML5/Phaser oder Godot-Web), Grafik aus einfachen Formen per Code, nur Geräusche, kurze Sessions (1–3 Min pro Runde), Budget 0 €. Release zuerst itch.io, dann CrazyGames Basic Launch (Recherche 2026-12-14).
Universum: Die Bibel ist noch ein leeres Gerüst (Y0 bis 2026-12-23). Es gibt noch keine Figuren. Die Ideen nutzen deshalb nur eine **Platzhalter-Rolle** (Hauptfigur als einfache Form mit einer Farbe) und werden nach Y0 an die echten Figuren gekoppelt. Neue Figuren nur über den youtube-autor.
Vergleiche mit Genres sind Einordnung, keine Zahlen. Keine Spielerzahlen oder Einnahmen sind belegt.

---

## Idee A: "Stapelturm" (Arbeitstitel)

**Logline:** Du lässt Formen von oben fallen und baust einen Turm, der nicht umkippen darf, bis ein Sturm kommt.

**Kern-Schleife:** (1) Ein Block schwebt hin und her, ein Klick lässt ihn fallen. (2) Er landet auf dem Turm, Physik entscheidet, ob er hält, wackelt oder fällt. (3) Jede 10. Etage kommt Wind: der Turm schwankt, ruhiges Platzieren zählt. Runde endet beim Umkippen, Ziel ist die Höhe, sofort neuer Versuch.

**Warum es funktionieren kann:** Einknopf-Geschicklichkeits- und Physik-Stapelspiele sind ein etabliertes Genre auf Browser-Portalen (Genre-Einordnung, Vermutung ohne Zahlen). Kurze Runden und Highscore passen zu Portal-Sessions. Risiko: Genre ist voll, Abgrenzung nötig (Wind-Mechanik, Figur als Baumeister).

**Universum:** Platzhalter-Figur steht als Baumeister neben dem Turm und reagiert (zittert, jubelt). Später: eine Figur der Bibel mit ihrem Running Gag als Reaktion.

**Prototyp (drin):** Ein Block-Typ-Set (3 Formen), Physik (Matter.js in Phaser), Höhenzähler, Wind ab Etage 10, Neustart, Geräusche (selbst erzeugt per Code). **Nicht drin:** Menüs, Level, Fortschritt, Skins, Online-Ranglisten, Musik.

**Risiken:** Physik-Gefühl braucht Feintuning; austauschbar wirkend; Kopie-Gefahr zu bekannten Stapelspielen: eigene Optik und Wind-Mechanik als Unterschied.

**Monetarisierung S3 (halal):** Portal-Werbung (Halal-Frage zu Werbekategorien vorher klären, Rechtsfrage für Harun), optional Pay-what-you-want auf itch.io, kosmetische Block-Farben als Festpreis ohne Zufall.

**TikTok:** Sehr stark: Turm wackelt, fällt in Zeitlupe um, in 3 Sekunden verständlich.

---

## Idee B: "Funkenkette" (Arbeitstitel)

**Logline:** Du zeichnest mit dem Finger/Maus eine Kettenreaktion, damit ein Funke eine Reihe Dominosteine, Kugeln und Hebel bis zum Ziel bringt.

**Kern-Schleife:** (1) Ein Rätselraum zeigt Start und Ziel. (2) Du platzierst 3 bis 5 Teile (Rampe, Kugel, Hebel). (3) Du drückst Start, siehst die Kette ablaufen, und sie gelingt oder scheitert, Sofort-Wiederholung. Sterne für wenige Teile.

**Warum es funktionieren kann:** Physik-Puzzle mit kurzen Leveln ist ein bekanntes Portal-Genre (Vermutung, Genre-Einordnung). Der Ablauf ist sichtbar und teilbar. Schwäche: Levelbau kostet Inhalt, die Kernzeit bis zum "mehr Content" ist länger.

**Universum:** Platzhalter-Figur sitzt am Ziel und wartet. Später: Orte der Bibel als Räume (z. B. Werkstatt einer Figur).

**Prototyp (drin):** 5 handgebaute Level, 3 Teiltypen, Physik, Start/Reset, Sternewertung. **Nicht drin:** Leveleditor, Fortschritts-Speicher über Sitzungen, Welten, Musik, Story.

**Risiken:** Level-Design ist Handarbeit und schwer automatisch zu testen; Physik-Determinismus; mehr Umfang als A und C; Ähnlichkeit zu bestehenden Rube-Goldberg-Spielen: eigene Optik und Figur.

**Monetarisierung S3 (halal):** Portal-Werbung (wie A), Level-Pack als Festpreis auf itch.io, kein Zufall.

**TikTok:** Gut: die Kettenreaktion ist ein Kurzclip ("Wird es klappen?"), aber setzt Level-Idee voraus, nicht ganz so sofort wie A.

---

## Idee C: "Kurz vor Schluss" (Arbeitstitel)

**Logline:** Eine kleine Figur sammelt in 30 Sekunden so viele Münzen wie möglich, während der Boden unter ihr Stück für Stück wegbricht.

**Kern-Schleife:** (1) Die Figur läuft/springt automatisch, du steuerst mit einer Taste/Klick die Richtung. (2) Münzen geben Zeit und Punkte, Bodenplatten fallen nach kurzer Zeit weg. (3) Runde endet beim Fallen, Highscore, sofort neu. Jede Runde etwas schneller.

**Warum es funktionieren kann:** Arcade-Survival mit kurzen Runden und Highscore passt zu Portalen (Genre-Einordnung, Vermutung). Einfachste Umsetzung, schnell spielbar. Schwäche: wenig Tiefe, Wiederkehr braucht Varianten (Hindernisse, Figuren).

**Universum:** Hauptfigur ist direkt die Spielfigur. Hier ist der Bezug am engsten: jede Bibel-Figur kann als Skin/Variante auftauchen, jede mit eigenem Gag beim Fallen.

**Prototyp (drin):** Ein Raster, Boden fällt nach Zeit, Münzen, Punktezähler, Neustart, Geräusche. **Nicht drin:** Zusatzfiguren, Power-ups, Menüs, Ranglisten, mehrere Arenen.

**Risiken:** Schnell langweilig; nur Spaß, wenn Steuerung "knackig" ist; kein starkes Alleinstellungsmerkmal.

**Monetarisierung S3 (halal):** Portal-Werbung (wie A), Figuren-Skins als Festpreis ohne Zufall, Pay-what-you-want auf itch.io.

**TikTok:** Gut: Fallen im letzten Moment ist ein klarer Clip-Moment, Fail-Clips mit Figur-Gag.

---

## Vergleich (1 = schwach, 5 = stark)

| | A Stapelturm | B Funkenkette | C Kurz vor Schluss |
|---|---|---|---|
| Umsetzbarkeit in 1–2 Wochen | 4 | 2 | 5 |
| Spaß-Potenzial | 4 | 4 | 3 |
| Clip-Tauglichkeit | 5 | 4 | 4 |
| Universum-Bezug | 3 | 3 | 4 |
| **Summe** | **16** | **13** | **16** |

## Empfehlung

**Idee A "Stapelturm"** als Prototyp. Sie ist in 1–2 Wochen machbar, die Clip-Tauglichkeit ist am höchsten (der fallende Turm braucht keine Erklärung), und die Wind-Mechanik gibt einen eigenen Dreh. Idee C ist die sichere Rückfalloption (gleiche Summe, am leichtesten zu bauen, engster Figurenbezug), falls das Physik-Gefühl bei A nicht in 3 Tagen stimmt. Idee B ist zu aufwendig für S1 und bleibt Reserve für später. Der Universum-Bezug wird nach Y0 (2026-12-23) mit echten Figuren nachgezogen.
