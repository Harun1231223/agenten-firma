# Stimmen verfremden für Stapelstadt (Recherche 2026-12-14)

Abrufdatum aller Quellen: 2026-12-14. "belegt" = Herstellerseite/Doku gelesen, "Vermutung" = nicht belegt.

## 1. Fazit
Der klassische Weg (Tonhöhe, Formanten, Effekte) ist kostenlos, offline und rechtlich am einfachsten; die Qualität entscheidet der Hörtest. Wenn er nicht reicht, ist ElevenLabs Voice Changer der einfachste KI-Weg (ab 6 $/Monat), lokale KI auf der GTX 1060 3 GB ist unbelegt und mit Lizenzfallen behaftet.

## 2. Lokale Open-Source-Wandlung
| Tool | Lizenz (belegt) | Hardware | Anmerkung |
|---|---|---|---|
| RVC (RVC-Project WebUI) | Repo MIT; README sagt nichts zu kommerzieller Nutzung. Abgeleitete Forks (z. B. Applio) teils nur nicht-kommerziell, und jedes Stimmmodell hat eigene Lizenz. [GitHub](https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI) | Keine VRAM-Angabe. Community-Forks erzwingen für "1060" FP32; "unter 4 GB" ist Drittbehauptung. Inferenz auf 3 GB: plausibel, nicht belegt (Vermutung). Setup manuell: Python 3.12, venv, ffmpeg, CUDA-11.8-Torch für ältere Karten; kein fertiges Windows-Paket. | Braucht pro Zielstimme ein trainiertes Modell (min. 10 Min saubere Sprache). Training auf 3 GB: Vermutung, eher nein. |
| Seed-VC | GPL-3.0 laut GitHub-Seitenleiste; Hugging-Face-Karte widersprüchlich (MIT/GPL). Repo am 2025-11-21 archiviert (read-only). [GitHub](https://github.com/Plachtaa/seed-vc) | Keine VRAM-Angabe; Tests auf RTX 3060 Laptop. Kleinstes Modell 25M Parameter. Zero-Shot mit 1-30 s Referenzclip. 3 GB: Vermutung. | Zero-Shot ist ideal für "Stimme aus Referenz"; Sprachen nicht gelistet; Qualität auf Deutsch unbelegt. |
| OpenVoice V1/V2 | MIT, "free for commercial and research use". [GitHub](https://github.com/myshell-ai/OpenVoice) | Keine Angabe. | Klont Tonfarbe, V2 nativ EN/ES/FR/ZH/JA/KO, Deutsch nicht gelistet. Eher TTS-Nachbau als echte Stimm-1:1-Wandlung. |

Fazit lokal: Für Haruns Rechner nichts belegt; Aufwand hoch (manuelles Python-Setup, Modelle auf D:). Seed-VC ist GPL-3.0 (Pflichten bei Weitergabe von Code, für reine Nutzung der Ausgabe nach üblicher Lesart unproblematisch, Rechtsfrage für Harun) und tot. Nicht empfohlen vor einem Test.

## 3. Zielstimmen (Herkunft)
- Eigene Stimme als Basis: eigene Aufnahme, danach verfremden. Unproblematisch.
- Stimm-Design (ElevenLabs): `voice_id` einer designten Stimme kann als Ausgabestimme genutzt werden ([Doku](https://elevenlabs.io/docs/capabilities/voice-changer)). Lizenzdetails zu designten Stimmen nicht gesondert geprüft (offen).
- RVC-Modelle aus Communities: Herkunft oft Promis/Spiele-Synchronsprecher, Lizenzen unklar. Nicht verwenden (Goldene Regel 3).
- Eigene synthetische Zielstimmen aus Zero-Shot-Referenzen: Referenz muss selbst aufgenommen oder lizenzfrei sein (z. B. Haruns eigene klassisch verfremdete Takes).

## 4. Online-Dienste
- ElevenLabs ([Preise](https://elevenlabs.io/pricing), Seite ohne Datum): Free 0 $ (keine kommerzielle Lizenz), Starter 6 $/Monat (30.000 Credits, kommerziell, Instant Cloning), Creator 22 $ (121.000), Pro 99 $ (600.000). Voice Changer: 1.000 Credits/Minute, also ca. 30 Min Audio im Starter. Welche Pläne Voice Changer enthalten, aus der Seite nicht sicher lesbar, vor Kauf prüfen. Drittseiten nennen API 0,12 $/Min (nicht verifiziert).
- Voice Changer: Emotion/Betonung bleiben, v1 Multilingual 29 Sprachen inkl. Deutsch, Segmente max. 5 Min, Option `pitch_shift_semitones`. [Doku](https://elevenlabs.io/docs/capabilities/voice-changer). Deutsche Qualität nur Herstellerwerbung, kein unabhängiger Test gefunden (Vermutung).
- Datenschutz ([Privacy Policy](https://elevenlabs.io/privacy-policy)): Eingaben inkl. Stimme können für Modellentwicklung genutzt werden (Rechtsgrundlage berechtigtes Interesse); Opt-out im Konto, wirkt nur für die Zukunft; Stimmdaten bis 3 Jahre nach letzter Nutzung; Speicherung USA (DPF/SCC); Stimm-Verifikation kann biometrisch sein. Rechtsfrage für Harun.
- Alternativen: Fish Audio Free (8.000 Credits, laut Drittblogs kommerziell erlaubt), Cartesia ab ca. 5 $ (Drittblogs, Okt/Nov 2026, SEO-Niveau, nicht verifiziert). Kits.ai v. a. Gesang; Voice.ai nennt keine kommerziellen Rechte (Dupple, Okt 2026). Kein Preis geprüft.

## 5. Plattformregeln (Fakten)
- YouTube [Hilfe 14328491](https://support.google.com/youtube/answer/14328491): Offenlegung bei realistischen veränderten/synthetischen Inhalten; "Creators don't need to disclose non-realistic content that's made with AI"; animierte, klar unrealistische Inhalte ausgenommen; Klonen der eigenen Stimme für Voice-over/Dubs steht bei den Beispielen ohne Offenlegung. YouTube kann trotzdem automatisch ein Label setzen, wenn Titel/Beschreibung KI erwähnen.
- YPP [Hilfe 1311392](https://support.google.com/youtube/answer/1311392): "inauthentic content" (seit 2025-07-15 umbenannt) betrifft massenproduzierte, wiederholende, template-artige Inhalte; Serien mit eigener Story pro Folge sind erlaubt; KI-Werkzeuge für eigene Figuren/Geschichten ausdrücklich okay. AI-Stimmen werden dort nicht erwähnt. Risiko liegt in Wiederholung, nicht in Verfremdung.
- TikTok: Hilfeseite [About AI-generated content](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content) leitet um, Text nicht abrufbar. Laut Suchzusammenfassung: Kennzeichnung für realistische KI-Bilder/Audio/Video verlangt, bei komplett/stark KI-bearbeitetem Inhalt empfohlen; TikTok-Effekte werden automatisch gelabelt. Ob Cartoon-Stimmen betroffen sind: nicht belegt. Sicher: Schalter "AI-generated content" beim Hochladen ist kostenlos setzbar.
- Bewertung, ob Kennzeichnung nötig/ratsam: Rechtsfrage für Harun. Einschätzung (Vermutung): bei klassischem Weg nichts nötig, bei KI-Wandlung einfach vorsichtshalber setzen kostet wenig Reichweite.

## 6. Rangfolge
1. Klassisch (ffmpeg/Python): 0 Euro einmalig, Aufwand ca. 1 Std Setup pro Figur, danach Skript-Batch pro Folge (Vermutung: 10-30 Min je Folge). Zuerst die Hörprobe des animationsstudios abwarten.
2. ElevenLabs Starter als 1-Monats-Test: 6 $ einmalig im Test, danach 6-22 $/Monat. Aufwand pro Folge: Takes hochladen, Figuren zuordnen, herunterladen (Vermutung: 20-40 Min). 30 Min Audio/Monat reichen nur für kurze Folgen, sonst Creator.
3. Hybrid: eigene Aufnahme mit klassischer Vorverfremdung, KI nur für 1-2 Hauptfiguren.
4. Lokal RVC/Seed-VC/OpenVoice: nur testen, wenn 1 und 2 enttäuschen. GTX 1060 3 GB unbelegt, hoher Bastelaufwand.

Geld-Freigabe-Vorschlag (nur falls Hörprobe klassisch nicht reicht): ElevenLabs Starter 6 $ (ca. 5-6 EUR), 1 Monat, Opt-out gegen Training aktivieren, jährlich nicht buchen. Konto legt Harun selbst an.

## 7. Offene Fragen
- Rechtsfrage für Harun: KI-Kennzeichnung der verfremdeten Stimme bei YouTube/TikTok.
- Rechtsfrage für Harun: DSGVO beim Upload der eigenen Stimme in die USA.
- Hörtest Deutsch (ElevenLabs Voice Changer) fehlt.
- Lizenz für ElevenLabs Voice Design Ausgaben nicht geprüft; Seed-VC-Lizenz GPL vs MIT widersprüchlich.

## 8. Kleinster Test (1-2 Wochen)
Tag 1-3: dieselbe 60-Sekunden-Szene mit 5 Figuren klassisch verfremden, 5 Nicht-Eingeweihte (nur schriftlich, über Harun) fragen "Wie viele Sprecher? Natürlich oder Chipmunk?". Tag 4-7: gleiche Szene in ElevenLabs (nach Freigabe Starter) und Vergleich. Entscheidung nach Hörtest, nicht nach Preis.
