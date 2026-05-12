from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Wandelt GIF-Dateien in PNG um. Unterstuetzt einzelne Dateien und ganze Ordner."
    )
    parser.add_argument(
        "eingabe",
        nargs="?",
        help="Pfad zu einer GIF-Datei oder zu einem Ordner mit GIF-Dateien",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Optionaler Ausgabe-Pfad. Bei Datei: Ziel-PNG oder Zielordner. Bei Ordner: Zielordner.",
    )
    parser.add_argument(
        "--all-frames",
        action="store_true",
        help="Exportiert bei animierten GIFs alle Frames als einzelne PNG-Dateien.",
    )
    return parser


def ensure_gif_file(path: Path) -> None:
    if path.suffix.lower() != ".gif":
        raise ValueError(f"'{path}' ist keine GIF-Datei.")


def default_file_output(source: Path) -> Path:
    return source.with_suffix(".png")


def default_folder_output(source_dir: Path) -> Path:
    return source_dir.parent / f"{source_dir.name}_png"


def default_frames_output(source: Path) -> Path:
    return source.parent / f"{source.stem}_frames"


def is_animated(image: Image.Image) -> bool:
    return getattr(image, "n_frames", 1) > 1


def save_first_frame(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(source) as image:
        image.seek(0)
        frame = image.convert("RGBA")
        frame.save(target, format="PNG")


def save_all_frames(source: Path, target_dir: Path) -> int:
    target_dir.mkdir(parents=True, exist_ok=True)

    with Image.open(source) as image:
        frame_total = getattr(image, "n_frames", 1)
        for frame_index in range(frame_total):
            image.seek(frame_index)
            frame = image.convert("RGBA")
            frame_path = target_dir / f"{source.stem}_{frame_index + 1:03d}.png"
            frame.save(frame_path, format="PNG")

    return frame_total


def resolve_file_output(source: Path, output_arg: str | None, export_all_frames: bool) -> Path:
    if output_arg is None:
        return default_frames_output(source) if export_all_frames else default_file_output(source)

    output_path = Path(output_arg).expanduser().resolve()
    if export_all_frames:
        return output_path

    if output_path.suffix.lower() == ".png":
        return output_path

    return output_path / f"{source.stem}.png"


def collect_gifs(source_dir: Path) -> list[Path]:
    return sorted(path for path in source_dir.rglob("*") if path.is_file() and path.suffix.lower() == ".gif")


def convert_single_file(source: Path, output_arg: str | None, export_all_frames: bool) -> int:
    ensure_gif_file(source)

    with Image.open(source) as image:
        animated = is_animated(image)

    output_path = resolve_file_output(source, output_arg, export_all_frames)

    if export_all_frames and animated:
        frame_count = save_all_frames(source, output_path)
        print(f"{source} -> {output_path} ({frame_count} Frames exportiert)")
        return 0

    if export_all_frames and not animated:
        print("Hinweis: Die GIF ist nicht animiert. Es wird eine einzelne PNG-Datei erstellt.")

    save_first_frame(source, output_path)
    if animated:
        print(f"{source} -> {output_path} (erstes Frame exportiert)")
    else:
        print(f"{source} -> {output_path}")
    return 0


def resolve_folder_output(source_dir: Path, output_arg: str | None) -> Path:
    if output_arg is None:
        return default_folder_output(source_dir)
    return Path(output_arg).expanduser().resolve()


def convert_folder(source_dir: Path, output_arg: str | None, export_all_frames: bool) -> int:
    output_root = resolve_folder_output(source_dir, output_arg)
    gif_files = collect_gifs(source_dir)

    if not gif_files:
        print(f"Keine GIF-Dateien in '{source_dir}' gefunden.")
        return 1

    converted = 0
    failed = 0

    for gif_path in gif_files:
        relative_path = gif_path.relative_to(source_dir)
        try:
            with Image.open(gif_path) as image:
                animated = is_animated(image)

            if export_all_frames and animated:
                target_dir = output_root / relative_path.parent / gif_path.stem
                frame_count = save_all_frames(gif_path, target_dir)
                print(f"{gif_path} -> {target_dir} ({frame_count} Frames exportiert)")
            else:
                target_file = output_root / relative_path.with_suffix(".png")
                save_first_frame(gif_path, target_file)
                if export_all_frames and not animated:
                    print(f"{gif_path} -> {target_file}")
                elif animated:
                    print(f"{gif_path} -> {target_file} (erstes Frame exportiert)")
                else:
                    print(f"{gif_path} -> {target_file}")
            converted += 1
        except Exception as exc:  # pragma: no cover - defensive CLI error handling
            failed += 1
            print(f"Fehler bei '{gif_path}': {exc}", file=sys.stderr)

    print(f"\nFertig. Erfolgreich: {converted}, Fehler: {failed}, Ausgabe: {output_root}")
    return 0 if converted and failed == 0 else 1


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
        return convert_single_file(source, args.output, args.all_frames)

    if source.is_dir():
        return convert_folder(source, args.output, args.all_frames)

    print(f"Ungueltiger Pfadtyp: {source}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    main()
