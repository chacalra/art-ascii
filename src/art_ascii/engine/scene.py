"""A scene, and the function that draws one frame of it."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from PIL import Image

from art_ascii.engine.canvas import Array
from art_ascii.engine.cloud import Cloud, merge
from art_ascii.engine.glyphs import draw_ascii
from art_ascii.engine.medium import CellStyle
from art_ascii.engine.render import Camera, Lighting, Points, Render, rasterize, shade


def in_place(cloud: Cloud, color: Array, _time: float) -> Points:
    """Leave every point where it was modeled."""
    return Points(cloud.position, color)


@dataclass(frozen=True)
class Scene:
    duration: float
    still_time: float
    camera: Camera
    lighting: Lighting
    clouds: Callable[[float], Iterable[Cloud]]
    medium: Callable[[Array], CellStyle]
    arrange: Callable[[Cloud, Array, float], Points] = in_place
    overlays: tuple[Callable[[Render, float], Render], ...] = ()


def draw_frame(scene: Scene, time: float) -> Image.Image:
    cloud = merge(scene.clouds(time))
    color = shade(cloud, scene.lighting, scene.camera)
    image = rasterize(scene.arrange(cloud, color, time), scene.camera)
    for overlay in scene.overlays:
        image = overlay(image, time)
    return draw_ascii(image, scene.medium)
