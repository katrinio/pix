<div align="center">

# PIX

A small Python toolkit for turning photographs into pixelated, textured and tinted images.

One photograph. A few parameters. An entirely different mood.

[Get started](#getting-started) · [Presets](#presets) · [Contributing](CONTRIBUTING.md)

[![Python](https://img.shields.io/badge/Python-3.13%2B-70538e)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-70538e)](LICENSE)

<img src="docs/images/preset-comparison.jpg" width="1020" alt="PIX contact sheet showing the original street portrait and four presets: green member_card, grayscale readme_showcase, lilac_pixel and the larger blocks of lilac_chunky." />

<sub>Source photograph supplied by the project maintainer for this README.</sub>

</div>

---

## What it does

PIX is a lightweight image-processing library built on Pillow. It combines
pixelation, grayscale conversion, tonal adjustments, texture, dithering and
colour toning in a configurable pipeline.

Use it from Python or the command line, for a single image or a folder of
photographs. No GPU, model downloads or external services required.

## Getting started

Requirements: Python 3.13 or newer and Poetry.

```bash
git clone https://github.com/katrinio/pix.git
cd pix
poetry install
```

### Process one photograph

```bash
poetry run pix photo.jpg --preset lilac_pixel --output result.jpg
```

<img src="docs/images/before-after.jpg" width="1020" alt="Left: a person in a yellow cardigan seated beside a brick wall and a dark shutter. Right: the same photograph rendered in five lilac tones with lilac_pixel." />

### Process a folder

```bash
poetry run pix ~/timelapse/archive \
  --preset lilac_pixel \
  --output ~/timelapse/processed_lilac \
  --skip-existing
```

The CLI processes JPG files in the selected directory (not recursively).
It writes to a separate output path and can skip files already processed.
Without `--skip-existing`, existing output files may be overwritten.

### Compare every preset

```bash
poetry run pix compare photo.jpg --output samples/comparison
```

This produces a copy of the original photograph, a separate JPG for each
preset and a labelled contact sheet, `comparison.jpg`.

## Presets

| Preset | Style | Output dimensions |
| --- | --- | --- |
| `member_card` | Green-tinted, five-level pixel portrait | 420 × 560, cropped to fit |
| `readme_showcase` | Seven-level grayscale with subtle texture | Fits within 840 × 560 |
| `lilac_pixel` | Five-level lilac palette, retro pixelation | Original, after EXIF orientation |
| `lilac_chunky` | Same palette, larger pixels | Original, after EXIF orientation |

Pixel size and image resolution are separate things. The lilac presets
pixelate the image without reducing its final dimensions.

## Python API

```python
from pix import LILAC_PIXEL_PRESET, process_photo_file

process_photo_file("photo.jpg", "result.jpg", preset=LILAC_PIXEL_PRESET)
```

For a Pillow image already in memory:

```python
from PIL import Image
from pix import LILAC_PIXEL_PRESET, process_photo

with Image.open("photo.jpg") as image:
    result = process_photo(image, preset=LILAC_PIXEL_PRESET)
    result.save("result.jpg")
```

Presets are immutable dataclasses. Use `dataclasses.replace` to experiment
without editing the original preset:

```python
from dataclasses import replace
from pix import LILAC_PIXEL_PRESET

custom = replace(
    LILAC_PIXEL_PRESET,
    pixelate_scale=0.08,
    gray_levels=8,
    dither=True,
)
```

See [PhotoPreset and the built-in presets](src/pix/presets.py) for the
available parameters.

## Scope

PIX handles image processing. It does not manage photo libraries, schedule
jobs or assemble timelapse videos. Those belong in a different layer.

## Development

```bash
poetry run ruff check .
poetry run pytest
```

CI runs the checks against Python 3.13 and 3.14.

See [Contributing](CONTRIBUTING.md) for development conventions.

## License

[MIT License](LICENSE) · Copyright © 2026 [Katrin Torsunova](https://github.com/katrinio).
