from os import PathLike
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

from pix.presets import PhotoPreset


def _fit_or_preserve(image: Image.Image, preset: PhotoPreset) -> Image.Image:
    if preset.size is None:
        return image.copy()

    if preset.fit:
        return ImageOps.fit(image, size=preset.size, method=Image.Resampling.LANCZOS)

    target = image.copy()
    target.thumbnail(preset.size, Image.Resampling.LANCZOS)
    return target


def _apply_gamma(image: Image.Image, gamma: float) -> Image.Image:
    if gamma == 1.0:
        return image

    inverse = 1.0 / max(gamma, 0.01)
    return image.point(lambda value: round(255 * ((value / 255) ** inverse)))


def _apply_scanner_texture(image: Image.Image, strength: float) -> Image.Image:
    if strength <= 0:
        return image

    overlay = Image.effect_noise(image.size, 18).convert("L")
    overlay = ImageOps.autocontrast(overlay)
    return Image.blend(image, overlay, strength)


def _apply_pixelation(image: Image.Image, scale: float) -> Image.Image:
    if scale >= 1.0:
        return image

    target_width = max(1, round(image.width * max(scale, 0.02)))
    target_height = max(1, round(image.height * max(scale, 0.02)))
    pixelated = image.resize((target_width, target_height), Image.Resampling.BILINEAR)
    return pixelated.resize(image.size, Image.Resampling.NEAREST)


def _apply_tint(
    image: Image.Image,
    black: tuple[int, int, int] | None,
    white: tuple[int, int, int] | None,
) -> Image.Image:
    if black is None or white is None:
        return image
    return ImageOps.colorize(image.convert("L"), black=black, white=white)


def _quantize_to_gray_levels(image: Image.Image, levels: int, dither: bool) -> Image.Image:
    if levels <= 1:
        return image.convert("L")

    if levels == 2:
        dither_mode = Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE
        return image.convert("1", dither=dither_mode).convert("L")

    if not dither:
        step = 255 / (levels - 1)
        return image.convert("L").point(lambda value: round(round(value / step) * step))

    palette = Image.new("P", (1, 1))
    palette_values: list[int] = []
    steps = levels - 1
    for index in range(levels):
        value = round(255 * (index / steps))
        palette_values.extend((value, value, value))
    palette.putpalette(palette_values + [0, 0, 0] * (256 - levels))
    quantized = image.convert("L").quantize(palette=palette, dither=Image.Dither.FLOYDSTEINBERG)
    return quantized.convert("L")


def process_photo(image: Image.Image, *, preset: PhotoPreset) -> Image.Image:
    working = ImageOps.exif_transpose(image).convert("RGB")
    working = _fit_or_preserve(working, preset)
    working = _apply_pixelation(working, preset.pixelate_scale)

    if preset.blur > 0:
        working = working.filter(ImageFilter.GaussianBlur(radius=preset.blur))

    working = ImageOps.grayscale(working)
    working = ImageOps.autocontrast(working)

    if preset.brightness != 1.0:
        working = ImageEnhance.Brightness(working).enhance(preset.brightness)

    if preset.contrast != 1.0:
        working = ImageEnhance.Contrast(working).enhance(min(preset.contrast, 1.3))

    if preset.sharpen > 0:
        working = ImageEnhance.Sharpness(working).enhance(preset.sharpen)

    working = _apply_gamma(working, preset.gamma)
    working = _apply_scanner_texture(working, preset.texture_strength)
    working = _quantize_to_gray_levels(working, preset.gray_levels, preset.dither)
    return _apply_tint(working, preset.tint_black, preset.tint_white)


def process_photo_file(
    input_path: str | PathLike[str],
    output_path: str | PathLike[str],
    *,
    preset: PhotoPreset,
) -> None:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(input_path) as image:
        process_photo(image, preset=preset).save(output)
