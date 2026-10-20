import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from pix.converter import process_photo_file
from pix.presets import PHOTO_PRESETS


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Process JPG photos with PIX presets.")
    parser.add_argument("input", type=Path, help="JPG file or directory containing JPG files")
    parser.add_argument("--preset", required=True, choices=PHOTO_PRESETS, help="processing preset")
    parser.add_argument("--output", required=True, type=Path, help="output file or directory")
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="skip output files that already exist",
    )
    return parser


def _same_path(first: Path, second: Path) -> bool:
    return first.samefile(second) if second.exists() else first.resolve() == second.resolve()


def _process_file(source: Path, output: Path, preset: str, skip_existing: bool) -> int:
    if source.suffix.lower() != ".jpg":
        raise ValueError(f"input file must have a .jpg extension: {source}")
    if output.suffix.lower() != ".jpg":
        raise ValueError(f"output file must have a .jpg extension: {output}")
    if _same_path(source, output):
        raise ValueError("input and output files must be different")
    if output.exists() and output.is_dir():
        raise ValueError(f"output path is a directory: {output}")
    if skip_existing and output.exists():
        print(f"Skipped existing: {output}")
        return 0

    try:
        process_photo_file(source, output, preset=PHOTO_PRESETS[preset])
    except Exception as error:
        print(f"Failed to process {source}: {error}", file=sys.stderr)
        return 1
    print(f"Processed: {source} -> {output}")
    return 0


def _process_directory(source: Path, output: Path, preset: str, skip_existing: bool) -> int:
    if _same_path(source, output):
        raise ValueError("input and output directories must be different")
    if output.exists() and not output.is_dir():
        raise ValueError(f"output path is not a directory: {output}")

    output.mkdir(parents=True, exist_ok=True)
    input_files = sorted(
        path for path in source.iterdir() if path.is_file() and path.suffix.lower() == ".jpg"
    )
    total = len(input_files)
    processed = skipped = failed = 0
    for completed, input_file in enumerate(input_files, start=1):
        output_file = output / input_file.name
        if skip_existing and output_file.exists():
            skipped += 1
        else:
            try:
                process_photo_file(input_file, output_file, preset=PHOTO_PRESETS[preset])
                processed += 1
            except Exception as error:
                failed += 1
                print(f"Failed to process {input_file}: {error}", file=sys.stderr)
        print(f"\rОбработано: {completed}/{total} ({completed * 100 // total}%)", end="", flush=True)

    if total:
        print()
    print(f"Готово!\nОбработано: {processed}\nПропущено: {skipped}\nОшибок: {failed}")
    return int(failed > 0)


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)

    if not args.input.exists():
        parser.error(f"input path does not exist: {args.input}")

    try:
        if args.input.is_file():
            return _process_file(args.input, args.output, args.preset, args.skip_existing)
        if args.input.is_dir():
            return _process_directory(args.input, args.output, args.preset, args.skip_existing)
        raise ValueError(f"input path is neither a file nor a directory: {args.input}")
    except (OSError, ValueError) as error:
        parser.error(str(error))

    return 2
