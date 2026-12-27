from collections.abc import Iterator
from dataclasses import dataclass
from itertools import chain

import numpy as np

from art_ascii.artworks.peonies.bouquet import (
    BOUQUET_CENTER,
    PEONIES,
    lower_stem,
    stem_growth,
    sway,
    upper_stem,
)
from art_ascii.artworks.peonies.falling import shed
from art_ascii.artworks.peonies.timeline import LEAFING, STEM_RETREAT
from art_ascii.engine.cloud import Cloud, cloud_from_grid
from art_ascii.engine.geometry import normalize, scaled
from art_ascii.engine.surfaces import (
    Curve,
    basis_along,
    blade_grid,
    sine_arch,
    strip_grid,
    tube_grid,
)
from art_ascii.engine.timing import ease, staggered


@dataclass(frozen=True)
class Leaf:
    tip: tuple[float, float, float]
    half_width: float


STEM_GREEN = np.array([0.17, 0.32, 0.10])
STEM_RADIUS = 0.045
STEM_SAMPLES = (300, 36)


def stem_cloud(curve: Curve, growth: float) -> Cloud:
    grid = tube_grid(curve, STEM_RADIUS * growth, STEM_SAMPLES, fraction=growth)
    return cloud_from_grid(grid, STEM_GREEN, translucency=0.2, gloss=0.05)


def stem_clouds(time: float) -> Iterator[Cloud]:
    standing = 1 - ease(STEM_RETREAT.progress(time))
    for peony in PEONIES:
        growth = standing * stem_growth(peony, time)
        if growth > 0:
            yield stem_cloud(upper_stem(peony), growth)
            yield stem_cloud(lower_stem(peony), growth)


LEAF_GREEN = np.array([0.13, 0.30, 0.15])
LEAF_SAMPLES = (260, 80)
LEAF_ROOT_POSITION = 0.45
LEAF_DROOP = 0.30


def leaf_cloud(leaf: Leaf, growth: float) -> Cloud:
    along, sideways = blade_grid(LEAF_SAMPLES)
    tip = np.array(leaf.tip)
    root = BOUQUET_CENTER + LEAF_ROOT_POSITION * (tip - BOUQUET_CENTER)
    spine = Curve(start=root, control=(root + tip) / 2 + [0.0, LEAF_DROOP, 0.1], end=tip)
    lateral, _, _ = basis_along(normalize(tip - root))

    half_width = growth * leaf.half_width * sine_arch((0.08 + 0.92 * along) ** 0.9)
    fold = 0.5 * half_width * np.abs(sideways)
    grid = strip_grid(spine.point(along * growth), lateral, half_width, sideways)
    grid[..., 2] += fold
    ribs = 1 - 0.35 * np.cos(26 * (along - 0.25 * np.abs(sideways))) ** 6
    midrib = 1 + 0.8 * np.exp(-((sideways / 0.10) ** 2))
    return cloud_from_grid(grid, scaled(LEAF_GREEN, ribs * midrib), translucency=0.35, gloss=0.10)


LEAVES = (
    Leaf(tip=(-0.95, 4.75, 0.05), half_width=0.30),
    Leaf(tip=(0.98, 4.80, 0.05), half_width=0.30),
    Leaf(tip=(-1.75, 3.25, 0.35), half_width=0.32),
    Leaf(tip=(1.78, 3.30, 0.35), half_width=0.32),
    Leaf(tip=(-2.05, 5.05, -0.30), half_width=0.21),
    Leaf(tip=(-1.62, 5.55, -0.45), half_width=0.18),
    Leaf(tip=(-0.30, 6.02, -0.45), half_width=0.18),
    Leaf(tip=(0.42, 6.08, -0.45), half_width=0.18),
    Leaf(tip=(1.75, 5.62, -0.45), half_width=0.19),
    Leaf(tip=(2.10, 5.05, -0.30), half_width=0.20),
    Leaf(tip=(-2.12, 2.90, 0.10), half_width=0.20),
    Leaf(tip=(2.12, 2.95, 0.10), half_width=0.20),
    Leaf(tip=(-1.80, 1.95, 0.40), half_width=0.24),
    Leaf(tip=(1.82, 1.92, 0.40), half_width=0.24),
    Leaf(tip=(-1.15, 1.55, 0.55), half_width=0.22),
    Leaf(tip=(1.18, 1.52, 0.55), half_width=0.22),
)
LEAF_STAGGER = 0.8


def leaf_clouds(time: float) -> Iterator[Cloud]:
    for index, leaf in enumerate(LEAVES):
        growth = float(staggered(LEAFING.progress(time), index / len(LEAVES), LEAF_STAGGER))
        if growth > 0:
            yield leaf_cloud(leaf, growth)


LEAF_SHED_SEED = 40


def greenery_clouds(time: float) -> Iterator[Cloud]:
    for part in chain(stem_clouds(time), shed(leaf_clouds(time), time, LEAF_SHED_SEED)):
        yield sway(part, time)
