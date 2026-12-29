"""Strict Pydantic v2 schemas for the Bengaluru Kannada SLA curriculum."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    """Base model forbidding unexpected fields so YAML typos fail fast."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, populate_by_name=True)


TeluguRelation = Literal["cognate", "structural_parallel", "false_friend", "distinct"]
Register = Literal["polite_casual", "neutral_polite", "street_casual"]
AudioVoice = Literal["male", "female"]
PhraseCardKind = Literal["listen", "produce"]
ContrastType = Literal[
    "telugu_false_friend",
    "literary_vs_bengaluru",
    "minimal_pair_sound",
    "register_pair",
]
PartnerDrillFormat = Literal["info_gap_roleplay", "fluency_60_45_30", "recast_qa"]


class TransferNote(StrictModel):
    """Cross-linguistic bridge from spoken Telugu and Hindi to spoken Kannada."""

    telugu_phonetic: str = Field(
        min_length=1,
        description="Spoken Telugu comparison in phonetic romanization (never Telugu script).",
    )
    telugu_relation: TeluguRelation
    hindi_hint: str | None = Field(
        default=None,
        description="Optional Hindi structural or lexical parallel.",
    )
    why_it_works: str = Field(
        min_length=5,
        description="Concrete explanation of the shared pattern or trap.",
    )


class PhraseItem(StrictModel):
    """Atomic spoken Bengaluru Kannada phrase generating listen and/or produce cards."""

    id: str = Field(pattern=r"^[a-z0-9_]+$", min_length=3, max_length=64)
    week: int = Field(ge=1, le=6)
    day: int = Field(ge=1, le=5)
    topic: str = Field(pattern=r"^[a-z0-9_]+$", min_length=2)
    situation: str = Field(min_length=3, max_length=80)
    spoken_phonetic: str = Field(min_length=2)
    spoken_kannada: str = Field(min_length=1)
    english_meaning: str = Field(min_length=2)
    literal_gloss: str = Field(min_length=2)
    production_prompt: str = Field(min_length=5)
    production_cue: str | None = None
    speech_register: Register = Field(default="polite_casual", alias="register")
    audio_voice: AudioVoice = "male"
    transfer: TransferNote
    usage_note: str | None = None
    cards: list[PhraseCardKind] = Field(default_factory=lambda: ["listen", "produce"], min_length=1)


class ClozeItem(StrictModel):
    """Single-slot spoken pattern cloze testing productive morphology or case markers."""

    id: str = Field(pattern=r"^[a-z0-9_]+$", min_length=3, max_length=64)
    week: int = Field(ge=1, le=6)
    day: int = Field(ge=1, le=5)
    topic: str = Field(pattern=r"^[a-z0-9_]+$", min_length=2)
    grammar_pattern: str = Field(min_length=3)
    prompt_context: str = Field(min_length=5)
    sentence_with_blank: str = Field(min_length=3)
    target_phonetic: str = Field(min_length=1)
    full_spoken_phonetic: str = Field(min_length=3)
    full_spoken_kannada: str = Field(min_length=2)
    english_meaning: str = Field(min_length=2)
    transfer: TransferNote
    contrast_hint: str = Field(min_length=3)
    audio_voice: AudioVoice = "female"


class ContrastItem(StrictModel):
    """Explicit contrast item targeting Telugu false friends, literary traps, or sound pairs."""

    id: str = Field(pattern=r"^[a-z0-9_]+$", min_length=3, max_length=64)
    week: int = Field(ge=1, le=6)
    day: int = Field(ge=1, le=5)
    topic: str = Field(pattern=r"^[a-z0-9_]+$", min_length=2)
    contrast_type: ContrastType
    prompt: str = Field(min_length=5)
    trap_or_source: str = Field(min_length=2)
    target_phonetic: str = Field(min_length=1)
    target_kannada: str = Field(min_length=1)
    example_spoken_phonetic: str = Field(min_length=2)
    example_spoken_kannada: str = Field(min_length=1)
    example_english: str = Field(min_length=2)
    explanation: str = Field(min_length=5)
    audio_voice: AudioVoice = "male"


class OpeningLine(StrictModel):
    """Recommended opener for a street micro-mission."""

    spoken_phonetic: str = Field(min_length=2)
    english: str = Field(min_length=2)


