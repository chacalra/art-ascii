"""Loose points that gather into the scene and dissolve back into the same points."""

from dataclasses import dataclass
from functools import cache

import numpy as np

from art_ascii.engine.canvas import Array
from art_ascii.engine.cloud import Cloud
from art_ascii.engine.geometry import FULL_TURN, mix
from art_ascii.engine.render import Points
from art_ascii.engine.timing import staggered

SEED = 7
LOOSE_SHARE = 0.0012
LOOSE_GLOW = 7.0
DRIFT = 0.12
SPREAD = 1.2
DISTANCE_WEIGHT = 0.7


@dataclass(frozen=True)
class LooseState:
    position_in_box: Array
    phase: Array
    rank: Array
    jitter: Array


@cache
def loose_state(count: int) -> LooseState:
    random = np.random.default_rng(SEED)
    return LooseState(
        position_in_box=random.random((count, 3)),
        phase=random.uniform(0, FULL_TURN, (count, 3)),
        rank=random.random(count),
        jitter=random.random(count),
    )


@dataclass(frozen=True)
class Scatter:
    """Loose points inside a box gather from the center outwards, up to the radius."""

    low: tuple[float, float, float]
    high: tuple[float, float, float]
    center: Array
    radius: float
    period: float

    def points(self, cloud: Cloud, color: Array, progress: float, time: float) -> Points:
        state = loose_state(len(cloud.position))
        distance = np.linalg.norm(cloud.position - self.center, axis=1) / self.radius
        delay = DISTANCE_WEIGHT * np.minimum(distance, 1) + (1 - DISTANCE_WEIGHT) * state.jitter
        gathered = staggered(progress, delay, SPREAD)
        # While loose, only LOOSE_SHARE of the points are drawn. The share grows to all of
        # them by equal factors, so that the image gains light evenly.
        visible = state.rank < LOOSE_SHARE ** (1 - gathered)

        drift = DRIFT * np.sin(FULL_TURN * time / self.period + state.phase[visible])
        box_size = np.subtract(self.high, self.low)
        loose_position = np.array(self.low) + state.position_in_box[visible] * box_size + drift
        loose_color = LOOSE_GLOW * (cloud.albedo[visible] + cloud.emission[visible])
        looseness = (1 - gathered[visible]) ** 2
        return Points(
            position=mix(loose_position, cloud.position[visible], gathered[visible]),
            color=mix(color[visible], loose_color, looseness),
        )
