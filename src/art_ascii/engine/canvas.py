"""Sizes of the video, the characters and the 3D render."""

from pathlib import Path

import numpy as np

type Array = np.ndarray
type Color = tuple[float, float, float]

# Pixels of the final video.
WIDTH, HEIGHT = 1080, 1920
# Pixels covered by one character.
CELL_WIDTH, CELL_HEIGHT = 6, 12
# The 3D render is coarser than the video: one sample every 3 pixels, 2x4 per character.
SAMPLE_SIZE = 3

COLUMNS, ROWS = WIDTH // CELL_WIDTH, HEIGHT // CELL_HEIGHT
SAMPLES_X, SAMPLES_Y = CELL_WIDTH // SAMPLE_SIZE, CELL_HEIGHT // SAMPLE_SIZE
RENDER_WIDTH, RENDER_HEIGHT = COLUMNS * SAMPLES_X, ROWS * SAMPLES_Y

FONTS_DIRECTORY = Path(__file__).parents[1] / "fonts"
