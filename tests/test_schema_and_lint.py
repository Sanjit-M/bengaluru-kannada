"""Tests for Pydantic curriculum schemas and SLA constraint linting."""

from pathlib import Path

from kannada_srs.models import (
    ClozeItem,
    LocalReply,
    OpeningLine,
    PartnerDrill,
    PhraseItem,
    StreetMission,
    TransferNote,
    WeekCurriculum,
)
from kannada_srs.validator import load_all_weeks, load_noticing_log, validate_curriculum

ROOT = Path(__file__).resolve().parents[1]


def _base_transfer(telugu_phonetic: str = "nēnu veḷtānu") -> TransferNote:
    return TransferNote(
        telugu_phonetic=telugu_phonetic,
        telugu_relation="structural_parallel",
        why_it_works="Direct SOV structural parallel.",
    )


def _sample_week(
    *,
    spoken_phonetic: str = "illi nil'si",
    spoken_kannada: str = "ಇಲ್ಲಿ ನಿಲ್ಸಿ",
    telugu_phonetic: str = "ikkaḍa āpaṇḍi",
    sentence_with_blank: str = "Indiranagar-___ hōgtīrā?",
    replies_count: int = 2,
) -> WeekCurriculum:
    replies = [
        LocalReply(
            spoken_phonetic=f"reply {i}",
            meaning=f"meaning {i}",
            your_response_phonetic="sari aṇṇa",
            your_response_english="okay brother",
        )
        for i in range(replies_count)
    ]
    return WeekCurriculum(
        week=1,
        title="Test Week",
        theme="Test theme for SLA linter checks.",
        learning_objectives=["Objective 1", "Objective 2"],
        phrases=[
            PhraseItem(
                id="test_phrase_1",
                week=1,
                day=1,
                topic="test",
                situation="Testing",
                spoken_phonetic=spoken_phonetic,
                spoken_kannada=spoken_kannada,
                english_meaning="Stop here",
                literal_gloss="here stop",
                production_prompt="Tell the driver to stop here.",
                transfer=_base_transfer(telugu_phonetic),
            )
        ],
        clozes=[
            ClozeItem(
                id="test_cloze_1",
                week=1,
                day=1,
                topic="test",
                grammar_pattern="-ge",
                prompt_context="Ask destination",
                sentence_with_blank=sentence_with_blank,
                target_phonetic="ge",
                full_spoken_phonetic="Indiranagar-ge hōgtīrā?",
                full_spoken_kannada="ಇಂದಿರಾನಗರಕ್ಕೆ ಹೋಗ್ತೀರಾ?",
                english_meaning="Will you go to Indiranagar?",
                transfer=_base_transfer(),
                contrast_hint="-ge marks destination",
            )
        ],
        street_missions=[
            StreetMission.model_construct(
                id=f"test_mission_{i}",
                week=1,
                title=f"Mission {i}",
                setting="Street",
                duration_sec=30,
                goal="Complete short exchange",
                opening_lines=[OpeningLine(spoken_phonetic="aṇṇa", english="brother")],
                likely_local_replies=replies,
                recovery_phrase="swalpa nidāna hēḷi",
                noticing_prompt="Write down one reply.",
            )
            for i in range(2)
        ],
        partner_drills=[
            PartnerDrill(
                id=f"test_drill_{i}",
                week=1,
                title=f"Drill {i}",
                format="info_gap_roleplay",
                duration_min=10,
                learner_brief="Navigate your partner in Kannada.",
                partner_brief="Follow the learner's Kannada directions.",
                recast_rules=["Use recasts only.", "Stay in Kannada."],
                target_phrases=["illi nil'si", "straight hōgi"],
                debrief_questions=["What caused hesitation?"],
            )
            for i in range(2)
        ],
    )


def test_real_curriculum_passes_validation() -> None:
    weeks = load_all_weeks(ROOT / "curriculum")
    assert len(weeks) >= 2
    noticing = load_noticing_log(ROOT / "logs" / "noticing.yaml")
    issues = validate_curriculum(weeks, noticing_log=noticing)
    assert issues == []


def test_linter_rejects_literary_kannada_in_spoken_fields() -> None:
    week = _sample_week(spoken_phonetic="nānu hōguttēne", spoken_kannada="ನಾನು ಹೋಗುತ್ತೇನೆ")
    issues = validate_curriculum([(Path("week01.yaml"), week)])
    assert any("non-colloquial" in issue.message for issue in issues)


def test_linter_rejects_multi_blank_clozes() -> None:
    week = _sample_week(sentence_with_blank="___-___ hōgtīrā?")
    issues = validate_curriculum([(Path("week01.yaml"), week)])
    assert any("exactly one '___' blank" in issue.message for issue in issues)


def test_linter_rejects_telugu_script_in_transfer_notes() -> None:
    week = _sample_week(telugu_phonetic="ఇక్కడ ఆపండి")
    issues = validate_curriculum([(Path("week01.yaml"), week)])
    assert any("no Telugu script" in issue.message for issue in issues)


def test_linter_rejects_mission_with_fewer_than_two_replies() -> None:
    week = _sample_week(replies_count=1)
    issues = validate_curriculum([(Path("week01.yaml"), week)])
    assert any("at least 2 likely_local_replies" in issue.message for issue in issues)
