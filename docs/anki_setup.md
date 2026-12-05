# Anki setup and FSRS configuration

Anki Desktop (`26.09.5`) is installed at `/Applications/Anki.app`. Follow these steps once to configure FSRS properly and sync between your Mac and phone.

## 1. Create an AnkiWeb account and install mobile Anki

1. Create a free account at [ankiweb.net](https://ankiweb.net).
2. Install Anki on your phone (AnkiDroid on Android, or AnkiMobile on iOS) and sign into the same AnkiWeb account.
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
   - **New cards/day:** `7` (adjust between `6` and `8` based on how busy your week is).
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
7. Click **Save to All Subdecks**, then **Sync** so your phone receives the exact same preset and cards.

## 4. Optional: live sync from CLI via AnkiConnect

If you want `uv run kannada-srs push-anki` to push curriculum edits directly while Anki Desktop is open:

1. In Anki Desktop, open **Tools -> Add-ons -> Get Add-ons...**
2. Enter AnkiConnect code `2055492159` and restart Anki Desktop.
3. While Anki is running, run `uv run kannada-srs push-anki`.
