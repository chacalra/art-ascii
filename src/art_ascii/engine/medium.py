"""Choose the character density and the colors of each cell."""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from art_ascii.engine.canvas import Array
from art_ascii.engine.geometry import EPSILON

LUMINANCE_WEIGHTS = np.array([0.2126, 0.7152, 0.0722])
GLOW_EXPONENT = 0.30
INK_EXPONENT = 2.0
INK_DEPTH = 0.80


@dataclass(frozen=True)
class CellStyle:
    """Per cell: how dense its character is, from 0 to 1, and its two colors."""

    density: Array
    character_color: Array
    background_color: Array


type Medium = Callable[[Array], CellStyle]


def light_on_black(cell_color: Array) -> CellStyle:
    peak = np.maximum(cell_color.max(axis=-1, keepdims=True), EPSILON)
    hue = cell_color / peak
    return CellStyle(
        density=cell_color @ LUMINANCE_WEIGHTS,
        character_color=hue * peak**GLOW_EXPONENT,
        background_color=np.zeros_like(cell_color),
    )


def ink_on_paper(cell_color: Array, paper: Array, wash: float) -> CellStyle:
    """Darker cells take denser characters, over a wash of the color of the cell."""
    darkness = 1 - (cell_color @ LUMINANCE_WEIGHTS) / (paper @ LUMINANCE_WEIGHTS)
    return CellStyle(
        density=np.clip(darkness, 0, 1),
        character_color=INK_DEPTH * cell_color**INK_EXPONENT,
        background_color=paper + wash * (cell_color - paper),
    )
