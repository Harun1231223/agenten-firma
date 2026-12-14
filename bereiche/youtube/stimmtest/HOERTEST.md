# Hörtest: was du in welcher Reihenfolge hörst

Dateien in `varianten/`. Pro Figur eine Datei `vergleich-<figur>.mp3` (kip, nubo, rakel, fiep, moss), alles zusammen in `vergleich-alle.mp3` (Reihenfolge Kip, Nubo, Rakel, Fiep, Moss, vor jeder Figur ein langer tiefer Ton).

**Abschnitte pro Figur, angesagt durch Piepse (kein Sprecher):**

| Piepse | Abschnitt | Was es ist |
|---|---|---|
| 1 | A | Deine Aufnahme, Variante A (Tonhöhe/Klangfarbe verändert) |
| 2 | B | Deine Aufnahme, Variante B |
| 3 | KI 1 | Kokoro-KI-Stimme 1 (gleiche englische Sätze) |
| 4 | KI 2 | Kokoro-KI-Stimme 2 |

Solange deine Aufnahmen fehlen, enthalten die Dateien nur die KI-Teile (3 bzw. 4 Piepse, die Zuordnung bleibt gleich). Die KI-Stimmen einzeln: `ki-<figur>-1.mp3`, `ki-<figur>-2.mp3`.

| Figur | KI 1 | KI 2 |
|---|---|---|
| Kip | af_bella, Tempo 1.20 | af_heart, Tempo 1.25 |
| Nubo | am_puck, 0.95 | am_michael, 0.92 |
| Rakel | bf_emma, 0.90 | af_nicole, 0.88 |
| Fiep | af_sky, 1.30, höher + Flanger | af_bella, 1.30, höher + Phaser |
| Moss | bf_emma, 0.65, tiefer + Hall | bm_george, 0.65, tiefer + Hall |

Zum Bewerten: Trifft die Stimme die Figur (Sprechzettel „Spielen“)? Deine Aufnahme, KI oder gemischt? Das Urteil trifft Harun.

---

## Runde 2 (nach Haruns Urteil zu Runde 1)

**Kip ist gesetzt:** `ki-kip-final.mp3` (Kokoro af_heart, Tempo 1.20, kein Effekt). Läuft in `vergleich2-alle.mp3` einmal am Anfang als Referenz.
Für Nubo, Rakel, Fiep, Moss: kein Verbiegen mehr (kein Tonhöhen-/Formant-Shift, keine Modulationseffekte, kein Hall). Nachbearbeitung nur Hochpass 70 Hz und Lautheit -18 LUFS. Zögern/Pausen kommen aus dem Text („…“, „I— I measured it“).
Runde-1-Dateien (`ki-*`, `vergleich-*`) bleiben unverändert.

Dateien in `varianten/`: `vergleich2-<figur>.mp3` (nubo, rakel, fiep, moss) und `vergleich2-alle.mp3`. Einzeln: `kokoro-<figur>-1/2.mp3`, `parler-<figur>-1/2.mp3`.
**Piepse pro Figur (Tabelle: 1-4 gelten je Figur neu):** 1 = kokoro-1, 2 = kokoro-2, 3 = parler-1, 4 = parler-2.

Parler-TTS Mini v1 (Apache-2.0): Stimme per englischer Beschreibung, keine Namen echter Sprecher. Seed fix (derselbe Seed vor jedem Satz); gleiche Beschreibung + Seed ergibt wieder die gleiche Stimme.

| Piepse | Variante | Engine / Stimme / Beschreibung | Seed | Tempo |
|---|---|---|---|---|
| 1 | Nubo: kokoro-nubo-1 | Kokoro `am_adam` (en-us), gezögerter Text, kein Effekt | - | 0.95 |
| 2 | Nubo: kokoro-nubo-2 | Kokoro `am_echo` (en-us), gezögerter Text, kein Effekt | - | 0.97 |
| 3 | Nubo: parler-nubo-1 | Parler-TTS Mini v1: "A young man speaks in a soft, slightly nervous voice at a moderate pace, hesitant and careful, with a mid-low pitch. Very close-sounding recording, no background noise." | 101 | modellgesteuert (nicht gesetzt) |
| 4 | Nubo: parler-nubo-2 | Parler-TTS Mini v1: "A young man with a gentle, anxious delivery, quiet and a little breathy, speaking carefully with small pauses. Clear, close recording, no background noise." | 102 | modellgesteuert (nicht gesetzt) |
| 1 | Rakel: kokoro-rakel-1 | Kokoro `af_sarah` (en-us), gezögerter Text, kein Effekt | - | 0.95 |
| 2 | Rakel: kokoro-rakel-2 | Kokoro `bf_isabella` (en-gb), gezögerter Text, kein Effekt | - | 0.95 |
| 3 | Rakel: parler-rakel-1 | Parler-TTS Mini v1: "A woman in her twenties speaks calmly with a dry, cool and controlled delivery, slightly slow, low-mid pitch, monotone with subtle irony. Very clear, close recording, no background noise." | 201 | modellgesteuert (nicht gesetzt) |
| 4 | Rakel: parler-rakel-2 | Parler-TTS Mini v1: "A confident young woman speaks in a quiet, composed and slightly sarcastic way, measured pace, smooth voice. Very close-sounding recording, no background noise." | 202 | modellgesteuert (nicht gesetzt) |
| 1 | Fiep: kokoro-fiep-1 | Kokoro `af_nova` (en-us), gezögerter Text, kein Effekt | - | 1.1 |
| 2 | Fiep: kokoro-fiep-2 | Kokoro `af_sky` (en-us), gezögerter Text, kein Effekt | - | 1.08 |
| 3 | Fiep: parler-fiep-1 | Parler-TTS Mini v1: "A young woman speaks with a high pitch, a playful, giggly and very animated delivery, fast speed, light and breathy. Very clear, close recording, no background noise." | 301 | modellgesteuert (nicht gesetzt) |
| 4 | Fiep: parler-fiep-2 | Parler-TTS Mini v1: "A cheerful girl with a bright, high-pitched, bubbly and energetic voice, speaking quickly and laughing a little. Clear, close recording, no background noise." | 302 | modellgesteuert (nicht gesetzt) |
| 1 | Moss: kokoro-moss-1 | Kokoro `bf_lily` (en-gb), gezögerter Text, kein Effekt | - | 0.92 |
| 2 | Moss: kokoro-moss-2 | Kokoro `bf_alice` (en-gb), gezögerter Text, kein Effekt | - | 0.92 |
| 3 | Moss: parler-moss-1 | Parler-TTS Mini v1: "A very old woman speaks slowly and softly with a warm, low, slightly raspy voice, long pauses, very close-sounding recording, no background noise." | 401 | modellgesteuert (nicht gesetzt) |
| 4 | Moss: parler-moss-2 | Parler-TTS Mini v1: "An elderly woman speaks very slowly in a deep, gentle, gravelly whisper-like voice, calm and wise, with long pauses. Very close recording, no background noise." | 402 | modellgesteuert (nicht gesetzt) |

Hinweis Text: Kokoro bekommt die gezögerten Textfassungen (siehe `KOKORO_TEXT` in `runde2.py`), Parler die Sätze aus dem Sprechzettel (`...` wird zu Komma). Moss/Fiep klingen dadurch inhaltlich leicht anders gesetzt, nicht schlechter oder besser.
Das Urteil trifft Harun.