class LocalReply(StrictModel):
    """Fast colloquial reply a local speaker is likely to give back."""

    spoken_phonetic: str = Field(min_length=2)
    meaning: str = Field(min_length=2)
    your_response_phonetic: str = Field(min_length=2)
    your_response_english: str = Field(min_length=2)


class StreetMission(StrictModel):
    """Task-Based Language Teaching (TBLT) micro-mission in real Bengaluru settings."""

    id: str = Field(pattern=r"^[a-z0-9_]+$", min_length=3, max_length=64)
    week: int = Field(ge=1, le=6)
    title: str = Field(min_length=3)
    setting: str = Field(min_length=3)
    duration_sec: int = Field(ge=15, le=300)
    goal: str = Field(min_length=5)
    opening_lines: list[OpeningLine] = Field(min_length=1)
    likely_local_replies: list[LocalReply] = Field(min_length=2)
    recovery_phrase: str = Field(min_length=5)
    noticing_prompt: str = Field(min_length=5)


class PartnerDrill(StrictModel):
    """Structured 10-minute speaking or fluency drill with a Kannada-speaking partner."""

    id: str = Field(pattern=r"^[a-z0-9_]+$", min_length=3, max_length=64)
    week: int = Field(ge=1, le=6)
    title: str = Field(min_length=3)
    format: PartnerDrillFormat
    duration_min: int = Field(ge=3, le=20)
    learner_brief: str = Field(min_length=10)
    partner_brief: str = Field(min_length=10)
    recast_rules: list[str] = Field(min_length=2)
    target_phrases: list[str] = Field(min_length=2)
    debrief_questions: list[str] = Field(min_length=1)


class DialogueTurn(StrictModel):
    """Single turn inside a daily Bengaluru mini-dialogue."""

    speaker: str = Field(min_length=1, max_length=40)
    spoken_phonetic: str = Field(min_length=2)
    english: str = Field(min_length=2)


class QuickCheckPrompt(StrictModel):
    """Active English-to-Kannada speak-aloud self-check prompt."""

    prompt_english: str = Field(min_length=3)
    answer_phonetic: str = Field(min_length=2)
    hint: str | None = None


class DayLesson(StrictModel):
    """Guided daily micro-lesson anchoring phrases, dialogue, and solo practice."""

    day: int = Field(ge=1, le=5)
    title: str = Field(min_length=3, max_length=80)
    estimated_min: int = Field(ge=2, le=10, default=3)
    core_unlock: str = Field(min_length=10)
    dialogue_context: str = Field(min_length=5)
    mini_dialogue: list[DialogueTurn] = Field(min_length=2)
    quick_check: list[QuickCheckPrompt] = Field(min_length=2)
    solo_desk_rep: str = Field(min_length=10)
    optional_street_rep: str = Field(min_length=10)


class WeekCurriculum(StrictModel):
    """Complete weekly curriculum unit combining SRS items and speaking tasks."""

    week: int = Field(ge=1, le=6)
    title: str = Field(min_length=3)
    theme: str = Field(min_length=5)
    daily_new_cap: int = Field(ge=4, le=12, default=8)
    learning_objectives: list[str] = Field(min_length=2)
    lessons: list[DayLesson] = Field(default_factory=list)
    phrases: list[PhraseItem] = Field(min_length=1)
    clozes: list[ClozeItem] = Field(default_factory=list)
    contrasts: list[ContrastItem] = Field(default_factory=list)
    street_missions: list[StreetMission] = Field(min_length=2)
    partner_drills: list[PartnerDrill] = Field(min_length=2)


class NoticingEntry(StrictModel):
    """Real phrase overheard during a street mission or conversation, mined into Anki."""

    id: str = Field(pattern=r"^[a-z0-9_]+$", min_length=3, max_length=64)
    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    context: str = Field(min_length=3)
    spoken_phonetic: str = Field(min_length=2)
    spoken_kannada: str = Field(min_length=1)
    english_meaning: str = Field(min_length=2)
    literal_gloss: str = Field(min_length=2)
    production_prompt: str = Field(min_length=5)
    transfer: TransferNote
    audio_voice: AudioVoice = "male"
    notes: str | None = None


class NoticingLog(StrictModel):
    """Collection of field-mined phrases logged by the learner."""

    entries: list[NoticingEntry] = Field(default_factory=list)
