# Verified free Bengaluru Kannada resources

These free, publicly verified resources supplement your daily Anki FSRS reviews and live speaking missions with extra native Bengaluru audio and listening exposure.

## Open-source repositories and Anki decks

- **Nithya Kannada (`thejeshgn/nithya-kannada`):** [github.com/thejeshgn/nithya-kannada](https://github.com/thejeshgn/nithya-kannada) (CC BY-NC-SA 4.0). Short conversational everyday lessons and Anki decks (`NithyaKannada_1`, `NithyaKannada_2`) recorded by Bengaluru locals. Good for extra native-voice listening practice.
- **Spoken Kannada Course (`prayanks/kannada-course`):** [github.com/prayanks/kannada-course](https://github.com/prayanks/kannada-course) and live site [prayanks.github.io/kannada-course](https://prayanks.github.io/kannada-course/). 22 short Bengaluru street and neighbor phrase pages (auto rides, darshini food, society staff, UPI) with Edge TTS audio.
- **AnkiWeb native minimal sound pairs deck:** Search AnkiWeb for *Kannada minimal sound pairs and 70+ basic daily sentences* for native Bengaluru recordings contrasting retroflex vs dental consonants (`n/ṇ`, `l/ḷ`, `d/ḍ`).

## Free web and audio tools

- **Kannada Kalike:** [kannadakalike.org](https://kannadakalike.org). Practical spoken listening modules recorded in natural Karnataka contexts.
- **Swalpa:** [swalpa.org](https://swalpa.org). Community-built Bengaluru spoken Kannada site with short phrase lessons and podcasts.
- **LearnKannada.org:** [learnkannada.org](https://learnkannada.org). Free downloadable Spoken Kannada Part 1 and Part 2 PDF reference sheets.

## Upgrading TTS audio (optional)

By default, `kannada-srs build-audio` uses free Microsoft Edge neural voices (`kn-IN-GaganNeural` and `kn-IN-SapnaNeural`). If you later want even more natural Bengaluru cadence and English-Kannada code-switching, export a Sarvam AI API key and rebuild:

```bash
export SARVAM_API_KEY="your_key"
uv run kannada-srs build-audio --provider sarvam --force
uv run kannada-srs build-deck
```
