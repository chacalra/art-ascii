"""Turns a render into colored characters chosen by density and edge direction."""

from collections.abc import Callable

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from art_ascii.engine.canvas import (
    CELL_HEIGHT,
    CELL_WIDTH,
    COLUMNS,
    FONTS_DIRECTORY,
    HEIGHT,
    ROWS,
    SAMPLES_X,
    SAMPLES_Y,
    WIDTH,
    Array,
)
from art_ascii.engine.geometry import EPSILON
from art_ascii.engine.medium import CellStyle
from art_ascii.engine.render import BACKGROUND_DEPTH, Render, display_color

FONT_PATH = FONTS_DIRECTORY / "JetBrainsMono-Bold.ttf"
FONT_WIDTH_PER_SIZE = 0.6
GLYPH_OVERSIZE = 1.2
FONT_SIZE = round(GLYPH_OVERSIZE * CELL_WIDTH / FONT_WIDTH_PER_SIZE)
BASELINE = 0.83

DENSITY_RAMP = " .:;+*oahkbd08Q$B@"
# One every 45 degrees, counterclockwise from horizontal.
EDGE_GLYPHS = "-/|\\"
GLYPHS = DENSITY_RAMP + EDGE_GLYPHS

EDGE_MINIMUM_STRENGTH = 0.07
EDGE_MINIMUM_COHERENCE = 0.55
EDGE_MINIMUM_DENSITY = 0.10
DEPTH_WEIGHT = 6.0


def glyph_ink(glyph: str, font: ImageFont.FreeTypeFont) -> Array:
    cell = Image.new("L", (CELL_WIDTH, CELL_HEIGHT))
    baseline_center = (CELL_WIDTH / 2, CELL_HEIGHT * BASELINE)
    ImageDraw.Draw(cell).text(baseline_center, glyph, fill=255, font=font, anchor="ms")
    return np.asarray(cell) / 255


def glyph_atlas() -> Array:
    """Ink of every glyph, from 0 to 1, shaped (glyph, cell height, cell width)."""
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    return np.stack([glyph_ink(glyph, font) for glyph in GLYPHS])


def cell_mean(image: Array) -> Array:
    """Average a (height, width, channels) image over the samples of each cell."""
    return image.reshape(ROWS, SAMPLES_Y, COLUMNS, SAMPLES_X, -1).mean(axis=(1, 3))


def edge_field(image: Render) -> tuple[Array, Array, Array]:
    """Strength, coherence and direction of the edge in each cell, from its structure tensor.

    Coherence is 1 for one clean edge and 0 for detail in every direction. The direction is
    in radians, and 0 is horizontal. https://en.wikipedia.org/wiki/Structure_tensor
    """
    nearness = DEPTH_WEIGHT * (1 - image.depth / BACKGROUND_DEPTH)
    channels = np.dstack([display_color(image.color), nearness])
    down, right = np.gradient(channels, axis=(0, 1))
    up = -down
    products = np.stack([right * right, up * up, right * up], axis=-1).sum(axis=2)
    xx, yy, xy = np.moveaxis(cell_mean(products), -1, 0)
    total = xx + yy
    difference = np.hypot(xx - yy, 2 * xy)
    gradient_angle = 0.5 * np.arctan2(2 * xy, xx - yy)
    return np.sqrt(total), difference / np.maximum(total, EPSILON), gradient_angle + np.pi / 2


def choose_glyphs(density: Array, image: Render) -> Array:
    by_density = np.rint(density * (len(DENSITY_RAMP) - 1)).astype(int)
    strength, coherence, direction = edge_field(image)
    angle_between_glyphs = np.pi / len(EDGE_GLYPHS)
    nearest_edge_glyph = np.rint(direction / angle_between_glyphs).astype(int) % len(EDGE_GLYPHS)
    by_edge = len(DENSITY_RAMP) + nearest_edge_glyph
    is_edge = (
        (strength > EDGE_MINIMUM_STRENGTH)
        & (coherence > EDGE_MINIMUM_COHERENCE)
        & (density > EDGE_MINIMUM_DENSITY)
    )
    return np.where(is_edge, by_edge, by_density)


def draw_ascii(image: Render, medium: Callable[[Array], CellStyle]) -> Image.Image:
    style = medium(display_color(cell_mean(image.color)))
    ink = glyph_atlas()[choose_glyphs(style.density, image)][..., None]
    character = style.character_color[:, :, None, None, :]
    background = style.background_color[:, :, None, None, :]
    # Shaped (row, column, cell height, cell width, color channel).
    cells = ink * character + (1 - ink) * background
    # Put the pixel rows of neighboring cells side by side.
    pixels = cells.transpose(0, 2, 1, 3, 4).reshape(HEIGHT, WIDTH, 3)
    return Image.fromarray(np.rint(pixels * 255).astype(np.uint8))
