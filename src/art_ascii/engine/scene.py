"""A scene, and the function that draws one frame of it."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from PIL import Image

from art_ascii.engine.cloud import Cloud, merge
from art_ascii.engine.geometry import Array
from art_ascii.engine.glyphs import draw_ascii
from art_ascii.engine.medium import Medium
from art_ascii.engine.render import Camera, Lighting, Points, Render, rasterize, shade


def keep_in_place(cloud: Cloud, color: Array, _time: float) -> Points:
    """Leave every point where it was modeled."""
    return Points(cloud.position, color)


@dataclass(frozen=True)
class Scene:
    duration: float
    still_time: float
    camera: Camera
    lighting: Lighting
    clouds: Callable[[float], Iterable[Cloud]]
    medium: Medium
    arrange: Callable[[Cloud, Array, float], Points] = keep_in_place
    overlays: tuple[Callable[[Render, float], Render], ...] = ()


def draw_frame(scene: Scene, time: float) -> Image.Image:
    cloud = merge(scene.clouds(time))
    color = shade(cloud, scene.lighting, scene.camera)
    render = rasterize(scene.arrange(cloud, color, time), scene.camera)
    for overlay in scene.overlays:
        render = overlay(render, time)
    return draw_ascii(render, scene.medium)
