"""Command-line interface for validating, synthesizing audio, and building Anki decks."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from kannada_srs.anki_builder import build_deck, compile_note_specs
from kannada_srs.anki_connect import AnkiConnectError, push_to_anki
from kannada_srs.audio import AudioProvider, build_audio_cache, collect_audio_specs
from kannada_srs.mission_renderer import write_missions
from kannada_srs.models import NoticingLog
from kannada_srs.obsidian_exporter import export_obsidian_vault
from kannada_srs.validator import export_json_schemas, load_all_weeks, load_noticing_log, validate_curriculum

app = typer.Typer(help="Bengaluru Kannada SLA curriculum validator, audio builder, and Anki compiler.")
console = Console()


def _resolve_paths(root: Path) -> tuple[Path, Path, Path, Path, Path, Path]:
    return (
        root / "curriculum",
        root / "logs" / "noticing.yaml",
        root / "schemas",
        root / "dist" / "audio_cache",
        root / "dist" / "bengaluru_kannada.apkg",
        root / "missions",
    )


def _load_and_check(root: Path) -> tuple[list, NoticingLog]:
    curriculum_dir, noticing_path, _, _, _, _ = _resolve_paths(root)
    weeks = load_all_weeks(curriculum_dir)
    if not weeks:
        console.print(f"[red]No week*.yaml files found in {curriculum_dir}[/red]")
        raise typer.Exit(code=1)

    noticing_log = load_noticing_log(noticing_path) if noticing_path.exists() else NoticingLog(entries=[])
    issues = validate_curriculum(weeks, noticing_log=noticing_log)
    if issues:
        for issue in issues:
            console.print(f"[red][{issue.source}:{issue.item_id}][/red] {issue.message}")
        raise typer.Exit(code=1)
    return weeks, noticing_log


@app.command()
def validate(root: Path = typer.Option(Path("."), help="Repository root path")) -> None:
    """Validate all curriculum YAML files, noticing log, and SLA constraints."""
    weeks, noticing_log = _load_and_check(root)
    console.print(
        f"[green]Validation passed.[/green] Weeks: {len(weeks)}, "
        f"Field-mined entries: {len(noticing_log.entries)}"
    )


@app.command("export-schemas")
def export_schemas(root: Path = typer.Option(Path("."), help="Repository root path")) -> None:
    """Export Pydantic JSON schemas to schemas/."""
    _, _, schema_dir, _, _, _ = _resolve_paths(root)
    written = export_json_schemas(schema_dir)
    for path in written:
        console.print(f"Wrote {path}")


@app.command("build-audio")
def build_audio(
    root: Path = typer.Option(Path("."), help="Repository root path"),
    provider: AudioProvider = typer.Option("edge", help="TTS provider: edge or sarvam"),
    force: bool = typer.Option(False, help="Regenerate cached clips even if text hash matches"),
) -> None:
    """Synthesize padded MP3 audio clips for all curriculum items."""
    weeks, noticing_log = _load_and_check(root)
    _, _, _, audio_dir, _, _ = _resolve_paths(root)
    specs = collect_audio_specs(weeks, noticing_log=noticing_log)
    result = build_audio_cache(specs, cache_dir=audio_dir, provider=provider, force=force)
    console.print(
        f"[green]Audio ready.[/green] Generated: {result['generated']}, "
        f"Cached: {result['cached']}, Total: {result['total']} ({audio_dir})"
    )


@app.command("build-deck")
def build_deck_cmd(
    root: Path = typer.Option(Path("."), help="Repository root path"),
    output: Path | None = typer.Option(None, help="Output .apkg path"),
    skip_audio: bool = typer.Option(False, help="Build deck without checking or embedding MP3 files"),
) -> None:
    """Compile validated curriculum and audio cache into an Anki .apkg package."""
    weeks, noticing_log = _load_and_check(root)
    _, _, _, audio_dir, default_apkg, _ = _resolve_paths(root)
    out_path = output or default_apkg
    summary = build_deck(
        weeks,
        output_path=out_path,
        audio_cache_dir=audio_dir,
        noticing_log=noticing_log,
        skip_audio=skip_audio,
    )
    console.print(
        f"[green]Built {summary.output_path}[/green] | "
        f"Total notes: {summary.total_notes} "
        f"(listen={summary.listen_notes}, produce={summary.produce_notes}, "
        f"cloze={summary.cloze_notes}, contrast={summary.contrast_notes}, "
        f"field_mined={summary.field_mined_notes}) | "
        f"Media files: {summary.media_files}"
    )


@app.command("render-missions")
def render_missions(root: Path = typer.Option(Path("."), help="Repository root path")) -> None:
    """Render weekly street micro-missions and partner drills to Markdown."""
    weeks, _ = _load_and_check(root)
    _, _, _, _, _, missions_dir = _resolve_paths(root)
    written = write_missions(weeks, output_dir=missions_dir)
    for path in written:
        console.print(f"Wrote {path}")


@app.command("export-obsidian")
def export_obsidian_cmd(
    vault: Path = typer.Option(..., help="Path to your Obsidian vault directory"),
    folder: str = typer.Option("Bengaluru Kannada", help="Subfolder inside the Obsidian vault"),
    root: Path = typer.Option(Path("."), help="Repository root path"),
) -> None:
    """Export curriculum lessons, guides, and mission checklists into an Obsidian vault."""
    _load_and_check(root)
    result = export_obsidian_vault(root, vault_path=vault, folder_name=folder)
    console.print(
        f"[green]Obsidian export complete.[/green] Written: {len(result['written'])}, "
        f"Preserved: {len(result['preserved'])} ({vault / folder})"
    )


@app.command("push-anki")
def push_anki_cmd(
    root: Path = typer.Option(Path("."), help="Repository root path"),
    url: str = typer.Option("http://127.0.0.1:8765", help="AnkiConnect endpoint URL"),
) -> None:
    """Sync decks, audio, and notes directly to a running Anki Desktop via AnkiConnect."""
    weeks, noticing_log = _load_and_check(root)
    _, _, _, audio_dir, _, _ = _resolve_paths(root)
    try:
        result = push_to_anki(weeks, audio_cache_dir=audio_dir, noticing_log=noticing_log, url=url)
    except AnkiConnectError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from exc
    console.print(f"[green]AnkiConnect sync complete.[/green] Created: {result['created']}, Updated: {result['updated']}")


@app.command()
def stats(root: Path = typer.Option(Path("."), help="Repository root path")) -> None:
    """Print card counts, speaking exercises, and estimated FSRS daily workload."""
    weeks, noticing_log = _load_and_check(root)
    specs = compile_note_specs(weeks, noticing_log=noticing_log)

    table = Table(title="Bengaluru Kannada Curriculum Stats")
    table.add_column("Week", style="bold")
    table.add_column("Phrases", justify="right")
    table.add_column("Clozes", justify="right")
    table.add_column("Contrasts", justify="right")
    table.add_column("Total Cards", justify="right")
    table.add_column("Missions", justify="right")
    table.add_column("Partner Drills", justify="right")

    total_cards = 0
    for _, week in weeks:
        week_cards = sum(len(p.cards) for p in week.phrases) + len(week.clozes) + len(week.contrasts)
        total_cards += week_cards
        table.add_row(
            f"Week {week.week:02d}: {week.title}",
            str(len(week.phrases)),
            str(len(week.clozes)),
            str(len(week.contrasts)),
            str(week_cards),
            str(len(week.street_missions)),
            str(len(week.partner_drills)),
        )

    console.print(table)
    console.print(
        f"Total compiled cards: {len(specs)} (including {len(noticing_log.entries) * 2} field-mined cards). "
        "Side-Quest Mode (4 new cards/day, FSRS 0.90): ~20-25 steady-state daily reviews (~5-7 min). "
        "Standard Mode (7 new cards/day): ~40-55 daily reviews (~10-12 min)."
    )
