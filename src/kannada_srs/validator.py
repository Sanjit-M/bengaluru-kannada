"""Static SLA linter and YAML/schema validator for Bengaluru Kannada curricula."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from kannada_srs.models import NoticingLog, WeekCurriculum

# Literary verb suffixes and textbook forms forbidden in spoken Bengaluru fields.
LITERARY_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"uttēne\b", re.IGNORECASE), "literary -uttēne (use colloquial -tīni)"),
    (re.compile(r"uttīri\b", re.IGNORECASE), "literary -uttīri (use colloquial -tīrā)"),
    (re.compile(r"uttāre\b", re.IGNORECASE), "literary -uttāre (use colloquial -tāre)"),
    (re.compile(r"uvudilla\b", re.IGNORECASE), "literary -uvudilla (use colloquial -alla)"),
    (re.compile(r"\biddēne\b", re.IGNORECASE), "literary iddēne (use colloquial idīni)"),
    (re.compile(r"\bhōguvudu\b", re.IGNORECASE), "literary hōguvudu (use colloquial hōgōdu)"),
    (re.compile(r"\bmāḍuvudu\b", re.IGNORECASE), "literary māḍuvudu (use colloquial māḍōdu)"),
    (re.compile(r"\bāguvudilla\b", re.IGNORECASE), "literary āguvudilla (use colloquial āgalla)"),
    (re.compile(r"\bnillisi\b", re.IGNORECASE), "formal nillisi (use Bengaluru nil'si)"),
    (re.compile(r"ುತ್ತೇನೆ"), "literary Kannada suffix -ುತ್ತೇನೆ (use -ತೀನಿ)"),
    (re.compile(r"ುತ್ತೀರಿ"), "literary Kannada suffix -ುತ್ತೀರಿ (use -ತೀರಾ)"),
    (re.compile(r"ುವುದಿಲ್ಲ"), "literary Kannada suffix -ುವುದಿಲ್ಲ (use -ಅಲ್ಲ)"),
    (re.compile(r"ಆಗುವುದಿಲ್ಲ"), "literary ಆಗುವುದಿಲ್ಲ (use ಆಗಲ್ಲ)"),
    (re.compile(r"ಇದ್ದೇನೆ"), "literary ಇದ್ದೇನೆ (use ಇದೀನಿ)"),
]

TELUGU_UNICODE_RE = re.compile(r"[\u0C00-\u0C7F]")
KANNADA_UNICODE_RE = re.compile(r"[\u0C80-\u0CFF]")
UNSAFE_FILENAME_RE = re.compile(r'[\\/:*?"<>|]')


@dataclass(frozen=True)
class ValidationIssue:
    """Single validation or SLA lint error."""

    source: str
    item_id: str
    message: str


def load_week(path: Path) -> WeekCurriculum:
    """Parse and schema-validate one weekly curriculum YAML file."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return WeekCurriculum.model_validate(raw)


def load_all_weeks(curriculum_dir: Path) -> list[tuple[Path, WeekCurriculum]]:
    """Load all weekXX_*.yaml files sorted by filename."""
    files = sorted(curriculum_dir.glob("week*.yaml"))
    return [(path, load_week(path)) for path in files]


