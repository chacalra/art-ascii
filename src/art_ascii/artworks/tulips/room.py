"""The window, the sill and the night sky."""

from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache

import numpy as np

from art_ascii.artworks.tulips.timeline import DURATION, time_from_still
from art_ascii.engine.cloud import Cloud, cloud_from_grid, merge
from art_ascii.engine.geometry import FULL_TURN, TOWARD_VIEWER, Array, mix, scaled

PAINT = np.array([0.085, 0.062, 0.055])

WINDOW_LEFT, WINDOW_RIGHT = -2.15, 2.15
WINDOW_BOTTOM, WINDOW_TOP = 0.0, 5.95
WINDOW_DEPTH = -2.2

SKY_DEPTH = WINDOW_DEPTH - 0.3


@dataclass(frozen=True)
class Box:
    low: tuple[float, float, float]
    high: tuple[float, float, float]
    color: Array


def upright_box(center_x: float, width: float) -> Box:
    return Box(
        low=(center_x - width / 2, WINDOW_BOTTOM, WINDOW_DEPTH),
        high=(center_x + width / 2, WINDOW_TOP, WINDOW_DEPTH + width / 2),
        color=PAINT,
    )


def rail_box(center_y: float, width: float) -> Box:
    return Box(
        low=(WINDOW_LEFT, center_y - width / 2, WINDOW_DEPTH),
        high=(WINDOW_RIGHT, center_y + width / 2, WINDOW_DEPTH + width / 2),
        color=PAINT,
    )


POINTS_PER_UNIT = 150


def samples_between(low: float, high: float) -> Array:
    return np.linspace(low, high, max(2, round((high - low) * POINTS_PER_UNIT)))


def box_face_cloud(box: Box, axis: int, level: float) -> Cloud:
    """The face of the box where the given axis stays at the given level."""
    first, second = (other for other in range(3) if other != axis)
    first_values, second_values = np.meshgrid(
        samples_between(box.low[first], box.high[first]),
        samples_between(box.low[second], box.high[second]),
        indexing="ij",
    )
    grid = np.empty((*first_values.shape, 3))
    grid[..., first] = first_values
    grid[..., second] = second_values
    grid[..., axis] = level
    x, y, z = np.moveaxis(grid, -1, 0)
    grain = 1 + 0.12 * np.sin(38 * (y + z) + 1.6 * np.sin(2.1 * x) + 0.8 * np.sin(5.3 * x))
    return cloud_from_grid(grid, scaled(box.color, grain))


def box_clouds(box: Box) -> Iterator[Cloud]:
    for axis in range(3):
        for corner in (box.low, box.high):
            yield box_face_cloud(box, axis, corner[axis])


SKY_LOW = np.array([0.004, 0.009, 0.030])
SKY_HIGH = np.array([0.0005, 0.0012, 0.006])


def sky_cloud() -> Cloud:
    x, y = np.meshgrid(
        samples_between(WINDOW_LEFT, WINDOW_RIGHT),
        samples_between(WINDOW_BOTTOM, WINDOW_TOP),
        indexing="ij",
    )
    altitude = (y - WINDOW_BOTTOM) / (WINDOW_TOP - WINDOW_BOTTOM)
    color = mix(SKY_LOW, SKY_HIGH, altitude)
    grid = np.stack([x, y, np.full_like(x, SKY_DEPTH)], axis=-1)
    return cloud_from_grid(grid, np.zeros(3), emission=color)


STAR_COUNT = 260
STAR_TINTS = np.array([(1.0, 0.92, 0.78), (0.80, 0.88, 1.0), (1.0, 1.0, 1.0)])
STAR_SEED = 11
TWINKLE_DEPTH = 0.45
TWINKLES_PER_LOOP = (2, 8)


def star_cloud(time: float) -> Cloud:
    random = np.random.default_rng(STAR_SEED)
    position = np.stack(
        [
            random.uniform(WINDOW_LEFT, WINDOW_RIGHT, STAR_COUNT),
            random.uniform(WINDOW_BOTTOM, WINDOW_TOP, STAR_COUNT),
            np.full(STAR_COUNT, SKY_DEPTH + 0.01),
        ],
        axis=-1,
    )
    brightness = 0.10 + 1.7 * random.random(STAR_COUNT) ** 5
    tint = random.choice(STAR_TINTS, STAR_COUNT)
    rate = random.integers(*TWINKLES_PER_LOOP, STAR_COUNT, endpoint=True) * FULL_TURN / DURATION
    twinkle = 1 + TWINKLE_DEPTH * np.sin(rate * time_from_still(time))
    return Cloud(
        position=position,
        normal=np.tile(TOWARD_VIEWER, (STAR_COUNT, 1)),
        albedo=np.zeros((STAR_COUNT, 3)),
        emission=scaled(tint, brightness * twinkle),
        translucency=np.zeros(STAR_COUNT),
        gloss=np.zeros(STAR_COUNT),
    )


WOOD = np.array([0.10, 0.042, 0.018])
FRAME_WIDTH = 0.20
BAR_WIDTH = 0.11
CROSSBAR_HEIGHT = 3.75
SILL = Box(low=(-2.8, -0.24, WINDOW_DEPTH), high=(2.8, WINDOW_BOTTOM, 1.10), color=WOOD)
BOXES = (
    SILL,
    upright_box(WINDOW_LEFT, FRAME_WIDTH),
    upright_box(0.0, BAR_WIDTH),
    upright_box(WINDOW_RIGHT, FRAME_WIDTH),
    rail_box(WINDOW_BOTTOM + FRAME_WIDTH / 2, FRAME_WIDTH),
    rail_box(CROSSBAR_HEIGHT, BAR_WIDTH),
    rail_box(WINDOW_TOP, FRAME_WIDTH),
)


def window_clouds() -> Iterator[Cloud]:
    yield sky_cloud()
    for box in BOXES:
        yield from box_clouds(box)


@cache
def window_cloud() -> Cloud:
    return merge(window_clouds())


def room_clouds(time: float) -> Iterator[Cloud]:
    yield window_cloud()
    yield star_cloud(time)
