"""A daisy in the breeze. Copy this folder to start your own artwork."""

from collections.abc import Iterator
from dataclasses import replace

import numpy as np

from art_ascii.engine.artwork import artwork_from_scene
from art_ascii.engine.canvas import Array
from art_ascii.engine.cloud import Cloud, cloud_from_grid
from art_ascii.engine.geometry import (
    FULL_TURN,
    RIGHT,
    TOWARD_VIEWER,
    UP,
    cylindrical,
    horizontal_direction,
    mix,
    normalize,
    rotation,
    scaled,
)
from art_ascii.engine.medium import light_on_black
from art_ascii.engine.render import Camera, DirectionalLight, Lighting
from art_ascii.engine.scene import Scene
from art_ascii.engine.surfaces import (
    Curve,
    blade_grid,
    parameter_grid,
    sine_arch,
    strip_grid,
    tube_grid,
)

DURATION = 4.0

PETAL_COUNT = 15
PETAL_LENGTH, PETAL_HALF_WIDTH = 1.25, 0.21
PETAL_DROOP, PETAL_ARCH = 0.35, 0.16
PETAL_ANGLES = np.linspace(0, FULL_TURN, PETAL_COUNT, endpoint=False)
DISC_RADIUS, DISC_HEIGHT_RATIO = 0.42, 0.55
SEED_DEPTH = 0.05
SEED_SPOKES = 23
SEED_RINGS = 16
BLOOM_HEIGHT = 3.6
STEM_RADIUS = 0.055
SWAY_ANGLE, SWAY_DISTANCE = 0.12, 0.48
TILT_ANGLE = 1.05

PETAL_BASE_COLOR = np.array([0.20, 0.10, 0.34])
PETAL_TIP_COLOR = np.array([0.85, 0.80, 0.92])
YELLOW = np.array([0.95, 0.55, 0.03])
GREEN = np.array([0.10, 0.36, 0.08])

CAMERA = Camera(
    eye=np.array([0.0, 2.6, 12.0]), target=np.array([0.0, 2.3, 0.0]), visible_height=6.4
)

LIGHTING = Lighting(
    key=DirectionalLight(
        direction=normalize(np.array([-0.6, 0.8, 0.8])), color=np.array([1.0, 0.92, 0.78]) * 0.75
    ),
    fill=DirectionalLight(
        direction=normalize(np.array([0.9, 0.2, 0.3])), color=np.array([0.5, 0.6, 1.0]) * 0.25
    ),
    ambient=np.array([0.10, 0.10, 0.16]),
)


def petal_cloud(angle: float) -> Cloud:
    along, sideways = blade_grid((260, 60))
    outward = horizontal_direction(angle)
    root_distance = 0.8 * DISC_RADIUS
    distance = root_distance + PETAL_LENGTH * along
    height = -PETAL_DROOP * along**2 - PETAL_ARCH * sideways**2
    spine = scaled(outward, distance) + scaled(UP, height)
    # A piece of a sine wave: a third of the width at the root, all of it halfway, a blunt tip.
    outline = sine_arch(0.10 + 0.78 * along) ** 0.9
    grid = strip_grid(spine, np.cross(UP, outward), PETAL_HALF_WIDTH * outline, sideways)
    return cloud_from_grid(
        grid, mix(PETAL_BASE_COLOR, PETAL_TIP_COLOR, along**0.7), translucency=0.3
    )


def disc_cloud() -> Cloud:
    along, across = parameter_grid((160, 260))
    angle = across * FULL_TURN
    polar = along * np.pi / 2
    seeds = 1 + SEED_DEPTH * np.sin(SEED_SPOKES * angle) * np.sin(SEED_RINGS * polar)
    dome = cylindrical(np.sin(polar) * seeds, angle, DISC_HEIGHT_RATIO * np.cos(polar) * seeds)
    return cloud_from_grid(DISC_RADIUS * dome, YELLOW)


def stem_cloud(top: Array) -> Cloud:
    curve = Curve(start=np.array([0.0, -1.5, 0.0]), control=np.array([0.0, 1.6, 0.0]), end=top)
    return cloud_from_grid(tube_grid(curve, STEM_RADIUS, (700, 40), fraction=1.0), GREEN)


def flower_clouds() -> Iterator[Cloud]:
    yield disc_cloud()
    yield from map(petal_cloud, PETAL_ANGLES)


def flower_orientation(lean: float) -> Array:
    # Points are rows, so the rotations apply from left to right.
    spin = rotation(UP, lean)
    face_viewer = rotation(RIGHT, TILT_ANGLE)
    lean_sideways = rotation(TOWARD_VIEWER, -lean)
    return spin @ face_viewer @ lean_sideways


def moved(cloud: Cloud, orientation: Array, center: Array) -> Cloud:
    return replace(
        cloud,
        position=center + cloud.position @ orientation,
        normal=cloud.normal @ orientation,
    )


def clouds(time: float) -> Iterator[Cloud]:
    breeze = np.sin(FULL_TURN * time / DURATION)
    center = np.array([SWAY_DISTANCE * breeze, BLOOM_HEIGHT, 0.0])
    orientation = flower_orientation(SWAY_ANGLE * breeze)
    yield stem_cloud(center)
    for part in flower_clouds():
        yield moved(part, orientation, center)


ARTWORK = artwork_from_scene(
    Scene(
        duration=DURATION,
        still_time=0.0,
        camera=CAMERA,
        lighting=LIGHTING,
        clouds=clouds,
        medium=light_on_black,
    )
)
