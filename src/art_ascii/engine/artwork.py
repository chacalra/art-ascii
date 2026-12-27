"""An artwork as the engine renders it."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from PIL import Image

from art_ascii.engine.scene import Scene, draw_frame


@dataclass(frozen=True)
class Artwork:
    duration: float
    still_time: float
    draw: Callable[[float], Image.Image]
    loops: bool


def artwork_from_scene(scene: Scene, *, loops: bool = True) -> Artwork:
    return Artwork(
        duration=scene.duration,
        still_time=scene.still_time,
        draw=partial(draw_frame, scene),
        loops=loops,
    )
