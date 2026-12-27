"""Peony petals, from bud to open flower."""

from collections.abc import Iterator
from dataclasses import dataclass, replace

import numpy as np

from art_ascii.artworks.peonies.bouquet import (
    PEONIES,
    SEPAL_GREEN,
    Palette,
    Peony,
    stem_growth,
    upper_stem,
)
from art_ascii.artworks.peonies.motion import shed, sway
from art_ascii.artworks.peonies.timeline import BLOOM
from art_ascii.engine.canvas import Array
from art_ascii.engine.cloud import Cloud, cloud_from_grid
from art_ascii.engine.geometry import FULL_TURN, cylindrical, lerp, normalize, scaled
from art_ascii.engine.surfaces import Curve, basis_along, blade_grid
from art_ascii.engine.timing import ease, staggered

PETAL_SAMPLES_PER_SIZE = np.array([100, 84])
MIN_SAMPLES = 16
CORE_RADIUS = 0.05
MIN_WRAP_RADIUS = 0.16
BUD_BASE_ANGLE, BUD_TIP_ANGLE = 0.95, -0.95

LENGTH_JITTER = 0.13
AZIMUTH_JITTER = 0.16
ANGLE_JITTER = 0.12

BUD_SCALE = 0.45
BLOOM_SPREAD = 0.9
LAYER_SPREAD = 1.0


@dataclass(frozen=True)
class Layer:
    """Angles are measured from the axis of the flower, at both ends of the petal."""

    petals: int
    length: float
    half_width: float
    base_angle: float
    tip_angle: float
    ruffle: float


SEPALS = Layer(petals=4, length=0.62, half_width=0.30, base_angle=1.75, tip_angle=1.30, ruffle=0.0)
SKIRT = (
    Layer(petals=7, length=1.18, half_width=0.56, base_angle=1.70, tip_angle=1.50, ruffle=0.060),
    Layer(petals=7, length=1.05, half_width=0.50, base_angle=1.60, tip_angle=0.95, ruffle=0.055),
)
BALL = (
    Layer(petals=7, length=1.02, half_width=0.40, base_angle=1.50, tip_angle=-0.10, ruffle=0.050),
    Layer(petals=7, length=1.06, half_width=0.36, base_angle=1.28, tip_angle=-0.35, ruffle=0.050),
    Layer(petals=6, length=1.04, half_width=0.28, base_angle=0.95, tip_angle=-0.45, ruffle=0.050),
    Layer(petals=5, length=0.98, half_width=0.20, base_angle=0.60, tip_angle=-0.40, ruffle=0.045),
)


def petal_color(palette: Palette, along: Array, sideways: Array) -> Array:
    gradient = Curve(
        start=np.array(palette.center),
        control=np.array(palette.middle),
        end=np.array(palette.edge),
    )
    veins = 1 - 0.16 * np.cos(sideways * 17) ** 2
    depth_shade = 0.30 + 0.70 * ease(np.clip((along - 0.35) / 0.50, 0, 1))
    pale_rim = 1 + 0.35 * np.clip((along - 0.86) / 0.14, 0, 1)
    return scaled(gradient.point(along), veins * depth_shade * pale_rim)


def place_on_stem(peony: Peony, upright: Array) -> Array:
    axis = normalize(np.array(peony.facing))
    return np.array(peony.center) + peony.size * upright @ basis_along(axis)


def arc_profile(base: float, tip: float, traveled: Array) -> tuple[Array, Array]:
    """Radius and height of a unit arc whose angle from the axis goes from base to tip."""
    bend = tip - base
    angle = base + bend * traveled
    return (np.cos(base) - np.cos(angle)) / bend, (np.sin(angle) - np.sin(base)) / bend


def petal_cloud(
    peony: Peony, layer: Layer, palette: Palette, azimuth: float, random: np.random.Generator
) -> Cloud:
    rows, columns = np.maximum(peony.size * PETAL_SAMPLES_PER_SIZE, MIN_SAMPLES).astype(int)
    along, sideways = blade_grid((rows, columns))
    phase = random.uniform(0, FULL_TURN)
    length = layer.length * (1 + random.uniform(-LENGTH_JITTER, LENGTH_JITTER))
    tilt = random.uniform(-ANGLE_JITTER, ANGLE_JITTER)

    notch = 0.08 * np.exp(-((sideways / 0.18) ** 2))
    scallops = 0.030 * np.sin(5 * sideways + phase)
    outline = 1 - 0.30 * np.abs(sideways) ** 2.6 - notch + scallops
    traveled = along * outline

    base = lerp(BUD_BASE_ANGLE, layer.base_angle + tilt, peony.opening)
    tip = lerp(BUD_TIP_ANGLE, layer.tip_angle + tilt, peony.opening)
    outward, upward = arc_profile(base, tip, traveled)
    ruffle = layer.ruffle * traveled**2
    radius = CORE_RADIUS + length * outward + ruffle * np.sin(5 * sideways + phase)
    height = length * upward + ruffle * np.cos(6 * sideways + phase)

    half_width = layer.half_width * (0.25 + 0.75 * traveled**0.7)
    wrap = sideways * half_width / np.maximum(radius, MIN_WRAP_RADIUS)
    upright = cylindrical(radius, azimuth + wrap, height)
    return cloud_from_grid(
        place_on_stem(peony, upright),
        petal_color(palette, along, sideways),
        translucency=0.35,
        gloss=0.04,
    )


def layer_clouds(
    peony: Peony, layer: Layer, palette: Palette, random: np.random.Generator
) -> Iterator[Cloud]:
    turn = random.uniform(0, FULL_TURN)
    for index in range(layer.petals):
        jitter = random.uniform(-AZIMUTH_JITTER, AZIMUTH_JITTER)
        azimuth = turn + index * FULL_TURN / layer.petals + jitter
        yield petal_cloud(peony, layer, palette, azimuth, random)


def growing_peony(peony: Peony, sprouted: float, bloomed: float) -> Peony:
    """The flower on its way up the stem, still small while it is a bud."""
    center = upper_stem(peony).point(sprouted)
    scale = sprouted * lerp(BUD_SCALE, 1, bloomed)
    return replace(peony, center=tuple(center), size=peony.size * scale)


def peony_clouds(peony: Peony, time: float) -> Iterator[Cloud]:
    sprouted = stem_growth(peony, time)
    if sprouted == 0:
        return
    bloomed = float(staggered(BLOOM.progress(time), peony.delay, BLOOM_SPREAD))
    current = growing_peony(peony, sprouted, bloomed)
    random = np.random.default_rng(peony.seed)
    yield from layer_clouds(current, SEPALS, SEPAL_GREEN, random)

    layers = SKIRT + BALL
    for index, layer in enumerate(layers):
        unfolded = float(staggered(bloomed, index / (len(layers) - 1), LAYER_SPREAD))
        opened = replace(current, opening=peony.opening * unfolded)
        yield from layer_clouds(opened, layer, peony.palette, random)


def flower_clouds(time: float) -> Iterator[Cloud]:
    for peony in PEONIES:
        for part in shed(peony_clouds(peony, time), time, peony.seed):
            yield sway(part, time)
