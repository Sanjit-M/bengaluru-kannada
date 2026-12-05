"""Optional AnkiConnect client for direct sync to a running Anki Desktop instance."""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

import httpx

from kannada_srs.anki_builder import (
    CLOZE_MODEL,
    COMMON_CSS,
    CONTRAST_MODEL,
    LISTEN_MODEL,
    PRODUCE_MODEL,
    compile_note_specs,
)
from kannada_srs.models import NoticingLog, WeekCurriculum


class AnkiConnectError(RuntimeError):
    """Raised when AnkiConnect is unreachable or returns an API error."""


def _invoke(action: str, params: dict[str, Any] | None = None, url: str = "http://127.0.0.1:8765") -> Any:
    payload = {"action": action, "version": 6, "params": params or {}}
    try:
        response = httpx.post(url, json=payload, timeout=10.0)
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise AnkiConnectError(
            "Could not reach AnkiConnect at http://127.0.0.1:8765. "
            "Open Anki Desktop with AnkiConnect (add-on 2055492159) installed, "
            "or import dist/bengaluru_kannada.apkg directly."
        ) from exc

    body = response.json()
    if body.get("error"):
        raise AnkiConnectError(f"AnkiConnect error for {action}: {body['error']}")
    return body.get("result")


def _ensure_models(url: str) -> None:
    existing = set(_invoke("modelNames", url=url))
    for model in (LISTEN_MODEL, PRODUCE_MODEL, CLOZE_MODEL, CONTRAST_MODEL):
        if model.name in existing:
            continue
        _invoke(
            "createModel",
            {
                "modelName": model.name,
                "inOrderFields": [f["name"] for f in model.fields],
                "css": COMMON_CSS,
                "cardTemplates": [
                    {"Name": t["name"], "Front": t["qfmt"], "Back": t["afmt"]}
                    for t in model.templates
                ],
            },
            url=url,
        )


def push_to_anki(
    weeks: list[tuple[Path, WeekCurriculum]],
    audio_cache_dir: Path,
    noticing_log: NoticingLog | None = None,
    url: str = "http://127.0.0.1:8765",
) -> dict[str, int]:
    """Push decks, audio media, and notes to a running Anki Desktop instance via AnkiConnect."""
    _invoke("version", url=url)
    _ensure_models(url)

    specs = compile_note_specs(weeks, noticing_log=noticing_log)
    created_decks: set[str] = set()
    uploaded_media: set[str] = set()
    created = 0
    updated = 0

    for spec in specs:
        if spec.deck_name not in created_decks:
            _invoke("createDeck", {"deck": spec.deck_name}, url=url)
            created_decks.add(spec.deck_name)

        if spec.audio_filename not in uploaded_media:
            clip = audio_cache_dir / spec.audio_filename
            if not clip.exists():
                raise FileNotFoundError(f"Missing audio {clip}. Run 'kannada-srs build-audio' first.")
            b64 = base64.b64encode(clip.read_bytes()).decode("ascii")
            _invoke("storeMediaFile", {"filename": spec.audio_filename, "data": b64}, url=url)
            uploaded_media.add(spec.audio_filename)

        existing_ids = _invoke(
            "findNotes",
            {"query": f'"note:{spec.model.name}" "ItemId:{spec.item_id}"'},
            url=url,
        )
        if existing_ids:
            _invoke(
                "updateNoteFields",
                {"note": {"id": existing_ids[0], "fields": spec.fields_by_name}},
                url=url,
            )
            updated += 1
        else:
            _invoke(
                "addNote",
                {
                    "note": {
                        "deckName": spec.deck_name,
                        "modelName": spec.model.name,
                        "fields": spec.fields_by_name,
                        "tags": spec.tags,
                        "options": {"allowDuplicate": False},
                    }
                },
                url=url,
            )
            created += 1

    return {"created": created, "updated": updated}
