"""Tests for Markdown speaking mission and partner drill rendering."""

from pathlib import Path

from kannada_srs.mission_renderer import render_week_missions_markdown
from kannada_srs.validator import load_week

ROOT = Path(__file__).resolve().parents[1]


def test_render_week_missions_contains_required_tblt_sections() -> None:
    week1 = load_week(ROOT / "curriculum" / "week01_auto_directions.yaml")
    rendered = render_week_missions_markdown(week1)

    assert "## Street micro-missions" in rendered
    assert "## Partner drills" in rendered
    assert "**Opening lines**" in rendered
    assert "**Likely local replies and your response**" in rendered
    assert "**Recovery line (if speech gets too fast):**" in rendered
    assert "**Partner recast rules (hand this to your partner)**" in rendered
    assert "swalpa nidāna hēḷi, nān Kannada kalītā idīni" in rendered
