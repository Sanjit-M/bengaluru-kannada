"""Compile curriculum YAML and repository docs into an Obsidian-native vault folder."""

from __future__ import annotations

from pathlib import Path

from kannada_srs.models import DayLesson, WeekCurriculum
from kannada_srs.validator import load_all_weeks


def _esc_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def lesson_number(week_num: int, day: int) -> int:
    """Return global sequential lesson index (L01..L10 for Weeks 1-2)."""
    return (week_num - 1) * 5 + day


def lesson_note_stem(week: WeekCurriculum, day: int, day_lesson: DayLesson | None) -> str:
    """Build deterministic Obsidian note filename stem for a daily lesson."""
    num = lesson_number(week.week, day)
    if day_lesson is not None:
        return f"L{num:02d} - {day_lesson.title}"
    return f"L{num:02d} - Week {week.week:02d} Day {day}"


def _lessons_by_day(week: WeekCurriculum) -> dict[int, DayLesson]:
    return {lesson.day: lesson for lesson in week.lessons}


def _active_days(week: WeekCurriculum) -> list[int]:
    days = (
        {lesson.day for lesson in week.lessons}
        | {p.day for p in week.phrases}
        | {c.day for c in week.clozes}
        | {ct.day for ct in week.contrasts}
    )
    return sorted(days)


def render_hub_note(weeks: list[WeekCurriculum]) -> str:
    """Render the top-level Map of Content (MOC) note for Obsidian."""
    lines: list[str] = [
        "---",
        "tags: [kannada, bengaluru, hub]",
        "type: moc",
        "---",
        "",
        "# Bengaluru Kannada hub",
        "",
        "> [!tip] Do this today (Side-Quest Mode: 5–8 min)",
        "> 1. Open your next unchecked lesson (`L01`–`L10`) below and read/speak aloud (2–3 min).",
        "> 2. Open Anki Desktop → `Bengaluru Kannada` → clear due reviews + `4` new cards aloud (5 min).",
        "> 3. Done — back to programming. (Street reps and `/kannada roleplay` are optional bonuses.)",
        "",
        "## Start-to-finish track",
        "",
        "- [ ] **Step 0 (One-time, 5 min):** [[01 - Phonology & Diacritic Guide]] (sound key from Hindi & spoken Telugu)",
        "",
    ]

    for week in weeks:
        unit_link = f"[[Week {week.week:02d} - {week.title}]]"
        mission_link = f"[[Week {week.week:02d} - Street Missions & Partner Drills]]"
        lines.append(
            f"- [ ] **Unit {week.week}: {week.title}** — {unit_link} | {mission_link} "
            f"({len(week.phrases)} phrases, {len(week.clozes)} clozes, {len(week.contrasts)} contrasts)"
        )
        by_day = _lessons_by_day(week)
        for day in _active_days(week):
            stem = lesson_note_stem(week, day, by_day.get(day))
            lines.append(f"  - [ ] [[{stem}]]")

    lines.extend(
        [
            "",
            "### Units 3–6 (Up next)",
            "",
            "- [ ] [[04 - Roadmap Weeks 3 to 6]] (spoken verb engine, darshinis/delivery, past tense, small talk)",
            "",
            "## Core guides & logs",
            "",
            "- [[02 - Daily Routine & Anki FSRS]] (Side-Quest 5–8 min loop & Anki settings)",
            "- [[03 - Science & Resources]] (SLA principles and free native audio supplements)",
            "- [[Field Noticing Log]] (phrases you overhear on Bengaluru rides before mining into Anki)",
            "",
        ]
    )
    return "\n".join(lines)


