from dataclasses import dataclass, replace


@dataclass(frozen=True, slots=True)
class PhotoPreset:
    size: tuple[int, int] | None
    fit: bool
    gray_levels: int
    contrast: float
    brightness: float = 1.0
    gamma: float = 1.0
    sharpen: float = 0.0
    blur: float = 0.0
    texture_strength: float = 0.0
    pixelate_scale: float = 1.0
    tint_black: tuple[int, int, int] | None = None
    tint_white: tuple[int, int, int] | None = None
    dither: bool = True


CARD_PRESET = PhotoPreset(
    size=(420, 560),
    fit=True,
    gray_levels=5,
    contrast=0.98,
    brightness=1.16,
    gamma=0.9,
    sharpen=0.12,
    blur=0.16,
    texture_strength=0.02,
    pixelate_scale=0.26,
    tint_black=(18, 24, 18),
    tint_white=(213, 224, 210),
    dither=False,
)

README_SHOWCASE_PRESET = PhotoPreset(
    size=(840, 560),
    fit=False,
    gray_levels=7,
    contrast=1.0,
    brightness=1.06,
    gamma=0.98,
    blur=0.18,
    sharpen=0.15,
    texture_strength=0.01,
    dither=False,
)

PRINTABLE_CARD_PRESET = PhotoPreset(
    size=(420, 560),
    fit=True,
    gray_levels=8,
    contrast=1.08,
    brightness=1.0,
    gamma=0.98,
    sharpen=0.7,
    texture_strength=0.03,
    dither=True,
)

LILAC_PIXEL_PRESET = PhotoPreset(
    size=None,
    fit=False,
    gray_levels=5,
    contrast=1.12,
    brightness=0.96,
    gamma=1.04,
    pixelate_scale=0.1,
    tint_black=(24, 10, 48),
    tint_white=(225, 190, 245),
    dither=False,
)

LILAC_CHUNKY_PRESET = replace(LILAC_PIXEL_PRESET, pixelate_scale=0.06)

# Original names are kept only to make output comparisons straightforward.
PHOTO_PRESETS = {
    "member_card": CARD_PRESET,
    "readme_showcase": README_SHOWCASE_PRESET,
    "printable_card": PRINTABLE_CARD_PRESET,
    "lilac_pixel": LILAC_PIXEL_PRESET,
    "lilac_chunky": LILAC_CHUNKY_PRESET,
}
