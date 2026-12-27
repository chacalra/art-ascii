"""The pot and its tulips."""

from collections.abc import Iterator
from dataclasses import dataclass, replace
from functools import cache

import numpy as np

from art_ascii.artworks.tulips.timeline import BLOOM, BREEZE, SPROUT, time_from_still
from art_ascii.engine.canvas import Color
from art_ascii.engine.cloud import Cloud, cloud_from_grid
from art_ascii.engine.geometry import (
    FULL_TURN,
    RIGHT,
    UP,
    cylindrical,
    horizontal_direction,
    lerp,
    mix,
    scaled,
)
from art_ascii.engine.surfaces import (
    Curve,
    basis_along,
    blade_grid,
    parameter_grid,
    sine_arch,
    strip_grid,
    tube_grid,
)
from art_ascii.engine.timing import ease, staggered

CLAY = np.array([0.72, 0.27, 0.12])
SOIL = np.array([0.10, 0.055, 0.03])
STEM_GREEN = np.array([0.20, 0.42, 0.10])
LEAF_GREEN = np.array([0.10, 0.36, 0.12])

SOIL_HEIGHT = 1.36
SOIL_RADIUS = 0.80


@dataclass(frozen=True)
class Whorl:
    turn: float
    radius_scale: float
    height_scale: float


PETALS_PER_WHORL = 3
WHORLS = (
    Whorl(turn=0.0, radius_scale=0.92, height_scale=1.00),
    Whorl(turn=np.pi / PETALS_PER_WHORL, radius_scale=1.05, height_scale=0.96),
)


@dataclass(frozen=True)
class PetalColor:
    base: Color
    tip: Color


CORAL = PetalColor(base=(1.00, 0.36, 0.10), tip=(1.00, 0.10, 0.07))
YELLOW = PetalColor(base=(0.80, 0.62, 0.05), tip=(1.00, 0.66, 0.04))
LILAC = PetalColor(base=(0.72, 0.50, 0.95), tip=(0.42, 0.14, 1.00))


@dataclass(frozen=True)
class Tulip:
    head: tuple[float, float, float]
    color: PetalColor
    openness: float
    turn: float
    delay: float


@dataclass(frozen=True)
class Leaf:
    azimuth: float
    reach: float
    height: float
    half_width: float


TULIPS = (
    Tulip(head=(-0.56, 4.14, -0.35), color=LILAC, openness=0.30, turn=0.3, delay=0.45),
    Tulip(head=(0.46, 4.46, -0.30), color=CORAL, openness=0.40, turn=1.1, delay=0.75),
    Tulip(head=(-1.22, 3.30, 0.00), color=CORAL, openness=0.45, turn=0.7, delay=0.15),
    Tulip(head=(1.26, 3.50, 0.00), color=YELLOW, openness=0.35, turn=0.2, delay=0.60),
    Tulip(head=(0.02, 3.16, 0.25), color=LILAC, openness=0.55, turn=0.9, delay=0.00),
    Tulip(head=(-0.72, 2.22, 0.60), color=YELLOW, openness=0.50, turn=0.5, delay=0.30),
    Tulip(head=(0.74, 2.30, 0.60), color=CORAL, openness=0.50, turn=1.4, delay=1.00),
)

LEAVES = (
    Leaf(azimuth=0.15, reach=1.35, height=1.25, half_width=0.19),
    Leaf(azimuth=0.75, reach=0.95, height=0.70, half_width=0.18),
    Leaf(azimuth=2.40, reach=1.00, height=0.75, half_width=0.18),
    Leaf(azimuth=3.05, reach=1.40, height=1.15, half_width=0.19),
    Leaf(azimuth=3.90, reach=0.90, height=1.90, half_width=0.17),
    Leaf(azimuth=4.70, reach=0.40, height=2.20, half_width=0.16),
    Leaf(azimuth=5.60, reach=0.95, height=1.95, half_width=0.17),
)


@dataclass(frozen=True)
class Growth:
    sprouted: float
    bloomed: float


