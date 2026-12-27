from dataclasses import dataclass, replace

import numpy as np

from art_ascii.artworks.tulips.stage import CAMERA
from art_ascii.artworks.tulips.timeline import FADE_OUT, FIREFLIES, MESSAGE_REVEAL, time_from_still
from art_ascii.engine.canvas import RENDER_HEIGHT, RENDER_WIDTH
from art_ascii.engine.message import Message
from art_ascii.engine.render import Render
from art_ascii.engine.timing import presence


@dataclass(frozen=True)
class Glow:
    strength: float
    radius: float


FIREFLY_COLOR = np.array([1.00, 0.80, 0.08])
FIREFLY_GLOWS = (
    Glow(strength=6.0, radius=RENDER_HEIGHT * 0.0041),
    Glow(strength=0.30, radius=RENDER_HEIGHT * 0.0117),
)
FIREFLY_SEED = 5
FIREFLY_RATES = (0.5, 1.5)
FIREFLY_WANDER = np.array([0.45, 0.35, 0.25])
FIREFLY_PULSE_DEPTH = 0.35
FIREFLY_PULSE_RATE = 2.6
FIREFLY_HOMES = np.array(
    [
        (-1.75, 4.55, 0.4),
        (-1.55, 2.35, 1.0),
        (-0.15, 5.15, 0.2),
        (1.30, 4.75, 0.6),
        (1.72, 2.60, 0.8),
        (0.10, 2.62, 1.3),
        (-1.30, 0.85, 1.1),
        (1.42, 1.15, 1.0),
        (-0.95, 5.35, -0.8),
    ]
)


def draw_fireflies(base: Render, time: float) -> Render:
    random = np.random.default_rng(FIREFLY_SEED)
    rates = random.uniform(*FIREFLY_RATES, FIREFLY_HOMES.shape)
    elapsed = time_from_still(time)
    position = FIREFLY_HOMES + FIREFLY_WANDER * np.sin(rates * elapsed)
    pulse = 1 - FIREFLY_PULSE_DEPTH * np.sin(FIREFLY_PULSE_RATE * rates[:, 0] * elapsed) ** 2

    rows, columns = np.mgrid[:RENDER_HEIGHT, :RENDER_WIDTH]
    light = np.zeros((RENDER_HEIGHT, RENDER_WIDTH))
    for x, y, depth, brightness in zip(*CAMERA.project(position), pulse, strict=True):
        squared_distance = (columns - x) ** 2 + (rows - y) ** 2
        unobstructed = base.depth > depth
        for glow in FIREFLY_GLOWS:
            falloff = glow.strength * np.exp(-squared_distance / glow.radius**2)
            light += unobstructed * brightness * falloff
    shown = presence(FIREFLIES, FADE_OUT, time)
    return replace(base, color=base.color + shown * light[..., None] * FIREFLY_COLOR)


MESSAGE = Message(text="for you!", size=0.1125, from_top=0.875)
MESSAGE_COLOR = np.array([1.00, 0.46, 0.20]) * 1.6


def draw_message(base: Render, time: float) -> Render:
    coverage = MESSAGE.coverage(presence(MESSAGE_REVEAL, FADE_OUT, time))
    return replace(base, color=base.color + coverage[..., None] * MESSAGE_COLOR)
