"""Compile curriculum YAML and repository docs into an Obsidian-native vault folder."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from kannada_srs.models import WeekCurriculum
from kannada_srs.validator import load_all_weeks


def _esc_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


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
        "Daily 15 to 20 minute spoken Bengaluru Kannada system. Anki handles FSRS memory scheduling and audio; this folder holds your readable lessons, street mission checklists, and field noticing log.",
        "",
        "## Core guides",
        "",
        "- [[01 - Phonology & Diacritic Guide]] (5-minute sound map from Hindi and spoken Telugu)",
        "- [[02 - Daily Routine & Anki FSRS]] (daily 15-minute loop and Anki settings)",
        "- [[03 - Science & Resources]] (SLA principles and free native audio supplements)",
        "- [[04 - Roadmap Weeks 3 to 6]] (upcoming verb engine, darshinis, past tense, small talk)",
        "- [[Field Noticing Log]] (phrases you overhear on Bengaluru rides before mining into Anki)",
        "",
        "## Daily 15 to 20 minute checklist",
        "",
        "- [ ] Clear due Anki FSRS reviews aloud (`Bengaluru Kannada`)",
        "- [ ] Encode 7 new cards (shadow audio twice aloud)",
        "- [ ] 1 real Bengaluru touchpoint or 3-minute Gemini Live / Sarvam Indus voice drill",
        "",
        "## Weekly lessons and speaking missions",
        "",
    ]

    for week in weeks:
        lesson_link = f"[[Week {week.week:02d} - {week.title}]]"
        mission_link = f"[[Week {week.week:02d} - Street Missions & Partner Drills]]"
        lines.append(
            f"- [ ] **Week {week.week:02d}:** {lesson_link} | {mission_link} "
            f"({len(week.phrases)} phrases, {len(week.street_missions)} missions, {len(week.partner_drills)} partner drills)"
        )

    lines.extend(
        [
            "- [ ] **Week 03:** Spoken verb engine (see [[04 - Roadmap Weeks 3 to 6]])",
            "- [ ] **Week 04:** Darshinis, shops, markets, and delivery calls",
            "- [ ] **Week 05:** Spoken past tense, time anchors, and apartment logistics",
            "- [ ] **Week 06:** Bengaluru discourse particles and natural small talk",
            "",
        ]
    )
    return "\n".join(lines)


def render_week_lesson_note(week: WeekCurriculum) -> str:
    """Compile one WeekCurriculum into a Day 1 to Day 5 Obsidian lesson handbook."""
    mission_link = f"[[Week {week.week:02d} - Street Missions & Partner Drills]]"
    lines: list[str] = [
        "---",
        f"tags: [kannada, bengaluru, lesson, week-{week.week:02d}]",
        f"week: {week.week}",
        "type: lesson",
        "---",
        "",
        f"Up: [[00 - Bengaluru Kannada Hub]] | Speaking checklists: {mission_link}",
        "",
        f"# Week {week.week:02d}: {week.title}",
        "",
        f"**Theme:** {week.theme}",
        "",
        "## Learning objectives",
        "",
    ]
    for obj in week.learning_objectives:
        lines.append(f"- {obj}")

    lines.extend(["", "## Week progress", ""])
    for day in range(1, 6):
        lines.append(f"- [ ] Day {day}")

    phrases_by_day: dict[int, list] = defaultdict(list)
    for phrase in week.phrases:
        phrases_by_day[phrase.day].append(phrase)

    lines.extend(["", "## Daily spoken lessons", ""])
    for day in range(1, 6):
        day_phrases = phrases_by_day.get(day, [])
        if not day_phrases:
            continue
        lines.extend(
            [
                f"### Day {day}",
                "",
                "| Spoken Bengaluru | English | Literal SOV gloss | Spoken Telugu / Hindi bridge | Register |",
                "|---|---|---|---|---|",
            ]
        )
        notes_for_day: list[str] = []
        script_rows: list[str] = []
        for p in day_phrases:
            bridge = f"**Te:** {p.transfer.telugu_phonetic}"
            if p.transfer.hindi_hint:
                bridge += f" / **Hi:** {p.transfer.hindi_hint}"
            bridge += f" ({p.transfer.why_it_works})"
            lines.append(
                f"| `{_esc_cell(p.spoken_phonetic)}` | {_esc_cell(p.english_meaning)} | "
                f"{_esc_cell(p.literal_gloss)} | {_esc_cell(bridge)} | `{p.speech_register}` |"
            )
            if p.usage_note:
                notes_for_day.append(f"**{p.spoken_phonetic}:** {p.usage_note}")
            script_rows.append(f"- `{p.spoken_phonetic}`: {p.spoken_kannada}")

        if notes_for_day:
            lines.append("")
            for note in notes_for_day:
                lines.append(f"> [!tip] Street note\n> {note}\n")

        lines.extend(
            [
                "",
                "<details>",
                f"<summary>Colloquial Kannada script (Day {day})</summary>",
                "",
                *script_rows,
                "",
                "</details>",
                "",
            ]
        )

    if week.clozes:
        lines.extend(
            [
                "## Pattern drills (clozes)",
                "",
                "| Grammar pattern | Prompt | Sentence with blank | Answer | Contrast hint |",
                "|---|---|---|---|---|",
            ]
        )
        for c in week.clozes:
            lines.append(
                f"| {_esc_cell(c.grammar_pattern)} | {_esc_cell(c.prompt_context)} | "
                f"`{_esc_cell(c.sentence_with_blank)}` | `{_esc_cell(c.target_phonetic)}` | "
                f"{_esc_cell(c.contrast_hint)} |"
            )
        lines.append("")

    if week.contrasts:
        lines.extend(["## False friends and street contractions", ""])
        for ct in week.contrasts:
            lines.extend(
                [
                    f"> [!warning] {ct.contrast_type}: {ct.trap_or_source} -> `{ct.target_phonetic}`",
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
