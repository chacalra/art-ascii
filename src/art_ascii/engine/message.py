"""Handwritten text, revealed in random character cells until it is complete."""

from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from art_ascii.engine.canvas import (
    COLUMNS,
    FONTS_DIRECTORY,
    RENDER_HEIGHT,
    RENDER_WIDTH,
    ROWS,
    SAMPLES_X,
    SAMPLES_Y,
)
from art_ascii.engine.geometry import Array

FONT_PATH = FONTS_DIRECTORY / "Pacifico-Regular.ttf"
REVEAL_SEED = 3


@dataclass(frozen=True)
class Message:
    """One centered line; its size and distance from the top are fractions of the image height."""

    text: str
    size: float
    from_top: float

    def coverage(self, revealed: Array | float) -> Array:
        """How much of each render sample the text covers, from 0 to 1."""
        mask = Image.new("L", (RENDER_WIDTH, RENDER_HEIGHT))
        font = ImageFont.truetype(FONT_PATH, round(RENDER_HEIGHT * self.size))
        center = (RENDER_WIDTH / 2, RENDER_HEIGHT * self.from_top)
        ImageDraw.Draw(mask).text(center, self.text, fill=255, font=font, anchor="mm")

        cell_order = np.random.default_rng(REVEAL_SEED).random((ROWS, COLUMNS))
        revealed_cells = cell_order < revealed
        visible = revealed_cells.repeat(SAMPLES_Y, axis=0).repeat(SAMPLES_X, axis=1)
        return visible * np.asarray(mask) / 255
