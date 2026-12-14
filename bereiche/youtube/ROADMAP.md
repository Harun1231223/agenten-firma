# Bereich YouTube: Animations-Stories

**Status:** Y0 Serienbibel
**Verantwortlich:** Writers' Room (`youtube-autor`, `skript-doktor`), `animationsstudio`, `pruefer`. Harun lädt hoch und liefert die Zahlen aus YouTube Studio.
**Messgrößen:** `KENNZAHLEN.md`, Werte in `data/content.json` und `data/kennzahlen.json`

Wichtig aus dem ersten Scouting: Monetarisierung erst ab den YPP-Schwellen (aktuell recherchieren lassen), YouTube monetarisiert keine schablonenhaften Massenvideos. Darum gilt Qualität vor Menge, und jede Folge braucht einen eigenen Beitrag.

## Stufen

| Stufe | Ziel | Kriterien zum Weitergehen | Frist | Abbruchkriterium |
|---|---|---|---|---|
| **Y0 Serienbibel** | Welt, Figuren, Ton, Format | `universum/BIBEL.md` vollständig (≥ 3 Figuren, Welt, Ton, Format, „Was jede Folge besonders macht“), Skript-Doktor-Gutachten, Harun bestätigt | 2026-12-23 | – |
| **Y1 Piloten** | 2–3 unterschiedliche Formate (z. B. 3–5-min-Sketch-Folge, 8–10-min-Abenteuer, Short-Serie) | je 1 Pilot fertig, Prüfer „bereit“, von Harun hochgeladen, je 1–2 Shorts als Trailer | 2027-01-24 | Studio schafft keinen Piloten in akzeptabler Qualität (Harun ≤ 2/5): Animationsstil vereinfachen, nach 2. Versuch Bereich überdenken |
| **Y2 Pilot-Auswertung** | bestes Format nach Zahlen | ≥ 14 Tage Daten je Pilot: Klickrate, durchschnittliche Wiedergabedauer, Zuschauerbindung (z. B. % nach 30 s). Gewinner-Format festgelegt | 2027-02-14 | Alle Piloten unter Mindestwerten (werden vor Upload festgelegt, z. B. Bindung nach 30 s < 50 %) und 2 Überarbeitungen ohne Verbesserung |
| **Y3 Serie** | regelmäßige Folgen im Gewinner-Format | Rhythmus, den das Kontingent trägt (z. B. 1 Folge alle 2 Wochen), Abonnenten und Wiedergabezeit wachsen | 2027-06-30 | Nach 10 Folgen < 100 Abonnenten oder fallende Bindung: beenden oder Format wechseln |
| **Y4 Monetarisierung** | YPP erreicht | Schwellen erreicht, Antrag nach Freigabe, Impressum geklärt | offen | – |

## Regeln
KI-Inhalte nach Plattformregeln kennzeichnen. Nur eigene oder lizenzierte Musik und Assets (Musik grundsätzlich nur nach Haruns Freigabe). Shorts sind Trailer für die langen Folgen.

## Log
- 2026-12-14: Bereich angelegt
- 2026-12-14: Humor- und Format-Recherche fertig (`firma/recherche/2026-12-14-youtube-humor-formate.md`, im Dashboard unter „Recherchen“). Vorschlag: Loop-Gag-Shorts plus Langform-Mini-Serie, Texttafel nur als Kleintest. YPP-Schwellen für neue Kanäle verdoppeln sich laut YouTube-Blog ab 01.02.2027. Zielgruppe (Kinder oder ab ca. 13) entscheidet Harun (Freigabe 15), danach Serienbibel.
- 2026-12-14: Harun (Nr. 15): Zielgruppe Jugendliche/Allgemein ab ca. 13, kein Kinder-Content. Vorgaben für die Bibel: roter Faden über die Folgen, aber Abwechslung; Humor plus Spannung, sodass Folgen auf TikTok als mehrteilige Parts laufen und indirekt für den Kanal werben. Nächster Schritt: Serienbibel (youtube-autor).
- 2026-12-14: Serienbibel v1 „Stapelstadt“ (youtube-autor, `universum/BIBEL.md`, im Dashboard unter „Universum“). Gutachten skript-doktor: „überarbeiten“ (Netz nimmt Stürzen die Spannung, sprachlose Figuren wirken wie Kinderprogramm, Staffelrätsel zu durchschaubar, Namen Fiep/Moss auf Marken prüfen). Harun: als erster Versuch okay.
- 2026-12-14: Harun: alles zuerst auf Englisch. Offen für Stimme: Figuren sprechen (eigene verfremdete Stimme oder kostenlose KI-Stimme). Stimmtest gebaut (`stimmtest/`): ffmpeg und Kokoro (Apache-2.0) auf D:. Hörtest Runde 1: Kip = Kokoro af_heart, Tempo 1.20 (gesetzt); Rest zu robotisch → Runde 2 mit Kokoro ohne Effekte und Parler-TTS. Haruns eigene Aufnahmen stehen noch aus. Danach Bibel überarbeiten (mit englischen Dialogen, Freigabe 16).
