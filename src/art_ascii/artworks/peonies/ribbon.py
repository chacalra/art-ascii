"""The ribbon, from its entrance to the tied bow."""

from collections.abc import Iterator
from dataclasses import dataclass

import numpy as np

from art_ascii.artworks.peonies.bouquet import WAIST
from art_ascii.artworks.peonies.timeline import (
    RIBBON_ENTRANCE,
    RIBBON_FALL,
    TIE,
    UNTIE,
    time_from_still,
)
from art_ascii.engine.cloud import Cloud, cloud_from_grid
from art_ascii.engine.geometry import (
    FULL_TURN,
    UP,
    Array,
    cylindrical,
    lerp,
    mix,
    normalize,
    scaled,
)
from art_ascii.engine.surfaces import blade_grid, parameter_grid, sine_arch, strip_grid
from art_ascii.engine.timing import Span, ease, staggered

SATIN = np.array([0.46, 0.005, 0.07])
GLOSS = 0.32
BAND_CENTER = WAIST + np.array([0.0, 0.02, 0.06])
BOW_CENTER = BAND_CENTER + np.array([0.0, 0.0, 0.46])

# The bow is one ribbon. ribbon_position goes from 0 at its left end to 1 at its right end;
# 0.5 is behind the stems. From there, each half is band, then loop, then tail.
BAND_PORTION = 0.12
LOOP_PORTION = 0.24
TAIL_PORTION = 0.5 - BAND_PORTION - LOOP_PORTION


@dataclass(frozen=True)
class BowLoop:
    side: int
    length: float
    lift: float
    half_width: float


@dataclass(frozen=True)
class Tail:
    side: int
    spread: float
    drop: float
    half_width: float
    wave: float


@dataclass(frozen=True)
class Strand:
    """A stretch of ribbon: its centerline, where its width points and how wide it is."""

    spine: Array
    lateral: Array
    half_width: Array


LOOSE_HALF_LENGTH = 2.1
LOOSE_HALF_WIDTH = 0.17
LOOSE_DEPTH = -0.55
LOOSE_WAVE, LOOSE_WAVE_RATE = 0.13, 3.0
ENTRANCE_DISTANCE = 5.4
FALL_DISTANCE = 4.6


def loose_strand(ribbon_position: Array, time: float) -> Strand:
    """The loose ribbon: slides in from the left behind the stems, and drops at the end."""
    away = 1 - ease(RIBBON_ENTRANCE.progress(time))
    dropped = ease(RIBBON_FALL.progress(time))
    wave = FULL_TURN * 1.3 * ribbon_position - LOOSE_WAVE_RATE * time
    spine = np.stack(
        [
            LOOSE_HALF_LENGTH * (2 * ribbon_position - 1) - ENTRANCE_DISTANCE * away,
            WAIST[1] + LOOSE_WAVE * np.sin(wave) - FALL_DISTANCE * dropped,
            LOOSE_DEPTH + 0.15 * np.cos(wave),
        ],
        axis=-1,
    )
    roll = 0.7 * np.sin(wave + 1.0)
    lateral = np.stack([-0.2 * np.cos(wave), np.cos(roll), np.sin(roll)], axis=-1)
    return Strand(spine, normalize(lateral), np.full(ribbon_position.shape, LOOSE_HALF_WIDTH))


def tie_progress(time: float) -> float:
    return TIE.progress(time) - UNTIE.progress(time)


HEM_START = 0.88
HEM_DARKNESS = 0.55
TIE_SPREAD = 1.3


def ribbon_cloud(tied: Strand, ribbon_position: Array, sideways: Array, time: float) -> Cloud:
    """From loose to tied: first around the stems, then the loops, then the tails."""
    loose = loose_strand(ribbon_position, time)
    progress = staggered(tie_progress(time), np.abs(2 * ribbon_position - 1), TIE_SPREAD)
    spine = mix(loose.spine, tied.spine, progress)
    lateral = normalize(mix(loose.lateral, normalize(tied.lateral), progress))
    half_width = lerp(loose.half_width, tied.half_width, progress)
    hem = 1 - HEM_DARKNESS * (np.abs(sideways) > HEM_START)
    return cloud_from_grid(
        strip_grid(spine, lateral, half_width, sideways),
        scaled(SATIN, hem),
        translucency=0.25,
        gloss=GLOSS,
    )


LOOP_SAMPLES = (640, 130)
LOOP_OPENING = 0.36
LOOP_ROLL = 0.95