POT_RADII, POT_HEIGHTS = np.array(
    [
        (0.00, 0.00),
        (0.56, 0.00),
        (0.60, 0.05),
        (0.80, 1.08),
        (0.81, 1.12),
        (0.93, 1.14),
        (0.95, 1.18),
        (0.97, 1.46),
        (0.95, 1.50),
        (0.88, 1.50),
        (0.85, 1.46),
        (SOIL_RADIUS, SOIL_HEIGHT - 0.05),
    ]
).T
POT_SAMPLES = (520, 1100)


@cache
def pot_cloud() -> Cloud:
    along, across = parameter_grid(POT_SAMPLES)
    lengths = np.hypot(np.diff(POT_RADII), np.diff(POT_HEIGHTS))
    distance = np.concatenate([[0], np.cumsum(lengths)])
    traveled = along * distance[-1]
    radius = np.interp(traveled, distance, POT_RADII)
    height = np.interp(traveled, distance, POT_HEIGHTS)
    angle = across * FULL_TURN
    wheel_marks = 1 + 0.10 * np.sin(height * 46) + 0.05 * np.sin(height * 19 + 3 * np.cos(angle))
    return cloud_from_grid(cylindrical(radius, angle, height), scaled(CLAY, wheel_marks))


SOIL_SAMPLES = (180, 600)


@cache
def soil_cloud() -> Cloud:
    along, across = parameter_grid(SOIL_SAMPLES)
    flat = cylindrical(along * SOIL_RADIUS, across * FULL_TURN, np.full(SOIL_SAMPLES, SOIL_HEIGHT))
    x, _, z = np.moveaxis(flat, -1, 0)
    clods = 0.025 * np.sin(x * 23 + 2 * np.sin(z * 17)) * np.cos(z * 21)
    return cloud_from_grid(flat + scaled(UP, clods), SOIL)


STEM_ROOT_SPREAD = np.array([0.28, 0.0, 0.45])
STEM_CONTROL_SPREAD = np.array([0.86, 0.0, 1.0])
STEM_CONTROL_RISE = 0.72


def stem_curve(tulip: Tulip) -> Curve:
    head = np.array(tulip.head)
    control_height = SOIL_HEIGHT + STEM_CONTROL_RISE * (head[1] - SOIL_HEIGHT)
    return Curve(
        start=head * STEM_ROOT_SPREAD + SOIL_HEIGHT * UP,
        control=head * STEM_CONTROL_SPREAD + control_height * UP,
        end=head,
    )


STEM_SAMPLES = (420, 40)
STEM_RADIUS = 0.042


def stem_cloud(tulip: Tulip, growth: Growth) -> Cloud:
    grid = tube_grid(
        stem_curve(tulip), STEM_RADIUS * growth.sprouted, STEM_SAMPLES, fraction=growth.sprouted
    )
    return cloud_from_grid(grid, STEM_GREEN, translucency=0.2)


PETAL_SAMPLES = (150, 110)
PETAL_HALF_ANGLE = 0.86
CUP_RADIUS = 0.33
CUP_HEIGHT = 0.92
MIDRIB_DEPTH, MIDRIB_WIDTH = 0.035, 0.12
VEIN_DARKNESS = 0.20
RIM_DARKNESS = 0.75
BUD_SIZE = 0.50
BUD_WIDTH = 0.65
BUD_OPENNESS = -0.50


def petal_cloud(tulip: Tulip, growth: Growth, whorl: Whorl, azimuth: float) -> Cloud:
    along, sideways = blade_grid(PETAL_SAMPLES)
    size = growth.sprouted * lerp(BUD_SIZE, 1, growth.bloomed)
    width = size * lerp(BUD_WIDTH, 1, growth.bloomed)
    openness = lerp(BUD_OPENNESS, tulip.openness, growth.bloomed)

    cup = sine_arch(0.03 + 0.70 * along**0.72) ** 0.85
    flare = openness * along**3
    edge_curl = 0.07 * sideways**2 * along
    midrib = MIDRIB_DEPTH * np.exp(-((sideways / MIDRIB_WIDTH) ** 2)) * along
    radius = width * CUP_RADIUS * whorl.radius_scale * (cup + flare + edge_curl - midrib)

    taper = (1 - along**2.6) ** 0.85
    angle = azimuth + sideways * PETAL_HALF_ANGLE * taper
    height = size * CUP_HEIGHT * whorl.height_scale * along

    curve = stem_curve(tulip)
    upright = cylindrical(radius, angle, height)
    grid = curve.point(growth.sprouted) + upright @ basis_along(curve.direction(growth.sprouted))

    veins = 1 - VEIN_DARKNESS * np.cos(sideways * 20) ** 2 * along
    dark_rim = 1 - RIM_DARKNESS * np.abs(sideways) ** 5
    base_shade = 0.45 + 0.55 * np.minimum(along / 0.35, 1)
    shade = veins * dark_rim * base_shade
    color = mix(np.array(tulip.color.base), np.array(tulip.color.tip), along**0.7)
    return cloud_from_grid(grid, scaled(color, shade), translucency=0.55)


