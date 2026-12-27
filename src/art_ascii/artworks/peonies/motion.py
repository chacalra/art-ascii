"""The breeze, the tug when the knot is tied, and how loose petals fall."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace

import numpy as np

from art_ascii.artworks.peonies.bouquet import WAIST
from art_ascii.artworks.peonies.timeline import (
    MESSAGE_REVEAL,
    PETALS_RETURN,
    SHEDDING,
    TIE,
    time_from_still,
)
from art_ascii.engine.canvas import Array
from art_ascii.engine.cloud import Cloud
from art_ascii.engine.geometry import RIGHT, UP, horizontal_direction, normalize, rotation, scaled
from art_ascii.engine.timing import presence


@dataclass(frozen=True)
class Swing:
    """A falling petal rocks like a pendulum: it slows, rises and tilts at each end."""

    heading: Array
    angle: float
    length: float

    def offset(self, phase: float) -> Array:
        angle = self.angle * np.sin(phase)
        return self.length * (np.sin(angle) * self.heading + (1 - np.cos(angle)) * UP)

    def tilt(self, phase: float) -> Array:
        return rotation(np.cross(self.heading, UP), self.angle * np.sin(phase))

    def pose(self, pivot: Array, axis: Array, spin: float, phase: float) -> tuple[Array, Array]:
        """Where the petal is and how it is turned."""
        return pivot + self.offset(phase), rotation(axis, spin) @ self.tilt(phase)


MESSAGE_TOP = 0.10
MESSAGE_FADE = 0.55


def visibility_above_message(height: float, time: float) -> float:
    """Petals vanish before they reach the message while it is shown."""
    shown = presence(MESSAGE_REVEAL, PETALS_RETURN, time)
    above = float(np.clip((height - MESSAGE_TOP) / MESSAGE_FADE, 0, 1))
    return 1 - shown * (1 - above)


SWING_ANGLES = (0.55, 0.95)
SWING_LENGTHS = (0.55, 1.05)
MAX_HEADING_ANGLE = 0.7


def random_swing(random: np.random.Generator) -> Swing:
    heading = random.uniform(-MAX_HEADING_ANGLE, MAX_HEADING_ANGLE)
    return Swing(
        heading=horizontal_direction(heading),
        angle=random.uniform(*SWING_ANGLES),
        length=random.uniform(*SWING_LENGTHS),
    )


SWING_RATES = (3.0, 4.6)


def random_swing_rate(random: np.random.Generator) -> float:
    return random.uniform(*SWING_RATES) * random.choice([-1, 1])


SHED_LIFE = 2.5
SHRINK_EXPONENT = 0.7


def shed_size(falling_for: float) -> float:
    """Size of a falling petal, from 1 to 0 at the end of its life."""
    return max(1 - falling_for / SHED_LIFE, 0) ** SHRINK_EXPONENT


SWING_WIDENING_SECONDS = 0.7


def widened_swing(swing: Swing, falling_for: float) -> Swing:
    """The swing of a petal that has just come loose, widening up to its full angle."""
    return replace(swing, angle=swing.angle * min(falling_for / SWING_WIDENING_SECONDS, 1))


FALL_SPEED = 1.7
FALL_BUILDUP_SECONDS = 0.6


def fall_distance(falling_for: float) -> float:
    """Distance fallen: slow at first, then at constant speed."""
    return FALL_SPEED * falling_for**2 / (falling_for + FALL_BUILDUP_SECONDS)


BREEZE_AMPLITUDE, BREEZE_RATE = 0.022, 1.3
TUG_AMPLITUDE = 0.055
TUG_RATE = 9.0
TUG_DECAY = 2.6


def sway(cloud: Cloud, time: float) -> Cloud:
    """Lean everything above the waist sideways, more the higher it is."""
    since_tug = max(time - TIE.end, 0)
    breeze = BREEZE_AMPLITUDE * np.sin(BREEZE_RATE * time_from_still(time))
    tug = TUG_AMPLITUDE * np.exp(-TUG_DECAY * since_tug) * np.sin(TUG_RATE * since_tug)
    height = np.maximum(cloud.position[:, 1] - WAIST[1], 0)
    lean = scaled(RIGHT, height * (breeze + tug))
    return replace(cloud, position=cloud.position + lean)


SHED_TUMBLE = 1.6


def shed(clouds: Iterable[Cloud], time: float, seed: int) -> Iterator[Cloud]:
    """Let each cloud come loose at its own moment, rock downwards and shrink to nothing."""
    random = np.random.default_rng(seed)
    for cloud in clouds:
        swing = random_swing(random)
        axis = normalize(random.normal(size=3))
        rate = random_swing_rate(random)
        loose_from = random.uniform(SHEDDING.start, SHEDDING.end)
        falling_for = max(time - loose_from, 0)
        center = cloud.position.mean(axis=0)
        position, orientation = widened_swing(swing, falling_for).pose(
            pivot=center - fall_distance(falling_for) * UP,
            axis=axis,
            spin=SHED_TUMBLE * falling_for,
            phase=rate * falling_for,
        )
        # A petal that vanished above the message stays gone when the rain returns.
        visibility = visibility_above_message(position[1], min(time, PETALS_RETURN.start))
        size = shed_size(falling_for) * visibility
        if size > 0:
            yield replace(
                cloud,
                position=position + size * (cloud.position - center) @ orientation,
                normal=cloud.normal @ orientation,
            )
