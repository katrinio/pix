from pathlib import Path

from PIL import Image

from pix import (
    CARD_PRESET,
    LILAC_CHUNKY_PRESET,
    LILAC_PIXEL_PRESET,
    PhotoPreset,
    process_photo,
    process_photo_file,
)


def _gradient(size: tuple[int, int]) -> Image.Image:
    image = Image.new("RGB", size)
    for x in range(size[0]):
        tone = round(255 * x / max(size[0] - 1, 1))
        for y in range(size[1]):
            image.putpixel((x, y), (tone, tone, tone))
    return image


def test_process_photo_applies_preset_without_changing_source() -> None:
    image = _gradient((12, 8))
    original_pixels = image.tobytes()
    preset = PhotoPreset(size=(6, 4), fit=True, gray_levels=2, contrast=1.0, dither=False)

    processed = process_photo(image, preset=preset)

    assert processed.size == (6, 4)
    assert set(processed.tobytes()) <= {0, 255}
    assert image.size == (12, 8)
    assert image.tobytes() == original_pixels


def test_process_photo_file_saves_result(tmp_path: Path) -> None:
    source = tmp_path / "source.png"
    destination = tmp_path / "result" / "processed.png"
    _gradient((20, 10)).save(source)

    process_photo_file(source, destination, preset=CARD_PRESET)

    with Image.open(destination) as processed:
        assert processed.size == CARD_PRESET.size
        assert processed.mode == "RGB"


def test_lilac_pixel_preset_is_deterministic_and_uses_five_colors() -> None:
    source = _gradient((100, 60))

    first = process_photo(source, preset=LILAC_PIXEL_PRESET)
    second = process_photo(source, preset=LILAC_PIXEL_PRESET)

    assert first.size == source.size
    assert first.tobytes() == second.tobytes()
    assert len(first.getcolors(maxcolors=256) or []) == 5
    assert LILAC_PIXEL_PRESET.pixelate_scale < CARD_PRESET.pixelate_scale


def test_lilac_chunky_preserves_size_palette_and_determinism() -> None:
    source = _gradient((120, 80))

    first = process_photo(source, preset=LILAC_CHUNKY_PRESET)
    second = process_photo(source, preset=LILAC_CHUNKY_PRESET)

    assert first.size == source.size
    assert first.tobytes() == second.tobytes()
    assert len(first.getcolors(maxcolors=256) or []) == 5
    assert LILAC_CHUNKY_PRESET.tint_black == LILAC_PIXEL_PRESET.tint_black
    assert LILAC_CHUNKY_PRESET.tint_white == LILAC_PIXEL_PRESET.tint_white
    assert LILAC_CHUNKY_PRESET.gray_levels == LILAC_PIXEL_PRESET.gray_levels
    assert LILAC_CHUNKY_PRESET.pixelate_scale == 0.06
    assert LILAC_CHUNKY_PRESET.pixelate_scale < LILAC_PIXEL_PRESET.pixelate_scale
