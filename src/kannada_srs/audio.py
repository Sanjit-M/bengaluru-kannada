"""Audio TTS generation pipeline with ffmpeg head/tail padding and hash caching."""

from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import edge_tts
import httpx

from kannada_srs.models import AudioVoice, NoticingLog, WeekCurriculum

AudioProvider = Literal["edge", "sarvam"]

EDGE_VOICES: dict[AudioVoice, str] = {
    "male": "kn-IN-GaganNeural",
    "female": "kn-IN-SapnaNeural",
}

SARVAM_VOICES: dict[AudioVoice, str] = {
    "male": "arvind",
    "female": "meera",
}


@dataclass(frozen=True)
class AudioSpec:
    """Single audio clip specification derived from a curriculum or noticing item."""

    item_id: str
    text_kannada: str
    voice: AudioVoice

    @property
    def filename(self) -> str:
        """Deterministic media filename referenced inside Anki notes."""
        return f"bk_{self.item_id}.mp3"


def collect_audio_specs(
    weeks: list[tuple[Path, WeekCurriculum]],
    noticing_log: NoticingLog | None = None,
) -> list[AudioSpec]:
    """Collect all audio clips required by phrases, clozes, contrasts, and noticing entries."""
    specs: list[AudioSpec] = []
    for _, week in weeks:
        for phrase in week.phrases:
            specs.append(AudioSpec(phrase.id, phrase.spoken_kannada, phrase.audio_voice))
        for cloze in week.clozes:
            specs.append(AudioSpec(cloze.id, cloze.full_spoken_kannada, cloze.audio_voice))
        for contrast in week.contrasts:
            specs.append(AudioSpec(contrast.id, contrast.example_spoken_kannada, contrast.audio_voice))
    if noticing_log is not None:
        for entry in noticing_log.entries:
            specs.append(AudioSpec(entry.id, entry.spoken_kannada, entry.audio_voice))
    return specs


def _text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _pad_audio_with_ffmpeg(raw_path: Path, out_path: Path) -> None:
    """Add 150ms silence at start/end and encode crisp 128kbps mono MP3."""
    if shutil.which("ffmpeg") is None:
        shutil.copyfile(raw_path, out_path)
        return

    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-i",
        str(raw_path),
        "-af",
        "adelay=150|150,apad=pad_dur=0.15",
        "-ac",
        "1",
        "-b:a",
        "128k",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)


async def _synthesize_edge(text: str, voice: AudioVoice, raw_out: Path) -> None:
    communicate = edge_tts.Communicate(text=text, voice=EDGE_VOICES[voice], rate="-5%")
    await communicate.save(str(raw_out))


def _synthesize_sarvam(text: str, voice: AudioVoice, raw_out: Path, api_key: str) -> None:
    payload = {
        "inputs": [text],
        "target_language_code": "kn-IN",
        "speaker": SARVAM_VOICES[voice],
        "model": "bulbul:v2",
        "enable_preprocessing": True,
    }
    headers = {
        "api-subscription-key": api_key,
        "Content-Type": "application/json",
    }
    response = httpx.post(
        "https://api.sarvam.ai/text-to-speech",
        json=payload,
        headers=headers,
        timeout=30.0,
    )
    response.raise_for_status()
    data = response.json()
    audios = data.get("audios") or []
    if not audios:
        raise RuntimeError(f"Sarvam TTS returned empty audio payload for {text!r}")
    raw_out.write_bytes(base64.b64decode(audios[0]))


async def _build_audio_async(
    specs: list[AudioSpec],
    cache_dir: Path,
    provider: AudioProvider,
    force: bool = False,
) -> dict[str, int]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = cache_dir / "manifest.json"
    manifest: dict[str, dict[str, str]] = {}
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    sarvam_key = os.environ.get("SARVAM_API_KEY", "")
    if provider == "sarvam" and not sarvam_key:
        raise RuntimeError("SARVAM_API_KEY environment variable is required when provider='sarvam'")

    generated = 0
    cached = 0

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for spec in specs:
            out_path = cache_dir / spec.filename
            text_digest = _text_hash(spec.text_kannada)
            prev = manifest.get(spec.item_id)

            if (
                not force
                and out_path.exists()
                and prev is not None
                and prev.get("provider") == provider
                and prev.get("voice") == spec.voice
                and prev.get("sha256") == text_digest
            ):
                cached += 1
                continue

            raw_ext = "wav" if provider == "sarvam" else "mp3"
            raw_path = tmp_dir / f"{spec.item_id}.{raw_ext}"

            if provider == "edge":
                await _synthesize_edge(spec.text_kannada, spec.voice, raw_path)
            else:
                _synthesize_sarvam(spec.text_kannada, spec.voice, raw_path, sarvam_key)

            _pad_audio_with_ffmpeg(raw_path, out_path)
            manifest[spec.item_id] = {
                "provider": provider,
                "voice": spec.voice,
                "sha256": text_digest,
                "filename": spec.filename,
            }
            generated += 1

    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"generated": generated, "cached": cached, "total": len(specs)}


def build_audio_cache(
    specs: list[AudioSpec],
    cache_dir: Path,
    provider: AudioProvider = "edge",
    force: bool = False,
) -> dict[str, int]:
    """Generate padded audio clips for any missing or modified curriculum items."""
    return asyncio.run(_build_audio_async(specs, cache_dir=cache_dir, provider=provider, force=force))
