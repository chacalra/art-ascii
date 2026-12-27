from dataclasses import replace

import numpy as np

from art_ascii.artworks.peonies.timeline import DAWN, DUSK, MESSAGE_END, MESSAGE_REVEAL
from art_ascii.engine.canvas import RENDER_HEIGHT, RENDER_WIDTH
from art_ascii.engine.geometry import mix
from art_ascii.engine.message import Message
from art_ascii.engine.render import BACKGROUND_DEPTH, Render, linear_color
from art_ascii.engine.timing import presence

SKY_STOPS = (0.00, 0.30, 0.62, 0.80)
NIGHT_SKY = np.array(
    [(0.13, 0.10, 0.34), (0.26, 0.19, 0.50), (0.46, 0.32, 0.62), (0.62, 0.44, 0.68)]
)
DAWN_SKY = np.array(
    [(0.21, 0.17, 0.47), (0.52, 0.40, 0.72), (0.86, 0.58, 0.74), (0.985, 0.76, 0.74)]
)
SUN_COLOR = linear_color(np.array([0.985, 0.88, 0.86]))
SUN_FROM_TOP = 0.38
SUN_RADIUS = 0.22


def draw_sky(base: Render, time: float) -> Render:
    rows, columns = np.mgrid[:RENDER_HEIGHT, :RENDER_WIDTH]
    from_top = rows / RENDER_HEIGHT
    side = (columns - RENDER_WIDTH / 2) / RENDER_HEIGHT
    daylight = presence(DAWN, DUSK, time)
    colors = linear_color(mix(NIGHT_SKY, DAWN_SKY, daylight))
    gradient = np.stack([np.interp(from_top, SKY_STOPS, channel) for channel in colors.T], axis=-1)
    sun = daylight * np.exp(-(side**2 + (from_top - SUN_FROM_TOP) ** 2) / SUN_RADIUS**2)
    is_sky = (base.depth == BACKGROUND_DEPTH)[..., None]
    return replace(base, color=np.where(is_sky, mix(gradient, SUN_COLOR, sun), base.color))


INK = np.array([0.020, 0.000, 0.018])
MESSAGE = Message(text="for you!", size=0.1125, from_top=0.872)


def draw_message(base: Render, time: float) -> Render:
    coverage = MESSAGE.coverage(presence(MESSAGE_REVEAL, MESSAGE_END, time))
    return replace(base, color=mix(base.color, INK, coverage))
