"""Deterministic Anki .apkg compiler preserving FSRS review history across rebuilds."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import genanki

from kannada_srs.models import NoticingLog, WeekCurriculum

TEMPLATE_DIR = Path(__file__).parent / "templates"


def stable_int_id(namespace: str) -> int:
    """Derive a deterministic positive 31-bit integer ID for Anki models and decks."""
    digest = hashlib.sha256(namespace.encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big") & 0x7FFFFFFF


def stable_guid(card_type: str, item_id: str) -> str:
    """Derive a deterministic note GUID so re-imports update in place without resetting FSRS."""
    return hashlib.sha256(f"bengaluru-kannada:{card_type}:{item_id}".encode("utf-8")).hexdigest()[:16]


def _read_template(filename: str) -> str:
    return (TEMPLATE_DIR / filename).read_text(encoding="utf-8")


COMMON_CSS = _read_template("common.css")

LISTEN_MODEL_ID = stable_int_id("bengaluru-kannada:model:listen:v1")
PRODUCE_MODEL_ID = stable_int_id("bengaluru-kannada:model:produce:v1")
CLOZE_MODEL_ID = stable_int_id("bengaluru-kannada:model:cloze:v1")
CONTRAST_MODEL_ID = stable_int_id("bengaluru-kannada:model:contrast:v1")

LISTEN_MODEL = genanki.Model(
    LISTEN_MODEL_ID,
    "Bengaluru Kannada - Listen",
    fields=[
        {"name": "ItemId"},
        {"name": "Situation"},
        {"name": "Audio"},
        {"name": "SpokenPhonetic"},
        {"name": "SpokenKannada"},
        {"name": "EnglishMeaning"},
        {"name": "LiteralGloss"},
        {"name": "Register"},
        {"name": "TeluguPhonetic"},
        {"name": "TeluguRelation"},
        {"name": "HindiHint"},
        {"name": "WhyItWorks"},
        {"name": "UsageNote"},
    ],
    templates=[
        {
            "name": "Listen -> Meaning",
            "qfmt": _read_template("listen_front.html"),
            "afmt": _read_template("listen_back.html"),
        }
    ],
    css=COMMON_CSS,
)

PRODUCE_MODEL = genanki.Model(
    PRODUCE_MODEL_ID,
    "Bengaluru Kannada - Speak",
    fields=[
        {"name": "ItemId"},
        {"name": "Situation"},
        {"name": "ProductionPrompt"},
        {"name": "ProductionCue"},
        {"name": "Audio"},
        {"name": "SpokenPhonetic"},
        {"name": "SpokenKannada"},
        {"name": "EnglishMeaning"},
        {"name": "LiteralGloss"},
        {"name": "Register"},
        {"name": "TeluguPhonetic"},
        {"name": "TeluguRelation"},
        {"name": "HindiHint"},
        {"name": "WhyItWorks"},
        {"name": "UsageNote"},
    ],
    templates=[
        {
            "name": "Situation -> Speak",
            "qfmt": _read_template("produce_front.html"),
            "afmt": _read_template("produce_back.html"),
        }
    ],
    css=COMMON_CSS,
)

CLOZE_MODEL = genanki.Model(
    CLOZE_MODEL_ID,
    "Bengaluru Kannada - Pattern Cloze",
    fields=[
        {"name": "ItemId"},
        {"name": "GrammarPattern"},
        {"name": "PromptContext"},
        {"name": "SentenceWithBlank"},
        {"name": "TargetPhonetic"},
        {"name": "Audio"},
        {"name": "FullSpokenPhonetic"},
        {"name": "FullSpokenKannada"},
        {"name": "EnglishMeaning"},
        {"name": "ContrastHint"},
        {"name": "TeluguPhonetic"},
        {"name": "TeluguRelation"},
        {"name": "HindiHint"},
        {"name": "WhyItWorks"},
    ],
    templates=[
        {
            "name": "Pattern Cloze",
            "qfmt": _read_template("cloze_front.html"),
            "afmt": _read_template("cloze_back.html"),
        }
    ],
    css=COMMON_CSS,
)

CONTRAST_MODEL = genanki.Model(
    CONTRAST_MODEL_ID,
    "Bengaluru Kannada - Contrast",
    fields=[
        {"name": "ItemId"},
        {"name": "ContrastType"},
        {"name": "Prompt"},
        {"name": "TrapOrSource"},
        {"name": "TargetPhonetic"},
        {"name": "TargetKannada"},
        {"name": "Audio"},
        {"name": "ExampleSpokenPhonetic"},
        {"name": "ExampleSpokenKannada"},
        {"name": "ExampleEnglish"},
        {"name": "Explanation"},
    ],
    templates=[
        {
            "name": "Contrast -> Target",
            "qfmt": _read_template("contrast_front.html"),
            "afmt": _read_template("contrast_back.html"),
        }
    ],
    css=COMMON_CSS,
)


@dataclass(frozen=True)
class NoteSpec:
    """Intermediate representation shared by .apkg builder and AnkiConnect sync."""

    deck_id: int
    deck_name: str
    model: genanki.Model
    card_type: str
    item_id: str
    audio_filename: str
    fields_by_name: dict[str, str]
    tags: list[str]

    @property
    def guid(self) -> str:
        return stable_guid(self.card_type, self.item_id)

    @property
    def ordered_fields(self) -> list[str]:
        return [self.fields_by_name[f["name"]] for f in self.model.fields]


@dataclass(frozen=True)
class BuildSummary:
    """Counts emitted by compiling the curriculum into an .apkg package."""

    output_path: Path
    total_notes: int
    listen_notes: int
    produce_notes: int
    cloze_notes: int
    contrast_notes: int
    field_mined_notes: int
    media_files: int


def _audio_filename(item_id: str) -> str:
    return f"bk_{item_id}.mp3"


def _sound_tag(item_id: str) -> str:
    return f"[sound:{_audio_filename(item_id)}]"


def _week_deck_name(week_num: int, title: str) -> str:
    return f"Bengaluru Kannada::Week {week_num:02d} - {title}"


def compile_note_specs(
    weeks: list[tuple[Path, WeekCurriculum]],
    noticing_log: NoticingLog | None = None,
) -> list[NoteSpec]:
    """Compile validated curriculum weeks and noticing log into canonical NoteSpec entries."""
    specs: list[NoteSpec] = []

    for _, week in weeks:
        deck_name = _week_deck_name(week.week, week.title)
        deck_id = stable_int_id(f"bengaluru-kannada:deck:week:{week.week}")
        sorted_days = sorted(
            {p.day for p in week.phrases}
            | {c.day for c in week.clozes}
            | {ct.day for ct in week.contrasts}
        )

        for day in sorted_days:
            for phrase in week.phrases:
                if phrase.day != day:
                    continue
                audio_file = _audio_filename(phrase.id)
                audio_tag = _sound_tag(phrase.id)
                base_tags = [
                    f"week:{week.week:02d}",
                    f"day:{phrase.day:02d}",
                    f"topic:{phrase.topic}",
                    f"telugu:{phrase.transfer.telugu_relation}",
                    f"register:{phrase.speech_register}",
                ]
                common_fields = {
                    "ItemId": phrase.id,
                    "Situation": phrase.situation,
                    "Audio": audio_tag,
                    "SpokenPhonetic": phrase.spoken_phonetic,
                    "SpokenKannada": phrase.spoken_kannada,
                    "EnglishMeaning": phrase.english_meaning,
                    "LiteralGloss": phrase.literal_gloss,
                    "Register": phrase.speech_register,
                    "TeluguPhonetic": phrase.transfer.telugu_phonetic,
                    "TeluguRelation": phrase.transfer.telugu_relation,
                    "HindiHint": phrase.transfer.hindi_hint or "",
                    "WhyItWorks": phrase.transfer.why_it_works,
                    "UsageNote": phrase.usage_note or "",
                }

                if "listen" in phrase.cards:
                    specs.append(
                        NoteSpec(
                            deck_id=deck_id,
                            deck_name=deck_name,
                            model=LISTEN_MODEL,
                            card_type="listen",
                            item_id=phrase.id,
                            audio_filename=audio_file,
                            fields_by_name=common_fields,
                            tags=[*base_tags, "type:listen"],
                        )
                    )

                if "produce" in phrase.cards:
                    specs.append(
                        NoteSpec(
                            deck_id=deck_id,
                            deck_name=deck_name,
                            model=PRODUCE_MODEL,
                            card_type="produce",
                            item_id=phrase.id,
                            audio_filename=audio_file,
                            fields_by_name={
                                **common_fields,
                                "ProductionPrompt": phrase.production_prompt,
                                "ProductionCue": phrase.production_cue or "",
                            },
                            tags=[*base_tags, "type:produce"],
                        )
                    )

            for cloze in week.clozes:
                if cloze.day != day:
                    continue
                specs.append(
                    NoteSpec(
                        deck_id=deck_id,
                        deck_name=deck_name,
                        model=CLOZE_MODEL,
                        card_type="cloze",
                        item_id=cloze.id,
                        audio_filename=_audio_filename(cloze.id),
                        fields_by_name={
                            "ItemId": cloze.id,
                            "GrammarPattern": cloze.grammar_pattern,
                            "PromptContext": cloze.prompt_context,
                            "SentenceWithBlank": cloze.sentence_with_blank,
                            "TargetPhonetic": cloze.target_phonetic,
                            "Audio": _sound_tag(cloze.id),
                            "FullSpokenPhonetic": cloze.full_spoken_phonetic,
                            "FullSpokenKannada": cloze.full_spoken_kannada,
                            "EnglishMeaning": cloze.english_meaning,
                            "ContrastHint": cloze.contrast_hint,
                            "TeluguPhonetic": cloze.transfer.telugu_phonetic,
                            "TeluguRelation": cloze.transfer.telugu_relation,
                            "HindiHint": cloze.transfer.hindi_hint or "",
                            "WhyItWorks": cloze.transfer.why_it_works,
                        },
                        tags=[
                            f"week:{week.week:02d}",
                            f"day:{cloze.day:02d}",
                            f"topic:{cloze.topic}",
                            f"telugu:{cloze.transfer.telugu_relation}",
                            "type:cloze",
                        ],
                    )
                )

            for contrast in week.contrasts:
                if contrast.day != day:
                    continue
                specs.append(
                    NoteSpec(
                        deck_id=deck_id,
                        deck_name=deck_name,
                        model=CONTRAST_MODEL,
                        card_type="contrast",
                        item_id=contrast.id,
                        audio_filename=_audio_filename(contrast.id),
                        fields_by_name={
                            "ItemId": contrast.id,
                            "ContrastType": contrast.contrast_type,
                            "Prompt": contrast.prompt,
                            "TrapOrSource": contrast.trap_or_source,
                            "TargetPhonetic": contrast.target_phonetic,
                            "TargetKannada": contrast.target_kannada,
                            "Audio": _sound_tag(contrast.id),
                            "ExampleSpokenPhonetic": contrast.example_spoken_phonetic,
                            "ExampleSpokenKannada": contrast.example_spoken_kannada,
                            "ExampleEnglish": contrast.example_english,
                            "Explanation": contrast.explanation,
                        },
                        tags=[
                            f"week:{week.week:02d}",
                            f"day:{contrast.day:02d}",
                            f"topic:{contrast.topic}",
                            f"contrast:{contrast.contrast_type}",
                            "type:contrast",
                        ],
                    )
                )

    if noticing_log is not None and noticing_log.entries:
        mined_deck_name = "Bengaluru Kannada::Field Mined"
        mined_deck_id = stable_int_id("bengaluru-kannada:deck:field_mined")
        for entry in noticing_log.entries:
            audio_file = _audio_filename(entry.id)
            audio_tag = _sound_tag(entry.id)
            base_tags = ["source:field_mined", f"telugu:{entry.transfer.telugu_relation}"]
            common_fields = {
                "ItemId": entry.id,
                "Situation": entry.context,
                "Audio": audio_tag,
                "SpokenPhonetic": entry.spoken_phonetic,
                "SpokenKannada": entry.spoken_kannada,
                "EnglishMeaning": entry.english_meaning,
                "LiteralGloss": entry.literal_gloss,
                "Register": "polite_casual",
                "TeluguPhonetic": entry.transfer.telugu_phonetic,
                "TeluguRelation": entry.transfer.telugu_relation,
                "HindiHint": entry.transfer.hindi_hint or "",
                "WhyItWorks": entry.transfer.why_it_works,
                "UsageNote": entry.notes or "",
            }
            specs.append(
                NoteSpec(
                    deck_id=mined_deck_id,
                    deck_name=mined_deck_name,
                    model=LISTEN_MODEL,
                    card_type="mined_listen",
                    item_id=entry.id,
                    audio_filename=audio_file,
                    fields_by_name=common_fields,
                    tags=[*base_tags, "type:listen"],
                )
            )
            specs.append(
                NoteSpec(
                    deck_id=mined_deck_id,
                    deck_name=mined_deck_name,
                    model=PRODUCE_MODEL,
                    card_type="mined_produce",
                    item_id=entry.id,
                    audio_filename=audio_file,
                    fields_by_name={
                        **common_fields,
                        "ProductionPrompt": entry.production_prompt,
                        "ProductionCue": "",
                    },
                    tags=[*base_tags, "type:produce"],
                )
            )

    return specs


def build_deck(
    weeks: list[tuple[Path, WeekCurriculum]],
    output_path: Path,
    audio_cache_dir: Path | None = None,
    noticing_log: NoticingLog | None = None,
    skip_audio: bool = False,
) -> BuildSummary:
    """Compile validated curriculum weeks and optional noticing log into a deterministic .apkg."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    specs = compile_note_specs(weeks, noticing_log=noticing_log)

    decks_by_id: dict[int, genanki.Deck] = {}
    media_files: list[str] = []
    attached_media: set[str] = set()

    counts = {
        "listen": 0,
        "produce": 0,
        "cloze": 0,
        "contrast": 0,
        "mined_listen": 0,
        "mined_produce": 0,
    }

    for spec in specs:
        if spec.deck_id not in decks_by_id:
            decks_by_id[spec.deck_id] = genanki.Deck(spec.deck_id, spec.deck_name)

        if not skip_audio and audio_cache_dir is not None:
            clip = audio_cache_dir / spec.audio_filename
            if not clip.exists():
                raise FileNotFoundError(
                    f"Missing audio file {clip}. Run 'kannada-srs build-audio' first or pass --skip-audio."
                )
            if spec.audio_filename not in attached_media:
                media_files.append(str(clip))
                attached_media.add(spec.audio_filename)

        decks_by_id[spec.deck_id].add_note(
            genanki.Note(
                model=spec.model,
                guid=spec.guid,
                fields=spec.ordered_fields,
                tags=spec.tags,
            )
        )
        counts[spec.card_type] += 1

    package = genanki.Package(list(decks_by_id.values()))
    if media_files:
        package.media_files = media_files
    package.write_to_file(str(output_path))

    field_mined = counts["mined_listen"] + counts["mined_produce"]
    total = counts["listen"] + counts["produce"] + counts["cloze"] + counts["contrast"] + field_mined
    return BuildSummary(
        output_path=output_path,
        total_notes=total,
        listen_notes=counts["listen"],
        produce_notes=counts["produce"],
        cloze_notes=counts["cloze"],
        contrast_notes=counts["contrast"],
        field_mined_notes=field_mined,
        media_files=len(media_files),
    )
