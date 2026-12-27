"""Loose petals: a constant rain, and a burst when the ribbon is tied."""

from collections.abc import Iterator
from dataclasses import dataclass

import numpy as np

from art_ascii.artworks.peonies.bouquet import BLUSH, BOUQUET_CENTER, IVORY, ORCHID, ROSE, Palette
from art_ascii.artworks.peonies.flowers import petal_color
from art_ascii.artworks.peonies.motion import Swing, random_swing, visibility_above_message
from art_ascii.artworks.peonies.timeline import (
    BURST,
    DURATION,
    PETALS_RETURN,
)
from art_ascii.engine.canvas import Array
from art_ascii.engine.cloud import Cloud, cloud_from_grid
from art_ascii.engine.geometry import FULL_TURN, UP, lerp, normalize
from art_ascii.engine.surfaces import blade_grid, sine_arch
from art_ascii.engine.timing import ease

SAMPLES = (44, 44)
PALETTES = (BLUSH, ROSE, ORCHID, IVORY)

FAR_SIZE, NEAR_SIZE = 0.09, 0.20


@dataclass(frozen=True)
class LoosePetal:
    palette: Palette
    size: float
    swing: Swing
    axis: Array
    phase: float


def random_petal(random: np.random.Generator, size: float) -> LoosePetal:
    return LoosePetal(
        palette=PALETTES[random.integers(len(PALETTES))],
        size=size,
        swing=random_swing(random),
        axis=normalize(random.normal(size=3)),
        phase=random.uniform(0, FULL_TURN),
    )


def petal_clouds(
    petal: LoosePetal, pivot: Array, rocking: float, turning: float, time: float
) -> Iterator[Cloud]:
    phase = petal.phase + rocking
    center, orientation = petal.swing.pose(pivot, petal.axis, petal.phase + turning, phase)
    size = petal.size * visibility_above_message(center[1], time)
    if size == 0:
        return
    along, sideways = blade_grid(SAMPLES)
    outline = sine_arch(0.06 + 0.84 * along) ** 0.6
    lengthwise = 2 * along - 1
    cup = 0.5 * (sideways**2 + lengthwise**2)
    shell = np.stack([0.8 * sideways * outline, cup, lengthwise], axis=-1)
    color = petal_color(petal.palette, 0.45 + 0.4 * along, sideways)
    yield cloud_from_grid(center + size * shell @ orientation, color, translucency=0.5, gloss=0.05)


RAIN_SEED = 21
RAIN_COUNT = 40
RAIN_TOP, RAIN_BOTTOM = 7.4, -4.0
RAIN_HALF_WIDTH = 2.5
RAIN_FAR_Z, RAIN_NEAR_Z = -2.6, 2.8
FAST_SHARE = 0.4
SLOW_FALLS_PER_LOOP, FAST_FALLS_PER_LOOP = 1, 2
SWINGS_PER_LOOP = (6, 10)
TURNS_PER_LOOP = (1, 4)


def rain_clouds(time: float) -> Iterator[Cloud]:
    """Every motion completes whole cycles per loop, so the rain never jumps."""
    random = np.random.default_rng(RAIN_SEED)
    loop = time / DURATION
    for _ in range(RAIN_COUNT):
        nearness = random.random()
        petal = random_petal(random, lerp(FAR_SIZE, NEAR_SIZE, nearness))
        falls = FAST_FALLS_PER_LOOP if nearness > 1 - FAST_SHARE else SLOW_FALLS_PER_LOOP
        fallen = (random.random() + falls * loop) % 1
        pivot = np.array(
            [
                random.uniform(-RAIN_HALF_WIDTH, RAIN_HALF_WIDTH),
                lerp(RAIN_TOP, RAIN_BOTTOM, fallen),
                lerp(RAIN_FAR_Z, RAIN_NEAR_Z, nearness),
            ]
        )
        rocking = FULL_TURN * random.integers(*SWINGS_PER_LOOP, endpoint=True) * loop
        turning = FULL_TURN * random.integers(*TURNS_PER_LOOP, endpoint=True) * loop
        yield from petal_clouds(petal, pivot, rocking, turning, time)


BURST_SEED = 34
BURST_COUNT = 16
BURST_DISTANCE = np.array([2.1, 1.7, 1.4])
BURST_FALL_SPEED = 0.85
BURST_RATES = (2.0, 3.4)


def burst_clouds(time: float) -> Iterator[Cloud]:
    if not BURST.start < time < PETALS_RETURN.start:
        return
    elapsed = time - BURST.start
    random = np.random.default_rng(BURST_SEED)
    thrown = ease(BURST.progress(time))
    for _ in range(BURST_COUNT):
        petal = random_petal(random, thrown * random.uniform(FAR_SIZE, NEAR_SIZE))
        spread = BURST_DISTANCE * normalize(random.normal(size=3))
        pivot = BOUQUET_CENTER + thrown * spread - BURST_FALL_SPEED * elapsed * thrown * UP
        rate = random.uniform(*BURST_RATES)
        yield from petal_clouds(petal, pivot, rate * elapsed, elapsed, time)


def falling_clouds(time: float) -> Iterator[Cloud]:
    yield from rain_clouds(time)
    yield from burst_clouds(time)
