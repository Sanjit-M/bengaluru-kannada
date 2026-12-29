# Daily Bengaluru Kannada protocol (Side-Quest Mode)

This routine is tuned so Kannada stays a low-friction **5 to 8 minute daily side quest** while programming stays your top priority. Memory consolidation (FSRS) and audio muscle memory compound quietly without draining focus.

## Default: Side-Quest Mode (5 to 8 minutes/day, solo-friendly)

### Step 1: Guided micro-lesson in Obsidian (2 to 3 minutes, on new lesson days)
1. Open `00 - Bengaluru Kannada Hub.md` and click your next unchecked lesson (`L01` through `L10`).
2. Read the **60-Second Unlock**, skim the phrases with their spoken Telugu/Hindi bridge, and read the **Mini-Dialogue** aloud once.
3. Run the **60-Second Speak-Aloud Check** and 30-second **Solo Desk Rep** right at your desk (no partner needed).
4. On busy programming days, skip reading a new lesson and just clear Step 2 (pure review day).

### Step 2: Anki Desktop FSRS loop (5 minutes)
1. Open Anki Desktop on your Mac (`/Applications/Anki.app`).
2. Clear every due card (`~20 to 25` cards at steady state with `4` new cards/day).
3. Encode up to **`4` new cards/day** (`Bury related cards` spreads `listen` and `produce` pairs across days, and day-aligned ordering keeps each lesson's phrases, clozes, and false-friend contrasts together).
4. **Speak every `Speak`, `Pattern Cloze`, and `Contrast` card aloud** before flipping. On `Listen` cards, grasp the full meaning from audio alone first.
5. Grade honestly:
   - **Again:** Forgot, wrong meaning, or slipped on a Telugu false friend.
   - **Hard:** Got it after noticeable hesitation or vowel/retroflex slip.
   - **Good:** Clean, accurate spoken recall.
   - **Easy:** Effortless, automatic reflex.

### Step 3: Optional bonus reps (zero pressure)
- **Casual street rep:** Use one phrase from your current `LXX` lesson when you already happen to be in an auto, cab, or shop.
- **Chat roleplay:** Run `/kannada roleplay` in chat for 3 minutes whenever you want low-stakes practice without leaving your desk.
- **Field mining (`logs/noticing.yaml`):** Jot down overheard Bengaluru phrases in `Field Noticing Log.md` whenever one catches your ear, then rebuild whenever you feel like it:

```bash
uv run kannada-srs validate
uv run kannada-srs build-audio
uv run kannada-srs build-deck
```

---

## Optional dial-up: Standard Mode (15 to 20 minutes/day)

Whenever your programming workload eases and you want faster progress:
- Bump `Bengaluru Kannada Spoken` **New cards/day** from `4` to `7` (`~40 to 55` steady-state daily reviews, ~10–12 min).
- Add **2 to 3 Street Micro-Missions per week** from `missions/weekXX_missions.md`.
- Add **1 Partner Session per week (15 minutes)** using the week's info-gap roleplay and 60s / 45s / 30s fluency sprint, plus 15 minutes of passive listening from `docs/resources.md`.
