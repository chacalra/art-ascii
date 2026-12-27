"""A clay pot with seven tulips in front of a window with a starry sky."""

from collections.abc import Iterator

from art_ascii.artworks.tulips.overlays import draw_fireflies, draw_message
from art_ascii.artworks.tulips.plant import plant_clouds
from art_ascii.artworks.tulips.room import room_clouds
from art_ascii.artworks.tulips.stage import CAMERA, LIGHTING, arrange
from art_ascii.artworks.tulips.timeline import DURATION, STILL_TIME
from art_ascii.engine.artwork import artwork_from_scene
from art_ascii.engine.cloud import Cloud
from art_ascii.engine.medium import light_on_black
from art_ascii.engine.scene import Scene


def clouds(time: float) -> Iterator[Cloud]:
    yield from room_clouds(time)
    yield from plant_clouds(time)


ARTWORK = artwork_from_scene(
    Scene(
        duration=DURATION,
        still_time=STILL_TIME,
        camera=CAMERA,
        lighting=LIGHTING,
        clouds=clouds,
        arrange=arrange,
        overlays=(draw_fireflies, draw_message),
        medium=light_on_black,
    )
)
