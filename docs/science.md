# Learning science behind this system

This system treats spoken Bengaluru Kannada as an acoustic and procedural skill, not a reading or grammar-table exercise. Every schema constraint, card template, and speaking task traces to empirical findings in second language acquisition (SLA) and memory modeling.

## 1. Audio-first encoding and orthographic interference

Adult second-language learners usually see written spellings at the same time they hear new words. Research by Rachel Hayes-Harb and Bene Bassetti shows that concurrent text triggers involuntary L1 grapheme-to-phoneme mapping. Once a learner binds an unfamiliar sound to an English spelling habit, that pronunciation distortion persists even after later listening drills.

This repository enforces two safeguards:

1. **Zero text on listening fronts.** `listen_front.html` displays only the audio player and a short situation tag. You parse the spoken acoustic stream first, then see text on the back.
2. **Diacritic phonetics instead of casual English spelling.** Casual spellings like `hogtini` or `kodi` erase Kannada contrasts between short/long vowels (`a/ā`, `e/ē`, `o/ō`) and dental/retroflex stops (`t/ṭ`, `d/ḍ`, `n/ṇ`, `l/ḷ`). Because you already speak Hindi and conversational Telugu, your ear separates those contrasts naturally. Transparent diacritics keep them intact without forcing you to decode Kannada script on day one.
3. **Secondary Kannada script on the back.** Colloquial Kannada script (`ಹೋಗ್ತೀರಾ`, `ನಿಲ್ಸಿ`) stays collapsed on the back of cards for passive signboard familiarity and feeds the Kannada TTS engine so generated audio pronounces street contractions cleanly.

## 2. FSRS spaced repetition at 0.90 retention

Legacy SM-2 scheduling uses fixed ease factors that either under-schedule hard items or flood reviews with easy ones. Anki's built-in FSRS (Free Spaced Repetition Scheduler) models Stability, Difficulty, and Retrievability directly.

- **Desired retention of 0.90:** Targets 90% recall probability before each review. Pushing retention to 0.95 raises daily review counts by roughly 35 to 40% for small marginal gains.
- **Isolated language preset:** Keep Bengaluru Kannada in its own Anki deck preset so FSRS parameter optimization learns your language forgetting curve separately from other subjects.
- **Atomicity and single-slot clozes:** Each card tests one retrieval target (`listen`, `produce`, single-blank `cloze`, or `contrast`). Multi-blank clozes and conjugation tables mask which piece actually failed.
- **150ms head/tail audio padding:** Raw TTS clips often start immediately on transient consonants (`k`, `t`, `p`). `ffmpeg` pads 150ms of silence on both ends so mobile and Bluetooth audio playback never clips the opening syllable.

## 3. High-variability phonetic training (HVPT)

Rotating between male (`kn-IN-GaganNeural`) and female (`kn-IN-SapnaNeural`) voices across cards prevents your ear from overfitting to one speaker's pitch or speaking rate.

## 4. Paul Nation's Four Strands and TBLT speaking exercises

Flashcards build declarative recall and listening recognition, which covers only part of real conversation. Paul Nation's Four Strands framework divides an effective language curriculum into four balanced strands:

1. **Language-focused learning:** Pattern clozes, explicit Telugu false-friend contrasts, and literary-vs-Bengaluru contractions.
2. **Meaning-focused input:** Audio-first comprehension cards plus real Bengaluru listening material (`docs/resources.md`).
3. **Meaning-focused output (TBLT street missions and partner drills):** Grounded in Merrill Swain's Output Hypothesis, forcing live production makes you notice exact gaps between what you want to say and what comes out. Street micro-missions pair your opening line with realistic local replies and a recovery phrase (`swalpa nidāna hēḷi, nān Kannada kalītā idīni`). Partner drills instruct Kannada-speaking friends to use conversational recasts (repeating your intended sentence naturally) instead of grammar lectures.
4. **Fluency development:** Timed 60s / 45s / 30s spoken rounds using strictly known phrases with zero new vocabulary. Shrinking time pressure converts slow conscious assembly into automatic street speech.

## 5. Schmidt's Noticing Hypothesis and field mining

Real street conversations expose expressions no pre-written textbook anticipates. After each mission, logging one phrase you actually heard in `logs/noticing.yaml` and compiling it into `Bengaluru Kannada::Field Mined` turns fleeting street exposure into permanent FSRS memory.

## 6. Cross-linguistic transfer from spoken Telugu and Hindi

Because you speak conversational Telugu and fluent Hindi, the curriculum skips generic beginner grammar explanations and maps directly to what you already know:

- **Shared Dravidian syntax:** Subject-Object-Verb order, destination postpositions (`-ge` maps to Telugu `-ki`), dative subjects (`nanage bēku` maps to `nāku kāvali` / `mujhe chāhiye`), and yes/no pitch + `-yā` (`ideyā` maps to `undā`).
- **Explicit false-friend guards:** High-interference mismatches (`bēku` vs `kāvali`, `bēḍa` vs `vaddhu`, `gottilla` vs `telīdu`, `eṣṭu` vs `enta`) get dedicated `contrast` cards so you drill the divergence deliberately.
- **No Telugu script:** All Telugu bridges stay strictly in spoken phonetic romanization.
