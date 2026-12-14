# Kostenlose KI-Stimmen (Englisch) für Stapelstadt

Abruf aller Quellen: 2026-12-14. Sprache: Englisch (Entscheidung Harun). Nichts installiert, keine Konten angelegt.
Kennzeichnung: **[belegt]** = Quelle abgerufen, **[Vermutung]** = nicht belegt.

## 1. Fazit
Lizenzsicher und kostenlos sind Kokoro (Apache-2.0, läuft auf der CPU, viele feste Stimmen, aber keine Emotionssteuerung), Parler-TTS (Apache-2.0, Stimme und Laune per Textbeschreibung steuerbar, auf dieser Hardware langsam) und Chatterbox (MIT, Emotions-Regler, aber vom Hersteller eingestellt und nur mit Referenz-Aufnahme pro Figur). Alle kostenlosen Online-Stufen scheiden aus: ElevenLabs Free ist laut AGB nicht kommerziell, die kleinste kommerzielle Stufe kostet 6 $/Monat. Die Qualitätsfrage (klingt es nach Figur?) ist nur per Hörtest zu klären.

## 2. Kandidaten (lokal)

| Kandidat | Code | Gewichte | Stimmen | Emotion/Stil | Hardware | Urteil |
|---|---|---|---|---|---|---|
| **Kokoro 82M** | Apache-2.0 [belegt, github.com/hexgrad/kokoro] | Apache-2.0 [belegt, huggingface.co/hexgrad/Kokoro-82M] | 54 Stimmen in 8 Sprachen, davon US-Englisch 11 w / 9 m, UK 4 w / 4 m [belegt, VOICES.md]. Trainiert mit freier Audio und synthetischer Audio kommerzieller TTS, keine Klone [belegt, Model Card]. Eigene Lizenz je Stimme: nicht genannt, Vermutung: gleiche Apache-Lizenz | keine Emotionssteuerung (Model Card nennt keine). Nur Tempo (`speed`) und Zeichensetzung [Vermutung für Tempo-Parameter, Kokoro-API hat ihn] | CPU reicht [belegt: Quellen nennen schneller als Echtzeit auf CPU, 3rd-party-Blogs] | Kandidat 1 |
| **Parler-TTS Mini v1** (880M) | Apache-2.0 [belegt, github.com/huggingface/parler-tts] | Apache-2.0 [belegt, HF-Seite] | 34 benannte Sprecher aus LibriTTS (echte Personen als Trainingsstimmen, Rechtsfrage für Harun) oder nur Beschreibung ohne Namen | Beschreibung per Text: Geschlecht, Tempo, Tonhöhe, "expressive and animated", Hall, Audioqualität [belegt] | CPU geht, GPU-Bedarf nicht angegeben [belegt: keine Angabe]; fp16 ca. 1,8 GB wäre denkbar auf 3 GB [Vermutung] | Kandidat 2 |
| **Chatterbox** (Original 500M, Turbo 350M, Nano 110M) | MIT [belegt, github.com/resemble-ai/chatterbox] | MIT [belegt, HF-Seite Turbo] | nur eine Standardstimme; weitere Stimmen nur per Referenz-Clip (ca. 10 s) | `exaggeration` und `cfg_weight` (0,5 Standard; dramatisch: ca. 0,7+ und 0,3) [belegt]; Turbo: Tags wie [laugh], [chuckle] [belegt] | Python 3.11, Beispiele mit CUDA [belegt]; VRAM nicht angegeben, GTX 1060 3 GB nicht belegt. Nano für CPU gedacht [belegt]. Alle Dateien tragen ein unhörbares Perth-Wasserzeichen [belegt] | Kandidat 3, mit Vorbehalt |

