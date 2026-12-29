# Anki setup and FSRS configuration

Anki Desktop (`26.09.5`) is installed at `/Applications/Anki.app` and serves as your primary study environment. Follow these steps if you ever want optional cloud backup or browser fallback.

## 1. Optional AnkiWeb backup and browser fallback

1. Because iOS AnkiMobile is not used, Mac Desktop (`/Applications/Anki.app`) handles all daily Anki reviews and FSRS scheduling.
2. If you want free cloud backup or occasional reviews from mobile Safari, create a free account at [ankiweb.net](https://ankiweb.net).
3. Open Anki Desktop on your Mac (`/Applications/Anki.app`), sign into AnkiWeb, and click **Sync**.

## 2. Import the generated deck

1. Double-click `dist/bengaluru_kannada.apkg` (or in Anki Desktop choose **File -> Import...** and select `dist/bengaluru_kannada.apkg`).
2. Keep **Import any learning progress** / default options enabled.
3. All notes use deterministic GUIDs derived from their YAML `id`, so re-importing an updated `.apkg` later updates card text and audio in place without wiping your FSRS review history.

## 3. Configure an isolated FSRS preset (one-time)

Do not share a preset between language decks and technical or factual decks.

1. Click the gear icon next to **Bengaluru Kannada** -> **Options**.
2. Create a new preset named `Bengaluru Kannada Spoken` (click the dropdown arrow next to Save -> **Add Preset**).
3. Under **Daily Limits**:
   - **New cards/day:** `4` (Side-Quest Mode: ~5–8 min/day; bump to `6`–`7` for Standard Mode when desired).
   - **Maximum reviews/day:** `9999` (never cap reviews, or FSRS scheduling falls behind).
4. Under **New Cards**:
   - **Learning steps:** `1m 10m`
   - **Insertion order:** `Sequential (oldest cards first)` so Day 1 phrases appear before Day 2 and Week 2.
5. Under **Display Order**:
   - **New/review priority:** `Show after reviews` (or `Show before reviews` if you prefer clearing new street phrases first; keep consistent).
   - **Bury related new cards / reviews:** `On` (recommended so the `listen` and `produce` cards for the same phrase appear on adjacent days instead of back-to-back).
6. Under **FSRS**:
   - Toggle **FSRS** to `On`.
   - Set **Desired retention** to `0.90`.
   - Set **Maximum interval** to `365` days (prevents rare street phrases from drifting too far out).
   - Once you accumulate 400+ reviews, click **Optimize** inside FSRS settings to fit parameters to your own recall curve.
7. Click **Save to All Subdecks**. Clicking **Sync** is optional if you are studying solely on Mac Desktop (or click **Sync** if you linked a free AnkiWeb account for backup or mobile Safari reviews).

## 4. Optional: live sync from CLI via AnkiConnect

If you want `uv run kannada-srs push-anki` to push curriculum edits directly while Anki Desktop is open:

1. In Anki Desktop, open **Tools -> Add-ons -> Get Add-ons...**
2. Enter AnkiConnect code `2055492159` and restart Anki Desktop.
3. While Anki is running, run `uv run kannada-srs push-anki`.
