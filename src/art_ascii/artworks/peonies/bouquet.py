"""Position, color and stem of each flower."""

from dataclasses import dataclass

import numpy as np

from art_ascii.artworks.peonies.timeline import SPROUT
from art_ascii.engine.canvas import Color
from art_ascii.engine.geometry import UP
from art_ascii.engine.surfaces import Curve
from art_ascii.engine.timing import staggered

SPROUT_SPREAD = 0.5
WITHOUT_HEIGHT = np.array([1.0, 0.0, 1.0])

WAIST = np.array([0.0, 1.30, 0.10])
WAIST_SPREAD = 0.10
UPPER_STEM_RISE = 1.1
STEM_END_HEIGHT = 0.42
STEM_CROSSING = -0.42
BOUQUET_CENTER = np.array([0.0, 3.40, -0.10])


@dataclass(frozen=True)
class Palette:
    center: Color
    middle: Color
    edge: Color


BLUSH = Palette(center=(0.50, 0.01, 0.17), middle=(0.84, 0.10, 0.34), edge=(0.98, 0.37, 0.60))
ROSE = Palette(center=(0.36, 0.00, 0.12), middle=(0.70, 0.02, 0.22), edge=(0.92, 0.12, 0.38))
ORCHID = Palette(center=(0.20, 0.01, 0.24), middle=(0.42, 0.08, 0.50), edge=(0.70, 0.32, 0.80))
WINE = Palette(center=(0.10, 0.00, 0.02), middle=(0.28, 0.00, 0.06), edge=(0.52, 0.03, 0.13))
IVORY = Palette(center=(0.80, 0.36, 0.36), middle=(0.92, 0.74, 0.66), edge=(1.00, 0.95, 0.88))
SEPAL_GREEN = Palette(center=(0.10, 0.18, 0.06), middle=(0.18, 0.32, 0.10), edge=(0.30, 0.42, 0.16))


@dataclass(frozen=True)
class Peony:
    center: tuple[float, float, float]
    facing: tuple[float, float, float]
    size: float
    palette: Palette
    opening: float
    delay: float
    seed: int


PEONIES = (
    Peony((0.00, 3.08, 1.00), (0.08, 0.58, 0.82), 1.04, BLUSH, opening=1.00, delay=1.0, seed=1),
    Peony((-1.14, 3.92, 0.40), (-0.45, 0.65, 0.65), 0.80, ORCHID, opening=1.00, delay=0.3, seed=2),
    Peony((1.14, 3.98, 0.40), (0.45, 0.65, 0.65), 0.80, ROSE, opening=1.00, delay=0.45, seed=3),
    Peony((0.02, 4.50, 0.00), (0.05, 0.80, 0.55), 0.78, WINE, opening=1.00, delay=0.6, seed=4),
    Peony((-1.16, 2.52, 0.75), (-0.50, 0.45, 0.75), 0.74, IVORY, opening=1.00, delay=0.15, seed=5),
    Peony((1.18, 2.56, 0.75), (0.50, 0.45, 0.75), 0.74, WINE, opening=1.00, delay=0.35, seed=6),
    Peony((0.02, 1.98, 1.15), (0.00, 0.35, 0.95), 0.54, ORCHID, opening=1.00, delay=0.75, seed=7),
    Peony((-0.92, 5.35, -0.35), (-0.35, 1.00, 0.35), 0.42, BLUSH, opening=0.05, delay=0.1, seed=9),
    Peony((0.98, 5.48, -0.35), (0.35, 1.00, 0.35), 0.42, ROSE, opening=0.05, delay=0.25, seed=10),
    Peony((-1.92, 3.40, -0.10), (-0.80, 0.80, 0.40), 0.38, WINE, opening=0.05, delay=0.2, seed=11),
    Peony((1.94, 3.46, -0.10), (0.80, 0.80, 0.40), 0.38, BLUSH, opening=0.05, delay=0.3, seed=12),
)


def upper_stem(peony: Peony) -> Curve:
    flower = np.array(peony.center)
    waist = WAIST + WAIST_SPREAD * flower * WITHOUT_HEIGHT
    return Curve(start=waist, control=waist + UPPER_STEM_RISE * UP, end=flower)


def lower_stem(peony: Peony) -> Curve:
    waist = upper_stem(peony).start
    ground = (WAIST + STEM_CROSSING * np.array(peony.center)) * WITHOUT_HEIGHT
    end = ground + STEM_END_HEIGHT * UP
    return Curve(start=waist, control=(waist + end) / 2, end=end)


def stem_growth(peony: Peony, time: float) -> float:
    """How far up its stem the flower has grown, from 0 to 1."""
    return float(staggered(SPROUT.progress(time), peony.delay, SPROUT_SPREAD))
