"""A bouquet of peonies tied with a satin bow at dawn."""

from collections.abc import Iterator
from functools import partial

from art_ascii.artworks.peonies.falling import falling_clouds
from art_ascii.artworks.peonies.flowers import flower_clouds
from art_ascii.artworks.peonies.greenery import greenery_clouds
from art_ascii.artworks.peonies.overlays import draw_message, draw_sky
from art_ascii.artworks.peonies.ribbon import ribbon_clouds
from art_ascii.artworks.peonies.stage import CAMERA, LIGHTING, PAPER
from art_ascii.artworks.peonies.timeline import DURATION, STILL_TIME
from art_ascii.engine.artwork import artwork_from_scene
from art_ascii.engine.cloud import Cloud
from art_ascii.engine.medium import ink_on_paper
from art_ascii.engine.scene import Scene


def clouds(time: float) -> Iterator[Cloud]:
    for part in (flower_clouds, greenery_clouds, ribbon_clouds, falling_clouds):
        yield from part(time)


ARTWORK = artwork_from_scene(
    Scene(
        duration=DURATION,
        still_time=STILL_TIME,
        camera=CAMERA,
        lighting=LIGHTING,
        clouds=clouds,
        overlays=(draw_sky, draw_message),
        medium=partial(ink_on_paper, paper=PAPER, wash=0.80),
    )
)