def load_noticing_log(path: Path) -> NoticingLog:
    """Parse and schema-validate the field-mined noticing log."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if raw is None:
        return NoticingLog(entries=[])
    return NoticingLog.model_validate(raw)


def _check_literary(source: str, item_id: str, text: str, issues: list[ValidationIssue]) -> None:
    for pattern, reason in LITERARY_PATTERNS:
        if pattern.search(text):
            issues.append(
                ValidationIssue(
                    source=source,
                    item_id=item_id,
                    message=f"Spoken field contains non-colloquial form: {reason} in {text!r}",
                )
            )


def _check_kannada_script(
    source: str, item_id: str, field_name: str, text: str, issues: list[ValidationIssue]
) -> None:
    if not KANNADA_UNICODE_RE.search(text):
        issues.append(
            ValidationIssue(
                source=source,
                item_id=item_id,
                message=f"Field {field_name} must contain Kannada script for TTS accuracy: {text!r}",
            )
        )


def _check_no_telugu_script(
    source: str, item_id: str, telugu_phonetic: str, issues: list[ValidationIssue]
) -> None:
    if TELUGU_UNICODE_RE.search(telugu_phonetic):
        issues.append(
            ValidationIssue(
                source=source,
                item_id=item_id,
                message=(
                    "telugu_phonetic must use romanized phonetics only (no Telugu script) "
                    f"because learner speaks conversational Telugu: {telugu_phonetic!r}"
                ),
            )
        )


def validate_curriculum(
    weeks: list[tuple[Path, WeekCurriculum]],
    noticing_log: NoticingLog | None = None,
    noticing_source: str = "logs/noticing.yaml",
) -> list[ValidationIssue]:
    """Run all cross-item uniqueness and SLA constraint checks."""
    issues: list[ValidationIssue] = []
    seen_ids: dict[str, str] = {}

    def register_id(item_id: str, source: str) -> None:
        if item_id in seen_ids:
            issues.append(
                ValidationIssue(
                    source=source,
                    item_id=item_id,
                    message=f"Duplicate ID {item_id!r} already defined in {seen_ids[item_id]}",
                )
            )
        else:
            seen_ids[item_id] = source

    for path, week in weeks:
        source = path.name
        expected_week = week.week

        for phrase in week.phrases:
            register_id(phrase.id, source)
            if phrase.week != expected_week:
                issues.append(
                    ValidationIssue(source, phrase.id, f"phrase.week={phrase.week} != file week {expected_week}")
                )
            _check_literary(source, phrase.id, phrase.spoken_phonetic, issues)
            _check_literary(source, phrase.id, phrase.spoken_kannada, issues)
            _check_kannada_script(source, phrase.id, "spoken_kannada", phrase.spoken_kannada, issues)
            _check_no_telugu_script(source, phrase.id, phrase.transfer.telugu_phonetic, issues)

            word_count = len(phrase.spoken_phonetic.split())
            if week.week <= 2 and word_count > 14:
                issues.append(
                    ValidationIssue(
                        source,
                        phrase.id,
                        f"Atomicity rule violated: {word_count} words exceeds 14-word cap for Weeks 1-2",
                    )
                )

        for cloze in week.clozes:
            register_id(cloze.id, source)
            if cloze.week != expected_week:
                issues.append(
                    ValidationIssue(source, cloze.id, f"cloze.week={cloze.week} != file week {expected_week}")
                )
            blank_count = cloze.sentence_with_blank.count("___")
            if blank_count != 1:
                issues.append(
                    ValidationIssue(
                        source,
                        cloze.id,
                        f"Cloze must contain exactly one '___' blank (found {blank_count})",
                    )
                )
            _check_literary(source, cloze.id, cloze.full_spoken_phonetic, issues)
            _check_literary(source, cloze.id, cloze.full_spoken_kannada, issues)
            _check_kannada_script(source, cloze.id, "full_spoken_kannada", cloze.full_spoken_kannada, issues)
            _check_no_telugu_script(source, cloze.id, cloze.transfer.telugu_phonetic, issues)

        for contrast in week.contrasts:
            register_id(contrast.id, source)
            if contrast.week != expected_week:
                issues.append(
                    ValidationIssue(source, contrast.id, f"contrast.week={contrast.week} != file week {expected_week}")
                )
            _check_literary(source, contrast.id, contrast.target_phonetic, issues)
            _check_literary(source, contrast.id, contrast.target_kannada, issues)
            _check_literary(source, contrast.id, contrast.example_spoken_phonetic, issues)
            _check_literary(source, contrast.id, contrast.example_spoken_kannada, issues)
            _check_kannada_script(source, contrast.id, "target_kannada", contrast.target_kannada, issues)
            _check_kannada_script(source, contrast.id, "example_spoken_kannada", contrast.example_spoken_kannada, issues)
            if TELUGU_UNICODE_RE.search(contrast.trap_or_source):
                issues.append(
                    ValidationIssue(
                        source,
                        contrast.id,
                        "trap_or_source must use phonetic romanization only (no Telugu script)",
                    )
                )

        for mission in week.street_missions:
            register_id(mission.id, source)
            if mission.week != expected_week:
                issues.append(
                    ValidationIssue(source, mission.id, f"mission.week={mission.week} != file week {expected_week}")
                )
            if len(mission.likely_local_replies) < 2:
                issues.append(
                    ValidationIssue(source, mission.id, "StreetMission requires at least 2 likely_local_replies")
                )

        for drill in week.partner_drills:
            register_id(drill.id, source)
            if drill.week != expected_week:
                issues.append(
                    ValidationIssue(source, drill.id, f"drill.week={drill.week} != file week {expected_week}")
                )

        seen_lesson_days: set[int] = set()
        for lesson in week.lessons:
            lesson_id = f"w{expected_week}_d{lesson.day}_lesson"
            if lesson.day in seen_lesson_days:
                issues.append(
                    ValidationIssue(source, lesson_id, f"Duplicate DayLesson entry for day {lesson.day}")
                )
            else:
                seen_lesson_days.add(lesson.day)

            if UNSAFE_FILENAME_RE.search(lesson.title):
                issues.append(
                    ValidationIssue(
                        source,
                        lesson_id,
                        f"Lesson title contains unsafe filename characters: {lesson.title!r}",
                    )
                )

            for text in (
                lesson.title,
                lesson.core_unlock,
                lesson.dialogue_context,
                lesson.solo_desk_rep,
                lesson.optional_street_rep,
            ):
                _check_no_telugu_script(source, lesson_id, text, issues)

            for turn in lesson.mini_dialogue:
                _check_no_telugu_script(source, lesson_id, turn.speaker, issues)
                _check_no_telugu_script(source, lesson_id, turn.spoken_phonetic, issues)
                _check_no_telugu_script(source, lesson_id, turn.english, issues)
                _check_literary(source, lesson_id, turn.spoken_phonetic, issues)

            for check in lesson.quick_check:
                _check_no_telugu_script(source, lesson_id, check.prompt_english, issues)
                _check_no_telugu_script(source, lesson_id, check.answer_phonetic, issues)
                if check.hint:
                    _check_no_telugu_script(source, lesson_id, check.hint, issues)
                _check_literary(source, lesson_id, check.answer_phonetic, issues)

    if noticing_log is not None:
        for entry in noticing_log.entries:
            register_id(entry.id, noticing_source)
            _check_literary(noticing_source, entry.id, entry.spoken_phonetic, issues)
            _check_literary(noticing_source, entry.id, entry.spoken_kannada, issues)
            _check_kannada_script(noticing_source, entry.id, "spoken_kannada", entry.spoken_kannada, issues)
            _check_no_telugu_script(noticing_source, entry.id, entry.transfer.telugu_phonetic, issues)

    return issues


def export_json_schemas(schema_dir: Path) -> list[Path]:
    """Write canonical JSON Schema files for WeekCurriculum and NoticingLog."""
    schema_dir.mkdir(parents=True, exist_ok=True)
    outputs = [
        (schema_dir / "week_curriculum.schema.json", WeekCurriculum.model_json_schema()),
        (schema_dir / "noticing_log.schema.json", NoticingLog.model_json_schema()),
    ]
    written: list[Path] = []
    for path, payload in outputs:
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written.append(path)
    return written
