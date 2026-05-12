from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="V2: Exportiert jede GIF in einen eigenen Ordner mit PNG-Dateien pro Frame."
    )
    parser.add_argument(
        "eingabe",
        nargs="?",
        help="Pfad zu einer GIF-Datei oder zu einem Ordner mit GIF-Dateien",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Optionaler Ausgabeordner. Bei Datei: Zielordner fuer diese eine GIF. Bei Ordner: Zielwurzel fuer alle GIFs.",
    )
    return parser


def prompt_for_source() -> str | None:
    try:
        value = input("Bitte gib den Pfad zu einer GIF-Datei oder einem Ordner ein: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nEingabe abgebrochen.", file=sys.stderr)
        return None

    if not value:
        print("Es wurde kein Pfad eingegeben.", file=sys.stderr)
        return None

    return value


def ensure_gif_file(path: Path) -> None:
    if path.suffix.lower() != ".gif":
        raise ValueError(f"'{path}' ist keine GIF-Datei.")


def collect_gifs(source_dir: Path) -> list[Path]:
    return sorted(path for path in source_dir.rglob("*") if path.is_file() and path.suffix.lower() == ".gif")


def default_single_output_dir(source: Path) -> Path:
    return source.parent / f"{source.stem}_frames"


def default_folder_output_root(source_dir: Path) -> Path:
    return source_dir.parent / f"{source_dir.name}_frames"


def export_frames(source: Path, target_dir: Path) -> int:
    target_dir.mkdir(parents=True, exist_ok=True)

    with Image.open(source) as image:
        frame_total = getattr(image, "n_frames", 1)
        for frame_index in range(frame_total):
            image.seek(frame_index)
            frame = image.convert("RGBA")
            frame_path = target_dir / f"{source.stem}_{frame_index + 1:03d}.png"
            frame.save(frame_path, format="PNG")

    return frame_total


def resolve_single_output_dir(source: Path, output_arg: str | None) -> Path:
    if output_arg is None:
        return default_single_output_dir(source)
    return Path(output_arg).expanduser().resolve()


def resolve_folder_output_root(source_dir: Path, output_arg: str | None) -> Path:
    if output_arg is None:
        return default_folder_output_root(source_dir)
    return Path(output_arg).expanduser().resolve()


def convert_single_file(source: Path, output_arg: str | None) -> int:
    ensure_gif_file(source)
    target_dir = resolve_single_output_dir(source, output_arg)
    frame_count = export_frames(source, target_dir)
    print(f"{source} -> {target_dir} ({frame_count} PNG-Dateien erstellt)")
    return 0


def convert_folder(source_dir: Path, output_arg: str | None) -> int:
    gif_files = collect_gifs(source_dir)
    if not gif_files:
        print(f"Keine GIF-Dateien in '{source_dir}' gefunden.")
        return 1

    output_root = resolve_folder_output_root(source_dir, output_arg)
    converted = 0
    failed = 0

    for gif_path in gif_files:
        relative_path = gif_path.relative_to(source_dir)
        target_dir = output_root / relative_path.parent / f"{gif_path.stem}_frames"

        try:
            frame_count = export_frames(gif_path, target_dir)
            print(f"{gif_path} -> {target_dir} ({frame_count} PNG-Dateien erstellt)")
            converted += 1
        except Exception as exc:  # pragma: no cover - defensive CLI error handling
            failed += 1
            print(f"Fehler bei '{gif_path}': {exc}", file=sys.stderr)

    print(f"\nFertig. Erfolgreich: {converted}, Fehler: {failed}, Ausgabe: {output_root}")
    return 0 if converted and failed == 0 else 1


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    source_input = args.eingabe or prompt_for_source()
    if source_input is None:
        return 1

    source = Path(source_input).expanduser().resolve()

    if not source.exists():
        print(f"Pfad nicht gefunden: {source}", file=sys.stderr)
        return 1

    if source.is_file():
        return convert_single_file(source, args.output)

    if source.is_dir():
        return convert_folder(source, args.output)

    print(f"Ungueltiger Pfadtyp: {source}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    main()
