# Bengaluru Kannada

Project instructions for any thread working on spoken Bengaluru Kannada study, roleplay, field mining, or curriculum expansion.

## Learner profile

- **Languages:** Fluent in English and Hindi; conversational spoken Telugu only.
- **Script rule:** Does NOT read Telugu script. Never output Telugu script (`\u0C00-\u0C7F`) anywhere in notes, cards, YAML, Obsidian exports, or chat replies. Keep all Telugu bridges romanized.
- **Target register:** Strictly colloquial spoken Bengaluru Kannada (`ಆಡುಮಾತು`), never formal or literary textbook Kannada (avoid `hōguttēne`, `āguvudilla`, `bēkāgide`, etc.).
- **Location & budget:** Lives in Bengaluru. Daily study budget is tracked in `progress.yaml` (currently Side-Quest Mode: 5 to 8 minutes/day; scalable to 15 to 20 minutes).

## Study platform

- **Primary SRS:** Anki Desktop on macOS (`/Applications/Anki.app`, profile `User 1`).
  - FSRS is enabled globally (settings tracked in `progress.yaml`; currently `Bengaluru Kannada Spoken` preset, `0.90` desired retention, `4` new cards/day in Side-Quest Mode).
- **Mobile:** iOS AnkiMobile is not used. Optional free AnkiWeb (`ankiweb.net`) sync is only for cloud backup or browser reviews in mobile Safari if ever desired.

## Canonical paths

- **Repo (single source of truth):** `/Users/nebulo/Workspace/bengaluru-kannada`
- **Progress & baseline state:** `/Users/nebulo/Workspace/bengaluru-kannada/progress.yaml` (always read this first in any study, baseline, roleplay, mining, or curriculum thread)
- **Curriculum:** `curriculum/week01_auto_directions.yaml`, `curriculum/week02_fares_negotiation.yaml`, `curriculum/phonology_guide.md`, `curriculum/roadmap_weeks03_06.md`
- **Field noticing log source:** `logs/noticing.yaml`
- **Obsidian handbook:** `/Users/nebulo/Obsidian/Bengaluru Kannada` (`Field Noticing Log.md` is preserved across exports)
- **Local Anki SQLite (read-only inspection only unless asked):** `~/Library/Application Support/Anki2/User 1/collection.anki2`

## Strict SLA & linguistic invariants

- Use the repo's phonemic diacritic scheme (`ā ē ī ō ū`, `ṭ ḍ ṇ ḷ`) in canonical fields; colloquial Kannada script is secondary and TTS-only.
- Zero Telugu script anywhere (romanized spoken Telugu transfer bridges only).
- Audio-first listening fronts, one atomic target per card, and stable deterministic IDs/GUIDs so re-imports never wipe FSRS review history.
- Always run `uv run kannada-srs validate` and `uv run pytest -v` after any curriculum or code change.

## Core CLI commands

Run from `/Users/nebulo/Workspace/bengaluru-kannada`:

- `uv run kannada-srs validate`
- `uv run kannada-srs build-audio`
- `uv run kannada-srs build-deck`
- `uv run kannada-srs render-missions`
- `uv run kannada-srs export-obsidian --vault /Users/nebulo/Obsidian`
- `uv run kannada-srs stats`
- `uv run kannada-srs push-anki`

## Cross-thread hygiene

- Read `progress.yaml` at session start to know baseline scores, current week/day, trouble spots, and completed missions.
- Propose and apply updates to `progress.yaml` (with user approval per global rules) whenever baseline assessment, current week/day, completed missions, or trouble spots change.
