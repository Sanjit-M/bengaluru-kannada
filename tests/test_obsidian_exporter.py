"""Tests for Obsidian vault Markdown exporter."""

import re
from pathlib import Path

from kannada_srs.obsidian_exporter import export_obsidian_vault

ROOT = Path(__file__).resolve().parents[1]
TELUGU_UNICODE_RE = re.compile(r"[\u0C00-\u0C7F]")


def test_export_obsidian_creates_expected_notes_without_telugu_script(tmp_path: Path) -> None:
    vault = tmp_path / "Obsidian"
    result = export_obsidian_vault(ROOT, vault_path=vault)

    assert len(result["written"]) == 20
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
        base / "Lessons" / "L01 - Politeness & Emergency Parachute.md",
        base / "Lessons" / "L02 - Hailing Autos & Destination -ge.md",
        base / "Lessons" / "L03 - Want, Refusal & Telugu False Friends.md",
        base / "Lessons" / "L04 - Live Driving Directions.md",
        base / "Lessons" / "L05 - Micro-Stops, Landmarks & Drop-Offs.md",
        base / "Lessons" / "L06 - Asking Fares, Meter & No Change.md",
        base / "Lessons" / "L07 - Core Bengaluru Fare Numbers.md",
        base / "Lessons" / "L08 - Calm Street Bargaining.md",
        base / "Lessons" / "L09 - UPI, QR Codes & Cash Balance.md",
        base / "Lessons" / "L10 - Traffic, U-Turns & Cab Comfort.md",
        base / "Missions" / "Week 01 - Street Missions & Partner Drills.md",
        base / "Missions" / "Week 02 - Street Missions & Partner Drills.md",
    ]
    for path in expected_paths:
        assert path.exists(), f"Missing exported note: {path}"
        content = path.read_text(encoding="utf-8")
        assert not TELUGU_UNICODE_RE.search(content), f"Unexpected Telugu script in {path}"

    hub_text = (base / "00 - Bengaluru Kannada Hub.md").read_text(encoding="utf-8")
    assert "Do this today (Side-Quest Mode: 5–8 min)" in hub_text
    assert "[[L01 - Politeness & Emergency Parachute]]" in hub_text
    assert "[[L10 - Traffic, U-Turns & Cab Comfort]]" in hub_text

    l02 = (base / "Lessons" / "L02 - Hailing Autos & Destination -ge.md").read_text(encoding="utf-8")
    assert "Today's 1 pattern" in l02
    assert "## 3. Mini-Dialogue" in l02
    assert "Whitefield-___ hōgtīrā?" in l02
    assert "## 5. 60-Second Speak-Aloud Check" in l02

    l03 = (base / "Lessons" / "L03 - Want, Refusal & Telugu False Friends.md").read_text(encoding="utf-8")
    assert "> [!warning]" in l03
    assert "bēku" in l03 and "bēḍa" in l03

    l05 = (base / "Lessons" / "L05 - Micro-Stops, Landmarks & Drop-Offs.md").read_text(encoding="utf-8")
    assert "[[L06 - Asking Fares, Meter & No Change]] →" in l05

    l06 = (base / "Lessons" / "L06 - Asking Fares, Meter & No Change.md").read_text(encoding="utf-8")
    assert "← [[L05 - Micro-Stops, Landmarks & Drop-Offs]]" in l06

    week1_unit = (base / "Lessons" / "Week 01 - Autos, Cabs & Directions.md").read_text(encoding="utf-8")
    assert "[[00 - Bengaluru Kannada Hub]]" in week1_unit
    assert "[[L01 - Politeness & Emergency Parachute]]" in week1_unit
    assert "> [!warning]" in week1_unit


def test_export_obsidian_preserves_existing_noticing_log(tmp_path: Path) -> None:
    vault = tmp_path / "Obsidian"
    export_obsidian_vault(ROOT, vault_path=vault)

    noticing_file = vault / "Bengaluru Kannada" / "Field Noticing Log.md"
    custom_note = "# Field noticing log\n\nCustom user phrase: ā mūle hatra nil'slā?\n"
    noticing_file.write_text(custom_note, encoding="utf-8")

    second_run = export_obsidian_vault(ROOT, vault_path=vault)
    assert noticing_file in second_run["preserved"]
    assert noticing_file not in second_run["written"]
    assert len(second_run["written"]) == 19
    assert noticing_file.read_text(encoding="utf-8") == custom_note