def loop_cloud(loop: BowLoop, time: float) -> Cloud:
    along, sideways = blade_grid(LOOP_SAMPLES)
    outward = sine_arch(along)
    pleats = 0.030 * np.sin(8 * sideways) * (1 - outward)
    spine = BOW_CENTER + np.stack(
        [
            loop.side * loop.length * outward,
            loop.lift * outward**1.5 + LOOP_OPENING * np.sin(FULL_TURN * along) + pleats,
            0.10 * outward,
        ],
        axis=-1,
    )
    lateral = np.array([-0.25 * loop.side, np.cos(LOOP_ROLL), np.sin(LOOP_ROLL)])
    half_width = loop.half_width * (0.35 + 0.65 * outward**0.7)
    ribbon_position = 0.5 + loop.side * (BAND_PORTION + LOOP_PORTION * along)
    return ribbon_cloud(Strand(spine, lateral, half_width), ribbon_position, sideways, time)


TAIL_SAMPLES = (520, 110)
TAIL_NOTCH = 0.09
TAIL_FLUTTER, TAIL_FLUTTER_RATE = 0.07, 2.2


def tail_cloud(tail: Tail, time: float) -> Cloud:
    along, sideways = blade_grid(TAIL_SAMPLES)
    traveled = along * (1 - TAIL_NOTCH * (1 - np.abs(sideways)))
    swing = np.sin(1.5 * np.pi * traveled)
    flutter = TAIL_FLUTTER * traveled * np.sin(TAIL_FLUTTER_RATE * time_from_still(time))
    spine = BOW_CENTER + np.stack(
        [
            tail.side * (tail.spread * traveled + tail.wave * swing) + flutter,
            -tail.drop * traveled,
            0.10 * np.sin(FULL_TURN * traveled) - 0.05,
        ],
        axis=-1,
    )
    twist = 0.9 * np.sin(FULL_TURN * traveled * 0.9)
    lateral = np.stack(
        [tail.side * np.cos(twist), np.full_like(twist, 0.45), tail.side * np.sin(twist)], axis=-1
    )
    half_width = tail.half_width * (0.45 + 0.55 * np.minimum(traveled / 0.3, 1))
    ribbon_position = 0.5 + tail.side * (BAND_PORTION + LOOP_PORTION + TAIL_PORTION * traveled)
    return ribbon_cloud(Strand(spine, lateral, half_width), ribbon_position, sideways, time)


# Fractions of tie_progress, not seconds.
TIGHTENING = Span(0.55, 0.85)


def tightness(time: float) -> float:
    return ease(TIGHTENING.progress(tie_progress(time)))


KNOT_CENTER = BOW_CENTER + np.array([0.0, 0.0, 0.20])
KNOT_SAMPLES = (160, 220)
KNOT_SIZE = np.array([0.20, 0.23, 0.17])


def knot_cloud(time: float) -> Cloud:
    along, across = parameter_grid(KNOT_SAMPLES)
    angle = across * FULL_TURN
    pleats = 1 + 0.06 * np.sin(7 * angle)
    ball = cylindrical(sine_arch(along) ** 0.6 * pleats, angle, np.cos(np.pi * along))
    return cloud_from_grid(KNOT_CENTER + tightness(time) * ball * KNOT_SIZE, SATIN, gloss=GLOSS)


BAND_SAMPLES = (420, 90)
BAND_RADIUS = 0.36
BAND_HALF_HEIGHT = 0.17
BACK_ANGLE = -np.pi / 2


def band_cloud(time: float) -> Cloud:
    along, sideways = blade_grid(BAND_SAMPLES)
    ribbon_position = 0.5 + BAND_PORTION * (2 * along - 1)
    folds = 0.012 * np.sin(11 * sideways)
    angle = BACK_ANGLE + np.pi * (2 * along - 1)
    spine = BAND_CENTER + cylindrical(BAND_RADIUS + folds, angle, np.zeros_like(along))
    tied = Strand(spine, UP, np.full(ribbon_position.shape, BAND_HALF_HEIGHT))
    return ribbon_cloud(tied, ribbon_position, sideways, time)


BOW_LOOPS = (
    BowLoop(side=-1, length=1.30, lift=0.30, half_width=0.36),
    BowLoop(side=1, length=1.30, lift=0.36, half_width=0.36),
)
TAILS = (
    Tail(side=-1, spread=0.95, drop=1.28, half_width=0.20, wave=0.16),
    Tail(side=1, spread=1.10, drop=1.16, half_width=0.20, wave=0.18),
)


def ribbon_clouds(time: float) -> Iterator[Cloud]:
    if not RIBBON_ENTRANCE.start < time < RIBBON_FALL.end:
        return
    if tightness(time) > 0:
        yield knot_cloud(time)
    yield band_cloud(time)
    for loop in BOW_LOOPS:
        yield loop_cloud(loop, time)
    for tail in TAILS:
        yield tail_cloud(tail, time)