**Wichtig zu Chatterbox:** Das Repo sagt, das Projekt sei seit August 2026 eingestellt, keine Updates und kein Support, der Code bleibt unter MIT als Archiv [belegt, GitHub-README]. Resemble stellt es nicht mehr als kommerzielles Produkt an, die offenen Modelle bleiben frei [belegt, resemble.ai Archivseite per Suche]. Bekannter Fehler: Wasserzeichen-Start scheitert mit neuen setuptools (Issue #588) [belegt].

### Ausgeschlossen (mit Grund)
- **XTTS-v2 (Coqui):** Gewichte nicht kommerziell [belegt, Zusammenfassung Vergleichsartikel, kein Primärbeleg abgerufen].
- **F5-TTS:** Code MIT, aber Gewichte CC-BY-NC wegen Emilia-Trainingsdaten [belegt, github.com/SWivid/F5-TTS].
- **Fish Speech / Higgs / Voxtral:** nicht kommerziell oder gesonderte Vereinbarung [Vermutung, nur aus Vergleichsartikel, nicht gegengeprüft].
- **StyleTTS2:** Code MIT, aber die vortrainierten Modelle verlangen den Hinweis an Hörer, dass die Sprache synthetisch ist (oder Erlaubnis der Sprecher); Inferenz hängt von GPL-Paket ab (oder schlechterer MIT-Ersatz); auf älteren GPUs hochfrequentes Rauschen [belegt, README]. Zu umständlich.
- **Piper:** Repo archiviert 6.10.2025, Nachfolger `piper1-gpl` (Name deutet auf GPL, nicht bestätigt); Stimmen-Lizenzen je Datensatz unterschiedlich [belegt/teilweise]. Keine Emotionssteuerung, daher nicht in der Auswahl.
- **Orpheus-TTS:** Apache-2.0 mit Emotions-Tags und 8 englischen Stimmen, aber Llama-3B-Basis (3 Mrd. Parameter), Llama-Lizenz ungeprüft, GPU-Bedarf unbelegt [belegt/Vermutung]. Auf 3 GB VRAM unwahrscheinlich.
- **Qwen3-TTS (Apache-2.0):** hat VoiceDesign (Stimme per Beschreibung) und Emotions-Anweisungen, aber 1,7B-Modell für Instruktionssteuerung; 0,6B-CustomVoice-Seite nennt ebenfalls Instruct, das README nur für 1,7B (Widerspruch). Englische Stimmen Ryan und Aiden (beide männlich). Keine Windows- oder VRAM-Angaben [belegt]. Auf GTX 1060 3 GB und 8 GB RAM unwahrscheinlich, **beobachten**.
- **Edge-TTS u. ä. inoffizielle Dienste:** nicht geprüft, Nutzungsbedingungen unsicher, nicht empfohlen.

## 3. Online-Stufen
- **ElevenLabs Free:** 10.000 Credits/Monat; AGB: "Free users may only use the Services for non-commercial purposes" [belegt, elevenlabs.io/terms-of-use, Abruf 2026-12-14]. **Ausgeschlossen** für den Kanal. Kleinste kommerzielle Stufe: Starter, 6 $/Monat (erster Monat 1 $, jährlich 60 $), 30.000 Credits, Commercial License [belegt, elevenlabs.io/pricing; Zuordnung der Tabelle schlecht lesbar].
- Andere Online-Dienste (Google, Azure, Amazon, OpenAI): nicht geprüft; Free-Tier-Bedingungen nicht abgerufen.

## 4. Plattformregeln (Fakten)
- **YouTube "inauthentic content"** (Stand Seite 15.7.2025): Nicht monetarisierbar sind massenhaft erzeugte, sich stark ähnelnde Videos, Vorlagen-Geschichten ohne eigenen Wert, KI-Inhalte auf generischen Vorlagen. Serien mit unterschiedlichen Geschichten bleiben erlaubt. Text-to-Speech wird auf der Seite nicht erwähnt [belegt, support.google.com/youtube/answer/1311392]. Heißt: Die Stimme ist nicht das Problem, sondern ob Folgen nach Schablone aussehen [Einschätzung].
- **Offenlegung KI-Inhalte:** Pflicht bei realistischen Inhalten; "unrealistic content" (z. B. voll animierte Fantasiewelt) ist ausgenommen; Skripthilfe per KI ist Kleinigkeit; eigene Stimme klonen ist Kleinigkeit [belegt, support.google.com/youtube/answer/14328491]. Synthetische Stimme für fiktive Cartoon-Figuren wird nicht ausdrücklich genannt. **Rechtsfrage für Harun:** ob das Label trotzdem sicherheitshalber gesetzt wird (laut Seite wirkt es sich nicht auf Monetarisierung aus).

## 5. Hörtest: 3 Kandidaten mit Anleitung
Alles auf D:. Auf C: nichts Größeres. Python 3.14 passt nicht (kokoro < 3.13, kokoro-onnx < 3.14 [belegt, PyPI]). Lösung: portables Python 3.12.10, Embeddable-Paket `https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip` (offiziell, Größe nicht abgerufen, ca. 10 MB [Vermutung]). Das Embeddable-Paket hat kein pip: `python312._pth` bearbeiten (Zeile `#import site` zu `import site`), dann `get-pip.py` von bootstrap.pypa.io ausführen [Vermutung, Standardweg, nicht abgerufen]. Ob ein `venv` ohne Admin ginge, ist nicht belegt.

### Kandidat 1: Kokoro über kokoro-onnx (empfohlen als Erstes)
Warum onnx: kein PyTorch nötig (viel kleiner), läuft auf CPU. `kokoro-onnx` 0.6.1 (19.8.2026), MIT, Python 3.10–3.13 [belegt, PyPI]. Modell Apache-2.0.
```
D:\Firma\tools\python312\python.exe -m pip install --target D:\Firma\tools\kokoro\lib kokoro-onnx soundfile
```
(oder `-m pip install` im portablen Python; Zielordner `D:\Firma\tools\kokoro`)
Modelldateien (GitHub-Release `model-files-v1.1` von thewh1teagle/kokoro-onnx, Größen [belegt]): `kokoro-v1.0.onnx` 326 MB (fp32), `kokoro-v1.0.fp16.onnx` 164 MB, `kokoro-v1.0.int8.onnx` 114 MB (schnellste, geringste Qualität [Vermutung]), `voices-v1.0.bin` 28 MB. Nach `D:\Firma\tools\kokoro\modelle\`.
Gesamtgröße: ca. 0,5 GB mit Bibliotheken (onnxruntime-Größe nicht abgerufen) [Vermutung].
Aufruf (Skizze): `Kokoro(model, voices).create(text, voice="af_heart", speed=1.0, lang="en-us")`, Ausgabe mit soundfile als WAV. Die genaue API vor Test prüfen.
Stimmvorschläge (Hörtest, Klangqualität laut Kokoro-Note, Eignung ist Vermutung):
- **Kip** (aufgedreht, Teen): `af_bella` (A-), `af_nicole` (B-), `af_heart` (A); Tempo `speed` 1.15–1.25
- **Nubo** (nervös, junger Mann): `am_puck` (C+), `am_fenrir` (C+), `am_michael` (C+); Tempo 0.95. Männerstimmen sind schwächer bewertet (viele D/F+).
- **Rakel** (kühl, trocken): `bf_emma` (B-), `af_nicole`; Tempo 0.9, Pausen per Satzzeichen ("..." oder Komma)
- **Fiep** (hoch, verspielt): hochgezogene Stimme `af_sky` oder `af_bella`, Tempo 1.3; Tonhöhe danach per ffmpeg `asetrate`/`rubberband` um 2–4 Halbtöne anheben (klassischer Weg) [Vermutung]
- **Moss** (tief, uralt, langsam): `bf_emma` oder `bm_george` (C), `speed` 0.6–0.7, danach per ffmpeg tiefer stellen und Hall [Vermutung]
Steuerung: nur Tempo, Zeichensetzung, danach ffmpeg. Echte Emotion (Lachen, Flüstern) geht nicht.
Risiko: Stimmen klingen für mehrere Figuren verwandt, weil nur ca. 20 US-Stimmen existieren.

### Kandidat 2: Parler-TTS Mini v1
```
D:\Firma\tools\python312\python.exe -m pip install --target D:\Firma\tools\parler torch (CPU-Variante) transformers git+https://github.com/huggingface/parler-tts.git
```
PyTorch CPU-Variante vom Index `https://download.pytorch.org/whl/cpu` (ca. 0,2 GB [Vermutung]); GPU-Variante (CUDA) ca. 2,5+ GB [Vermutung]. Modell `parler-tts/parler-tts-mini-v1`, 880M Parameter [belegt], Download ca. 3–4 GB [Vermutung], Zielordner per Umgebungsvariable `HF_HOME=D:\Firma\tools\hf-cache`. Gesamt ca. 4–7 GB.
Steuerung per Beschreibung (belegt, Beispiele von der Model Card), z. B.:
- Kip: "A young female speaker delivers very expressive and animated speech with fast speed and high pitch, very clear audio."
- Nubo: "A young male speaker with a slightly nervous, hesitant delivery, moderate speed, close recording, very clear audio."
- Rakel: "A female speaker with a monotone, dry and calm delivery, slightly slow, very clear audio."
- Fiep: "A female speaker with a very high pitch, playful and fast delivery, very clear audio."
- Moss: "A female speaker with a very low pitch, very slow and quiet delivery, very clear audio."
Beschreibungen sind meine Entwürfe, ob das Modell sie so umsetzt, ist **Vermutung**. Sprecher-Konsistenz zwischen Sätzen schwankt laut README; benannte LibriTTS-Sprecher (Jon, Lea, Gary, Jenna, Mike, Laura) vermeiden, wegen Regel "keine Stimmen echter Personen" (Rechtsfrage/Regelfrage für Harun).
Tempo: Hörtest auf CPU wahrscheinlich viele Sekunden pro Satz [Vermutung].

### Kandidat 3: Chatterbox (Original oder Turbo)
Python 3.11 getestet [belegt], daher wäre ein zweites portables Python 3.11 nötig, oder 3.12 auf eigenes Risiko. Install: `pip install chatterbox-tts` mit CUDA-PyTorch (ca. 2,5+ GB, [Vermutung]) + Modell ca. 1–2 GB [Vermutung]. Zielordner `D:\Firma\tools\chatterbox`, `HF_HOME` auf D:.
Steuerung: `exaggeration` 0,3–1,0, `cfg_weight` 0,2–0,5 (hohe Übertreibung beschleunigt, kleines cfg_weight verlangsamt) [belegt]. Turbo: Tags `[laugh]`, `[chuckle]`.
Eine einzige Standardstimme; für 5 Figuren braucht es je einen 10-Sekunden-Referenz-Clip. Quelle der Clips: Harun's eigene Stimmtest-Aufnahmen (eigene Stimme, laut YouTube-Seite beim Klonen der eigenen Stimme unkritisch) oder Kokoro-Ausgaben als Referenz. Letzteres ist **Vermutung** (Klangqualität, keine Lizenzprüfung der Ausgaben).
Risiken: eingestellt (keine Fixes), 3 GB VRAM nicht belegt, Wasserzeichen in jeder Datei (kein Verbot, aber bekannt), setuptools-Problem (#588).

## 6. Empfohlene Reihenfolge
1. Kokoro-onnx zuerst (klein, CPU, null Lizenzfragen). Mit den Testsätzen aus `bereiche/youtube/stimmtest/SPRECHZETTEL.md` (englisch neu schreiben, die jetzigen sind deutsch) und 2 Varianten pro Figur.
2. Reicht der Ausdruck nicht: Parler-TTS (Beschreibung statt fester Stimme).
3. Chatterbox nur, wenn Emotion fehlt und die Hardware mitspielt. Qwen3-TTS beobachten.
4. Bleibt alles zu "Roboter": ElevenLabs Starter 6 $ für einen Monat (Freigabe nötig).

## Offene Fragen
- Rechtsfrage für Harun: KI-Label bei synthetischen Cartoon-Stimmen (Seite sagt unrealistische Inhalte ausgenommen).
- Rechtsfrage für Harun: Kokoro-Stimmen: Model Card nennt keine eigene Stimmlizenz; Trainingsdaten teils synthetisch von geschlossenen TTS-Anbietern.
- Parler-TTS: benannte Sprecher sind echte Personen im Trainingsdatensatz.
- Halal: Gesang/Musik nicht betroffen, Sprache unkritisch (Entscheidung bei Harun).

## Quellenqualität
Gut: GitHub-Repos und Hugging-Face-Karten per WebFetch, PyPI, elevenlabs.io/terms-of-use, support.google.com/youtube. Schwach: Vergleichsartikel (bitdoze, pinggy, assemblyai-Blog, SEO/Affiliate, widersprüchlich zur Chatterbox-Einstellung). Keine Belege zu GTX 1060 3 GB für irgendein Modell, keine Hörproben bewertet.
