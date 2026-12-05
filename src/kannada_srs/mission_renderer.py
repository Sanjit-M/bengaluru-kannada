"""Render weekly street micro-missions and partner drills into mobile-friendly Markdown."""

from __future__ import annotations

from pathlib import Path

from kannada_srs.models import WeekCurriculum


def render_week_missions_markdown(week: WeekCurriculum) -> str:
    """Render one WeekCurriculum's speaking exercises into clean Markdown."""
    lines: list[str] = [
        f"# Week {week.week:02d} speaking field guide: {week.title}",
        "",
        f"**Theme:** {week.theme}",
        "",
        "## Learning objectives",
        "",
    ]
    for obj in week.learning_objectives:
        lines.append(f"- {obj}")

    lines.extend(["", "## Street micro-missions (30 to 90 seconds each)", ""])
    for idx, mission in enumerate(week.street_missions, start=1):
        lines.extend(
            [
                f"### Mission {idx}: {mission.title}",
                "",
                f"- **Setting:** {mission.setting}",
                f"- **Duration:** ~{mission.duration_sec}s",
                f"- **Goal:** {mission.goal}",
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
                f"| `{reply.spoken_phonetic}` | {reply.meaning} | "
                f"`{reply.your_response_phonetic}` | {reply.your_response_english} |"
            )

        lines.extend(
            [
                "",
                f"**Recovery line (if speech gets too fast):** `{mission.recovery_phrase}`",
                "",
                f"**60-second noticing log prompt:** {mission.noticing_prompt}",
                "",
            ]
        )

    lines.extend(["## Partner drills (10 minutes with a Kannada speaker)", ""])
    for idx, drill in enumerate(week.partner_drills, start=1):
        lines.extend(
            [
                f"### Drill {idx}: {drill.title}",
                "",
                f"- **Format:** `{drill.format}` ({drill.duration_min} min)",
                f"- **Your brief:** {drill.learner_brief}",
                f"- **Partner brief:** {drill.partner_brief}",
                "",
                "**Partner recast rules (hand this to your partner)**",
                "",
            ]
        )
        for rule in drill.recast_rules:
            lines.append(f"- {rule}")

        lines.extend(["", "**Target phrases to hit**", ""])
        for phrase in drill.target_phrases:
            lines.append(f"- `{phrase}`")

        lines.extend(["", "**Quick debrief**", ""])
        for q in drill.debrief_questions:
            lines.append(f"- {q}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def write_missions(weeks: list[tuple[Path, WeekCurriculum]], output_dir: Path) -> list[Path]:
    """Write rendered mission guides for every curriculum week."""
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for _, week in weeks:
        out_path = output_dir / f"week{week.week:02d}_missions.md"
        out_path.write_text(render_week_missions_markdown(week), encoding="utf-8")
        written.append(out_path)
    return written
