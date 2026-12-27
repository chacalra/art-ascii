"""Every petal that falls: from the flowers, in the rain, and in the burst when the bow is tied."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace

import numpy as np

from art_ascii.artworks.peonies.bouquet import (
    BLUSH,
    BOUQUET_CENTER,
    IVORY,
    ORCHID,
    ROSE,
    Palette,
    petal_color,
)
from art_ascii.artworks.peonies.timeline import (
    BURST,
    DURATION,
    MESSAGE_REVEAL,
    PETALS_RETURN,
    SHEDDING,
)
from art_ascii.engine.cloud import Cloud, cloud_from_grid
from art_ascii.engine.geometry import (
    FULL_TURN,
    UP,
    Array,
    horizontal_direction,
    lerp,
    normalize,
    rotation,
)
from art_ascii.engine.surfaces import blade_grid, sine_arch
from art_ascii.engine.timing import ease, presence

FAR_SIZE, NEAR_SIZE = 0.09, 0.20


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


SHED_SECONDS = 2.5
SHRINK_EXPONENT = 0.7


def shed_size(falling_for: float) -> float:
    """Size of a falling petal, from 1 to 0 at the end of its life."""
    return max(1 - falling_for / SHED_SECONDS, 0) ** SHRINK_EXPONENT


SWING_WIDENING_SECONDS = 0.7


def widened_swing(swing: Swing, falling_for: float) -> Swing:
    """The swing of a petal that has just come loose, widening up to its full angle."""
    return replace(swing, angle=swing.angle * min(falling_for / SWING_WIDENING_SECONDS, 1))


FALL_SPEED = 1.7
FALL_BUILDUP_SECONDS = 0.6


def fall_distance(falling_for: float) -> float:
    """Distance fallen: slow at first, then at constant speed."""
    return FALL_SPEED * falling_for**2 / (falling_for + FALL_BUILDUP_SECONDS)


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


@dataclass(frozen=True)
class LoosePetal:
    palette: Palette
    size: float
    swing: Swing
    axis: Array
    phase: float


PALETTES = (BLUSH, ROSE, ORCHID, IVORY)


def random_petal(random: np.random.Generator, size: float) -> LoosePetal:
    return LoosePetal(
        palette=PALETTES[random.integers(len(PALETTES))],
        size=size,
        swing=random_swing(random),
        axis=normalize(random.normal(size=3)),
        phase=random.uniform(0, FULL_TURN),
    )


SAMPLES = (44, 44)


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
