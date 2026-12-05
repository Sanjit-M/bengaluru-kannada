# Daily 15 to 20 minute Bengaluru Kannada protocol

This routine balances memory consolidation (FSRS), listening comprehension, and real spoken output inside a strict 15 to 20 minute daily budget.

## Daily loop (15 to 20 minutes)

### Part 1: Clear due FSRS reviews (8 to 10 minutes)
1. Open Anki on your phone or Mac before checking messages, or during your morning commute.
2. Clear every due card (`~40 to 55` cards once you reach steady state).
3. **Speak every `Speak`, `Pattern Cloze`, and `Contrast` card aloud** before flipping. Silent mental reading builds passive recognition, not muscle memory for Bengaluru speed.
4. On `Listen` cards, pause and grasp the full sentence meaning from audio alone before flipping.
5. Grade honestly:
   - **Again:** Forgot, wrong meaning, or stalled on a Telugu false friend.
   - **Hard:** Got it after noticeable hesitation or minor vowel/retroflex slip.
   - **Good:** Clean, accurate spoken recall.
   - **Easy:** Effortless, automatic reflex.

### Part 2: Encode 7 new cards (5 to 7 minutes)
1. After reviews finish, encode that day's `7` new cards (`Bury related cards` spreads `listen` and `produce` pairs across days automatically).
2. Read the Telugu/Hindi bridge once to anchor the structure, shadow the audio twice aloud at full speed, and move on.

### Part 3: Live street touchpoint (1 to 3 minutes, integrated into your day)
Pick one real interaction already happening that day:
- Boarding an auto or cab (`missions/week01_missions.md`)
- Checking fare or paying UPI at a stall (`missions/week02_missions.md`)
- Saying one sentence to building security or a delivery rider

After the interaction, jot down one new word or phrasing you actually heard in `logs/noticing.yaml`. Once a week, run:

```bash
uv run kannada-srs validate
uv run kannada-srs build-audio
uv run kannada-srs build-deck
```

Re-import `dist/bengaluru_kannada.apkg` (or run `uv run kannada-srs push-anki`) to add your field-mined phrases into `Bengaluru Kannada::Field Mined`.

## Weekly speaking cadence (outside the 15-minute Anki slot)

- **2 to 3 Street Micro-Missions per week** (~45 seconds each during normal commutes or errands).
- **1 Partner Session per week (15 minutes)** with a Kannada-speaking friend or coworker using that week's two partner drills in `missions/weekXX_missions.md`:
  - 10 minutes: Information-gap role-play with recasts (no English, no grammar lectures).
  - 5 minutes: 60s / 45s / 30s fluency sprint on phrases you already know.
- **15 minutes passive listening:** Listen to short native clips from `docs/resources.md` while walking or commuting to train your ear for natural Bengaluru rhythm.