TULIP_SPREAD = 0.6


def tulip_clouds(tulip: Tulip, time: float) -> Iterator[Cloud]:
    growth = Growth(
        sprouted=float(staggered(SPROUT.progress(time), tulip.delay, TULIP_SPREAD)),
        bloomed=float(staggered(BLOOM.progress(time), tulip.delay, TULIP_SPREAD)),
    )
    yield stem_cloud(tulip, growth)
    for whorl in WHORLS:
        for index in range(PETALS_PER_WHORL):
            azimuth = tulip.turn + whorl.turn + index * FULL_TURN / PETALS_PER_WHORL
            yield petal_cloud(tulip, growth, whorl, azimuth)


LEAF_SAMPLES = (420, 90)
LEAF_ROOT_DISTANCE = 0.25
LEAF_CONTROL_REACH, LEAF_CONTROL_RISE = 0.15, 1.05
LEAF_TIP_RISE = 0.82


def leaf_cloud(leaf: Leaf, time: float) -> Cloud:
    along, sideways = blade_grid(LEAF_SAMPLES)
    outward = horizontal_direction(leaf.azimuth)
    lateral = np.cross(UP, outward)
    growth = ease(SPROUT.progress(time))

    root = LEAF_ROOT_DISTANCE * outward + SOIL_HEIGHT * UP
    spine = Curve(
        start=root,
        control=root
        + leaf.reach * LEAF_CONTROL_REACH * outward
        + leaf.height * LEAF_CONTROL_RISE * UP,
        end=root + leaf.reach * outward + leaf.height * LEAF_TIP_RISE * UP,
    )
    half_width = growth * leaf.half_width * sine_arch((0.10 + 0.90 * along) ** 0.8)
    blade_strip = strip_grid(spine.point(along * growth), lateral, half_width, sideways)
    fold = scaled(UP, 0.55 * half_width * np.abs(sideways))
    veins = 1 - 0.25 * np.cos(sideways * 16) ** 2
    return cloud_from_grid(blade_strip + fold, scaled(LEAF_GREEN, veins), translucency=0.4)


BREEZE_AMPLITUDE = 0.011
BREEZE_RATE = 2.3
FLUTTER_AMPLITUDE = 0.4
FLUTTER_RATE = 4.1


def sway(cloud: Cloud, time: float) -> Cloud:
    """Bend the plant sideways in the breeze, more the higher it is above the soil."""
    x, y, _ = cloud.position.T
    elapsed = time_from_still(time)
    gust = np.sin(BREEZE_RATE * elapsed)
    flutter = FLUTTER_AMPLITUDE * np.cos(1.7 * x) * np.sin(FLUTTER_RATE * elapsed)
    strength = BREEZE_AMPLITUDE * ease(BREEZE.progress(time))
    bend = strength * np.maximum(y - SOIL_HEIGHT, 0) ** 2 * (gust + flutter)
    return replace(cloud, position=cloud.position + scaled(RIGHT, bend))


def plant_clouds(time: float) -> Iterator[Cloud]:
    yield pot_cloud()
    yield soil_cloud()
    for leaf in LEAVES:
        yield sway(leaf_cloud(leaf, time), time)
    for tulip in TULIPS:
        for part in tulip_clouds(tulip, time):
            yield sway(part, time)