def render_day_lesson_note(
    week: WeekCurriculum,
    day: int,
    day_lesson: DayLesson | None,
    prev_stem: str | None,
    next_stem: str | None,
) -> str:
    """Render a focused single-day guided lesson note (L01..L10)."""
    num = lesson_number(week.week, day)
    unit_link = f"[[Week {week.week:02d} - {week.title}]]"
    heading_title = day_lesson.title if day_lesson is not None else f"Week {week.week:02d} Day {day}"
    read_min = day_lesson.estimated_min if day_lesson is not None else 3

    nav_parts = [f"Up: [[00 - Bengaluru Kannada Hub]]", f"Unit: {unit_link}"]
    if prev_stem:
        nav_parts.append(f"← [[{prev_stem}]]")
    if next_stem:
        nav_parts.append(f"[[{next_stem}]] →")

    lines: list[str] = [
        "---",
        f"tags: [kannada, bengaluru, lesson, week-{week.week:02d}, day-{day:02d}]",
        f"week: {week.week}",
        f"day: {day}",
        f"lesson: {num}",
        "type: lesson",
        "---",
        "",
        " | ".join(nav_parts),
        "",
        f"# L{num:02d}: {heading_title}",
        "",
        f"Unit {week.week} · ~{read_min} min read + 5 min Anki (Side-Quest Mode)",
        "",
    ]

    if day_lesson is not None:
        lines.extend(
            [
                "## 1. 60-Second Unlock",
                "",
                "> [!abstract] Today's 1 pattern",
                f"> {day_lesson.core_unlock}",
                "",
            ]
        )

    day_phrases = [p for p in week.phrases if p.day == day]
    lines.extend(["## 2. Core Phrases", ""])
    script_rows: list[str] = []
    for p in day_phrases:
        bridge = f"**Te:** {p.transfer.telugu_phonetic}"
        if p.transfer.hindi_hint:
            bridge += f" / **Hi:** {p.transfer.hindi_hint}"
        bridge += f" — {p.transfer.why_it_works}"
        lines.extend(
            [
                f"### `{p.spoken_phonetic}`",
                "",
                f"- **Meaning:** {p.english_meaning}",
                f"- **Literal order:** {p.literal_gloss}",
                f"- **Bridge:** {bridge}",
                "",
            ]
        )
        if p.usage_note:
            lines.extend([f"> [!tip] Street note", f"> {p.usage_note}", ""])
        script_rows.append(f"- `{p.spoken_phonetic}`: {p.spoken_kannada}")

    if script_rows:
        lines.extend(
            [
                "<details>",
                f"<summary>Colloquial Kannada script (L{num:02d})</summary>",
                "",
                *script_rows,
                "",
                "</details>",
                "",
            ]
        )

    if day_lesson is not None:
        lines.extend(
            [
                "## 3. Mini-Dialogue",
                "",
                f"*{day_lesson.dialogue_context}*",
                "",
                "| Speaker | Spoken Bengaluru | Meaning |",
                "|---|---|---|",
            ]
        )
        for turn in day_lesson.mini_dialogue:
            lines.append(
                f"| **{_esc_cell(turn.speaker)}** | `{_esc_cell(turn.spoken_phonetic)}` | {_esc_cell(turn.english)} |"
            )
        lines.append("")

    day_clozes = [c for c in week.clozes if c.day == day]
    day_contrasts = [ct for ct in week.contrasts if ct.day == day]
    lines.extend(["## 4. Today's Pattern Cloze & Trap Watch", ""])
    if not day_clozes and not day_contrasts:
        lines.extend(["No extra grammar traps today — focus on rhythm and speaking aloud.", ""])
    else:
        for c in day_clozes:
            lines.extend(
                [
                    f"- **{c.grammar_pattern}** — {c.prompt_context}: `{c.sentence_with_blank}`",
                    "  <details>",
                    "  <summary>Answer</summary>",
                    "",
                    f"  **`{c.target_phonetic}`** → `{c.full_spoken_phonetic}` ({c.english_meaning})",
                    f"  *Tip:* {c.contrast_hint}",
                    "",
                    "  </details>",
                    "",
                ]
            )
        for ct in day_contrasts:
            lines.extend(
                [
                    f"> [!warning] {ct.contrast_type}: {ct.trap_or_source} -> `{ct.target_phonetic}`",
                    f"> **Use in a sentence:** `{ct.example_spoken_phonetic}` ({ct.example_english})",
                    ">",
                    f"> {ct.explanation}",
                    "",
                ]
            )

    if day_lesson is not None:
        lines.extend(["## 5. 60-Second Speak-Aloud Check", ""])
        for idx, check in enumerate(day_lesson.quick_check, start=1):
            hint_part = f" *(Hint: {check.hint})*" if check.hint else ""
            lines.append(f"{idx}. {check.prompt_english}{hint_part}")
        lines.extend(
            [
                "",
                "<details>",
                "<summary>Check your spoken Kannada</summary>",
                "",
            ]
        )
        for idx, check in enumerate(day_lesson.quick_check, start=1):
            lines.append(f"{idx}. `{check.answer_phonetic}`")
        lines.extend(
            [
                "",
                "</details>",
                "",
                "> [!tip] Solo desk rep (30s)",
                f"> {day_lesson.solo_desk_rep}",
                "",
                "> [!note] Optional street rep (zero pressure)",
                f"> {day_lesson.optional_street_rep}",
                "",
            ]
        )

    lines.extend(
        [
            "## 6. Done for Today",
            "",
            "- [ ] Read this lesson aloud (~3 min)",
            "- [ ] Passed the speak-aloud check",
            "- [ ] Cleared Anki reviews + 4 new cards",
            "",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def render_week_lesson_note(week: WeekCurriculum) -> str:
    """Compile one WeekCurriculum into a Unit Overview & Checkpoint note linking to L01..L10."""
    mission_link = f"[[Week {week.week:02d} - Street Missions & Partner Drills]]"
    by_day = _lessons_by_day(week)
    lines: list[str] = [
        "---",
        f"tags: [kannada, bengaluru, unit-overview, week-{week.week:02d}]",
        f"week: {week.week}",
        "type: unit-overview",
        "---",
        "",
        f"Up: [[00 - Bengaluru Kannada Hub]] | Speaking checklists: {mission_link}",
        "",
        f"# Unit {week.week:02d}: {week.title}",
        "",
        f"**Theme:** {week.theme}",
        "",
        "## Learning objectives",
        "",
    ]
    for obj in week.learning_objectives:
        lines.append(f"- {obj}")

    lines.extend(["", "## Lessons in this unit", ""])
    for day in _active_days(week):
        stem = lesson_note_stem(week, day, by_day.get(day))
        phrase_count = sum(1 for p in week.phrases if p.day == day)
        lines.append(f"- [ ] [[{stem}]] ({phrase_count} phrases)")

    lines.extend(
        [
            "",
            "## Unit checkpoint (Days 6–7 consolidation)",
            "",
            "- [ ] Clear Anki reviews with zero new cards for 1–2 days if reviews feel heavy",
            f"- [ ] Optional: try 1 micro-mission from {mission_link} or run `/kannada roleplay` in chat",
            "",
        ]
    )

    if week.clozes:
        lines.extend(
            [
                "## Pattern drills index (clozes)",
                "",
                "| Day | Grammar pattern | Sentence with blank | Answer |",
                "|---|---|---|---|",
            ]
        )
        for c in week.clozes:
            lines.append(
                f"| Day {c.day} | {_esc_cell(c.grammar_pattern)} | "
                f"`{_esc_cell(c.sentence_with_blank)}` | `{_esc_cell(c.target_phonetic)}` |"
            )
        lines.append("")

    if week.contrasts:
        lines.extend(["## False friends and street contractions index", ""])
        for ct in week.contrasts:
            lines.extend(
                [
                    f"> [!warning] Day {ct.day} · {ct.contrast_type}: {ct.trap_or_source} -> `{ct.target_phonetic}`",
                    f"> **Use in a sentence:** `{ct.example_spoken_phonetic}` ({ct.example_english})",
                    ">",
                    f"> {ct.explanation}",
                    "",
                ]
            )

    return "\n".join(lines).rstrip() + "\n"


def render_week_missions_obsidian(week: WeekCurriculum) -> str:
    """Compile a week's street micro-missions and partner drills into Obsidian checklists."""
    lesson_link = f"[[Week {week.week:02d} - {week.title}]]"
    lines: list[str] = [
        "---",
        f"tags: [kannada, bengaluru, missions, week-{week.week:02d}]",
        f"week: {week.week}",
        "type: missions",
        "---",
        "",
        f"Up: [[00 - Bengaluru Kannada Hub]] | Lesson notes: {lesson_link}",
        "",
        f"# Week {week.week:02d} street missions and partner drills",
        "",
        "## Street micro-missions (30 to 90 seconds each)",
        "",
    ]

    for idx, mission in enumerate(week.street_missions, start=1):
        lines.extend(
            [
                f"- [ ] **Mission {idx}: {mission.title}**",
                f"  - **Setting:** {mission.setting} (~{mission.duration_sec}s)",
                f"  - **Goal:** {mission.goal}",
                "",
                "**Opening lines**",
                "",
            ]
        )
        for opener in mission.opening_lines:
            lines.append(f"- `{opener.spoken_phonetic}` ({opener.english})")

        lines.extend(
            [
                "",
                "**Likely local replies and your response**",
                "",
                "| What you might hear | Meaning | Your response | English |",
                "|---|---|---|---|",
            ]
        )
        for reply in mission.likely_local_replies:
            lines.append(
                f"| `{_esc_cell(reply.spoken_phonetic)}` | {_esc_cell(reply.meaning)} | "
                f"`{_esc_cell(reply.your_response_phonetic)}` | {_esc_cell(reply.your_response_english)} |"
            )

        lines.extend(
            [
                "",
                f"> [!tip] Recovery line (if speech gets too fast)\n> `{mission.recovery_phrase}`",
                "",
                f"> [!note] 60-second noticing prompt (log in [[Field Noticing Log]])\n> {mission.noticing_prompt}",
                "",
            ]
        )

    lines.extend(["## Partner drills (10 minutes with a Kannada speaker)", ""])
    for idx, drill in enumerate(week.partner_drills, start=1):
        lines.extend(
            [
                f"- [ ] **Drill {idx}: {drill.title}** (`{drill.format}`, {drill.duration_min} min)",
                "",
                f"**Your brief:** {drill.learner_brief}",
                "",
                f"**Partner brief:** {drill.partner_brief}",
                "",
                "> [!info] Hand these recast rules to your partner",
            ]
        )
        for rule in drill.recast_rules:
            lines.append(f"> - {rule}")

        lines.extend(["", "**Target phrases to hit**", ""])
        for phrase in drill.target_phrases:
            lines.append(f"- `{phrase}`")

        lines.extend(["", "**Quick debrief**", ""])
        for q in drill.debrief_questions:
            lines.append(f"- {q}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_noticing_log_template() -> str:
    """Render the initial personal Field Noticing Log note (never overwritten once created)."""
    return "\n".join(
        [
            "---",
            "tags: [kannada, bengaluru, noticing-log]",
            "type: log",
            "---",
            "",
            "Up: [[00 - Bengaluru Kannada Hub]]",
            "",
            "# Field noticing log",
            "",
            "Jot down real phrases you hear auto drivers, shopkeepers, security guards, or neighbors say in Bengaluru.",
            "Once a week, copy your best 2 to 5 catches into `/Users/nebulo/Workspace/bengaluru-kannada/logs/noticing.yaml` and run:",
            "",
            "```bash",
            "cd /Users/nebulo/Workspace/bengaluru-kannada",
            "uv run kannada-srs validate && uv run kannada-srs build-audio && uv run kannada-srs build-deck",
            "```",
            "",
            "## Overheard phrases",
            "",
            "| Date | Setting | What I heard | Meaning | Mined to Anki? |",
            "|---|---|---|---|---|",
            "| | | | | [ ] |",
            "",
        ]
    )


def _wrap_doc_note(title_tags: list[str], body: str, extra_links: list[str] | None = None) -> str:
    tags_str = ", ".join(title_tags)
    nav_parts = ["Up: [[00 - Bengaluru Kannada Hub]]"]
    if extra_links:
        nav_parts.extend(extra_links)
    nav_line = " | ".join(nav_parts)
    return "\n".join(
        [
            "---",
            f"tags: [{tags_str}]",
            "type: reference",
            "---",
            "",
            nav_line,
            "",
            body.strip(),
            "",
        ]
    )


def export_obsidian_vault(
    repo_root: Path,
    vault_path: Path,
    folder_name: str = "Bengaluru Kannada",
) -> dict[str, list[Path]]:
    """Export curriculum lessons, guides, and mission checklists into an Obsidian vault."""
    loaded = load_all_weeks(repo_root / "curriculum")
    weeks = [week for _, week in loaded]

    target = vault_path / folder_name
    lessons_dir = target / "Lessons"
    missions_dir = target / "Missions"
    lessons_dir.mkdir(parents=True, exist_ok=True)
    missions_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    preserved: list[Path] = []

    def write_note(path: Path, content: str) -> None:
        path.write_text(content, encoding="utf-8")
        written.append(path)

    write_note(target / "00 - Bengaluru Kannada Hub.md", render_hub_note(weeks))

    phonology_body = (repo_root / "curriculum" / "phonology_guide.md").read_text(encoding="utf-8")
    write_note(
        target / "01 - Phonology & Diacritic Guide.md",
        _wrap_doc_note(["kannada", "bengaluru", "phonology"], phonology_body),
    )

    daily_body = (repo_root / "docs" / "daily_protocol.md").read_text(encoding="utf-8")
    anki_body = (repo_root / "docs" / "anki_setup.md").read_text(encoding="utf-8")
    write_note(
        target / "02 - Daily Routine & Anki FSRS.md",
        _wrap_doc_note(
            ["kannada", "bengaluru", "routine", "fsrs"],
            f"{daily_body.strip()}\n\n---\n\n{anki_body.strip()}",
        ),
    )

    science_body = (repo_root / "docs" / "science.md").read_text(encoding="utf-8")
    resources_body = (repo_root / "docs" / "resources.md").read_text(encoding="utf-8")
    write_note(
        target / "03 - Science & Resources.md",
        _wrap_doc_note(
            ["kannada", "bengaluru", "science"],
            f"{science_body.strip()}\n\n---\n\n{resources_body.strip()}",
        ),
    )

    roadmap_body = (repo_root / "curriculum" / "roadmap_weeks03_06.md").read_text(encoding="utf-8")
    write_note(
        target / "04 - Roadmap Weeks 3 to 6.md",
        _wrap_doc_note(["kannada", "bengaluru", "roadmap"], roadmap_body),
    )

    ordered_lessons: list[tuple[WeekCurriculum, int, DayLesson | None, str]] = []
    for week in weeks:
        by_day = _lessons_by_day(week)
        for day in _active_days(week):
            day_lesson = by_day.get(day)
            stem = lesson_note_stem(week, day, day_lesson)
            ordered_lessons.append((week, day, day_lesson, stem))

    for idx, (week, day, day_lesson, stem) in enumerate(ordered_lessons):
        prev_stem = ordered_lessons[idx - 1][3] if idx > 0 else None
        next_stem = ordered_lessons[idx + 1][3] if idx + 1 < len(ordered_lessons) else None
        day_path = lessons_dir / f"{stem}.md"
        write_note(day_path, render_day_lesson_note(week, day, day_lesson, prev_stem, next_stem))

    for week in weeks:
        lesson_path = lessons_dir / f"Week {week.week:02d} - {week.title}.md"
        write_note(lesson_path, render_week_lesson_note(week))

        mission_path = missions_dir / f"Week {week.week:02d} - Street Missions & Partner Drills.md"
        write_note(mission_path, render_week_missions_obsidian(week))

    noticing_path = target / "Field Noticing Log.md"
    if noticing_path.exists():
        preserved.append(noticing_path)
    else:
        write_note(noticing_path, render_noticing_log_template())

    return {"written": written, "preserved": preserved}
