import argparse
import math
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from pix.converter import process_photo_file
from pix.presets import PHOTO_PRESETS


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Process JPG photos with PIX presets.",
        epilog="Use 'pix compare --help' to compare every preset.",
    )
    parser.add_argument("input", type=Path, help="JPG file or directory containing JPG files")
    parser.add_argument("--preset", required=True, choices=PHOTO_PRESETS, help="processing preset")
    parser.add_argument("--output", required=True, type=Path, help="output file or directory")
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="skip output files that already exist",
    )
    return parser


def _compare_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pix compare", description="Process one JPG with every PIX preset."
    )
    parser.add_argument("input", type=Path, help="source JPG file")
    parser.add_argument("--output", required=True, type=Path, help="output directory")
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


def _create_contact_sheet(items: list[tuple[str, Path]], output: Path) -> None:
    thumbnail_size = (320, 240)
    cell_size = (340, 280)
    columns = math.ceil(math.sqrt(len(items)))
    rows = math.ceil(len(items) / columns)
    sheet = Image.new("RGB", (columns * cell_size[0], rows * cell_size[1]), (30, 24, 36))
    draw = ImageDraw.Draw(sheet)

    for index, (label, path) in enumerate(items):
        with Image.open(path) as image:
            thumbnail = ImageOps.exif_transpose(image).convert("RGB")
            thumbnail.thumbnail(thumbnail_size, Image.Resampling.LANCZOS)
        column, row = index % columns, index // columns
        x = column * cell_size[0] + (cell_size[0] - thumbnail.width) // 2
        y = row * cell_size[1] + (thumbnail_size[1] - thumbnail.height) // 2
        sheet.paste(thumbnail, (x, y))
        text_box = draw.textbbox((0, 0), label)
        text_width = text_box[2] - text_box[0]
        draw.text(
            (column * cell_size[0] + (cell_size[0] - text_width) // 2, row * cell_size[1] + 250),
            label,
            fill="white",
        )

    sheet.save(output, quality=90)


def _compare(source: Path, output: Path) -> int:
    if not source.is_file():
        raise ValueError(f"input file does not exist: {source}")
    if source.suffix.lower() != ".jpg":
        raise ValueError(f"input file must have a .jpg extension: {source}")
    if output.exists() and not output.is_dir():
        raise ValueError(f"output path is not a directory: {output}")

    original_output = output / "00_original.jpg"
    preset_outputs = [
        (name, output / f"{index:02d}_{name}.jpg")
        for index, name in enumerate(PHOTO_PRESETS, start=1)
    ]
    contact_sheet = output / "comparison.jpg"
    for destination in [original_output, *(path for _, path in preset_outputs), contact_sheet]:
        if _same_path(source, destination):
            raise ValueError(f"output would overwrite the source file: {destination}")
        if destination.exists() and destination.is_dir():
            raise ValueError(f"output file is a directory: {destination}")

    output.mkdir(parents=True, exist_ok=True)
    try:
        shutil.copy2(source, original_output)
    except OSError as error:
        print(f"Failed to copy original: {error}", file=sys.stderr)
        return 1
    print(f"Created: {original_output}")

    sheet_items = [("original", original_output)]
    failed = False
    for (name, preset), (_, destination) in zip(PHOTO_PRESETS.items(), preset_outputs):
        try:
            process_photo_file(source, destination, preset=preset)
            sheet_items.append((name, destination))
            print(f"Created: {destination}")
        except Exception as error:
            failed = True
            print(f"Failed to process preset {name}: {error}", file=sys.stderr)

    try:
        _create_contact_sheet(sheet_items, contact_sheet)
        print(f"Created: {contact_sheet}")
    except Exception as error:
        failed = True
        print(f"Failed to create contact sheet: {error}", file=sys.stderr)
    return int(failed)


def main(argv: Sequence[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments[:1] == ["compare"]:
        parser = _compare_parser()
        args = parser.parse_args(arguments[1:])
        try:
            return _compare(args.input, args.output)
        except (OSError, ValueError) as error:
            parser.error(str(error))

    parser = _parser()
    args = parser.parse_args(arguments)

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
