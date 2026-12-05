"""Tests for Obsidian vault Markdown exporter."""

import re
from pathlib import Path

from kannada_srs.obsidian_exporter import export_obsidian_vault

ROOT = Path(__file__).resolve().parents[1]
TELUGU_UNICODE_RE = re.compile(r"[\u0C00-\u0C7F]")


def test_export_obsidian_creates_expected_notes_without_telugu_script(tmp_path: Path) -> None:
    vault = tmp_path / "Obsidian"
    result = export_obsidian_vault(ROOT, vault_path=vault)

    assert len(result["written"]) == 10
    assert result["preserved"] == []

    base = vault / "Bengaluru Kannada"
    expected_paths = [
        base / "00 - Bengaluru Kannada Hub.md",
        base / "01 - Phonology & Diacritic Guide.md",
        base / "02 - Daily Routine & Anki FSRS.md",
        base / "03 - Science & Resources.md",
        base / "04 - Roadmap Weeks 3 to 6.md",
        base / "Field Noticing Log.md",
        base / "Lessons" / "Week 01 - Autos, Cabs & Directions.md",
        base / "Lessons" / "Week 02 - Fares, UPI & Ride Negotiation.md",
        base / "Missions" / "Week 01 - Street Missions & Partner Drills.md",
        base / "Missions" / "Week 02 - Street Missions & Partner Drills.md",
    ]
    for path in expected_paths:
        assert path.exists(), f"Missing exported note: {path}"
        content = path.read_text(encoding="utf-8")
        assert not TELUGU_UNICODE_RE.search(content), f"Unexpected Telugu script in {path}"

    week1_lesson = (base / "Lessons" / "Week 01 - Autos, Cabs & Directions.md").read_text(encoding="utf-8")
    for day in range(1, 6):
        assert f"### Day {day}" in week1_lesson
    assert "[[00 - Bengaluru Kannada Hub]]" in week1_lesson
    assert "> [!warning]" in week1_lesson


def test_export_obsidian_preserves_existing_noticing_log(tmp_path: Path) -> None:
    vault = tmp_path / "Obsidian"
    export_obsidian_vault(ROOT, vault_path=vault)

    noticing_file = vault / "Bengaluru Kannada" / "Field Noticing Log.md"
    custom_note = "# Field noticing log\n\nCustom user phrase: ā mūle hatra nil'slā?\n"
    noticing_file.write_text(custom_note, encoding="utf-8")

    second_run = export_obsidian_vault(ROOT, vault_path=vault)
    assert noticing_file in second_run["preserved"]
    assert noticing_file not in second_run["written"]
    assert len(second_run["written"]) == 9
    assert noticing_file.read_text(encoding="utf-8") == custom_note
