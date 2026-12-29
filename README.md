# Bengaluru Kannada

A science-based spoken Bengaluru Kannada learning system designed for 5 to 8 minute daily sessions in Side-Quest Mode (scalable to 15 to 20 minutes; configured in `progress.yaml` and `docs/daily_protocol.md`). Built for learners who speak English, Hindi, and conversational Telugu (no Telugu script required), focusing strictly on colloquial Bengaluru street speech (`ಆಡುಮಾತು`) rather than formal literary Kannada.

## How the system works

1. **Audio-first FSRS Anki decks:** Listening cards play padded native-speed Kannada audio with zero text on the front (`listen`), avoiding L1 spelling interference. Production cards prompt real Bengaluru situations (`produce`), single-slot grammar patterns (`cloze`), and Telugu false-friend or literary-vs-street contrasts (`contrast`).
2. **Spoken Telugu and Hindi transfer layer:** Every item maps directly to spoken Telugu and Hindi equivalents (romanized only, zero Telugu script) and explicitly drills high-risk false friends (`bēku` vs `kāvali`, `bēḍa` vs `vaddhu`, `gottilla` vs `telīdu`).
3. **Real-world TBLT speaking missions:** Every week pairs Anki flashcards with 30 to 60 second Bengaluru street micro-missions (complete with likely local replies and a recovery phrase) and 10-minute partner role-plays plus 60s / 45s / 30s fluency sprints.
4. **Field mining (`logs/noticing.yaml`):** Phrases you overhear on the street compile into a `Bengaluru Kannada::Field Mined` subdeck so real life feeds directly back into FSRS.

## Quickstart

```bash
# 1. Install dependencies (already synced if cloned with uv)
uv sync

# 2. Validate curriculum YAML and SLA constraints
uv run kannada-srs validate

# 3. Generate padded MP3 audio clips (free Edge TTS)
uv run kannada-srs build-audio

# 4. Build deterministic Anki package (preserves FSRS history on re-import)
uv run kannada-srs build-deck

# 5. Render weekly street missions and partner drills
uv run kannada-srs render-missions

# 6. Export readable lessons and checklists to your Obsidian vault
uv run kannada-srs export-obsidian --vault /Users/nebulo/Obsidian
```

Import `dist/bengaluru_kannada.apkg` into Anki Desktop (`/Applications/Anki.app` on macOS) or AnkiMobile/AnkiDroid, enable FSRS at `0.90` desired retention (`docs/anki_setup.md`), and follow `docs/daily_protocol.md`.

## Repository layout

- `curriculum/phonology_guide.md`: 5-minute diacritic and sound key mapped to Hindi and Telugu.
- `curriculum/week01_auto_directions.yaml`: Week 1 (autos, cabs, destination `-ge`, live directions, 3 street missions, 2 partner drills).
- `curriculum/week02_fares_negotiation.yaml`: Week 2 (fares, meter, numbers, polite bargaining, UPI, cab logistics, 3 street missions, 2 partner drills).
- `curriculum/roadmap_weeks03_06.md`: Syllabus for Weeks 3 to 6 (spoken verbs, darshinis/delivery, past tense, discourse particles).
- `missions/`: Rendered mobile-friendly Markdown field guides (`week01_missions.md`, `week02_missions.md`).
- `logs/noticing.yaml`: Your personal street-mined phrase log.
- `src/kannada_srs/`: Strict Pydantic v2 schemas, SLA linter, Edge/Sarvam TTS + ffmpeg padder, deterministic `genanki` compiler, AnkiConnect pusher, and CLI.
- `schemas/`: Exported JSON Schemas for curriculum and noticing YAML files.
- `docs/`: [Science rationale](docs/science.md), [Anki FSRS setup](docs/anki_setup.md), [daily protocol](docs/daily_protocol.md), and [free resources](docs/resources.md).
- `tests/`: Automated schema, SLA linter, deterministic Anki builder, and mission renderer tests.
