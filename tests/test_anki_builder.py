"""Tests for deterministic Anki .apkg compilation and audio-first template invariants."""

import sqlite3
import tempfile
import zipfile
from pathlib import Path

from kannada_srs.anki_builder import (
    LISTEN_MODEL,
    build_deck,
    compile_note_specs,
)
from kannada_srs.validator import load_all_weeks, load_noticing_log

ROOT = Path(__file__).resolve().parents[1]


def test_listen_front_template_is_audio_only_without_text_leaks() -> None:
    qfmt = LISTEN_MODEL.templates[0]["qfmt"]
    assert "{{Audio}}" in qfmt
    assert "{{Situation}}" in qfmt
    for forbidden in ("{{SpokenPhonetic}}", "{{SpokenKannada}}", "{{EnglishMeaning}}", "{{LiteralGloss}}"):
        assert forbidden not in qfmt


def test_guids_are_deterministic_across_compilations() -> None:
    weeks = load_all_weeks(ROOT / "curriculum")
    noticing = load_noticing_log(ROOT / "logs" / "noticing.yaml")
    specs_a = compile_note_specs(weeks, noticing_log=noticing)
    specs_b = compile_note_specs(weeks, noticing_log=noticing)
    assert [s.guid for s in specs_a] == [s.guid for s in specs_b]
    assert len({s.guid for s in specs_a}) == len(specs_a)


def test_build_deck_skip_audio_produces_valid_sqlite_apkg(tmp_path: Path) -> None:
    weeks = load_all_weeks(ROOT / "curriculum")
    out_apkg = tmp_path / "test_deck.apkg"
    summary = build_deck(weeks, output_path=out_apkg, skip_audio=True)

    assert out_apkg.exists()
    assert summary.total_notes == 118
    assert summary.listen_notes == 45
    assert summary.produce_notes == 45
    assert summary.cloze_notes == 16
    assert summary.contrast_notes == 12

    with zipfile.ZipFile(out_apkg, "r") as zf:
        names = set(zf.namelist())
        assert "collection.anki2" in names or "collection.anki21" in names
        db_name = "collection.anki21" if "collection.anki21" in names else "collection.anki2"
        with tempfile.TemporaryDirectory() as db_tmp:
            db_path = Path(db_tmp) / db_name
            db_path.write_bytes(zf.read(db_name))
            conn = sqlite3.connect(db_path)
            note_count = conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
            conn.close()
            assert note_count == summary.total_notes
